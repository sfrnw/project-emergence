"""Paired numerical correction to EXP-008k. Local curvature on a globally ranked backbone."""

from __future__ import annotations

import importlib.util
import math
import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.distances import compute_pairwise_information_stats

OUT = ROOT / "reports" / "verification" / "ricci" / "EXP-008k"
SIZES = (36, 64, 100)
MODES = ("ricci_flow_mi_mild", "ricci_flow_mi_strong", "birkhoff_box_cap_mi_ep120", "const_fiedler_mi")
CHECKPOINTS = (80, 90, 100, 110, 120)

_spec8 = importlib.util.spec_from_file_location("exp008_mod", ROOT / "experiments" / "EXP-008" / "run_exp008.py")
assert _spec8 is not None and _spec8.loader is not None
_mod8 = importlib.util.module_from_spec(_spec8)
_spec8.loader.exec_module(_mod8)
_weighted_glauber_numba = _mod8._weighted_glauber_numba
sinkhorn_symmetric_normalize = _mod8.sinkhorn_symmetric_normalize

_spec8e = importlib.util.spec_from_file_location("exp008e_mod", ROOT / "experiments" / "EXP-008e" / "run_exp008e.py")
assert _spec8e is not None and _spec8e.loader is not None
_mod8e = importlib.util.module_from_spec(_spec8e)
_spec8e.loader.exec_module(_mod8e)
birkhoff_box_project = _mod8e.birkhoff_box_project

_spec8g = importlib.util.spec_from_file_location("exp008g_mod", ROOT / "experiments" / "EXP-008g" / "run_exp008g.py")
assert _spec8g is not None and _spec8g.loader is not None
_mod8g = importlib.util.module_from_spec(_spec8g)
_spec8g.loader.exec_module(_mod8g)
fiedler_gradient_matrix = _mod8g.fiedler_gradient_matrix

_spec8j = importlib.util.spec_from_file_location("exp008j_mod", ROOT / "experiments" / "EXP-008j" / "run_exp008j.py")
assert _spec8j is not None and _spec8j.loader is not None
_mod8j = importlib.util.module_from_spec(_spec8j)
_spec8j.loader.exec_module(_mod8j)
extract_top_3n = _mod8j.extract_top_3n
canonical_edges = _mod8j.canonical_edges
lcc_fraction = _mod8j.lcc_fraction

_spec10 = importlib.util.spec_from_file_location("exp010_mod", ROOT / "experiments" / "EXP-010" / "run_exp010.py")
assert _spec10 is not None and _spec10.loader is not None
_mod10 = importlib.util.module_from_spec(_spec10)
_spec10.loader.exec_module(_mod10)
gaussian_cut_mi = _mod10.gaussian_cut_mi
coordinate_free_fiedler_order = _mod10.coordinate_free_fiedler_order


def stream(n: int, seed: int, slot: int) -> int:
    return int(np.random.SeedSequence([815, n, seed, slot]).generate_state(1)[0])


def validate_seeds() -> int:
    """Guarantee zero internal collisions and strict disjointness from EXP-008i (810) and EXP-008j (812)."""
    slots = [*range(122), 900, 901, 902]
    vals = [stream(n, s, sl) for n in SIZES for s in range(6) for sl in slots]
    if min(vals) <= 60000 or len(vals) != len(set(vals)):
        raise ValueError("Internal seed collision or low seed value in EXP-008k")
    vals_8i = {int(np.random.SeedSequence([810, n, s, sl]).generate_state(1)[0]) for n in SIZES for s in range(6) for sl in [*range(122), 500]}
    vals_8j = {int(np.random.SeedSequence([812, n, s, sl]).generate_state(1)[0]) for n in SIZES for s in range(6) for sl in [*range(122), 900, 901]}
    if (set(vals) & vals_8i) or (set(vals) & vals_8j):
        raise ValueError("Seed overlap with EXP-008i or EXP-008j")
    return len(vals)


# The archived runs used a fixed iteration ceiling with no feasibility check.
# Keep the corrected, paired reanalysis separate from those original records.
OT_TOL = 1e-13
OT_MAX_ITER = 256


