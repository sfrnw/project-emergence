"""Run EXP-008l (H040a/H040b): Symmetric & Asymmetric Quadratic Flat-Curvature Ollivier-Ricci Potentials vs Monotonic Ricci Flow."""

from __future__ import annotations

import importlib.util
import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.distances import compute_pairwise_information_stats

OUT = ROOT / "reports" / "verification" / "ricci" / "EXP-008l"
SIZES = (36, 64, 100)
MODES = ("ricci_quad_flat_sym", "ricci_quad_flat_asym", "ricci_mono_mid", "birkhoff_box_cap_mi_ep120")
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

_spec8j = importlib.util.spec_from_file_location("exp008j_mod", ROOT / "experiments" / "EXP-008j" / "run_exp008j.py")
assert _spec8j is not None and _spec8j.loader is not None
_mod8j = importlib.util.module_from_spec(_spec8j)
_spec8j.loader.exec_module(_mod8j)
extract_top_3n = _mod8j.extract_top_3n
canonical_edges = _mod8j.canonical_edges
lcc_fraction = _mod8j.lcc_fraction

_spec8k = importlib.util.spec_from_file_location("exp008k_mod", ROOT / "experiments" / "EXP-008k" / "run_exp008k.py")
assert _spec8k is not None and _spec8k.loader is not None
_mod8k = importlib.util.module_from_spec(_spec8k)
_spec8k.loader.exec_module(_mod8k)
ollivier_ricci_matrix = _mod8k.ollivier_ricci_matrix
eval_final_dynamics_and_arealaw = _mod8k.eval_final_dynamics_and_arealaw


def stream(n: int, seed: int, slot: int) -> int:
    return int(np.random.SeedSequence([816, n, seed, slot]).generate_state(1)[0])


def validate_seeds() -> int:
    """Guarantee zero internal collisions and strict disjointness from EXP-008i (810), EXP-008j (812), EXP-008k (815)."""
    slots = [*range(122), 900, 901, 902]
    vals = [stream(n, s, sl) for n in SIZES for s in range(6) for sl in slots]
    if min(vals) <= 60000 or len(vals) != len(set(vals)):
        raise ValueError("Internal seed collision or low seed in EXP-008l")
    for prev_tag in (810, 812, 815):
        prev_vals = {int(np.random.SeedSequence([prev_tag, n, s, sl]).generate_state(1)[0]) for n in SIZES for s in range(6) for sl in slots}
        if set(vals) & prev_vals:
            raise ValueError(f"Seed overlap with tag {prev_tag}")
    return len(vals)


def curvature_modulation_factor(K_mat: np.ndarray, mode: str) -> np.ndarray:
    """Strictly local, permutation-equivariant curvature potential factor applied elementwise to MI drive."""
    if mode == "ricci_quad_flat_sym":
        return np.exp(-2.5 * (K_mat * K_mat))
    if mode == "ricci_quad_flat_asym":
        k_pos = np.maximum(K_mat, 0.0)
        k_neg = np.maximum(-K_mat, 0.0)
        return np.exp(-3.0 * (k_pos * k_pos) - 0.8 * (k_neg * k_neg))
    if mode == "ricci_mono_mid":
        return np.exp(-1.15 * K_mat)
    if mode == "birkhoff_box_cap_mi_ep120":
        return np.ones_like(K_mat)
    raise ValueError(f"Unknown mode: {mode}")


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

        if mode == "birkhoff_box_cap_mi_ep120":
            mod_drive = drive
        else:
            G_curr, _ = extract_top_3n(W)
            K_mat, _ = ollivier_ricci_matrix(G_curr)
            mod_drive = drive * curvature_modulation_factor(K_mat, mode)
            np.fill_diagonal(mod_drive, 0.0)

        total_drive = mod_drive / max(float(mod_drive.mean()), 1e-12)
        W_raw = (1.0 - alpha) * W + alpha * total_drive * (capacity / (n - 1))
        W = birkhoff_box_project(np.maximum(0.0, W_raw - lam_shrink) + 1e-6, capacity=capacity, max_edge_frac=0.25, n_iter=50)
        if ep in CHECKPOINTS:
            snaps[ep] = W.copy()

    archive_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(archive_dir / f"{mode}_{n}_{seed}.npz", **{f"ep{ep}": w for ep, w in snaps.items()})
    return snaps


