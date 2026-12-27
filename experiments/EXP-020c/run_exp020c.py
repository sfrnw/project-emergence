"""EXP-020c (H069a / H069b / H069c): Post-Relaxation [L, 2L] Prospective Certification of
Non-Cartesian Thermalization, Exact L Non-Trivial Line Momenta & L=192 Asymptotic Butterfly Cones.

Pre-registered at commit 82bdb0c (experiments/EXP-020c/SPECIFICATION.md).
Fresh disjoint seed stream: np.random.SeedSequence([20203, 44]).
"""

from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.compute import full_speed
from emergence.provenance import collect_provenance, save_json


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


exp20 = _load("exp020_c_mod", "experiments/EXP-020/run_exp020.py")
exp20b = _load("exp020b_c_mod", "experiments/EXP-020b/run_exp020b.py")

OUT_DIR = ROOT / "results" / "EXP-020c"


def exact_nontrivial_line_momenta_error(g0: np.ndarray, g_even: np.ndarray) -> tuple[int, float, int]:
    """Return (max_abs_diff, mean_l1_over_L_nontrivial_lines, max_vacuous_parity_abs).

    Exact L non-trivial lines: L/2 even main diagonals u=(r-c) mod L + L/2 odd anti-diagonals v=(r+c) mod L.
    Complementary L parity lines must be identically 0 on every grid.
    """
    pm0, pp0 = exp20b.diagonal_line_momenta(g0)
    pm1, pp1 = exp20b.diagonal_line_momenta(g_even)

    vac_max = int(max(
        np.abs(pm0[1::2]).max(), np.abs(pm1[1::2]).max(),
        np.abs(pp0[0::2]).max(), np.abs(pp1[0::2]).max(),
    ))
    dm = np.abs(pm1[0::2] - pm0[0::2])
    dp = np.abs(pp1[1::2] - pp0[1::2])
    max_d = int(max(dm.max(), dp.max()))
    l1_L = float((dm.sum() + dp.sum()) / float(g0.shape[0]))
    return max_d, l1_L, vac_max