@njit
def _uniform_transport_plan(cost: np.ndarray, eps: float, max_iter: int) -> np.ndarray:
    """Scale exp(-cost/eps) to uniform margins, or fail before using a biased cost.

    For these hop distances and eps=.05, kernel entries are in [exp(-60), 1].
    After eight Sinkhorn steps accelerate slow modes by Newton updates to the
    log column multipliers. Row normalization eliminates the row potentials.
    """
    if not (eps >= 0.01 and math.isfinite(eps)):
        raise ValueError("Expected finite eps >= 0.01 for the bounded hop kernel")
    m, n = cost.shape
    plan = np.exp(-cost / eps)
    target_row = 1.0 / m
    target_col = 1.0 / n
    col = np.empty(n)
    for it in range(max_iter):
        col.fill(0.0)
        error = 0.0
        for i in range(m):
            scale = target_row / plan[i].sum()
            row_sum = 0.0
            for j in range(n):
                plan[i, j] *= scale
                col[j] += plan[i, j]
                row_sum += plan[i, j]
            error = max(error, abs(row_sum - target_row))
        for j in range(n):
            error = max(error, abs(col[j] - target_col))
        if error <= OT_TOL:
            return plan

        if it < 8:
            factor = target_col / col
        else:
            # Jacobian of column sums after row normalization. The constant
            # direction is a gauge freedom. A small ridge also stabilizes
            # nearly disconnected kernels without changing the stopping test.
            jac = np.diag(col + 1e-14) - m * (plan.T @ plan)
            delta = np.linalg.solve(jac, target_col - col)
            # Bound the change in pairwise log odds during the damped phase.
            delta -= delta.mean()
            factor = np.exp(delta / max(1.0, delta.max() - delta.min()))
        for i in range(m):
            for j in range(n):
                plan[i, j] *= factor[j]
    raise RuntimeError("Entropic OT marginal tolerance not reached")


@njit
def _entropic_ot_ricci_numba(
    A: np.ndarray,
    A2: np.ndarray,
    edge_u: np.ndarray,
    edge_v: np.ndarray,
    eps: float = 0.05,
    n_sinkhorn: int = OT_MAX_ITER,
) -> np.ndarray:
    """Entropic transport cost on exact hop distances in {0, 1, 2, 3}."""
    n = A.shape[0]
    m = len(edge_u)
    kappas = np.zeros(m, dtype=np.float64)

    deg = np.zeros(n, dtype=np.int64)
    for i in range(n):
        c = 0
        for j in range(n):
            if A[i, j] > 0:
                c += 1
        deg[i] = c
    max_d = 1
    for i in range(n):
        if deg[i] > max_d:
            max_d = deg[i]
    nbrs = np.empty((n, max_d), dtype=np.int64)
    for i in range(n):
        idx = 0
        for j in range(n):
            if A[i, j] > 0:
                nbrs[i, idx] = j
                idx += 1

    for e in range(m):
        u = edge_u[e]
        v = edge_v[e]
        du = deg[u]
        dv = deg[v]
        if du == 0 or dv == 0:
            kappas[e] = 0.0
            continue
        C = np.empty((du, dv), dtype=np.float64)
        for i in range(du):
            x = nbrs[u, i]
            for j in range(dv):
                y = nbrs[v, j]
                if x == y:
                    d_xy = 0.0
                elif A[x, y] > 0:
                    d_xy = 1.0
                elif A2[x, y] > 0:
                    d_xy = 2.0
                else:
                    d_xy = 3.0
                C[i, j] = d_xy

        plan = _uniform_transport_plan(C, eps, n_sinkhorn)
        w1 = 0.0
        for i in range(du):
            for j in range(dv):
                w1 += plan[i, j] * C[i, j]
        kap = 1.0 - w1
        if kap < -1.5:
            kap = -1.5
        elif kap > 1.0:
            kap = 1.0
        kappas[e] = kap

    return kappas


def ollivier_ricci_matrix(G: nx.Graph) -> tuple[np.ndarray, float]:
    """Return symmetric N x N matrix of strictly local entropic-OT Ollivier-Ricci curvatures on E(G) and mean kappa."""
    n = G.number_of_nodes()
    m = G.number_of_edges()
    K_mat = np.zeros((n, n), dtype=np.float64)
    if m == 0:
        return K_mat, 0.0
    A = nx.to_numpy_array(G, nodelist=range(n), weight=None, dtype=np.int64)
    A2 = A @ A
    edges = list(G.edges())
    eu = np.array([u for u, _ in edges], dtype=np.int64)
    ev = np.array([v for _, v in edges], dtype=np.int64)
    kappas = _entropic_ot_ricci_numba(A, A2, eu, ev, eps=0.05)
    for idx in range(m):
        u, v = int(eu[idx]), int(ev[idx])
        kv = float(kappas[idx])
        K_mat[u, v] = kv
        K_mat[v, u] = kv
    return K_mat, float(np.mean(kappas))


