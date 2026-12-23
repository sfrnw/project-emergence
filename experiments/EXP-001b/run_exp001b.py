"""Run EXP-001b: Falsification & Confounder Resolution Suite (H006, H007, H008, H009)."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.agent_network import (
    diffusion_distance_matrix,
    effective_sample_size,
    generate_graph,
    shortest_path_matrix,
    shuffle_histories,
    simulate_collider_binary_network,
    simulate_dynamic_glauber,
    simulate_glauber_ising,
    simulate_wolff_ising,
)
from simulations.information_geometry.distances import (
    OBSERVER_METRICS,
    THEORETICALLY_METRIC,
    check_metric_axioms,
    compute_all_observer_distances,
    compute_pairwise_information_stats,
    evaluate_distance_vs_graph,
)


def stitched_geodesic_from_history(history: np.ndarray, seed: int = 0) -> tuple[np.ndarray, nx.Graph, float]:
    """Observer-only local-edge geodesic stitching (ZERO knowledge of |E| or hidden graph!).

    Uses a self-calibrated permutation threshold (99.9th percentile of shuffled pairwise MI)
    plus MST connectivity backbone so the reconstructed graph is guaranteed connected.
    """
    stats = compute_pairwise_information_stats(history)
    MI = stats["MI"].copy()
    n = MI.shape[0]
    np.fill_diagonal(MI, 0.0)

    # Self-calibrated permutation threshold from observer's own temporally shuffled histories
    shuf = shuffle_histories(history, seed=seed * 7919 + 13)
    MI_shuf = compute_pairwise_information_stats(shuf)["MI"]
    iu = np.triu_indices(n, k=1)
    thresh = float(np.quantile(MI_shuf[iu], 0.999)) * 1.25

    # Build Chow-Liu MST backbone to guarantee connectivity
    complete = nx.Graph()
    for i in range(n):
        for j in range(i + 1, n):
            complete.add_edge(i, j, weight=float(MI[i, j]))
    G_hat = nx.maximum_spanning_tree(complete, weight="weight")

    # Add all statistically significant local MI edges above observer threshold
    for i in range(n):
        for j in range(i + 1, n):
            if MI[i, j] > thresh:
                G_hat.add_edge(i, j, weight=float(MI[i, j]))

    D_stitch = shortest_path_matrix(G_hat)
    return D_stitch, G_hat, thresh


def miller_madow_nvi(history: np.ndarray) -> np.ndarray:
    """Miller-Madow finite-sample bias-corrected Normalized Variation of Information."""
    X = history.astype(np.float64)
    T, N = X.shape
    stats = compute_pairwise_information_stats(history)
    H_m = stats["H_marg"].copy()
    H_j = stats["H_joint"].copy()

    # Count non-zero bins for each marginal and pair
    p1 = X.mean(axis=0)
    k_m = ((p1 > 0).astype(np.float64) + ((1.0 - p1) > 0).astype(np.float64))
    H_m_mm = H_m + (k_m - 1.0) / (2.0 * T * np.log(2.0))

    X1, X0 = X, 1.0 - X
    k_j = (
        ((X1.T @ X1) > 0).astype(np.float64)
        + ((X1.T @ X0) > 0).astype(np.float64)
        + ((X0.T @ X1) > 0).astype(np.float64)
        + ((X0.T @ X0) > 0).astype(np.float64)
    )
    H_j_mm = H_j + (k_j - 1.0) / (2.0 * T * np.log(2.0))
    np.fill_diagonal(H_j_mm, H_m_mm)

    MI_mm = np.maximum(0.0, H_m_mm[:, None] + H_m_mm[None, :] - H_j_mm)
    d_nvi_mm = np.zeros((N, N), dtype=np.float64)
    nz = H_j_mm > 1e-12
    d_nvi_mm[nz] = np.clip(1.0 - MI_mm[nz] / H_j_mm[nz], 0.0, 1.0)
    d_nvi_mm = 0.5 * (d_nvi_mm + d_nvi_mm.T)
    np.fill_diagonal(d_nvi_mm, 0.0)
    return d_nvi_mm


def calibrate_beta_for_rho_nn(G: nx.Graph, target_rho: float, seed: int = 0) -> float:
    """Binary search beta so Wolff Ising achieves mean nearest-neighbor correlation ~ target_rho."""
    lo, hi = 0.02, 1.40
    edges = list(G.edges())
    u_idx = np.array([e[0] for e in edges])
    v_idx = np.array([e[1] for e in edges])

    for _ in range(11):
        mid = 0.5 * (lo + hi)
        hist = simulate_wolff_ising(G, beta=mid, n_burn=150, n_samples=600, clusters_per_sample=3, seed=seed)
        rho = compute_pairwise_information_stats(hist)["rho"]
        mean_nn = float(np.mean(rho[u_idx, v_idx]))
        if mean_nn < target_rho:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-001b"
    res_dir.mkdir(parents=True, exist_ok=True)

    # =========================================================================
    # PART 1: H006 — Wolff Cluster vs Glauber MCMC across beta (15 seeds)
    # =========================================================================
    print("=== EXP-001b Part 1 (H006): Wolff Cluster vs Glauber MCMC Phase Collapse ===", flush=True)
    h6_rows: list[dict[str, Any]] = []
    beta_grid = [0.05, 0.15, 0.25, 0.35, 0.44, 0.65, 1.00]
    for fam in ["lattice_2d", "tree", "regular", "scale_free"]:
        for beta in beta_grid:
            for seed in range(15):
                G = generate_graph(fam, n=36, seed=seed)
                D_geo = shortest_path_matrix(G)
                D_diff = diffusion_distance_matrix(G, tau=4)
                for sampler in ["glauber", "wolff"]:
                    if sampler == "glauber":
                        hist = simulate_glauber_ising(G, beta=beta, n_burn=200, n_samples=1500, thin=2, seed=seed * 101 + 3)
                    else:
                        hist = simulate_wolff_ising(G, beta=beta, n_burn=300, n_samples=1500, clusters_per_sample=4, seed=seed * 101 + 3)
                    ess = effective_sample_size(hist)
                    dists, meta = compute_all_observer_distances(hist)
                    ev_nvi = evaluate_distance_vs_graph(dists["d_NVI"], D_geo, D_diff, G)
                    ev_jsd = evaluate_distance_vs_graph(dists["d_JSD_prof"], D_geo, D_diff, G)
                    h6_rows.append(
                        {
                            "family": fam,
                            "beta": beta,
                            "sampler": sampler,
                            "seed": seed,
                            "d_NVI_spearman": ev_nvi["spearman_geo"],
                            "d_NVI_auroc": ev_nvi["edge_auroc"],
                            "d_JSD_spearman": ev_jsd["spearman_geo"],
                            "mean_entropy": meta["mean_entropy"],
                            "frozen_fraction": meta["frozen_fraction"],
                            "mean_abs_rho": float(np.mean(np.abs(meta["rho"][np.triu_indices(36, 1)]))),
                            **ess,
                        }
                    )
    df_h6 = pd.DataFrame(h6_rows)
    df_h6.to_csv(res_dir / "h006_wolff_vs_glauber.csv", index=False)
    print(f"  Part 1 done in {time.perf_counter() - t0:.1f}s", flush=True)

    # =========================================================================
    # PART 2: H007 — Matched Nearest-Neighbor Correlation rho_nn & diam/xi Collapse
    # =========================================================================
    print("=== EXP-001b Part 2 (H007): Matched rho_nn Cross-Topology Scaling ===", flush=True)
    h7_rows: list[dict[str, Any]] = []
    for fam in ["lattice_2d", "tree", "regular", "scale_free", "erdos_renyi"]:
        for target_rho in [0.25, 0.50, 0.75]:
            for seed in range(15):
                G = generate_graph(fam, n=36, seed=seed)
                beta_cal = calibrate_beta_for_rho_nn(G, target_rho=target_rho, seed=seed * 53 + 11)
                hist = simulate_wolff_ising(G, beta=beta_cal, n_burn=300, n_samples=1500, clusters_per_sample=4, seed=seed * 53 + 99)
                dists, meta = compute_all_observer_distances(hist)
                D_geo = shortest_path_matrix(G)
                D_diff = diffusion_distance_matrix(G, tau=4)
                ev_nvi = evaluate_distance_vs_graph(dists["d_NVI"], D_geo, D_diff, G)
                ev_jsd = evaluate_distance_vs_graph(dists["d_JSD_prof"], D_geo, D_diff, G)

                edges = list(G.edges())
                emp_rho_nn = float(np.mean([meta["rho"][u, v] for u, v in edges]))
                # Effective correlation length xi = -1 / ln(clip(emp_rho_nn, 0.01, 0.99))
                xi_eff = float(-1.0 / np.log(np.clip(emp_rho_nn, 0.01, 0.99)))
                diam = int(nx.diameter(G))
                h7_rows.append(
                    {
                        "family": fam,
                        "target_rho_nn": target_rho,
                        "beta_calibrated": beta_cal,
                        "emp_rho_nn": emp_rho_nn,
                        "diameter": diam,
                        "xi_eff": xi_eff,
                        "diam_over_xi": diam / xi_eff,
                        "seed": seed,
                        "d_NVI_spearman": ev_nvi["spearman_geo"],
                        "d_JSD_spearman": ev_jsd["spearman_geo"],
                        "d_NVI_auroc": ev_nvi["edge_auroc"],
                    }
                )
    df_h7 = pd.DataFrame(h7_rows)
    df_h7.to_csv(res_dir / "h007_matched_rho_nn.csv", index=False)
    print(f"  Part 2 done in {time.perf_counter() - t0:.1f}s", flush=True)

    # =========================================================================
    # PART 3: H008 — Local-Edge Geodesic Stitching vs Direct d_NVI across N=[16, 36, 64, 144]
    # =========================================================================
    print("=== EXP-001b Part 3 (H008): Geodesic Stitching vs Horizon Collapse (N=16..144) ===", flush=True)
    h8_rows: list[dict[str, Any]] = []
    for fam in ["lattice_2d", "tree", "regular", "erdos_renyi"]:
        for N in [16, 36, 64, 144]:
            for seed in range(10):
                G = generate_graph(fam, n=N, seed=seed)
                hist = simulate_wolff_ising(G, beta=0.30, n_burn=250, n_samples=1500, clusters_per_sample=4, seed=seed * 71 + 7)
                dists, _ = compute_all_observer_distances(hist)
                D_geo = shortest_path_matrix(G)
                D_stitch, G_hat, thresh = stitched_geodesic_from_history(hist, seed=seed)

                iu = np.triu_indices(N, k=1)
                sp_nvi = float(spearmanr(dists["d_NVI"][iu], D_geo[iu]).statistic)
                sp_jsd = float(spearmanr(dists["d_JSD_prof"][iu], D_geo[iu]).statistic)
                sp_stitch = float(spearmanr(D_stitch[iu], D_geo[iu]).statistic)
                pr_stitch = float(np.corrcoef(D_stitch[iu], D_geo[iu])[0, 1])

                true_e = {tuple(sorted(e)) for e in G.edges()}
                pred_e = {tuple(sorted(e)) for e in G_hat.edges()}
                tp = len(true_e & pred_e)
                f1_e = (2.0 * tp / (len(true_e) + len(pred_e))) if (len(true_e) + len(pred_e)) > 0 else 0.0
                h8_rows.append(
                    {
                        "family": fam,
                        "n": N,
                        "seed": seed,
                        "diameter": int(nx.diameter(G)),
                        "d_NVI_spearman": sp_nvi,
                        "d_JSD_spearman": sp_jsd,
                        "d_stitch_spearman": sp_stitch,
                        "d_stitch_pearson": pr_stitch,
                        "stitched_edge_f1": f1_e,
                        "mi_threshold": thresh,
                        "n_pred_edges": len(pred_e),
                        "n_true_edges": len(true_e),
                    }
                )
    df_h8 = pd.DataFrame(h8_rows)
    df_h8.to_csv(res_dir / "h008_geodesic_stitching.csv", index=False)
    print(f"  Part 3 done in {time.perf_counter() - t0:.1f}s", flush=True)

    # =========================================================================
    # PART 4: H009 — Collider Breaking GKS + Miller-Madow Metricity + Dynamic Rewiring Fix
    # =========================================================================
    print("=== EXP-001b Part 4 (H009): Collider Non-Metricity, Miller-Madow Audit & Dynamic Fix ===", flush=True)
    col_rows: list[dict[str, Any]] = []
    for seed in range(20):
        hist_col = simulate_collider_binary_network(n_triples=10, n_samples=2500, noise_p=0.02, seed=seed)
        dists_col, _ = compute_all_observer_distances(hist_col)
        for m in OBSERVER_METRICS:
            au = check_metric_axioms(dists_col[m])
            col_rows.append(
                {
                    "seed": seed,
                    "metric": m,
                    "theoretically_metric": THEORETICALLY_METRIC[m],
                    "is_pseudometric": au["is_pseudometric"],
                    "triangle_violation_rate": au["triangle_violation_rate"],
                    "triangle_max_rel_excess": au["triangle_max_rel_excess"],
                }
            )
    df_col = pd.DataFrame(col_rows)
    df_col.to_csv(res_dir / "h009_collider_metricity.csv", index=False)

    # Miller-Madow bias correction metricity audit at T=150, 500
    mm_rows: list[dict[str, Any]] = []
    for T in [150, 500]:
        for fam in ["lattice_2d", "scale_free"]:
            for seed in range(20):
                G = generate_graph(fam, n=36, seed=seed)
                hist = simulate_wolff_ising(G, beta=0.30, n_burn=200, n_samples=T, clusters_per_sample=4, seed=seed * 37)
                d_mm = miller_madow_nvi(hist)
                au = check_metric_axioms(d_mm)
                mm_rows.append(
                    {
                        "family": fam,
                        "T": T,
                        "seed": seed,
                        "is_pseudometric": au["is_pseudometric"],
                        "triangle_violation_rate": au["triangle_violation_rate"],
                        "triangle_max_rel_excess": au["triangle_max_rel_excess"],
                    }
                )
    df_mm = pd.DataFrame(mm_rows)
    df_mm.to_csv(res_dir / "h009_miller_madow_audit.csv", index=False)

    # Dynamic rewiring ground-truth fix (evaluate G_init, G_final, D_mean, and last-300 window!)
    dyn_rows: list[dict[str, Any]] = []
    for seed in range(15):
        G_init = generate_graph("dynamic_rewiring", n=36, seed=seed)
        hist, G_final, D_mean = simulate_dynamic_glauber(
            G_init, beta=0.30, n_burn=200, n_samples=1500, thin=2, rewire_interval=50, swaps_per_interval=2, seed=seed * 1009 + 17
        )
        D_init = shortest_path_matrix(G_init)
        D_final = shortest_path_matrix(G_final)
        dists_full, _ = compute_all_observer_distances(hist)
        dists_win, _ = compute_all_observer_distances(hist[-300:])

        iu = np.triu_indices(36, k=1)
        e0 = {tuple(sorted(e)) for e in G_init.edges()}
        e1 = {tuple(sorted(e)) for e in G_final.edges()}
        jacc = len(e0 & e1) / max(len(e0 | e1), 1)
        for label, dmat in [("full_1500_dNVI", dists_full["d_NVI"]), ("last_300_dNVI", dists_win["d_NVI"])]:
            ev_init = evaluate_distance_vs_graph(dmat, D_init, diffusion_distance_matrix(G_init, 4), G_init)
            ev_fin = evaluate_distance_vs_graph(dmat, D_final, diffusion_distance_matrix(G_final, 4), G_final)
            sp_mean = float(spearmanr(dmat[iu], D_mean[iu]).statistic)
            dyn_rows.append(
                {
                    "seed": seed,
                    "window": label,
                    "edge_jaccard_init_final": jacc,
                    "spearman_vs_init": ev_init["spearman_geo"],
                    "auroc_vs_init": ev_init["edge_auroc"],
                    "spearman_vs_final": ev_fin["spearman_geo"],
                    "auroc_vs_final": ev_fin["edge_auroc"],
                    "spearman_vs_time_avg": sp_mean,
                }
            )
    df_dyn = pd.DataFrame(dyn_rows)
    df_dyn.to_csv(res_dir / "dynamic_rewiring_fixed_eval.csv", index=False)

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-001b",
        "elapsed_seconds": elapsed,
        "h006_summary": df_h6.groupby(["family", "sampler", "beta"])[["d_NVI_spearman", "d_NVI_auroc", "mean_entropy", "T_eff_mag", "T_eff_abs_mag"]].mean().reset_index().to_dict(orient="records"),
        "h007_r2_diam_over_xi": float(np.corrcoef(df_h7["diam_over_xi"], df_h7["d_NVI_spearman"])[0, 1] ** 2),
        "h007_spearman_diam_over_xi": float(spearmanr(df_h7["diam_over_xi"], df_h7["d_NVI_spearman"]).statistic),
        "h008_summary": df_h8.groupby(["family", "n"])[["d_NVI_spearman", "d_JSD_spearman", "d_stitch_spearman", "stitched_edge_f1"]].mean().reset_index().to_dict(orient="records"),
        "h009_collider_summary": df_col.groupby("metric")[["is_pseudometric", "triangle_violation_rate", "triangle_max_rel_excess"]].mean().reset_index().to_dict(orient="records"),
        "h009_miller_madow_pass_rate": float(df_mm["is_pseudometric"].mean()),
        "dynamic_fixed_summary": df_dyn.groupby("window")[["edge_jaccard_init_final", "spearman_vs_init", "auroc_vs_init", "spearman_vs_final", "auroc_vs_final", "spearman_vs_time_avg"]].mean().reset_index().to_dict(orient="records"),
    }
    save_json(res_dir / "summary.json", summary)
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-001b", "elapsed_seconds": elapsed}))
    print(f"\nEXP-001b COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
