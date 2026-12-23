"""Run EXP-010 (H038a/H038b): Inverse Cauchy-Crofton Half-Perimeter, 3-Body O-Information, and Coordinate-Free Cut-MI Area-Law Detector."""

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
from scipy.stats import mannwhitneyu, spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.agent_network import simulate_wolff_ising
from simulations.information_geometry.distances import compute_pairwise_information_stats

_spec1e = importlib.util.spec_from_file_location("exp001e_mod", ROOT / "experiments" / "EXP-001e" / "run_exp001e.py")
assert _spec1e is not None and _spec1e.loader is not None
_mod1e = importlib.util.module_from_spec(_spec1e)
_spec1e.loader.exec_module(_mod1e)
reconstruct_bartlett_precision_bonf = _mod1e.reconstruct_bartlett_precision_bonf

OUT = ROOT / "results" / "EXP-010"
CUT_SIZES = (4, 6, 8, 12, 16, 20, 24, 32)
FIT_CUT_SIZES = (4, 8, 12, 16, 24, 32)


def stream(geom_id: int, seed: int, slot: int) -> int:
    return int(np.random.SeedSequence([1010, geom_id, seed, slot]).generate_state(1)[0])


def validate_seeds() -> int:
    vals = [stream(gid, s, sl) for gid in range(1, 7) for s in range(10) for sl in (0, 1, 2, 3)]
    if min(vals) <= 60000 or len(vals) != len(set(vals)):
        raise ValueError("Seed collision or low seed in EXP-010")
    return len(vals)


def _binary_entropy_from_counts(counts: np.ndarray, total: float) -> float:
    p = counts[counts > 0] / total
    return float(-np.sum(p * np.log2(p)))


def triplet_information_metrics(history: np.ndarray, i: int, j: int, k: int) -> tuple[float, float, float]:
    """Exact binary 3-body (TC_3, DTC_3, O-information Omega_3) in bits from raw spin history."""
    T = float(history.shape[0])
    xi = history[:, i].astype(np.int32)
    xj = history[:, j].astype(np.int32)
    xk = history[:, k].astype(np.int32)

    hi = _binary_entropy_from_counts(np.bincount(xi, minlength=2), T)
    hj = _binary_entropy_from_counts(np.bincount(xj, minlength=2), T)
    hk = _binary_entropy_from_counts(np.bincount(xk, minlength=2), T)

    hij = _binary_entropy_from_counts(np.bincount((xi << 1) | xj, minlength=4), T)
    hjk = _binary_entropy_from_counts(np.bincount((xj << 1) | xk, minlength=4), T)
    hki = _binary_entropy_from_counts(np.bincount((xk << 1) | xi, minlength=4), T)

    hijk = _binary_entropy_from_counts(np.bincount((xi << 2) | (xj << 1) | xk, minlength=8), T)

    tc3 = max(0.0, hi + hj + hk - hijk)
    dtc3 = max(0.0, hij + hjk + hki - 2.0 * hijk)
    omega3 = tc3 - dtc3  # Exact Rosas-Mediano O-information for n=3: >0 redundant, <0 synergistic
    return float(tc3), float(dtc3), float(omega3)


def gaussian_cut_mi(corr_reg: np.ndarray, subset: np.ndarray) -> float:
    """Exact regularized multivariate Gaussian MI I_Gauss(A : V\\A) = 0.5*log2(det R_A det R_B / det R)."""
    n = corr_reg.shape[0]
    mask = np.zeros(n, dtype=bool)
    mask[subset] = True
    idx_a = np.flatnonzero(mask)
    idx_b = np.flatnonzero(~mask)
    if len(idx_a) == 0 or len(idx_b) == 0:
        return 0.0
    _, ld_all = np.linalg.slogdet(corr_reg)
    _, ld_a = np.linalg.slogdet(corr_reg[np.ix_(idx_a, idx_a)])
    _, ld_b = np.linalg.slogdet(corr_reg[np.ix_(idx_b, idx_b)])
    mi_nats = max(0.0, 0.5 * (ld_a + ld_b - ld_all))
    return float(mi_nats / math.log(2.0))


