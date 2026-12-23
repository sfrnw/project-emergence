"""Run EXP-001: Emergent Geometry from Information (pre-registered protocol)."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.agent_network import (
    GRAPH_FAMILIES,
    diffusion_distance_matrix,
    generate_graph,
    graph_summary_stats,
    shortest_path_matrix,
    shuffle_histories,
    simulate_dynamic_glauber,
    simulate_glauber_ising,
    simulate_noisy_majority,
)
from simulations.information_geometry.distances import (
    OBSERVER_METRICS,
    THEORETICALLY_METRIC,
    chow_liu_f1,
    classical_mds,
    compute_all_observer_distances,
    evaluate_distance_vs_graph,
)


def bootstrap_ci(values: np.ndarray, n_boot: int = 2000, seed: int = 0) -> tuple[float, float]:
    arr = np.asarray(values, dtype=np.float64)
    if arr.size <= 1:
        v = float(arr[0]) if arr.size == 1 else 0.0
        return v, v
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, arr.size, size=(n_boot, arr.size))
    means = np.mean(arr[idx], axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo), float(hi)


def run_single_trial(
    family: str,
    n: int,
    beta: float,
    n_samples: int,
    seed: int,
    rule: str = "glauber",
    noise_p: float = 0.25,
    include_nulls: bool = True,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    G = generate_graph(family, n=n, seed=seed)
    extra_meta: dict[str, Any] = {}

    if family == "dynamic_rewiring":
        hist, G_eval, D_geo_eval = simulate_dynamic_glauber(
            G,
            beta=beta,
            n_burn=200,
            n_samples=n_samples,
            thin=2,
            rewire_interval=50,
            swaps_per_interval=2,
            seed=seed * 1009 + 17,
        )
        # Edge Jaccard between initial and final graph to quantify rewiring extent
        e0 = {tuple(sorted(e)) for e in G.edges()}
        e1 = {tuple(sorted(e)) for e in G_eval.edges()}
        extra_meta["edge_jaccard_init_final"] = float(len(e0 & e1) / max(len(e0 | e1), 1))
        D_diff_eval = diffusion_distance_matrix(G_eval, tau=4)
    else:
        if rule == "glauber":
            hist = simulate_glauber_ising(G, beta=beta, n_burn=200, n_samples=n_samples, thin=2, seed=seed * 1009 + 17)
        elif rule == "noisy_majority":
            hist = simulate_noisy_majority(G, noise_p=noise_p, n_burn=200, n_samples=n_samples, thin=2, seed=seed * 1009 + 17)
        else:
            raise ValueError(f"Unknown rule: {rule}")
        G_eval = G
        D_geo_eval = shortest_path_matrix(G_eval)
        D_diff_eval = diffusion_distance_matrix(G_eval, tau=4)

    gstats = graph_summary_stats(G_eval)
    dists, meta = compute_all_observer_distances(hist)
    cl_f1 = chow_liu_f1(meta["MI"], G_eval)

    rows: list[dict[str, Any]] = []

    def _record(condition: str, d_map: dict[str, np.ndarray], D_geo_ref: np.ndarray, D_diff_ref: np.ndarray, G_ref: nx.Graph, cl_score: float, m_info: dict[str, Any]) -> None:
        for mname in OBSERVER_METRICS:
            ev = evaluate_distance_vs_graph(d_map[mname], D_geo_ref, D_diff_ref, G_ref)
            rows.append(
                {
                    "family": family,
                    "condition": condition,
                    "rule": rule,
                    "n": n,
                    "beta": beta,
                    "n_samples": n_samples,
                    "seed": seed,
                    "metric": mname,
                    "theoretically_metric": THEORETICALLY_METRIC[mname],
                    "chow_liu_f1": cl_score,
                    "frozen_fraction": m_info["frozen_fraction"],
                    "mean_entropy": m_info["mean_entropy"],
                    "graph_diameter": gstats["diameter"],
                    "graph_avg_path": gstats["avg_shortest_path"],
                    "graph_mean_degree": gstats["mean_degree"],
                    **extra_meta,
                    **ev,
                }
            )

    _record("real", dists, D_geo_eval, D_diff_eval, G_eval, cl_f1, meta)

    if include_nulls:
        # Negative Control 1: Shuffled histories
        shuf_hist = shuffle_histories(hist, seed=seed * 2027 + 31)
        shuf_dists, shuf_meta = compute_all_observer_distances(shuf_hist)
        shuf_cl_f1 = chow_liu_f1(shuf_meta["MI"], G_eval)
        _record("shuffled_histories", shuf_dists, D_geo_eval, D_diff_eval, G_eval, shuf_cl_f1, shuf_meta)

        # Negative Control 2: Independent random graph with same N (connected ER)
        G_rand = generate_graph("erdos_renyi", n=n, seed=seed * 3037 + 97)
        D_geo_rand = shortest_path_matrix(G_rand)
        D_diff_rand = diffusion_distance_matrix(G_rand, tau=4)
        rand_cl_f1 = chow_liu_f1(meta["MI"], G_rand)
        _record("randomized_graph", dists, D_geo_rand, D_diff_rand, G_rand, rand_cl_f1, meta)

    exemplar = {
        "G_eval": G_eval,
        "D_geo": D_geo_eval,
        "D_diff": D_diff_eval,
        "dists": dists,
        "MI": meta["MI"],
        "rho": meta["rho"],
        "gstats": gstats,
    }
    return rows, exemplar


def main() -> None:
    t0 = time.perf_counter()
    results_dir = ROOT / "results" / "EXP-001"
    ckpt_dir = ROOT / "checkpoints"
    results_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    print("=== EXP-001 Stage 1: Main Cross-Topology Benchmark (7 families x 30 seeds + 2 null controls) ===")
    main_rows: list[dict[str, Any]] = []
    exemplars_payload: dict[str, Any] = {}

    for fam in GRAPH_FAMILIES:
        t_fam = time.perf_counter()
        for seed in range(30):
            rows, ex = run_single_trial(
                family=fam,
                n=36,
                beta=0.30,
                n_samples=1500,
                seed=seed,
                rule="glauber",
                include_nulls=True,
            )
            main_rows.extend(rows)
            if seed == 0:
                # Save compact exemplar for visualizations and dashboard
                coords_nvi, stress_nvi = classical_mds(ex["dists"]["d_NVI"], n_components=2)
                coords_nlog, stress_nlog = classical_mds(ex["dists"]["d_neglog_corr"], n_components=2)
                coords_true, stress_true = classical_mds(ex["D_geo"], n_components=2)
                exemplars_payload[fam] = {
                    "gstats": ex["gstats"],
                    "edges": [[int(u), int(v)] for u, v in ex["G_eval"].edges()],
                    "D_geo": ex["D_geo"].tolist(),
                    "D_NVI": ex["dists"]["d_NVI"].tolist(),
                    "D_neglog_corr": ex["dists"]["d_neglog_corr"].tolist(),
                    "D_JSD_prof": ex["dists"]["d_JSD_prof"].tolist(),
                    "MI": ex["MI"].tolist(),
                    "mds2_NVI": coords_nvi.tolist(),
                    "mds2_NVI_stress1": stress_nvi,
                    "mds2_neglog_corr": coords_nlog.tolist(),
                    "mds2_neglog_corr_stress1": stress_nlog,
                    "mds2_true_geo": coords_true.tolist(),
                    "mds2_true_geo_stress1": stress_true,
                }
        print(f"  Completed {fam} (30 seeds) in {time.perf_counter() - t_fam:.2f}s")

    df_main = pd.DataFrame(main_rows)
    df_main.to_csv(results_dir / "main_trials.csv", index=False)
    save_json(results_dir / "exemplars.json", exemplars_payload)
    save_json(ckpt_dir / "exp001_progress.json", {"stage": "main_complete", "elapsed_s": time.perf_counter() - t0})

    print("=== EXP-001 Stage 2: Coupling Strength Sweep (beta in [0.05, 1.00], 4 families x 10 seeds) ===")
    beta_rows: list[dict[str, Any]] = []
    beta_grid = [0.05, 0.15, 0.25, 0.35, 0.44, 0.65, 1.00]
    sweep_fams = ["lattice_2d", "tree", "regular", "scale_free"]
    for fam in sweep_fams:
        for beta in beta_grid:
            for seed in range(10):
                rows, _ = run_single_trial(
                    family=fam, n=36, beta=beta, n_samples=1500, seed=100 + seed, rule="glauber", include_nulls=False
                )
                beta_rows.extend(rows)
    df_beta = pd.DataFrame(beta_rows)
    df_beta.to_csv(results_dir / "beta_sweep.csv", index=False)
    print(f"  Completed beta sweep in {time.perf_counter() - t0:.2f}s total")

    print("=== EXP-001 Stage 3: Sample Size Sweep (T in [150, 500, 1500, 4000], 4 families x 10 seeds) ===")
    t_rows: list[dict[str, Any]] = []
    for fam in ["lattice_2d", "tree", "regular", "erdos_renyi"]:
        for T in [150, 500, 1500, 4000]:
            for seed in range(10):
                rows, _ = run_single_trial(
                    family=fam, n=36, beta=0.30, n_samples=T, seed=200 + seed, rule="glauber", include_nulls=False
                )
                t_rows.extend(rows)
    df_T = pd.DataFrame(t_rows)
    df_T.to_csv(results_dir / "T_sweep.csv", index=False)

    print("=== EXP-001 Stage 4: System Size Scaling (N in [16, 36, 64], 5 families x 10 seeds) ===")
    n_rows: list[dict[str, Any]] = []
    for fam in ["lattice_2d", "tree", "regular", "erdos_renyi", "scale_free"]:
        for N in [16, 36, 64]:
            for seed in range(10):
                rows, _ = run_single_trial(
                    family=fam, n=N, beta=0.30, n_samples=1500, seed=300 + seed, rule="glauber", include_nulls=False
                )
                n_rows.extend(rows)
    df_N = pd.DataFrame(n_rows)
    df_N.to_csv(results_dir / "N_sweep.csv", index=False)

    print("=== EXP-001 Stage 5: Microscopic Rule Sensitivity (Noisy Majority, 4 families x 10 seeds) ===")
    rule_rows: list[dict[str, Any]] = []
    for fam in ["lattice_2d", "tree", "regular", "scale_free"]:
        for seed in range(10):
            rows, _ = run_single_trial(
                family=fam, n=36, beta=0.0, n_samples=1500, seed=400 + seed, rule="noisy_majority", noise_p=0.25, include_nulls=True
            )
            rule_rows.extend(rows)
    df_rule = pd.DataFrame(rule_rows)
    df_rule.to_csv(results_dir / "rule_sensitivity.csv", index=False)

    # Aggregate statistical summaries with bootstrap CIs and Mann-Whitney U tests vs nulls
    summary_records: list[dict[str, Any]] = []
    n_tests = len(GRAPH_FAMILIES) * len(OBSERVER_METRICS) * 2
    for fam in GRAPH_FAMILIES:
        for mname in OBSERVER_METRICS:
            sub_real = df_main[(df_main["family"] == fam) & (df_main["metric"] == mname) & (df_main["condition"] == "real")]
            sub_shuf = df_main[(df_main["family"] == fam) & (df_main["metric"] == mname) & (df_main["condition"] == "shuffled_histories")]
            sub_rand = df_main[(df_main["family"] == fam) & (df_main["metric"] == mname) & (df_main["condition"] == "randomized_graph")]

            sp_lo, sp_hi = bootstrap_ci(sub_real["spearman_geo"].to_numpy(), seed=42)
            auc_lo, auc_hi = bootstrap_ci(sub_real["edge_auroc"].to_numpy(), seed=43)
            _, p_vs_shuf = mannwhitneyu(sub_real["spearman_geo"], sub_shuf["spearman_geo"], alternative="greater")
            _, p_vs_rand = mannwhitneyu(sub_real["spearman_geo"], sub_rand["spearman_geo"], alternative="greater")

            summary_records.append(
                {
                    "family": fam,
                    "metric": mname,
                    "theoretically_metric": bool(THEORETICALLY_METRIC[mname]),
                    "spearman_geo_mean": float(sub_real["spearman_geo"].mean()),
                    "spearman_geo_sd": float(sub_real["spearman_geo"].std(ddof=1)),
                    "spearman_geo_ci95_lo": sp_lo,
                    "spearman_geo_ci95_hi": sp_hi,
                    "pearson_geo_mean": float(sub_real["pearson_geo"].mean()),
                    "spearman_diff_mean": float(sub_real["spearman_diff"].mean()),
                    "edge_auroc_mean": float(sub_real["edge_auroc"].mean()),
                    "edge_auroc_ci95_lo": auc_lo,
                    "edge_auroc_ci95_hi": auc_hi,
                    "edge_topE_f1_mean": float(sub_real["edge_topE_f1"].mean()),
                    "chow_liu_f1_mean": float(sub_real["chow_liu_f1"].mean()),
                    "mds2_stress1_mean": float(sub_real["mds2_stress1"].mean()),
                    "mds2_spearman_geo_mean": float(sub_real["mds2_spearman_geo"].mean()),
                    "triangle_violation_rate_mean": float(sub_real["triangle_violation_rate"].mean()),
                    "triangle_violation_rate_max": float(sub_real["triangle_violation_rate"].max()),
                    "triangle_max_rel_excess_max": float(sub_real["triangle_max_rel_excess"].max()),
                    "shuffled_spearman_geo_mean": float(sub_shuf["spearman_geo"].mean()),
                    "shuffled_edge_auroc_mean": float(sub_shuf["edge_auroc"].mean()),
                    "randgraph_spearman_geo_mean": float(sub_rand["spearman_geo"].mean()),
                    "p_vs_shuffled_bonf": float(min(1.0, p_vs_shuf * n_tests)),
                    "p_vs_randgraph_bonf": float(min(1.0, p_vs_rand * n_tests)),
                }
            )

    # Metric axiom summary across ALL real + shuffled runs
    axiom_summary = {}
    for mname in OBSERVER_METRICS:
        sub = df_main[df_main["metric"] == mname]
        axiom_summary[mname] = {
            "theoretically_metric": bool(THEORETICALLY_METRIC[mname]),
            "pseudometric_pass_rate": float(sub["is_pseudometric"].mean()),
            "mean_triangle_violation_rate": float(sub["triangle_violation_rate"].mean()),
            "max_triangle_violation_rate": float(sub["triangle_violation_rate"].max()),
            "max_triangle_rel_excess": float(sub["triangle_max_rel_excess"].max()),
        }

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-001",
        "elapsed_seconds": elapsed,
        "n_main_rows": int(len(df_main)),
        "axiom_audit": axiom_summary,
        "main_summary": summary_records,
    }
    save_json(results_dir / "summary.json", summary)
    pd.DataFrame(summary_records).to_csv(results_dir / "main_summary.csv", index=False)
    save_json(results_dir / "provenance.json", collect_provenance({"experiment": "EXP-001", "elapsed_seconds": elapsed}))
    save_json(ckpt_dir / "exp001_progress.json", {"stage": "all_complete", "elapsed_s": elapsed})
    print(f"\nEXP-001 COMPLETE in {elapsed:.2f}s! Results saved to {results_dir}")


if __name__ == "__main__":
    main()
