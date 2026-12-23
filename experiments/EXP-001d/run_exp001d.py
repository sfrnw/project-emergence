"""Run EXP-001d: N-Scaled Wolff Conditional-Independence Geodesic Stitching & Biased-AND d_TV_ind Counterexample."""

from __future__ import annotations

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
    generate_graph,
    shortest_path_matrix,
    shuffle_histories,
    simulate_wolff_ising,
)
from simulations.information_geometry.distances import (
    OBSERVER_METRICS,
    THEORETICALLY_METRIC,
    check_metric_axioms,
    compute_all_observer_distances,
    compute_pairwise_information_stats,
)


def mean_spin_lag1_autocorr(history: np.ndarray) -> float:
    X = history.astype(np.float64)
    Xc = X - X.mean(axis=0, keepdims=True)
    var = np.mean(Xc * Xc, axis=0)
    cov1 = np.mean(Xc[:-1] * Xc[1:], axis=0)
    valid = var > 1e-12
    if not np.any(valid):
        return 1.0
    return float(np.mean(cov1[valid] / var[valid]))


def partial_corr_abs(history: np.ndarray, ridge: float = 0.02) -> np.ndarray:
    X = history.astype(np.float64)
    Xc = X - X.mean(axis=0, keepdims=True)
    std = np.std(Xc, axis=0)
    Xs = np.zeros_like(Xc)
    valid = std > 1e-12
    Xs[:, valid] = Xc[:, valid] / std[None, valid]
    cov = (Xs.T @ Xs) / X.shape[0]
    cov_reg = (1.0 - ridge) * cov + ridge * np.eye(X.shape[1])
    prec = np.linalg.inv(cov_reg)
    d = np.sqrt(np.maximum(np.diag(prec), 1e-12))
    pc = -prec / np.outer(d, d)
    pc = 0.5 * (pc + pc.T)
    np.fill_diagonal(pc, 0.0)
    return np.abs(pc)


def fwer_precision_stitch(history: np.ndarray, seed: int = 0, ridge: float = 0.02) -> tuple[np.ndarray, nx.Graph, float]:
    """Zero-prior conditional-independence stitching with strict FWER max-null threshold over 3 shuffles."""
    n = history.shape[1]
    iu = np.triu_indices(n, k=1)
    pcorr = partial_corr_abs(history, ridge=ridge)

    max_null = 0.0
    for r in range(3):
        shuf = shuffle_histories(history, seed=seed * 10007 + r * 313 + 7)
        pc_s = partial_corr_abs(shuf, ridge=ridge)
        m = float(np.max(pc_s[iu]))
        if m > max_null:
            max_null = m
    thresh = max_null * 1.05

    complete = nx.Graph()
    for i in range(n):
        for j in range(i + 1, n):
            complete.add_edge(i, j, weight=float(pcorr[i, j]))
    G_hat = nx.maximum_spanning_tree(complete, weight="weight")
    for i in range(n):
        for j in range(i + 1, n):
            if pcorr[i, j] > thresh:
                G_hat.add_edge(i, j, weight=float(pcorr[i, j]))
    return shortest_path_matrix(G_hat), G_hat, thresh