def coordinate_free_fiedler_order(G_hat: nx.Graph) -> np.ndarray:
    """Permutation-equivariant spectral ordering from the Fiedler eigenvector of reconstructed G_hat."""
    n = G_hat.number_of_nodes()
    if G_hat.number_of_edges() == 0:
        return np.arange(n, dtype=np.int64)
    A = nx.to_numpy_array(G_hat, nodelist=range(n), dtype=np.float64)
    # Add tiny uniform connectivity epsilon only if disconnected so Fiedler vector orders components cleanly
    comps = list(nx.connected_components(G_hat))
    if len(comps) > 1:
        A = A + 1e-4 * (1.0 - np.eye(n))
    L = np.diag(A.sum(axis=1)) - A
    _, evecs = np.linalg.eigh(L)
    v2 = evecs[:, 1]
    return np.argsort(v2, kind="mergesort")


def make_substrate(geom: str, seed: int, n: int = 64, t_samples: int = 5000) -> tuple[nx.Graph, np.ndarray, float]:
    """Generate raw spin history on matched N=64 substrates without exposing coordinates."""
    if geom == "ring_1d":
        G = nx.cycle_graph(n)
        cps = max(12, int(round(0.60 * n)))
        hist = simulate_wolff_ising(G, beta=0.485, n_samples=t_samples, n_burn=800, clusters_per_sample=cps, seed=stream(1, seed, 0))
        return G, hist, 0.485
    if geom == "torus_2d":
        side = int(round(math.sqrt(n)))
        G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(side, side, periodic=True))
        cps = max(12, int(round(0.60 * n)))
        hist = simulate_wolff_ising(G, beta=0.340, n_samples=t_samples, n_burn=800, clusters_per_sample=cps, seed=stream(2, seed, 0))
        return G, hist, 0.340
    if geom == "tree_binary":
        # 64-vertex rooted binary tree (depth 5 has 63 nodes; add 1 leaf to node 31 -> 64 nodes)
        G = nx.balanced_tree(2, 5)
        G.add_edge(31, 63)
        assert G.number_of_nodes() == n and nx.is_tree(G)
        cps = max(12, int(round(0.60 * n)))
        hist = simulate_wolff_ising(G, beta=0.485, n_samples=t_samples, n_burn=800, clusters_per_sample=cps, seed=stream(3, seed, 0))
        return G, hist, 0.485
    if geom == "expander_4reg":
        G = nx.convert_node_labels_to_integers(nx.random_regular_graph(4, n, seed=stream(4, seed, 1)))
        cps = max(12, int(round(0.60 * n)))
        hist = simulate_wolff_ising(G, beta=0.350, n_samples=t_samples, n_burn=800, clusters_per_sample=cps, seed=stream(4, seed, 0))
        return G, hist, 0.350
    if geom == "xor_synergy_null":
        rng = np.random.default_rng(stream(5, seed, 0))
        hist = np.empty((t_samples, n), dtype=np.uint8)
        for tr in range(21):
            a = (rng.random(t_samples) < 0.5).astype(np.uint8)
            b = (rng.random(t_samples) < 0.5).astype(np.uint8)
            hist[:, 3 * tr] = a
            hist[:, 3 * tr + 1] = b
            hist[:, 3 * tr + 2] = a ^ b
        hist[:, 63] = (rng.random(t_samples) < 0.5).astype(np.uint8)
        return nx.empty_graph(n), hist, 0.0
    if geom == "iid_white_noise_null":
        rng = np.random.default_rng(stream(6, seed, 0))
        hist = (rng.random((t_samples, n)) < 0.5).astype(np.uint8)
        return nx.empty_graph(n), hist, 0.0
    raise ValueError(f"Unknown geometry: {geom}")