def run_disk_suite_post_relax(rules: list[dict[str, Any]], ss_a: np.random.SeedSequence) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    size_specs = [
        (64, 18.0, [80, 96]),
        (96, 27.0, [120, 144]),
    ]
    n_seeds = 16
    therm_rows: list[dict[str, Any]] = []
    echo_rows: list[dict[str, Any]] = []
    trace_rows: list[dict[str, Any]] = []

    size_streams = ss_a.spawn(len(size_specs))
    for sz_idx, (L, radius, horizons) in enumerate(size_specs):
        rule_streams = size_streams[sz_idx].spawn(len(rules))
        T_2L = 2 * L
        even_ts = np.arange(0, T_2L + 1, 2)
        post_relax_mask = even_ts >= L  # Post-relaxation window [L, 2L]

        for r_idx, rule in enumerate(rules):
            rid = rule["rule_id"]
            fwd_lut = rule["fwd_lut"]
            inv_lut = rule["inv_lut"]
            seed_streams = rule_streams[r_idx].spawn(n_seeds)

            fwd_ds_mat = np.empty((n_seeds, len(even_ts)), dtype=np.float64)
            bwd_ds_mat = np.empty((n_seeds, len(even_ts)), dtype=np.float64)

            for s_idx, s in enumerate(seed_streams):
                rng = np.random.default_rng(s)
                g0, g_eq, mask = exp20b.make_disk_and_eq(L, radius, rng, patch_density=0.80)
                n_init_live = int(g0.sum())
                s0 = exp20.boltzmann_coarse_entropy_b4(g0)
                s_eq0 = exp20.boltzmann_coarse_entropy_b4(g_eq)

                fwd_traj = exp20.evolve_lut_traj(g0, fwd_lut, T_2L, 0, False)
                bwd_traj = exp20.evolve_lut_traj(g0, inv_lut, T_2L, -1, True)
                g_ret_from_bwd = exp20.evolve_lut_final(bwd_traj[T_2L], fwd_lut, T_2L, -T_2L, False)
                err_bwd_fwd = int(np.sum(g_ret_from_bwd != g0))

                g_eq_end = exp20.evolve_lut_final(g_eq, fwd_lut, T_2L, 0, False)
                dS_eq = exp20.boltzmann_coarse_entropy_b4(g_eq_end) - s_eq0

                max_dp, l1_L, vac_max = exact_nontrivial_line_momenta_error(g0, fwd_traj[T_2L])

                for ti, t in enumerate(even_ts):
                    fwd_ds_mat[s_idx, ti] = exp20.boltzmann_coarse_entropy_b4(fwd_traj[t]) - s0
                    bwd_ds_mat[s_idx, ti] = exp20.boltzmann_coarse_entropy_b4(bwd_traj[t]) - s0

                therm_rows.append({
                    "rule_id": rid,
                    "L": L,
                    "seed_idx": s_idx,
                    "err_bwd_fwd_2L": err_bwd_fwd,
                    "max_abs_line_mom_err": max_dp,
                    "l1_L_line_mom_err": l1_L,
                    "vacuous_parity_max": vac_max,
                    "dS_min_fwd_L_2L": float(fwd_ds_mat[s_idx, post_relax_mask].min()),
                    "dS_min_bwd_L_2L": float(bwd_ds_mat[s_idx, post_relax_mask].min()),
                    "dS_mean_fwd_L_2L": float(fwd_ds_mat[s_idx, post_relax_mask].mean()),
                    "dS_mean_bwd_L_2L": float(bwd_ds_mat[s_idx, post_relax_mask].mean()),
                    "dS_eq_2L": float(dS_eq),
                })

                for T_h in horizons:
                    g_mid = fwd_traj[T_h]
                    g_rev_exact = exp20.evolve_lut_final(g_mid, inv_lut, T_h, T_h - 1, True)
                    err_fwd_bwd = int(np.sum(g_rev_exact != g0))
                    dS_exact = exp20.boltzmann_coarse_entropy_b4(g_rev_exact) - s0

                    g_pert = g_mid.copy()
                    g_pert[L // 2, L // 2] ^= np.uint8(1)
                    g_echo = exp20.evolve_lut_final(g_pert, inv_lut, T_h, T_h - 1, True)

                    echo_bits = int(np.sum(g_echo != g0))
                    echo_hamming = float(echo_bits / (L * L))
                    dS_echo = exp20.boltzmann_coarse_entropy_b4(g_echo) - s0
                    out_particles = int(g_echo[~mask].sum())
                    f_out = float(out_particles / n_init_live)

                    echo_rows.append({
                        "rule_id": rid,
                        "L": L,
                        "T": T_h,
                        "seed_idx": s_idx,
                        "err_fwd_bwd": err_fwd_bwd,
                        "dS_exact_rewind": float(dS_exact),
                        "echo_bits": echo_bits,
                        "echo_hamming": echo_hamming,
                        "dS_echo": float(dS_echo),
                        "out_particles": out_particles,
                        "f_out": f_out,
                    })

            mean_fwd = fwd_ds_mat.mean(axis=0)
            mean_bwd = bwd_ds_mat.mean(axis=0)
            for ti, t in enumerate(even_ts):
                trace_rows.append({
                    "rule_id": rid,
                    "L": L,
                    "t": int(t),
                    "mean_dS_fwd": float(mean_fwd[ti]),
                    "mean_dS_bwd": float(mean_bwd[ti]),
                })

    df_therm = pd.DataFrame(therm_rows)
    df_echo = pd.DataFrame(echo_rows)
    df_trace = pd.DataFrame(trace_rows)

    boot_rng = np.random.default_rng(np.random.SeedSequence([20203, 44, 101]))
    summary: dict[str, Any] = {"thermalization": {}, "echo": {}}

    for L, grp_L in df_therm.groupby("L"):
        lkey = f"L{int(L)}"
        summary["thermalization"][lkey] = {}
        for rid, grp in grp_L.groupby("rule_id"):
            m_min_f = exp20.bootstrap_mean_ci(grp["dS_min_fwd_L_2L"].to_numpy(), boot_rng)
            m_min_b = exp20.bootstrap_mean_ci(grp["dS_min_bwd_L_2L"].to_numpy(), boot_rng)
            m_avg_f = exp20.bootstrap_mean_ci(grp["dS_mean_fwd_L_2L"].to_numpy(), boot_rng)
            m_avg_b = exp20.bootstrap_mean_ci(grp["dS_mean_bwd_L_2L"].to_numpy(), boot_rng)
            m_eq = exp20.bootstrap_mean_ci(grp["dS_eq_2L"].to_numpy(), boot_rng)
            m_l1 = exp20.bootstrap_mean_ci(grp["l1_L_line_mom_err"].to_numpy(), boot_rng)
            denom = max(abs(m_avg_f[0]), abs(m_avg_b[0]), 1e-12)
            summary["thermalization"][lkey][str(rid)] = {
                "n_seeds": int(len(grp)),
                "total_err_bwd_fwd_2L": int(grp["err_bwd_fwd_2L"].sum()),
                "max_abs_line_mom_err_all": int(grp["max_abs_line_mom_err"].max()),
                "vacuous_parity_max_all": int(grp["vacuous_parity_max"].max()),
                "min_l1_L_line_mom_err_all": float(grp["l1_L_line_mom_err"].min()),
                "l1_L_line_mom_err_mean": m_l1[0], "l1_L_line_mom_err_ci95": [m_l1[1], m_l1[2]],
                "dS_min_fwd_L_2L_mean": m_min_f[0], "dS_min_fwd_L_2L_ci95": [m_min_f[1], m_min_f[2]],
                "dS_min_bwd_L_2L_mean": m_min_b[0], "dS_min_bwd_L_2L_ci95": [m_min_b[1], m_min_b[2]],
                "dS_mean_fwd_L_2L_mean": m_avg_f[0],
                "dS_mean_bwd_L_2L_mean": m_avg_b[0],
                "t_symmetry_imbalance_L_2L": float(abs(m_avg_f[0] - m_avg_b[0]) / denom),
                "dS_eq_2L_mean": m_eq[0],
            }

    for (L, T_h), grp_LT in df_echo.groupby(["L", "T"]):
        ckey = f"L{int(L)}_T{int(T_h)}"
        summary["echo"][ckey] = {}
        for rid, grp in grp_LT.groupby("rule_id"):
            he = exp20.bootstrap_mean_ci(grp["echo_hamming"].to_numpy(), boot_rng)
            dse = exp20.bootstrap_mean_ci(grp["dS_echo"].to_numpy(), boot_rng)
            fo = exp20.bootstrap_mean_ci(grp["f_out"].to_numpy(), boot_rng)
            summary["echo"][ckey][str(rid)] = {
                "n_seeds": int(len(grp)),
                "total_err_fwd_bwd": int(grp["err_fwd_bwd"].sum()),
                "max_abs_dS_exact_rewind": float(np.max(np.abs(grp["dS_exact_rewind"].to_numpy()))),
                "echo_bits_min": int(grp["echo_bits"].min()),
                "echo_bits_max": int(grp["echo_bits"].max()),
                "echo_hamming_mean": he[0], "echo_hamming_ci95": [he[1], he[2]],
                "dS_echo_mean": dse[0], "dS_echo_ci95": [dse[1], dse[2]],
                "f_out_mean": fo[0], "f_out_ci95": [fo[1], fo[2]],
            }

    return df_therm, df_echo, df_trace, summary


def main() -> None:
    full_speed()
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rules = exp20.build_five_reversible_rules()
    t_rules = ["critters", "c4comp_1_1_0_3", "c4comp_1_0_0_3"]
    c_rules = ["margolus_gas", "free_shift_null"]

    ss = np.random.SeedSequence([20203, 44])
    ss_a, ss_b = ss.spawn(2)

    print("[EXP-020c] Running Non-Cartesian Disk [L, 2L] Thermalization, Exact L Line Momenta & Multi-Horizon Echo...")
    df_therm, df_echo, df_trace, sum_disk = run_disk_suite_post_relax(rules, ss_a)

    print("[EXP-020c] Running L=192, T=80 Asymptotic Wrap-Free Classical OTOC (p=0.50 & 0.20, 12 fresh seeds)...")
    df_otoc_tr, df_otoc_cu, sum_otoc = exp20b.run_otoc_192(rules, ss_b)

    th = sum_disk["thermalization"]
    ec = sum_disk["echo"]
    all_cells = ("L64_T80", "L64_T96", "L96_T120", "L96_T144")

    g1 = (
        all(th[lk][r["rule_id"]]["total_err_bwd_fwd_2L"] == 0 for lk in ("L64", "L96") for r in rules)
        and all(ec[ck][r["rule_id"]]["total_err_fwd_bwd"] == 0 for ck in all_cells for r in rules)
    )
    g2 = all(sum_otoc[pk]["rules"][r["rule_id"]]["total_lc_violations"] == 0 for pk in ("p50", "p20") for r in rules)
    g3 = (
        all(th[lk][r["rule_id"]]["vacuous_parity_max_all"] == 0 for lk in ("L64", "L96") for r in rules)
        and all(th[lk][rid]["max_abs_line_mom_err_all"] == 0 for lk in ("L64", "L96") for rid in c_rules)
        and all(
            th[lk][rid]["l1_L_line_mom_err_mean"] >= 1.60 and th[lk][rid]["min_l1_L_line_mom_err_all"] > 0.0
            for lk in ("L64", "L96")
            for rid in t_rules
        )
    )
    th96 = th["L96"]
    g4 = (
        all(
            th96[rid]["dS_min_fwd_L_2L_mean"] >= 0.20
            and th96[rid]["dS_min_bwd_L_2L_mean"] >= 0.20
            and abs(th96[rid]["dS_eq_2L_mean"]) <= 0.015
            and th96[rid]["t_symmetry_imbalance_L_2L"] <= 0.05
            for rid in t_rules
        )
        and th96["free_shift_null"]["dS_min_fwd_L_2L_mean"] == 0.0
        and th96["margolus_gas"]["dS_min_fwd_L_2L_mean"] < 0.10
    )
    h069a_pass = bool(g1 and g2 and g3 and g4)

    g5 = (
        sum_otoc["p50"]["rules"]["free_shift_null"]["mass_identically_1_all"]
        and sum_otoc["p20"]["rules"]["free_shift_null"]["mass_identically_1_all"]
    )
    p50_r = sum_otoc["p50"]["rules"]
    g6 = (
        all(
            p50_r[rid]["sqrt_m_r2_20_80"] >= 0.995
            and 0.40 <= p50_r[rid]["v_B_40_80"] <= 1.02
            and p50_r[rid]["v_B_40_80_r2"] >= 0.98
            for rid in t_rules
        )
        and 1.90 <= p50_r["critters"]["mass_alpha_40_80"] <= 2.25
    )
    g7 = all(
        sum_otoc[pk]["rules"]["c4comp_1_1_0_3"]["mass_t80_ci95"][0] > sum_otoc[pk]["rules"]["c4comp_1_0_0_3"]["mass_t80_ci95"][1]
        and sum_otoc[pk]["rules"]["c4comp_1_1_0_3"]["v_B_40_80_ci95"][0] > sum_otoc[pk]["rules"]["c4comp_1_0_0_3"]["v_B_40_80_ci95"][1]
        for pk in ("p20", "p50")
    )
    h069b_pass = bool(g5 and g6 and g7)

    g8 = all(
        ec[ck]["free_shift_null"]["echo_bits_min"] == 1
        and ec[ck]["free_shift_null"]["echo_bits_max"] == 1
        and abs(ec[ck]["free_shift_null"]["dS_echo_mean"]) <= 0.002
        for ck in all_cells
    )
    g9 = all(
        ec[ck]["margolus_gas"]["dS_echo_mean"] <= 0.05
        and ec[ck]["margolus_gas"]["f_out_mean"] <= 0.12
        and all(ec[ck][r["rule_id"]]["max_abs_dS_exact_rewind"] == 0.0 for r in rules)
        and all(
            ec[ck][rid]["dS_echo_mean"] >= 0.22
            and ec[ck][rid]["echo_hamming_mean"] >= 0.18
            and ec[ck][rid]["f_out_mean"] >= 0.30
            and ec[ck][rid]["dS_echo_mean"] >= 5.0 * max(ec[ck]["margolus_gas"]["dS_echo_mean"], 1e-12)
            and ec[ck][rid]["dS_echo_ci95"][0] > ec[ck]["margolus_gas"]["dS_echo_ci95"][1]
            for rid in t_rules
        )
        for ck in all_cells
    )
    ec96 = ec["L96_T120"]
    min_t_dse = min(ec96[rid]["dS_echo_mean"] for rid in t_rules)
    max_c_dse = max(ec96[rid]["dS_echo_mean"] for rid in c_rules)
    min_t_fout = min(ec96[rid]["f_out_mean"] for rid in t_rules)
    max_c_fout = max(ec96[rid]["f_out_mean"] for rid in c_rules)
    g10 = bool(min_t_dse >= 5.0 * max(max_c_dse, 1e-12) and min_t_fout >= 3.0 * max(max_c_fout, 1e-12))
    h069c_pass = bool(g8 and g9 and g10)

    elapsed = round(time.perf_counter() - t0, 2)
    summary = {
        "experiment": "EXP-020c",
        "elapsed_seconds": elapsed,
        "rules": [r["rule_id"] for r in rules],
        "thermalization_rules": t_rules,
        "line_conserving_controls": c_rules,
        "disk_suite": sum_disk,
        "otoc_192": sum_otoc,
        "line_breaking_separation_L96_T120": {
            "min_T_dS_echo": min_t_dse,
            "max_C_dS_echo": max_c_dse,
            "dS_echo_ratio_minT_over_maxC": float(min_t_dse / max(max_c_dse, 1e-12)),
            "min_T_f_out": min_t_fout,
            "max_C_f_out": max_c_fout,
            "f_out_ratio_minT_over_maxC": float(min_t_fout / max(max_c_fout, 1e-12)),
            "auroc_binary_separation": 1.0 if (min_t_dse > max_c_dse and min_t_fout > max_c_fout) else 0.0,
        },
        "gates": {
            "H069a_g1_exact_reversibility": g1,
            "H069a_g2_strict_light_cone": g2,
            "H069a_g3_exact_L_line_momentum_dichotomy": g3,
            "H069a_g4_post_relaxation_t_symmetric_thermalization": g4,
            "H069a_pass": h069a_pass,
            "H069b_g5_free_shift_zero_chaos": g5,
            "H069b_g6_asymptotic_2d_ballistic_cones": g6,
            "H069b_g7_r2d_multiplier_replicated": g7,
            "H069b_pass": h069b_pass,
            "H069c_g8_free_shift_exact_zero_echo": g8,
            "H069c_g9_thermalizers_dominate_line_conserving_gas": g9,
            "H069c_g10_line_breaking_predicts_echo_separation": g10,
            "H069c_pass": h069c_pass,
        },
    }

    df_therm.to_csv(OUT_DIR / "disk_thermalization_trials.csv", index=False)
    df_echo.to_csv(OUT_DIR / "disk_echo_trials.csv", index=False)
    df_trace.to_csv(OUT_DIR / "disk_entropy_traces.csv", index=False)
    df_otoc_tr.to_csv(OUT_DIR / "otoc_192_trials.csv", index=False)
    df_otoc_cu.to_csv(OUT_DIR / "otoc_192_curves.csv", index=False)
    save_json(OUT_DIR / "summary.json", summary)
    save_json(OUT_DIR / "provenance.json", collect_provenance({"experiment": "EXP-020c", "seed_root": [20203, 44]}))

    print(f"\n[EXP-020c] Completed in {elapsed:.2f}s.")
    for r in rules:
        rid = r["rule_id"]
        x = th96[rid]
        e = ec96[rid]
        print(
            f"  {rid:16s}: max|dP|={x['max_abs_line_mom_err_all']:3d} L1_L={x['l1_L_line_mom_err_mean']:5.2f} vac={x['vacuous_parity_max_all']} | "
            f"dS_min[L,2L]+={x['dS_min_fwd_L_2L_mean']:+.4f} -={x['dS_min_bwd_L_2L_mean']:+.4f} (imb={x['t_symmetry_imbalance_L_2L']:.4f}) | "
            f"Echo(T=120): H={e['echo_hamming_mean']:.4f} dS_e={e['dS_echo_mean']:+.4f} f_out={e['f_out_mean']:.4f}"
        )
    print("\n--- Gates ---")
    print(json.dumps(summary["gates"], indent=2))


if __name__ == "__main__":
    main()