def edge_curvature_distribution(G: nx.Graph) -> dict[str, float]:
    """Compute exact anti-bimodal flatness distribution on E(G)."""
    K_mat, _ = ollivier_ricci_matrix(G)
    vals = np.array([K_mat[u, v] for u, v in G.edges()], dtype=np.float64)
    if vals.size == 0:
        return {
            "mean_ricci_kappa_120": 0.0,
            "kap_std_120": 0.0,
            "flat_edge_frac_120": 0.0,
            "pos_edge_frac_120": 0.0,
            "neg_edge_frac_120": 0.0,
        }
    return {
        "mean_ricci_kappa_120": float(np.mean(vals)),
        "kap_std_120": float(np.std(vals)),
        "flat_edge_frac_120": float(np.mean(np.abs(vals) <= 0.15)),
        "pos_edge_frac_120": float(np.mean(vals > 0.25)),
        "neg_edge_frac_120": float(np.mean(vals < -0.25)),
    }


def eval_trial_dynamics_816(
    W120: np.ndarray,
    G120: nx.Graph,
    e_cap: set[tuple[int, int]],
    n: int,
    seed: int,
) -> dict[str, float]:
    """Use EXP-008l's disjoint tag-816 evaluation streams for held-out Glauber CE & Wishart-debiased area law."""
    # Patch _mod8k.stream temporarily to tag 816? No — cleaner to call directly with tag-816 seeds!
    import math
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
    order = _mod8k.coordinate_free_fiedler_order(G120)
    mi_f = 0.5 * (_mod8k.gaussian_cut_mi(R_reg, order[:k_half]) + _mod8k.gaussian_cut_mi(R_reg, order[-k_half:]))
    rng_c = np.random.default_rng(stream(n, seed, 902))
    mi_r = float(np.mean([_mod8k.gaussian_cut_mi(R_reg, rng_c.choice(n, size=k_half, replace=False)) for _ in range(20)]))
    mi_f_deb = max(0.0, mi_f - wishart_bias)
    mi_r_deb = max(1e-6, mi_r - wishart_bias)
    return {
        "ce_gain_full": ce_full,
        "ce_gain_pers": ce_pers,
        "eta_area_debiased": float(mi_f_deb / mi_r_deb),
    }