def simulate_biased_and_collider(n_triples: int = 10, n_samples: int = 4000, p_parent: float = 2.0 / 3.0, seed: int = 0) -> np.ndarray:
    """Role 6 counterexample: X1, X3 ~ Bern(2/3) independent, X2 = X1 & X3 -> breaks BOTH 1-|rho| AND d_TV_ind!"""
    rng = np.random.default_rng(seed)
    cols = []
    for _ in range(n_triples):
        x1 = (rng.random(n_samples) < p_parent).astype(np.uint8)
        x3 = (rng.random(n_samples) < p_parent).astype(np.uint8)
        x2 = (x1 & x3).astype(np.uint8)
        cols.extend([x1, x2, x3])
    return np.column_stack(cols)


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-001d"
    res_dir.mkdir(parents=True, exist_ok=True)

    print("=== EXP-001d Part 1 (H015 Remediated): N-Scaled Wolff + FWER Precision Stitching (N=16..256) ===", flush=True)
    rows: list[dict[str, Any]] = []
    for fam in ["lattice_2d", "tree", "regular", "erdos_renyi"]:
        tf = time.perf_counter()
        for N in [16, 36, 64, 144, 256]:
            n_seeds = 8 if N <= 144 else 5
            cps = max(6, int(round(0.45 * N)))  # Scale Wolff cluster flips linearly with N!
            T_obs = 1500 if N <= 64 else (2000 if N == 144 else 3000)
            for seed in range(n_seeds):
                G = generate_graph(fam, n=N, seed=seed)
                hist = simulate_wolff_ising(G, beta=0.30, n_burn=max(300, 3 * N), n_samples=T_obs, clusters_per_sample=cps, seed=seed * 83 + 17)
                ac1 = mean_spin_lag1_autocorr(hist)
                D_geo = shortest_path_matrix(G)
                iu = np.triu_indices(N, k=1)

                stats = compute_pairwise_information_stats(hist)
                H_j, MI = stats["H_joint"], stats["MI"]
                d_NVI = np.where(H_j > 1e-12, np.clip(1.0 - MI / np.maximum(H_j, 1e-12), 0.0, 1.0), 0.0)
                sp_nvi = float(spearmanr(d_NVI[iu], D_geo[iu]).statistic)

                D_cmi, G_hat, thresh = fwer_precision_stitch(hist, seed=seed, ridge=0.02)
                sp_cmi = float(spearmanr(D_cmi[iu], D_geo[iu]).statistic)
                pr_cmi = float(np.corrcoef(D_cmi[iu], D_geo[iu])[0, 1])

                true_e = {tuple(sorted(e)) for e in G.edges()}
                pred_e = {tuple(sorted(e)) for e in G_hat.edges()}
                tp = len(true_e & pred_e)
                f1 = 2.0 * tp / max(len(true_e) + len(pred_e), 1)
                rows.append(
                    {
                        "family": fam,
                        "n": N,
                        "T": T_obs,
                        "wolff_cps": cps,
                        "spin_ac1": ac1,
                        "seed": seed,
                        "diameter": int(nx.diameter(G)),
                        "d_NVI_spearman": sp_nvi,
                        "d_cmi_stitch_spearman": sp_cmi,
                        "d_cmi_stitch_pearson": pr_cmi,
                        "cmi_edge_precision": tp / max(len(pred_e), 1),
                        "cmi_edge_recall": tp / max(len(true_e), 1),
                        "cmi_edge_f1": f1,
                        "n_pred_edges": len(pred_e),
                        "n_true_edges": len(true_e),
                        "fwer_thresh": thresh,
                    }
                )
        print(f"  Completed {fam} (N=16..256) in {time.perf_counter() - tf:.1f}s", flush=True)
    df_h15 = pd.DataFrame(rows)
    df_h15.to_csv(res_dir / "h015_remediated_stitching.csv", index=False)

    print("=== EXP-001d Part 2: Role 6 Biased-AND Bern(2/3) Counterexample for d_TV_ind ===", flush=True)
    cex_rows = []
    for seed in range(20):
        hist_b = simulate_biased_and_collider(n_triples=10, n_samples=4000, p_parent=2.0 / 3.0, seed=seed)
        dists_b, _ = compute_all_observer_distances(hist_b)
        for m in OBSERVER_METRICS:
            au = check_metric_axioms(dists_b[m])
            cex_rows.append(
                {
                    "seed": seed,
                    "metric": m,
                    "theoretically_metric": THEORETICALLY_METRIC[m],
                    "is_pseudometric": au["is_pseudometric"],
                    "triangle_violation_rate": au["triangle_violation_rate"],
                    "triangle_max_rel_excess": au["triangle_max_rel_excess"],
                }
            )
    df_cex = pd.DataFrame(cex_rows)
    df_cex.to_csv(res_dir / "biased_and_dtv_counterexample.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(
        res_dir / "summary.json",
        {
            "experiment": "EXP-001d",
            "elapsed_seconds": elapsed,
            "h015_remediated": df_h15.groupby(["family", "n"])[["spin_ac1", "d_NVI_spearman", "d_cmi_stitch_spearman", "cmi_edge_f1", "n_pred_edges", "n_true_edges"]].mean().reset_index().to_dict(orient="records"),
            "biased_and_summary": df_cex.groupby("metric")[["is_pseudometric", "triangle_violation_rate", "triangle_max_rel_excess"]].mean().reset_index().to_dict(orient="records"),
        },
    )
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-001d", "elapsed_seconds": elapsed}))
    print(f"\nEXP-001d COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
