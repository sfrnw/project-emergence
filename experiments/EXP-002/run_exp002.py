"""Run EXP-002: Emergent Dimensionality in Coordinate-Free Local Graph Rewriting."""

from __future__ import annotations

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
from simulations.graph_rewriting.dimension import analyze_graph_dimensionality
from simulations.graph_rewriting.rewriting import (
    RULE_NAMES,
    evolve_rewriting_graph,
    generate_control_graph,
)


CONTROL_NAMES = [
    "ctrl_1d_ring",
    "ctrl_2d_torus",
    "ctrl_2d_grid_open",
    "ctrl_3d_torus",
    "ctrl_3d_grid_open",
    "ctrl_binary_tree",
    "ctrl_erdos_renyi",
]

INIT_GRAPHS = ["K3", "C4", "K4"]


def main() -> None:
    t0 = time.perf_counter()
    results_dir = ROOT / "results" / "EXP-002"
    ckpt_dir = ROOT / "checkpoints"
    results_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    print("=== EXP-002 Stage 1: Analytical Positive & Non-Euclidean Calibration Controls ===")
    ctrl_rows: list[dict[str, Any]] = []
    exemplar_profiles: dict[str, Any] = {}

    for cname in CONTROL_NAMES:
        n_seeds = 10 if cname == "ctrl_erdos_renyi" else 1
        for seed in range(n_seeds):
            G, true_d = generate_control_graph(cname, seed=seed)
            res = analyze_graph_dimensionality(G, seed=seed)
            profiles = res.pop("profiles")
            ctrl_rows.append({"control": cname, "true_dim": true_d, "seed": seed, **res})
            if seed == 0:
                exemplar_profiles[cname] = {
                    "profiles": profiles,
                    "edges": [[int(u), int(v)] for u, v in G.edges()],
                    "n_nodes": G.number_of_nodes(),
                    "summary": res,
                }

    df_ctrl = pd.DataFrame(ctrl_rows)
    df_ctrl.to_csv(results_dir / "controls.csv", index=False)

    print("=== EXP-002 Stage 2: Main Survey (10 rules x 3 initial conditions x 15 seeds, N_target=180) ===")
    main_rows: list[dict[str, Any]] = []
    for rule in RULE_NAMES:
        t_rule = time.perf_counter()
        for init_name in INIT_GRAPHS:
            for seed in range(15):
                G, meta = evolve_rewriting_graph(
                    rule_name=rule,
                    init_name=init_name,
                    target_n=180,
                    max_steps=800,
                    seed=seed * 131 + 7,
                )
                if meta["halted_early"] or G.number_of_nodes() < 12:
                    main_rows.append(
                        {
                            "rule": rule,
                            "init_graph": init_name,
                            "target_n": 180,
                            "seed": seed,
                            **meta,
                            "n_nodes": G.number_of_nodes(),
                            "n_edges": G.number_of_edges(),
                            "d_V_est": float("nan"),
                            "d_S_est": float("nan"),
                            "d_S_rw_est": float("nan"),
                            "d_B_est": float("nan"),
                            "dv_ds_gap": float("nan"),
                            "is_exponential_growth": False,
                            "manifold_like_d_ge_1_5": False,
                        }
                    )
                    continue

                res = analyze_graph_dimensionality(G, seed=seed)
                profiles = res.pop("profiles")
                main_rows.append(
                    {
                        "rule": rule,
                        "init_graph": init_name,
                        "target_n": 180,
                        "seed": seed,
                        **meta,
                        **res,
                    }
                )
                if init_name == "K3" and seed == 0:
                    exemplar_profiles[rule] = {
                        "profiles": profiles,
                        "edges": [[int(u), int(v)] for u, v in G.edges()],
                        "n_nodes": G.number_of_nodes(),
                        "summary": res,
                    }
        print(f"  Completed {rule} in {time.perf_counter() - t_rule:.2f}s")

    df_main = pd.DataFrame(main_rows)
    df_main.to_csv(results_dir / "main_trials.csv", index=False)

    print("=== EXP-002 Stage 3: System-Size Scaling (N in [80, 180, 320], 10 rules x K3 x 5 seeds) ===")
    size_rows: list[dict[str, Any]] = []
    for rule in RULE_NAMES:
        for target_n in [80, 180, 320]:
            for seed in range(5):
                G, meta = evolve_rewriting_graph(
                    rule_name=rule,
                    init_name="K3",
                    target_n=target_n,
                    max_steps=1200,
                    seed=500 + seed * 37,
                )
                res = analyze_graph_dimensionality(G, seed=seed)
                res.pop("profiles")
                size_rows.append(
                    {
                        "rule": rule,
                        "init_graph": "K3",
                        "target_n": target_n,
                        "seed": seed,
                        **meta,
                        **res,
                    }
                )
    df_size = pd.DataFrame(size_rows)
    df_size.to_csv(results_dir / "size_scaling.csv", index=False)

    # Aggregate summary per rule (excluding halted runs for numeric means, while reporting halt rate explicitly!)
    rule_summary: list[dict[str, Any]] = []
    for rule in RULE_NAMES:
        sub_all = df_main[df_main["rule"] == rule]
        sub_ok = sub_all[~sub_all["halted_early"]]
        sub_k3 = sub_ok[sub_ok["init_graph"] == "K3"]
        # Size drift: d_V(320) - d_V(80) and d_S(320) - d_S(80)
        s80 = df_size[(df_size["rule"] == rule) & (df_size["target_n"] == 80)]
        s320 = df_size[(df_size["rule"] == rule) & (df_size["target_n"] == 320)]
        rule_summary.append(
            {
                "rule": rule,
                "n_total_runs": int(len(sub_all)),
                "halt_rate": float(sub_all["halted_early"].mean()),
                "d_V_mean": float(sub_ok["d_V_est"].mean()),
                "d_V_sd": float(sub_ok["d_V_est"].std(ddof=1)),
                "d_S_mean": float(sub_ok["d_S_est"].mean()),
                "d_S_sd": float(sub_ok["d_S_est"].std(ddof=1)),
                "d_S_rw_mean": float(sub_ok["d_S_rw_est"].mean()),
                "d_B_mean": float(sub_ok["d_B_est"].mean()),
                "dv_ds_gap_mean": float(sub_ok["dv_ds_gap"].mean()),
                "d_S_plateau_sd_mean": float(sub_ok["d_S_plateau_sd"].mean()),
                "exp_minus_pow_r2_mean": float(sub_ok["exp_minus_pow_r2"].mean()),
                "frac_exponential": float(sub_ok["is_exponential_growth"].mean()),
                "frac_manifold_like_d_ge_1_5": float(sub_ok["manifold_like_d_ge_1_5"].mean()),
                "d_V_size_drift_80_to_320": float(s320["d_V_est"].mean() - s80["d_V_est"].mean()),
                "d_S_size_drift_80_to_320": float(s320["d_S_est"].mean() - s80["d_S_est"].mean()),
                "mean_degree_K3": float(sub_k3["mean_degree"].mean()),
                "diameter_K3": float(sub_k3["diameter"].mean()),
            }
        )

    valid_all = df_main[~df_main["halted_early"]]
    frac_near_3_dS = float(((valid_all["d_S_est"] >= 2.7) & (valid_all["d_S_est"] <= 3.3)).mean())
    frac_near_3_dV = float(((valid_all["d_V_est"] >= 2.7) & (valid_all["d_V_est"] <= 3.3)).mean())

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-002",
        "elapsed_seconds": elapsed,
        "controls": ctrl_rows,
        "rule_summary": rule_summary,
        "overall_distribution": {
            "n_valid_runs": int(len(valid_all)),
            "d_S_median": float(valid_all["d_S_est"].median()),
            "d_S_iqr": [float(valid_all["d_S_est"].quantile(0.25)), float(valid_all["d_S_est"].quantile(0.75))],
            "d_V_median": float(valid_all["d_V_est"].median()),
            "d_V_iqr": [float(valid_all["d_V_est"].quantile(0.25)), float(valid_all["d_V_est"].quantile(0.75))],
            "frac_near_3_dS": frac_near_3_dS,
            "frac_near_3_dV": frac_near_3_dV,
            "frac_manifold_like_overall": float(valid_all["manifold_like_d_ge_1_5"].mean()),
            "frac_exponential_overall": float(valid_all["is_exponential_growth"].mean()),
        },
    }

    save_json(results_dir / "summary.json", summary)
    pd.DataFrame(rule_summary).to_csv(results_dir / "rule_summary.csv", index=False)
    save_json(results_dir / "exemplars.json", exemplar_profiles)
    save_json(results_dir / "provenance.json", collect_provenance({"experiment": "EXP-002", "elapsed_seconds": elapsed}))
    save_json(ckpt_dir / "exp002_progress.json", {"stage": "all_complete", "elapsed_s": elapsed})
    print(f"\nEXP-002 COMPLETE in {elapsed:.2f}s! Results saved to {results_dir}")


if __name__ == "__main__":
    main()
