"""Run EXP-003b: True Toffoli-Margolus Critters (k==2 fixed) Chaotic Loschmidt Echo & Boltzmann Entropy Growth."""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.cellular_automata.reversible_ca import (
    boltzmann_coarse_entropy,
    evolve_reversible_ca,
    make_initial_state,
    measure_damage_spreading,
    rewind_reversible_ca,
)


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-003b"
    res_dir.mkdir(parents=True, exist_ok=True)

    L = 64
    T_fwd = 100
    n_seeds = 20
    rules = ["margolus_critters", "margolus_gas"]

    print("=== EXP-003b: True Toffoli-Margolus Critters (k==2 fixed) vs Margolus Gas (L=64, 20 seeds) ===", flush=True)
    trial_rows: list[dict[str, Any]] = []
    echo_traj_rows: list[dict[str, Any]] = []

    for rule in rules:
        for seed in range(n_seeds):
            g0 = make_initial_state(L, "low_entropy_quadrant", seed=seed, patch_density=0.80)
            g_eq = make_initial_state(L, "equilibrium_control", seed=seed + 500, patch_density=0.80)

            fwd = evolve_reversible_ca(g0, rule, T_fwd)
            fwd_eq = evolve_reversible_ca(g_eq, rule, T_fwd)

            # Exact rewind
            rev_exact = rewind_reversible_ca(fwd[-1], rule, T_fwd, T_fwd - 1)
            exact_err = int(np.sum(rev_exact[-1] != g0))

            # 1-bit Loschmidt perturbation at t = T_fwd (center site)
            g_pert = fwd[-1].copy()
            g_pert[L // 2, L // 2] = 1 - g_pert[L // 2, L // 2]
            rev_pert = rewind_reversible_ca(g_pert, rule, T_fwd, T_fwd - 1)
            pert_hamming = float(np.mean(rev_pert[-1] != g0))

            s0 = boltzmann_coarse_entropy(g0, 4)
            s_mid = boltzmann_coarse_entropy(fwd[-1], 4)
            s_eq_end = boltzmann_coarse_entropy(fwd_eq[-1], 4)
            s_rev_exact = boltzmann_coarse_entropy(rev_exact[-1], 4)
            s_rev_pert = boltzmann_coarse_entropy(rev_pert[-1], 4)

            dmg = measure_damage_spreading(g0, rule, n_steps=60)

            trial_rows.append(
                {
                    "rule": rule,
                    "seed": seed,
                    "exact_reversal_bit_errors": exact_err,
                    "S_B4_t0": s0,
                    "S_B4_t100_fwd": s_mid,
                    "delta_S_B4_fwd": s_mid - s0,
                    "S_B4_eq_t100": s_eq_end,
                    "S_B4_t200_exact_rewind": s_rev_exact,
                    "S_B4_t200_pert_rewind": s_rev_pert,
                    "echo_entropy_irreversibility": s_rev_pert - s0,
                    "loschmidt_1bit_hamming_t200": pert_hamming,
                    "damage_60steps_hamming": dmg["final_hamming_frac"],
                    "v_front_chebyshev": dmg["v_front_chebyshev"],
                    "exceeds_lightcone": int(dmg["exceeds_lightcone_bound"]),
                }
            )

            # Save coarse trajectory on every 5th step
            for t in range(0, T_fwd + 1, 5):
                echo_traj_rows.append(
                    {
                        "rule": rule,
                        "seed": seed,
                        "t_total": t,
                        "S_B4_exact": boltzmann_coarse_entropy(fwd[t], 4),
                        "S_B4_pert": boltzmann_coarse_entropy(fwd[t], 4),
                    }
                )
            for k in range(5, T_fwd + 1, 5):
                echo_traj_rows.append(
                    {
                        "rule": rule,
                        "seed": seed,
                        "t_total": T_fwd + k,
                        "S_B4_exact": boltzmann_coarse_entropy(rev_exact[k], 4),
                        "S_B4_pert": boltzmann_coarse_entropy(rev_pert[k], 4),
                    }
                )

    df = pd.DataFrame(trial_rows)
    df.to_csv(res_dir / "exp003b_trials.csv", index=False)
    pd.DataFrame(echo_traj_rows).to_csv(res_dir / "loschmidt_echo_trajectories.csv", index=False)
    agg = df.groupby("rule").mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    for _, r in agg.iterrows():
        print(
            f"  {r['rule']:18s}: rev_err={r['exact_reversal_bit_errors']:.0f}  "
            f"dS_fwd={r['delta_S_B4_fwd']:+.4f}  loschmidt_H={r['loschmidt_1bit_hamming_t200']:.4f}  "
            f"echo_irrev={r['echo_entropy_irreversibility']:+.4f}  v_front={r['v_front_chebyshev']:.3f}  "
            f"lc_viol={r['exceeds_lightcone']:.0f}",
            flush=True,
        )

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-003b", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-003b", "elapsed_seconds": elapsed}))
    print(f"\nEXP-003b COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
