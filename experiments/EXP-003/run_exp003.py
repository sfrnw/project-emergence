"""Run EXP-003: Emergent Arrow of Time, Loschmidt Echo & Causal Light Cone in Reversible CA."""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.cellular_automata.reversible_ca import (
    adjacent_block_mutual_information,
    boltzmann_coarse_entropy,
    evolve_reversible_ca,
    find_exact_recurrence,
    local_2x2_pattern_entropy,
    make_initial_state,
    measure_damage_spreading,
    rewind_reversible_ca,
)


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-003"
    res_dir.mkdir(parents=True, exist_ok=True)

    rules = ["margolus_gas", "margolus_critters"]
    modes = ["low_entropy_quadrant", "equilibrium_control"]
    L = 32
    T = 200
    sample_ts = list(range(0, T + 1, 5))

    print("=== EXP-003 Stage 1: Coarse-Grained Entropy, Conservation & Reversibility (2 rules x 2 modes x 30 seeds) ===", flush=True)
    traj_rows: list[dict[str, Any]] = []
    trial_rows: list[dict[str, Any]] = []
    exemplar_snapshots: dict[str, Any] = {}

    for rule in rules:
        for mode in modes:
            for seed in range(30):
                g0 = make_initial_state(L, mode, seed=seed)
                traj = evolve_reversible_ca(g0, rule, n_steps=T)
                # Explicit exact reversibility verification on every single seed!
                rev = rewind_reversible_ca(traj[-1], rule, n_steps=T, last_step_idx=T - 1)
                rev_bit_errors = int(np.sum(rev[-1] != g0))

                # Conservation check (even steps for critters, all steps for gas)
                n0 = int(g0.sum())
                cons_steps = traj[::2] if rule == "margolus_critters" else traj
                max_cons_err = int(np.max(np.abs(cons_steps.sum(axis=(1, 2)) - n0)))

                s_b4_0 = boltzmann_coarse_entropy(traj[0], block_size=4)
                s_b4_end = boltzmann_coarse_entropy(traj[-1], block_size=4)
                s_b8_0 = boltzmann_coarse_entropy(traj[0], block_size=8)
                s_b8_end = boltzmann_coarse_entropy(traj[-1], block_size=8)

                for t in sample_ts:
                    # Use even steps only or record parity so critters flip doesn't confuse entropy?
                    # Note: Boltzmann C(b^2, n_c) = C(b^2, b^2 - n_c) is EXACTLY invariant under bit-flip!
                    g = traj[t]
                    traj_rows.append(
                        {
                            "rule": rule,
                            "mode": mode,
                            "seed": seed,
                            "t": t,
                            "S_B_b2": boltzmann_coarse_entropy(g, 2),
                            "S_B_b4": boltzmann_coarse_entropy(g, 4),
                            "S_B_b8": boltzmann_coarse_entropy(g, 8),
                            "H_2x2": local_2x2_pattern_entropy(g),
                            "MI_adj_2x2": adjacent_block_mutual_information(g),
                        }
                    )

                # Damage spreading / emergent light cone (on first 15 seeds)
                v_front = float("nan")
                exceeded_lc = False
                final_dmg = float("nan")
                if seed < 15:
                    dmg = measure_damage_spreading(g0, rule, n_steps=60)
                    v_front = dmg["v_front_chebyshev"]
                    exceeded_lc = dmg["exceeds_lightcone_bound"]
                    final_dmg = dmg["final_hamming_frac"]

                trial_rows.append(
                    {
                        "rule": rule,
                        "mode": mode,
                        "seed": seed,
                        "rev_bit_errors": rev_bit_errors,
                        "max_conservation_err": max_cons_err,
                        "S_B4_t0": s_b4_0,
                        "S_B4_t200": s_b4_end,
                        "delta_S_B4": s_b4_end - s_b4_0,
                        "S_B8_t0": s_b8_0,
                        "S_B8_t200": s_b8_end,
                        "delta_S_B8": s_b8_end - s_b8_0,
                        "v_front_chebyshev": v_front,
                        "exceeds_lightcone": exceeded_lc,
                        "final_damage_t60": final_dmg,
                    }
                )

                if seed == 0 and mode == "low_entropy_quadrant":
                    exemplar_snapshots[rule] = {
                        "t0": traj[0].tolist(),
                        "t20": traj[20].tolist(),
                        "t60": traj[60].tolist(),
                        "t200": traj[200].tolist(),
                    }

    df_traj = pd.DataFrame(traj_rows)
    df_trials = pd.DataFrame(trial_rows)
    df_traj.to_csv(res_dir / "entropy_trajectories.csv", index=False)
    df_trials.to_csv(res_dir / "trial_summary.csv", index=False)

    print("=== EXP-003 Stage 2: Exact vs 1-Bit Perturbed Loschmidt Echo (t=100 forward -> t=100 backward) ===", flush=True)
    echo_rows = []
    for rule in rules:
        for seed in range(15):
            g0 = make_initial_state(L, "low_entropy_quadrant", seed=seed)
            fwd = evolve_reversible_ca(g0, rule, n_steps=100)
            # Exact reversal
            bwd_exact = rewind_reversible_ca(fwd[-1], rule, n_steps=100, last_step_idx=99)
            # 1-bit perturbed reversal (flip 1 bit at center at t=100 before reversing!)
            g_pert = fwd[-1].copy()
            g_pert[L // 2, L // 2] = 1 - g_pert[L // 2, L // 2]
            bwd_pert = rewind_reversible_ca(g_pert, rule, n_steps=100, last_step_idx=99)

            for step_k in range(0, 101, 5):
                # Forward phase t=0..100, then backward phase t=100..200
                echo_rows.append(
                    {
                        "rule": rule,
                        "seed": seed,
                        "phase": "forward",
                        "t_total": step_k,
                        "S_B4_exact": boltzmann_coarse_entropy(fwd[step_k], 4),
                        "S_B4_perturbed": boltzmann_coarse_entropy(fwd[step_k], 4),
                        "hamming_from_exact": 0.0,
                    }
                )
            for step_k in range(5, 101, 5):
                echo_rows.append(
                    {
                        "rule": rule,
                        "seed": seed,
                        "phase": "backward",
                        "t_total": 100 + step_k,
                        "S_B4_exact": boltzmann_coarse_entropy(bwd_exact[step_k], 4),
                        "S_B4_perturbed": boltzmann_coarse_entropy(bwd_pert[step_k], 4),
                        "hamming_from_exact": float(np.mean(bwd_pert[step_k] != bwd_exact[step_k])),
                    }
                )
    df_echo = pd.DataFrame(echo_rows)
    df_echo.to_csv(res_dir / "loschmidt_echo.csv", index=False)

    print("=== EXP-003 Stage 3: Exact Poincare Recurrence on Small 4x4 Lattices (20 seeds/rule) ===", flush=True)
    rec_rows = []
    for rule in rules:
        for seed in range(20):
            r4 = find_exact_recurrence(L=4, rule=rule, seed=seed, max_steps=40000)
            rec_rows.append({"rule": rule, "L": 4, "seed": seed, **r4})
    df_rec = pd.DataFrame(rec_rows)
    df_rec.to_csv(res_dir / "recurrence_small_lattice.csv", index=False)

    # Statistical tests comparing low_entropy_quadrant vs equilibrium_control
    stat_summary = []
    for rule in rules:
        low = df_trials[(df_trials["rule"] == rule) & (df_trials["mode"] == "low_entropy_quadrant")]
        eq = df_trials[(df_trials["rule"] == rule) & (df_trials["mode"] == "equilibrium_control")]
        _, p_val = mannwhitneyu(low["delta_S_B4"], eq["delta_S_B4"], alternative="greater")
        echo_end = df_echo[(df_echo["rule"] == rule) & (df_echo["t_total"] == 200)]
        rec_sub = df_rec[df_rec["rule"] == rule]
        stat_summary.append(
            {
                "rule": rule,
                "max_rev_bit_errors": int(low["rev_bit_errors"].max()),
                "max_conservation_err": int(low["max_conservation_err"].max()),
                "low_S_B4_t0": float(low["S_B4_t0"].mean()),
                "low_S_B4_t200": float(low["S_B4_t200"].mean()),
                "low_delta_S_B4": float(low["delta_S_B4"].mean()),
                "eq_delta_S_B4": float(eq["delta_S_B4"].mean()),
                "p_low_gt_eq": float(p_val),
                "v_front_mean": float(low["v_front_chebyshev"].dropna().mean()),
                "any_lightcone_violation": bool(low["exceeds_lightcone"].any()),
                "final_damage_t60_mean": float(low["final_damage_t60"].dropna().mean()),
                "echo_exact_S_B4_t200": float(echo_end["S_B4_exact"].mean()),
                "echo_pert1bit_S_B4_t200": float(echo_end["S_B4_perturbed"].mean()),
                "echo_pert1bit_hamming_t200": float(echo_end["hamming_from_exact"].mean()),
                "recurrence_4x4_rate": float(rec_sub["recurred"].mean()),
                "recurrence_4x4_median_steps": float(rec_sub[rec_sub["recurred"]]["period_steps"].median()) if rec_sub["recurred"].any() else -1.0,
            }
        )

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "exemplars.json", exemplar_snapshots)
    save_json(res_dir / "summary.json", {"experiment": "EXP-003", "elapsed_seconds": elapsed, "summary": stat_summary})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-003", "elapsed_seconds": elapsed}))
    print(f"\nEXP-003 COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