def train_and_archive(mode: str, n: int, seed: int, archive_dir: Path) -> dict[int, np.ndarray]:
    """Run 120 epochs and archive W at ep = 80, 90, 100, 110, 120."""
    capacity = 0.85
    alpha = 0.35
    lam_shrink = 0.28 * capacity / (n - 1)
    rng = np.random.default_rng(stream(n, seed, 0))
    noise = rng.normal(0.0, 2e-3 * (36.0 / n), size=(n, n))
    W = sinkhorn_symmetric_normalize(np.full((n, n), capacity / (n - 1)) + 0.5 * (noise + noise.T), capacity=capacity)

    snaps: dict[int, np.ndarray] = {}
    for ep in range(1, 121):
        hist = _weighted_glauber_numba(W, n_burn=50, n_samples=350, thin=2, seed=stream(n, seed, ep))
        MI = compute_pairwise_information_stats(hist)["MI"].copy()
        np.fill_diagonal(MI, 0.0)
        drive = (MI + 1e-6) ** 1.5
        drive_norm = drive / max(float(drive.mean()), 1e-12)

        if mode == "birkhoff_box_cap_mi_ep120":
            total_drive = drive_norm
        elif mode == "const_fiedler_mi":
            F, _ = fiedler_gradient_matrix(W)
            F_norm = F / max(float(F.mean()), 1e-12)
            total_drive = drive_norm + 0.25 * F_norm
        elif mode in ("ricci_flow_mi_mild", "ricci_flow_mi_strong"):
            gamma_rc = 0.80 if mode == "ricci_flow_mi_mild" else 1.60
            G_curr, _ = extract_top_3n(W)
            K_mat, _ = ollivier_ricci_matrix(G_curr)
            # Local curvature-flattening modulation: weakens K_5 cliques (kappa>0), fixes flat 2D plaquettes (kappa=0), boosts bottlenecks (kappa<0)
            mod_drive = drive * np.exp(-gamma_rc * K_mat)
            np.fill_diagonal(mod_drive, 0.0)
            total_drive = mod_drive / max(float(mod_drive.mean()), 1e-12)
        else:
            raise ValueError(f"Unknown mode: {mode}")

        W_raw = (1.0 - alpha) * W + alpha * (total_drive / max(float(total_drive.mean()), 1e-12)) * (capacity / (n - 1))
        W = birkhoff_box_project(np.maximum(0.0, W_raw - lam_shrink) + 1e-6, capacity=capacity, max_edge_frac=0.25, n_iter=50)
        if ep in CHECKPOINTS:
            snaps[ep] = W.copy()

    archive_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(archive_dir / f"{mode}_{n}_{seed}.npz", **{f"ep{ep}": w for ep, w in snaps.items()})
    return snaps


