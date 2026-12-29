"""EXP-066b: Interior-Band Continuous All-to-All Plaquette Self-Wiring & Certified-Optimal
Strictly-Local 2D Emergence (N = 48, 64; n = 8 Paired Dense Starts; 3 Arms = 48 Runs).

Executes the exact two Role 6 prescriptions from reports/negative_results/adversarial_review_exp066.md:
  1. Pull Phase-1 coupling into the strict interior of (6*alpha1, 8*alpha1):
     J1 = -108.0 (r = 7.714, alpha1 = 14.0, eta1 = 4.0, beta1 = 45.0; hebb_pos_plaq: +108.0).
  2. Symmetric zero-contention HiGHS MILP at MILP_TIME_LIMIT = 150.0 s (mip_rel_gap = 0.0)
     for all 48 N = 48 solves, with max_workers = 2 for simulation.

Pre-registered in experiments/EXP-066b/SPECIFICATION.md (commit 11d27da).
Fresh disjoint seed stream: np.random.SeedSequence([660662, 137]).
ALL 22 pass/fail thresholds across H100a/b/c are 100% identical to EXP-066's H096a/b/c.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(os.environ.get("TEMP", "C:/Temp")) / "numba_cache_exp066b"))

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066"))

import numpy as np
import pandas as pd

import run_exp066 as base

OUT_DIR = ROOT / "results" / "EXP-066b"
SEED_STREAM = (660662, 137)
N_LIST = (48, 64)
N_SEEDS = 8
MAX_WORKERS = 2
MILP_TIME_LIMIT = 150.0

# Exact interior-band arms (frozen in experiments/EXP-066b/SPECIFICATION.md commit 11d27da)
ARMS: list[tuple[str, float, float, float, float, float]] = [
    ("af_plaq_local", -108.0, 14.0, 4.0, 45.0, -28.0),
    ("af_ablate_b0", -98.0, 14.0, 4.0, 0.0, -28.0),
    ("hebb_pos_plaq", +108.0, 14.0, 4.0, 45.0, +28.0),
]


def build_tasks() -> tuple[list[dict], dict[str, np.ndarray]]:
    """Deterministically build all 48 paired tasks from SeedSequence([660662, 137])."""
    master_ss = np.random.SeedSequence(list(SEED_STREAM))
    pair_streams = master_ss.spawn(len(N_LIST) * N_SEEDS)
    tasks: list[dict] = []
    init_arrays: dict[str, np.ndarray] = {}
    p_idx = 0
    for n in N_LIST:
        for seed in range(N_SEEDS):
            p_ss = pair_streams[p_idx]
            p_idx += 1
            init_ss, *arm_streams = p_ss.spawn(1 + 6 * len(ARMS))
            rng_init = np.random.default_rng(init_ss)
            W0, S0 = base.make_all_to_all_start(n, rng_init)
            init_arrays[f"W0_N{n}_s{seed}"] = W0.astype(np.float32)
            init_arrays[f"S0_N{n}_s{seed}"] = S0.astype(np.int8)
            for a_i, (arm_name, J1, alpha1, eta1, beta1, J2) in enumerate(ARMS):
                b = 6 * a_i
                tasks.append({
                    "arm": arm_name, "n": n, "seed": seed,
                    "J1": J1, "alpha1": alpha1, "eta1": eta1, "beta1": beta1, "J2": J2,
                    "W0": W0, "S0": S0,
                    "p1_ss": arm_streams[b + 0],
                    "p2_ss": arm_streams[b + 1],
                    "sh1_bip_ss": arm_streams[b + 2],
                    "sh1_gen_ss": arm_streams[b + 3],
                    "sh2_bip_ss": arm_streams[b + 4],
                    "sh2_gen_ss": arm_streams[b + 5],
                    "record_movie": False,
                })
    return tasks, init_arrays


def evaluate_gates(df: pd.DataFrame) -> tuple[dict, dict, dict]:
    """Evaluate all 22 identical pre-registered sub-checks under H100a, H100b, H100c."""
    aggs, paired, old_gates = base.evaluate_gates(df)
    rename_map = {
        "H096a_continuous_phase1_spatial_locality_and_hypercube_collapse": "H100a_continuous_phase1_spatial_locality_and_hypercube_collapse",
        "H096b_strictly_local_phase2_retention_exact_milp_and_2d_scaling": "H100b_strictly_local_phase2_retention_exact_milp_and_2d_scaling",
        "H096c_causal_necessity_of_plaquette_term_and_af_spin_sign": "H100c_causal_necessity_of_plaquette_term_and_af_spin_sign",
    }
    gates = {rename_map[k]: v for k, v in old_gates.items()}
    return aggs, paired, gates


def main() -> None:
    t_start = time.perf_counter()
    base.warmup_numba()
    t_jit = time.perf_counter() - t_start
    print(f"EXP-066b Numba warmup done in {t_jit:.1f}s. Launching 48 simulations on {MAX_WORKERS} workers...", flush=True)

    tasks, init_arrays = build_tasks()
    rows: list[dict] = []
    npz_data: dict[str, np.ndarray] = dict(init_arrays)
    milp_queue: list[tuple[int, str, np.ndarray, np.ndarray, dict[str, np.ndarray]]] = []

    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        for row, A, S, A1, S1, milp_shufs, _ in ex.map(base.run_single_simulation, tasks):
            idx = len(rows)
            rows.append(row)
            k = f"{row['arm']}_N{row['n']}_s{row['seed']}"
            npz_data[f"A_{k}"] = A.astype(np.int8)
            npz_data[f"S_{k}"] = S.astype(np.int8)
            npz_data[f"A1_{k}"] = A1.astype(np.int8)
            npz_data[f"S1_{k}"] = S1.astype(np.int8)
            if milp_shufs:
                for sk, sarr in milp_shufs.items():
                    npz_data[f"MILP_{k}_{sk}"] = sarr.astype(np.int8)
                milp_queue.append((idx, k, A1, A, milp_shufs))
            print(
                f"  {k:22s} | p1={row['p1_seconds']:4.1f}s p2={row['p2_seconds']:4.1f}s "
                f"nb={row['p1_max_nonbin']:.0e} |M|={row['p1_abs_mag']} p1_d={row['p1_mean_deg']:.2f} "
                f"P1: sq={row['p1_squares']:2d}({row['p1_sq_bip_shuf']:4.1f}) rms={row['p1_rms_kappa']:.3f} drB={row['p1_dist_ratio_bip']:.3f} | "
                f"P2: ret={100*row['edge_retention']:4.1f}% W0={row['w0_on_A_mean']:.3f}/{row['w0_off_A_mean']:.3f} "
                f"fd4={row['frac_d4']:.2f} rms={row['rms_kappa']:.3f} sq={row['squares']:2d} tri={row['triangles']:2d} "
                f"nc={row['node_connectivity']} rw={row['reeb_1width']} ds={row['d_s_loc_15']:.2f} "
                f"lam={row['lambda2']:.2f}/{row['lambda2_bip_shuf']:.2f} drB={row['dist_ratio_bip']:.3f}",
                flush=True,
            )

    t_sim = time.perf_counter() - t_start - t_jit
    print(f"\nSimulations done in {t_sim:.1f}s. Running {len(milp_queue) * 6} sequential symmetric N=48 MILPs (tl={MILP_TIME_LIMIT:.0f}s)...", flush=True)

    t_milp0 = time.perf_counter()
    for idx, k, A1, A, msh in milp_queue:
        c1, lb1, o1 = base.exact_min_bisection_opt(A1, time_limit=MILP_TIME_LIMIT)
        c1b, _, o1b = base.exact_min_bisection_opt(msh["sh1_bip_0"], time_limit=MILP_TIME_LIMIT)
        c2, lb2, o2 = base.exact_min_bisection_opt(A, time_limit=MILP_TIME_LIMIT)
        c2b0, _, o2b0 = base.exact_min_bisection_opt(msh["sh2_bip_0"], time_limit=MILP_TIME_LIMIT)
        c2b1, _, o2b1 = base.exact_min_bisection_opt(msh["sh2_bip_1"], time_limit=MILP_TIME_LIMIT)
        c2g, _, o2g = base.exact_min_bisection_opt(msh["sh2_gen_0"], time_limit=MILP_TIME_LIMIT)
        r = rows[idx]
        r["p1_bal_cut"] = int(c1)
        r["p1_bal_cut_lb"] = int(lb1)
        r["p1_bal_cut_opt"] = bool(o1)
        r["p1_bal_cut_bip_shuf"] = float(c1b)
        r["p1_bal_cut_bip_shuf_opt"] = bool(o1b)
        r["bal_cut"] = int(c2)
        r["bal_cut_lb"] = int(lb2)
        r["bal_cut_opt"] = bool(o2)
        r["bal_cut_bip_shuf"] = float(0.5 * (c2b0 + c2b1))
        r["bal_cut_bip_shuf_opt"] = bool(o2b0 and o2b1)
        r["bal_cut_gen_shuf"] = float(c2g)
        r["bal_cut_gen_shuf_opt"] = bool(o2g)
        print(
            f"  MILP {k:22s} | A1={c1}(lb={lb1},opt={o1}) vs bip={c1b}(opt={o1b}) | "
            f"A={c2}(lb={lb2},opt={o2}) vs bip={0.5*(c2b0+c2b1):.1f}({c2b0},{c2b1},opt={o2b0 and o2b1}) vs gen={c2g}(opt={o2g})",
            flush=True,
        )
    t_milp = time.perf_counter() - t_milp0
    runtime_s = time.perf_counter() - t_start

    df = pd.DataFrame(rows)
    aggs, paired, gates = evaluate_gates(df)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_data)

    summary = {
        "experiment": "EXP-066b",
        "seed_stream": list(SEED_STREAM),
        "runtime_seconds": round(runtime_s, 2),
        "jit_seconds": round(t_jit, 2),
        "sim_seconds": round(t_sim, 2),
        "milp_seconds": round(t_milp, 2),
        "max_workers": MAX_WORKERS,
        "milp_time_limit_symmetric": MILP_TIME_LIMIT,
        "n_runs": len(rows),
        "aggregates": aggs,
        "paired_tests": paired,
        "gates": gates,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\nEXP-066b completed in {runtime_s:.1f}s (jit={t_jit:.1f}s, sim={t_sim:.1f}s, milp={t_milp:.1f}s).", flush=True)
    for gname, gval in gates.items():
        print(f"  {gname}: {'PASS' if gval['passed'] else 'FAIL'} -> {gval['checks']}", flush=True)


if __name__ == "__main__":
    main()