def main() -> None:
    t0 = time.perf_counter()
    n_seeds_total = validate_seeds()
    OUT.mkdir(parents=True, exist_ok=True)
    w_dir = OUT / "weights"

    decisions: list[dict[str, Any]] = []
    print("=== EXP-008l (H040a/H040b): Quadratic Flat-Curvature Ricci Potentials vs Monotonic Flow ===", flush=True)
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
                emb_k5 = [c for c in nx.find_cliques(g120) if len(c) >= 5]
                diam120 = float(nx.diameter(g120.subgraph(lcc120_nodes))) if len(lcc120_nodes) > 1 else 0.0
                aspl120 = float(nx.average_shortest_path_length(g120.subgraph(lcc120_nodes))) if len(lcc120_nodes) > 1 else 0.0
                clust120 = float(nx.average_clustering(g120))
                comms = nx.community.louvain_communities(g120, seed=0)
                louvain_q = float(nx.community.modularity(g120, comms)) if g120.number_of_edges() > 0 else 0.0

                kap_stats = edge_curvature_distribution(g120)
                lcc_cap = lcc_fraction(n, e_cap)
                retained_edge_frac = float(len(e_cap) / max(len(e_120), 1))
                max_row_err = float(max(row_errs))
                dyn = eval_trial_dynamics_816(W120, g120, e_cap, n, seed)

                pass_h040a = bool(
                    max_row_err <= 0.0085
                    and lcc_cap >= 0.90
                    and retained_edge_frac >= 0.50
                    and kap_stats["flat_edge_frac_120"] >= 0.45
                    and kap_stats["kap_std_120"] <= 0.35
                    and len(emb_k5) <= 2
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
                        "n_embedded_k5_120": float(len(emb_k5)),
                        "louvain_Q_120": louvain_q,
                        "lcc_diameter_120": diam120,
                        "lcc_aspl_120": aspl120,
                        **kap_stats,
                        **dyn,
                        "pass_h040a": pass_h040a,
                    }
                )
        for mode in MODES:
            sub = [r for r in decisions if r["N"] == n and r["mode"] == mode]
            print(
                f"  N={n:3d} {mode:25s}: lcc_cap={np.mean([r['lcc_cap'] for r in sub]):.3f} "
                f"ret={np.mean([r['retained_edge_frac'] for r in sub]):.2f} "
                f"flat={np.mean([r['flat_edge_frac_120'] for r in sub]):.2f} "
                f"k_std={np.mean([r['kap_std_120'] for r in sub]):.2f} "
                f"k_mu={np.mean([r['mean_ricci_kappa_120'] for r in sub]):+.2f} "
                f"embK5={np.mean([r['n_embedded_k5_120'] for r in sub]):4.1f} "
                f"cl={np.mean([r['avg_clustering_120'] for r in sub]):.2f} "
                f"Q={np.mean([r['louvain_Q_120'] for r in sub]):.2f} "
                f"eta={np.mean([r['eta_area_debiased'] for r in sub]):.2f} "
                f"CE={np.mean([r['ce_gain_full'] for r in sub]):+.4f} H040a={sum(r['pass_h040a'] for r in sub)}/6",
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
        per_n = {int(n): int(sub_m[sub_m["N"] == n]["pass_h040a"].sum()) for n in SIZES}
        h40a_ok = all(v >= 5 for v in per_n.values())
        sub_agg = agg[agg["mode"] == mode].sort_values("N")
        alpha_diam = float(np.polyfit(np.log(sub_agg["N"].to_numpy(float)), np.log(np.maximum(sub_agg["lcc_diameter_120"].to_numpy(float), 1e-6)), 1)[0])
        eta_100 = float(sub_agg[sub_agg["N"] == 100]["eta_area_debiased"].iloc[0])
        h40b_ok = bool(h40a_ok and eta_100 <= 0.40 and alpha_diam >= 0.35)
        gates[mode] = {
            "per_n_h040a_passes": per_n,
            "h040a_pass": h40a_ok,
            "h040b_pass": h40b_ok,
            "diam_exponent_alpha": alpha_diam,
            "eta_area_debiased_n100": eta_100,
        }

    overall = {
        "H040a": any(gates[m]["h040a_pass"] for m in ("ricci_quad_flat_sym", "ricci_quad_flat_asym")),
        "H040b": any(gates[m]["h040b_pass"] for m in ("ricci_quad_flat_sym", "ricci_quad_flat_asym")),
    }
    elapsed = time.perf_counter() - t0
    save_json(
        OUT / "summary.json",
        {
            "experiment": "EXP-008l",
            "analysis": "paired OT correction",
            "ot_marginal_tolerance": _mod8k.OT_TOL,
            "ot_iteration_limit": _mod8k.OT_MAX_ITER,
            "elapsed_seconds": elapsed,
            "distinct_seed_count": n_seeds_total,
            "passes": overall,
            "gates_by_mode": gates,
            "summary": agg.to_dict(orient="records"),
        },
    )
    save_json(OUT / "provenance.json", collect_provenance({"experiment": "EXP-008l", "distinct_seed_count": n_seeds_total, "elapsed": elapsed}))
    print(f"\nEXP-008l COMPLETE in {elapsed:.1f}s! Overall: {overall}", flush=True)


if __name__ == "__main__":
    main()