def evaluate_run(geom: str, geom_id: int, seed: int) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    n = 64
    G_true, hist, beta = make_substrate(geom, seed=seed, n=n, t_samples=5000)
    stats = compute_pairwise_information_stats(hist)
    rho = stats["rho"].copy()
    np.fill_diagonal(rho, 0.0)
    abs_rho = np.abs(rho)
    d_info = -np.log(np.clip(abs_rho, 1e-4, 1.0))
    np.fill_diagonal(d_info, 0.0)

    # Check empirical nearest-neighbor correlation on true edges (for matched-rho_nn verification)
    if G_true.number_of_edges() > 0:
        emp_rho_nn = float(np.mean([abs_rho[u, v] for u, v in G_true.edges()]))
    else:
        iu, iv = np.triu_indices(n, 1)
        emp_rho_nn = float(np.mean(abs_rho[iu, iv]))

    # Part 1: Inverse Half-Perimeter & 3-Body O-Information
    rng_tr = np.random.default_rng(stream(geom_id, seed, 2))
    local_triples: list[tuple[int, int, int]] = []
    seen: set[tuple[int, int, int]] = set()
    # Coordinate-free local triples: for each vertex i, pair it with top-k pairwise partners (and 2-hop partners)
    for i in range(n):
        order_i = np.argsort(-abs_rho[i])
        top_nbrs = [int(x) for x in order_i if x != i][:4]
        for a_idx in range(len(top_nbrs)):
            for b_idx in range(a_idx + 1, len(top_nbrs)):
                tri = tuple(sorted((i, top_nbrs[a_idx], top_nbrs[b_idx])))
                if tri not in seen:
                    seen.add(tri)
                    local_triples.append(tri)
    # Mix in random triples spanning wider half-perimeters to test full range cleanly!
    while len(local_triples) < 200:
        tri = tuple(sorted(rng_tr.choice(n, size=3, replace=False).tolist()))
        if tri not in seen:
            seen.add(tri)
            local_triples.append(tri)
    if len(local_triples) > 200:
        # Take 120 top-local + 80 wider random triples to cover full half-perimeter spectrum
        sel_local = local_triples[:120]
        sel_rand: list[tuple[int, int, int]] = []
        seen_sel = set(sel_local)
        while len(sel_rand) < 80:
            tri = tuple(sorted(rng_tr.choice(n, size=3, replace=False).tolist()))
            if tri not in seen_sel:
                seen_sel.add(tri)
                sel_rand.append(tri)
        eval_triples = sel_local + sel_rand
    else:
        eval_triples = local_triples[:200]

    tcs, omegas, half_perims = [], [], []
    for i, j, k in eval_triples:
        tc3, _, om3 = triplet_information_metrics(hist, i, j, k)
        hp = 0.5 * (d_info[i, j] + d_info[j, k] + d_info[k, i])
        tcs.append(tc3)
        omegas.append(om3)
        half_perims.append(hp)

    neglog_tc = -np.log(np.maximum(np.array(tcs), 1e-6))
    rho_hp_tc = float(spearmanr(neglog_tc, half_perims).statistic) if np.std(neglog_tc) > 1e-12 and np.std(half_perims) > 1e-12 else float("nan")
    mean_tc_local = float(np.mean(tcs))
    mean_omega_local = float(np.mean(omegas))

    # Planted/sequential 21 disjoint triples check (critical for xor_synergy_null vs iid_white_noise_null)
    planted_tcs, planted_omegas = [], []
    for tr in range(21):
        tc3, _, om3 = triplet_information_metrics(hist, 3 * tr, 3 * tr + 1, 3 * tr + 2)
        planted_tcs.append(tc3)
        planted_omegas.append(om3)

    # Part 2: Coordinate-Free Multivariate Cut-MI Area-Law Scaling
    G_hat, _ = reconstruct_bartlett_precision_bonf(hist, alpha=0.05, ridge=1e-4)
    order = coordinate_free_fiedler_order(G_hat)

    # Regularized spin correlation matrix R (eps = 1e-3)
    X = hist.astype(np.float64)
    Xc = X - X.mean(axis=0, keepdims=True)
    std = np.std(Xc, axis=0)
    Xs = np.zeros_like(Xc)
    valid = std > 1e-12
    Xs[:, valid] = Xc[:, valid] / std[None, valid]
    R_raw = (Xs.T @ Xs) / float(X.shape[0])
    R_reg = (1.0 - 1e-3) * R_raw + 1e-3 * np.eye(n)

    rng_cut = np.random.default_rng(stream(geom_id, seed, 3))
    cut_rows: list[dict[str, Any]] = []
    fit_k, fit_mi = [], []
    eta_32 = float("nan")
    mi_32 = float("nan")

    for k in CUT_SIZES:
        # Sign-invariant sweep average: prefix order[:k] and suffix order[-k:]
        mi_fwd = gaussian_cut_mi(R_reg, order[:k])
        mi_bwd = gaussian_cut_mi(R_reg, order[-k:])
        mi_fied = 0.5 * (mi_fwd + mi_bwd)

        # Random cut baseline (20 uniform subsets of size k)
        rand_mis = [gaussian_cut_mi(R_reg, rng_cut.choice(n, size=k, replace=False)) for _ in range(20)]
        mi_rand = float(np.mean(rand_mis))
        eta = float(mi_fied / max(mi_rand, 1e-9))

        cut_rows.append(
            {
                "geometry": geom,
                "seed": seed,
                "k": k,
                "mi_fiedler_bits": mi_fied,
                "mi_rand_bits": mi_rand,
                "area_ratio_eta": eta,
            }
        )
        if k in FIT_CUT_SIZES:
            fit_k.append(float(k))
            fit_mi.append(max(mi_fied, 1e-6))
        if k == 32:
            eta_32 = eta
            mi_32 = mi_fied

    gamma_cut = float(np.polyfit(np.log(fit_k), np.log(fit_mi), 1)[0])

    row = {
        "geometry": geom,
        "seed": seed,
        "beta": beta,
        "emp_rho_nn": emp_rho_nn,
        "n_hat_edges": float(G_hat.number_of_edges()),
        "rho_neglog_tc_vs_halfperim": rho_hp_tc,
        "mean_tc3_local": mean_tc_local,
        "mean_omega3_local": mean_omega_local,
        "planted_tc3_mean": float(np.mean(planted_tcs)),
        "planted_omega3_mean": float(np.mean(planted_omegas)),
        "gamma_cut": gamma_cut,
        "mi_cut32_bits": mi_32,
        "eta_area_32": eta_32,
    }
    return row, cut_rows