def eval_final_dynamics_and_arealaw(
    W120: np.ndarray,
    G120: nx.Graph,
    e_cap: set[tuple[int, int]],
    n: int,
    seed: int,
) -> dict[str, float]:
    """Fresh held-out Glauber trajectory on W120: CE gain + Session 14 Wishart-debiased half-cut area compression."""
    T = 3000
    hist = _weighted_glauber_numba(W120, n_burn=250, n_samples=T, thin=2, seed=stream(n, seed, 900))
    h_tr, h_te = hist[:1000], hist[1000:]
    rng = np.random.default_rng(stream(n, seed, 901))

    def _ce_gain(edge_subset: set[tuple[int, int]] | None) -> float:
        adj: list[list[int]] = [[] for _ in range(n)]
        if edge_subset is not None:
            for u, v in edge_subset:
                adj[u].append(v)
                adj[v].append(u)
        gains = []
        for i in range(n):
            others = [j for j in range(n) if j != i]
            if edge_subset is None:
                row_w = W120[i].copy()
                row_w[i] = -1.0
                nbrs = np.argsort(-row_w)[:4]
            else:
                cands = adj[i]
                if not cands:
                    gains.append(0.0)
                    continue
                nbrs = np.array(sorted(cands, key=lambda j: (-float(W120[i, j]), j))[:4], dtype=np.int64)
            k = len(nbrs)
            rand_nbrs = rng.choice(others, size=k, replace=False)
            n_states = 2 * (k + 1)
            ce_vals = []
            for idx_arr in (nbrs, rand_nbrs):
                x_tr = (h_tr[:-1, i] * (k + 1) + h_tr[:-1][:, idx_arr].sum(axis=1)).astype(np.int32)
                y_tr = h_tr[1:, i]
                x_te = (h_te[:-1, i] * (k + 1) + h_te[:-1][:, idx_arr].sum(axis=1)).astype(np.int32)
                y_te = h_te[1:, i]
                ct = np.bincount(x_tr, minlength=n_states).astype(np.float64)
                cp = np.bincount(x_tr, weights=y_tr, minlength=n_states).astype(np.float64)
                probs = np.clip((cp + 1.0) / (ct + 2.0), 1e-6, 1.0 - 1e-6)
                p_te = probs[x_te]
                ce_vals.append(-float(np.mean(y_te * np.log2(p_te) + (1.0 - y_te) * np.log2(1.0 - p_te))))
            gains.append(ce_vals[1] - ce_vals[0])
        return float(np.mean(gains))

    ce_full = _ce_gain(None)
    ce_pers = _ce_gain(e_cap)

    # Session 14 Wishart-debiased half-system boundary compression eta_area(N/2) on unweighted G120 Fiedler sweep
    X = hist.astype(np.float64)
    Xc = X - X.mean(axis=0, keepdims=True)
    std = np.std(Xc, axis=0)
    Xs = np.zeros_like(Xc)
    valid = std > 1e-12
    Xs[:, valid] = Xc[:, valid] / std[None, valid]
    R_raw = (Xs.T @ Xs) / float(T)
    R_reg = (1.0 - 1e-3) * R_raw + 1e-3 * np.eye(n)

    k_half = n // 2
    wishart_bias = float(k_half * (n - k_half) / (2.0 * T * math.log(2.0)))
    order = coordinate_free_fiedler_order(G120)
    mi_f = 0.5 * (gaussian_cut_mi(R_reg, order[:k_half]) + gaussian_cut_mi(R_reg, order[-k_half:]))
    rng_c = np.random.default_rng(stream(n, seed, 902))
    mi_r = float(np.mean([gaussian_cut_mi(R_reg, rng_c.choice(n, size=k_half, replace=False)) for _ in range(20)]))
    mi_f_deb = max(0.0, mi_f - wishart_bias)
    mi_r_deb = max(1e-6, mi_r - wishart_bias)
    eta_deb = float(mi_f_deb / mi_r_deb)

    return {
        "ce_gain_full": ce_full,
        "ce_gain_pers": ce_pers,
        "mi_half_fiedler_debiased": mi_f_deb,
        "mi_half_rand_debiased": mi_r_deb,
        "eta_area_debiased": eta_deb,
    }


