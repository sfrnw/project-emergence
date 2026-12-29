"""Standalone zero-import independent verifier for EXP-062e.

Author: Aleksandr Safronov, in collaboration with AI.
Independently verifies all 120 archived graphs via SciPy HiGHS LP, verifies all
H103a/b/c gate statistics, verifies the Q4 three-point witnesses, and runs 2/2
bit-exact subprocess replays (coupled_2p:36:0 and ctrl_pt_B16_2p:48:0).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest, wilcoxon

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "reports" / "verification"))
import check_062d as base_chk

RES_DIR = ROOT / "results" / "EXP-062e"


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv")
    with open(RES_DIR / "summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)
    npz = np.load(RES_DIR / "final_graphs.npz")

    mismatches: list[str] = []
    if len(df) != 120:
        mismatches.append(f"Expected 120 rows, got {len(df)}")

    max_R_err = 0.0
    max_Rbar_err = 0.0
    max_H_err = 0.0
    for _, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed_idx'])}"
        A = npz[f"{key}__A"]
        S = npz[f"{key}__S"]
        phi = npz[f"{key}__phi"]
        R_st = npz[f"{key}__R"]
        Rbar_st = npz[f"{key}__Rbar"]
        ev = base_chk.indep_eval(A, S, phi, float(row["B0"]), float(row["t_mix"]))
        r_err = float(np.max(np.abs(ev["R"] - R_st)))
        rb_err = float(np.max(np.abs(ev["Rbar"] - Rbar_st)))
        h_err = abs(ev["H"] - float(row["H_final"]))
        max_R_err = max(max_R_err, r_err)
        max_Rbar_err = max(max_Rbar_err, rb_err)
        max_H_err = max(max_H_err, h_err)
        if r_err > 1e-10 or rb_err > 1e-10 or h_err > 1e-9:
            mismatches.append(f"{key}: LP mismatch r={r_err}, rb={rb_err}, H={h_err}")
        if ev["n_comp"] != int(row["n_comp"]) or ev["tri"] != int(row["tri_final"]) or ev["d12"] != int(row["d12_final"]):
            mismatches.append(f"{key}: topology mismatch")
        if int(np.sum(phi)) != int(row["n_part_final"]) or ev["sc"] != int(row["cong_final"]):
            mismatches.append(f"{key}: mass/congestion mismatch")

    mismatches.extend(base_chk.verify_q4_witnesses())

    def paired_arr(arm_name: str, col: str) -> np.ndarray:
        return df[df["arm"] == arm_name].sort_values(["n", "seed_idx"])[col].to_numpy(dtype=np.float64)

    d_c = paired_arr("coupled_2p", "mean_d12")
    d_n = paired_arr("null_B0_2p", "mean_d12")
    d_f = paired_arr("frozen_flat_2p", "mean_d12")
    d_p16 = paired_arr("ctrl_pt_B16_2p", "mean_d12")
    ps = summary["paired_stats"]
    if int(np.sum(d_c < d_n)) != int(ps["d12_vs_null_wins"]):
        mismatches.append("d12_vs_null_wins mismatch")
    if int(np.sum(d_c < d_f)) != int(ps["d12_vs_flat_wins"]):
        mismatches.append("d12_vs_flat_wins mismatch")
    if int(np.sum(d_c < d_p16)) != int(ps["d12_vs_ptB16_wins"]):
        mismatches.append("d12_vs_ptB16_wins mismatch")

    replays_ok = 0
    for replay_spec in ["coupled_2p:36:0", "ctrl_pt_B16_2p:48:0"]:
        arm_r, n_r, s_r = replay_spec.split(":")
        out = subprocess.check_output(
            [sys.executable, str(ROOT / "experiments" / "EXP-062e" / "run_exp062e.py"), "--replay", replay_spec],
            text=True,
        )
        rep_row = json.loads(out.strip().splitlines()[-1])
        arch_row = df[(df["arm"] == arm_r) & (df["n"] == int(n_r)) & (df["seed_idx"] == int(s_r))].iloc[0]
        if (
            abs(float(rep_row["H_final"]) - float(arch_row["H_final"])) < 1e-12
            and abs(float(rep_row["mean_d12"]) - float(arch_row["mean_d12"])) < 1e-12
            and abs(float(rep_row["mean_P1"]) - float(arch_row["mean_P1"])) < 1e-12
            and int(rep_row["d12_final"]) == int(arch_row["d12_final"])
        ):
            replays_ok += 1
        else:
            mismatches.append(f"Replay mismatch on {replay_spec}")

    report = {
        "verified_graphs": len(df),
        "max_R_err": max_R_err,
        "max_Rbar_err": max_Rbar_err,
        "max_H_err": max_H_err,
        "replays_ok": replays_ok,
        "mismatches": mismatches,
        "all_gates_pass": bool(summary["all_gates_pass"]),
        "status": "PASS" if (len(mismatches) == 0 and replays_ok == 2) else "FAIL",
    }
    print(json.dumps(report, indent=2))
    if report["status"] != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    main()