def main() -> None:
    t0 = time.perf_counter()
    n_seeds_total = validate_seeds()
    OUT.mkdir(parents=True, exist_ok=True)

    geoms = [
        ("ring_1d", 1),
        ("torus_2d", 2),
        ("tree_binary", 3),
        ("expander_4reg", 4),
        ("xor_synergy_null", 5),
        ("iid_white_noise_null", 6),
    ]
    rows: list[dict[str, Any]] = []
    all_cuts: list[dict[str, Any]] = []

    print("=== EXP-010 (H038a/H038b): Inverse Cauchy-Crofton Half-Perimeter, O-Information & Cut-MI Area Law ===", flush=True)
    for geom, gid in geoms:
        tg = time.perf_counter()
        for seed in range(10):
            r, c = evaluate_run(geom, gid, seed)
            rows.append(r)
            all_cuts.extend(c)
        sub = [r for r in rows if r["geometry"] == geom]
        print(
            f"  {geom:22s}: rho_nn={np.mean([r['emp_rho_nn'] for r in sub]):.3f} "
            f"edges={np.mean([r['n_hat_edges'] for r in sub]):5.1f} | "
            f"rho(TC3,P/2)={np.nanmean([r['rho_neglog_tc_vs_halfperim'] for r in sub]):+.3f} "
            f"O3_loc={np.mean([r['mean_omega3_local'] for r in sub]):+.4f} "
            f"O3_plt={np.mean([r['planted_omega3_mean'] for r in sub]):+.4f} | "
            f"gamma_cut={np.mean([r['gamma_cut'] for r in sub]):+.3f} "
            f"eta32={np.mean([r['eta_area_32'] for r in sub]):.3f} ({time.perf_counter()-tg:.1f}s)",
            flush=True,
        )

    df = pd.DataFrame(rows)
    df.to_csv(OUT / "trials.csv", index=False)
    df_cuts = pd.DataFrame(all_cuts)
    df_cuts.to_csv(OUT / "cut_curves.csv", index=False)
    agg = df.groupby("geometry").mean(numeric_only=True).reset_index()
    agg.to_csv(OUT / "summary_table.csv", index=False)

    # Evaluate pre-registered H038a & H038b gates strictly
    ferro = ("ring_1d", "torus_2d", "tree_binary", "expander_4reg")
    h038a_ferro_ok = all(
        float(df[df["geometry"] == g]["rho_neglog_tc_vs_halfperim"].mean()) >= 0.85
        and float(df[df["geometry"] == g]["mean_omega3_local"].mean()) > 0.0
        for g in ferro
    )
    xor_sub = df[df["geometry"] == "xor_synergy_null"]
    iid_sub = df[df["geometry"] == "iid_white_noise_null"]
    h038a_xor_ok = bool(
        float(xor_sub["emp_rho_nn"].mean()) < 0.02
        and (xor_sub["planted_tc3_mean"] >= 0.95).all()
        and (xor_sub["planted_omega3_mean"] <= -0.90).all()
        and (iid_sub["planted_tc3_mean"] < 0.01).all()
        and (iid_sub["planted_omega3_mean"].abs() < 0.005).all()
    )
    pass_h038a = bool(h038a_ferro_ok and h038a_xor_ok)

    # H038b checks
    matched_rho = all(0.38 <= float(df[df["geometry"] == g]["emp_rho_nn"].mean()) <= 0.52 for g in ferro)
    g_ring = df[df["geometry"] == "ring_1d"]["gamma_cut"].to_numpy()
    g_torus = df[df["geometry"] == "torus_2d"]["gamma_cut"].to_numpy()
    g_tree = df[df["geometry"] == "tree_binary"]["gamma_cut"].to_numpy()
    g_exp = df[df["geometry"] == "expander_4reg"]["gamma_cut"].to_numpy()

    p_ring_torus = float(mannwhitneyu(g_torus, g_ring, alternative="greater").pvalue)
    p_torus_exp = float(mannwhitneyu(g_exp, g_torus, alternative="greater").pvalue)
    p_tree_torus = float(mannwhitneyu(g_torus, g_tree, alternative="greater").pvalue)

    eta_ring = float(df[df["geometry"] == "ring_1d"]["eta_area_32"].mean())
    eta_tree = float(df[df["geometry"] == "tree_binary"]["eta_area_32"].mean())
    eta_torus = float(df[df["geometry"] == "torus_2d"]["eta_area_32"].mean())
    eta_exp = float(df[df["geometry"] == "expander_4reg"]["eta_area_32"].mean())

    pass_h038b = bool(
        matched_rho
        and float(g_ring.mean()) <= 0.15
        and 0.30 <= float(g_torus.mean()) <= 0.65
        and float(g_exp.mean()) >= 0.70
        and float(g_ring.mean()) < float(g_torus.mean()) < float(g_exp.mean())
        and p_ring_torus < 1e-3
        and p_torus_exp < 1e-3
        and p_tree_torus < 1e-3
        and eta_ring < 0.20
        and eta_tree < 0.20
        and eta_torus < 0.45
        and eta_exp >= 0.55
    )

    gates = {
        "H038a": pass_h038a,
        "H038b": pass_h038b,
        "h038a_ferro_ok": h038a_ferro_ok,
        "h038a_xor_ok": h038a_xor_ok,
        "matched_rho_nn_ok": matched_rho,
        "p_ring_lt_torus": p_ring_torus,
        "p_torus_lt_exp": p_torus_exp,
        "p_tree_lt_torus": p_tree_torus,
        "eta_area_32": {"ring_1d": eta_ring, "tree_binary": eta_tree, "torus_2d": eta_torus, "expander_4reg": eta_exp},
    }
    elapsed = time.perf_counter() - t0
    save_json(
        OUT / "summary.json",
        {
            "experiment": "EXP-010",
            "elapsed_seconds": elapsed,
            "distinct_seed_count": n_seeds_total,
            "gates": gates,
            "summary": agg.to_dict(orient="records"),
        },
    )
    save_json(OUT / "provenance.json", collect_provenance({"experiment": "EXP-010", "distinct_seed_count": n_seeds_total, "elapsed": elapsed}))
    print(f"\nEXP-010 COMPLETE in {elapsed:.1f}s! Verdicts: H038a={pass_h038a}, H038b={pass_h038b}", flush=True)


if __name__ == "__main__":
    main()