def main() -> None:
    t0 = time.perf_counter()
    n_seeds_total = validate_seeds()
    OUT.mkdir(parents=True, exist_ok=True)
    w_dir = OUT / "weights"

    decisions: list[dict[str, Any]] = []
    print("=== EXP-008k (H039a/H039b): Local Entropic-OT Ollivier-Ricci Curvature Flow Plasticity ===", flush=True)
    for n in SIZES:
        tn = time.perf_counter()
        for seed in range(6):
            for mode in MODES:
                snaps = train_and_archive(mode, n, seed, w_dir)
                edge_sets = []
                row_errs = []
                g120 = None
                mass_120 = 0.0
                for ep in CHECKPOINTS:
                    w = snaps[ep]
                    g, mass = extract_top_3n(w)
                    edge_sets.append(canonical_edges(g))
                    row_errs.append(float(np.max(np.abs(w.sum(axis=1) - 0.85))))
                    if ep == 120:
                        g120 = g
                        mass_120 = mass
                assert g120 is not None
                e_120 = edge_sets[-1]
                e_cap = set.intersection(*edge_sets)
                W120 = snaps[120]
                u_idx, v_idx = np.triu_indices(n, 1)
                tot_w120 = float(W120[u_idx, v_idx].sum())
                mass_cap_120 = float(sum(W120[u, v] for u, v in e_cap) / max(tot_w120, 1e-12))

                comps120 = list(nx.connected_components(g120))
                lcc120_nodes = max(comps120, key=len)
                iso_k5 = [c for c in comps120 if len(c) == 5 and g120.subgraph(c).number_of_edges() == 10]
                diam120 = float(nx.diameter(g120.subgraph(lcc120_nodes))) if len(lcc120_nodes) > 1 else 0.0
                aspl120 = float(nx.average_shortest_path_length(g120.subgraph(lcc120_nodes))) if len(lcc120_nodes) > 1 else 0.0
                clust120 = float(nx.average_clustering(g120))
                _, mean_kap120 = ollivier_ricci_matrix(g120)

                lcc_cap = lcc_fraction(n, e_cap)
                retained_edge_frac = float(len(e_cap) / max(len(e_120), 1))
                max_row_err = float(max(row_errs))

                dyn = eval_final_dynamics_and_arealaw(W120, g120, e_cap, n, seed)

                pass_h039a = bool(
                    max_row_err <= 0.0085
                    and lcc_cap >= 0.90
                    and retained_edge_frac >= 0.50
                    and len(iso_k5) == 0
                    and clust120 <= 0.45
                    and dyn["ce_gain_full"] >= 0.015
                )

                decisions.append(
                    {
                        "mode": mode,
                        "N": n,
                        "seed": seed,
                        "n_edges_120": len(e_120),
                        "n_edges_cap": len(e_cap),
                        "retained_edge_frac": retained_edge_frac,
                        "max_row_error": max_row_err,
                        "lcc_120": float(len(lcc120_nodes) / n),
                        "lcc_cap": lcc_cap,
                        "mass_120": mass_120,
                        "mass_cap_120": mass_cap_120,
                        "avg_clustering_120": clust120,
                        "n_isolated_exact_k5_120": float(len(iso_k5)),
                        "mean_ricci_kappa_120": mean_kap120,
                        "lcc_diameter_120": diam120,
                        "lcc_aspl_120": aspl120,
                        **dyn,
                        "pass_h039a": pass_h039a,
                    }
                )
        for mode in MODES:
            sub = [r for r in decisions if r["N"] == n and r["mode"] == mode]
            print(
                f"  N={n:3d} {mode:25s}: lcc120={np.mean([r['lcc_120'] for r in sub]):.3f} "
                f"lcc_cap={np.mean([r['lcc_cap'] for r in sub]):.3f} ret={np.mean([r['retained_edge_frac'] for r in sub]):.2f} "
                f"cl={np.mean([r['avg_clustering_120'] for r in sub]):.2f} k5={np.mean([r['n_isolated_exact_k5_120'] for r in sub]):.1f} "
                f"kap={np.mean([r['mean_ricci_kappa_120'] for r in sub]):+.2f} d={np.mean([r['lcc_diameter_120'] for r in sub]):4.1f} "
                f"eta={np.mean([r['eta_area_debiased'] for r in sub]):.2f} CE={np.mean([r['ce_gain_full'] for r in sub]):+.4f} "
                f"H039a={sum(r['pass_h039a'] for r in sub)}/6",
                flush=True,
            )
        print(f"  [N={n} elapsed {time.perf_counter()-tn:.1f}s]", flush=True)

    df = pd.DataFrame(decisions)
    df.to_csv(OUT / "decisions.csv", index=False)
    agg = df.groupby(["mode", "N"]).mean(numeric_only=True).reset_index()
    agg.to_csv(OUT / "summary_table.csv", index=False)

    gates: dict[str, dict[str, Any]] = {}
    for mode in MODES:
        sub_m = df[df["mode"] == mode]
        per_n_h39a = {int(n): int(sub_m[sub_m["N"] == n]["pass_h039a"].sum()) for n in SIZES}
        h39a_ok = all(v >= 5 for v in per_n_h39a.values())

        sub_agg = agg[agg["mode"] == mode].sort_values("N")
        alpha_diam = float(np.polyfit(np.log(sub_agg["N"].to_numpy(float)), np.log(np.maximum(sub_agg["lcc_diameter_120"].to_numpy(float), 1e-6)), 1)[0])
        eta_100 = float(sub_agg[sub_agg["N"] == 100]["eta_area_debiased"].iloc[0])
        h39b_ok = bool(h39a_ok and eta_100 <= 0.40 and alpha_diam >= 0.35)
        gates[mode] = {
            "per_n_h039a_passes": per_n_h39a,
            "h039a_pass": h39a_ok,
            "h039b_pass": h39b_ok,
            "diam_exponent_alpha": alpha_diam,
            "eta_area_debiased_n100": eta_100,
        }

    overall = {
        "H039a": any(gates[m]["h039a_pass"] for m in ("ricci_flow_mi_mild", "ricci_flow_mi_strong")),
        "H039b": any(gates[m]["h039b_pass"] for m in ("ricci_flow_mi_mild", "ricci_flow_mi_strong")),
    }
    elapsed = time.perf_counter() - t0
    save_json(
        OUT / "summary.json",
        {
            "experiment": "EXP-008k",
            "analysis": "paired OT correction",
            "ot_marginal_tolerance": OT_TOL,
            "ot_iteration_limit": OT_MAX_ITER,
            "elapsed_seconds": elapsed,
            "distinct_seed_count": n_seeds_total,
            "passes": overall,
            "gates_by_mode": gates,
            "summary": agg.to_dict(orient="records"),
        },
    )
    save_json(OUT / "provenance.json", collect_provenance({"experiment": "EXP-008k", "distinct_seed_count": n_seeds_total, "elapsed": elapsed}))
    print(f"\nEXP-008k COMPLETE in {elapsed:.1f}s! Overall: {overall}", flush=True)


if __name__ == "__main__":
    main()
