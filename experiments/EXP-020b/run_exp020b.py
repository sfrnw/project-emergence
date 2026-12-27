"""EXP-020b (H068a / H068b / H068c): Non-Cartesian Disk Thermalization, 2L Diagonal Line-Momentum
Conservation vs Macroscopic Loschmidt Irreversibility, and L=192 Asymptotic Butterfly Cones.

Pre-registered at commit cbe6a91 (experiments/EXP-020b/SPECIFICATION.md).
Fresh disjoint seed stream: np.random.SeedSequence([20202, 43]).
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

_spec20 = importlib.util.spec_from_file_location("exp020_mod", ROOT / "experiments" / "EXP-020" / "run_exp020.py")
assert _spec20 is not None and _spec20.loader is not None
exp20 = importlib.util.module_from_spec(_spec20)
_spec20.loader.exec_module(exp20)

OUT_DIR = ROOT / "results" / "EXP-020b"


# ---------------------------------------------------------------------------
# 1. Exact 2L Diagonal Line Momenta & Non-Cartesian Circular Disk Initializer
# ---------------------------------------------------------------------------

def diagonal_line_momenta(grid: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute the exact 2L directed diagonal line momenta P_-(u) and P_+(u) at an even tick.

    Main diagonal u = (r - c) mod L: +(0,0) sites minus (1,1) sites.
    Anti-diagonal u = (r + c) mod L: +(0,1) sites minus (1,0) sites.
    Exact invariant of margolus_gas and free_shift_null (Theorem 1).
    """
    L = grid.shape[0]
    p_minus = np.zeros(L, dtype=np.int64)
    p_plus = np.zeros(L, dtype=np.int64)
    rr, cc = np.indices((L, L))
    g = grid.astype(np.int64)

    # Channel (0,0) -> +1 on (r - c) mod L; Channel (1,1) -> -1 on (r - c) mod L
    u_m = (rr - cc) % L
    s_m = np.where((rr % 2 == 0) & (cc % 2 == 0), g, 0) - np.where((rr % 2 == 1) & (cc % 2 == 1), g, 0)
    np.add.at(p_minus, u_m.ravel(), s_m.ravel())

    # Channel (0,1) -> +1 on (r + c) mod L; Channel (1,0) -> -1 on (r + c) mod L
    u_p = (rr + cc) % L
    s_p = np.where((rr % 2 == 0) & (cc % 2 == 1), g, 0) - np.where((rr % 2 == 1) & (cc % 2 == 0), g, 0)
    np.add.at(p_plus, u_p.ravel(), s_p.ravel())

    return p_minus, p_plus


def line_momentum_l1_error(g0: np.ndarray, g_even: np.ndarray) -> tuple[int, float]:
    """Return (max_abs_diff, mean_l1_per_line) across all 2L diagonal lines."""
    pm0, pp0 = diagonal_line_momenta(g0)
    pm1, pp1 = diagonal_line_momenta(g_even)
    dm = np.abs(pm1 - pm0)
    dp = np.abs(pp1 - pp0)
    max_d = int(max(dm.max(), dp.max()))
    l1_mean = float((dm.sum() + dp.sum()) / (2.0 * g0.shape[0]))
    return max_d, l1_mean


def make_disk_mask(L: int, radius: float) -> np.ndarray:
    rr, cc = np.indices((L, L))
    center = L / 2.0 - 0.5
    return ((rr - center) ** 2 + (cc - center) ** 2) <= (radius ** 2)


def make_disk_and_eq(L: int, radius: float, rng: np.random.Generator, patch_density: float = 0.80) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mask = make_disk_mask(L, radius)
    n_mask = int(mask.sum())
    n_particles = int(round(patch_density * n_mask))

    g_disk = np.zeros((L, L), dtype=np.uint8)
    fp = np.zeros(n_mask, dtype=np.uint8)
    fp[:n_particles] = 1
    rng.shuffle(fp)
    g_disk[mask] = fp

    fe = np.zeros(L * L, dtype=np.uint8)
    fe[:n_particles] = 1
    rng.shuffle(fe)
    g_eq = fe.reshape(L, L)
    return g_disk, g_eq, mask


# ---------------------------------------------------------------------------
# 2. Part A & C: Non-Cartesian Disk [0, 2L] Thermalization, Line Momenta & Multi-Horizon Echo
# ---------------------------------------------------------------------------

def run_disk_suite(rules: list[dict[str, Any]], ss_a: np.random.SeedSequence) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Any]]:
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
        late_mask = even_ts >= (L // 2)

        for r_idx, rule in enumerate(rules):
            rid = rule["rule_id"]
            fwd_lut = rule["fwd_lut"]
            inv_lut = rule["inv_lut"]
            seed_streams = rule_streams[r_idx].spawn(n_seeds)

            fwd_ds_mat = np.empty((n_seeds, len(even_ts)), dtype=np.float64)
            bwd_ds_mat = np.empty((n_seeds, len(even_ts)), dtype=np.float64)

            for s_idx, s in enumerate(seed_streams):
                rng = np.random.default_rng(s)
                g0, g_eq, mask = make_disk_and_eq(L, radius, rng, patch_density=0.80)
                n_init_live = int(g0.sum())
                s0 = exp20.boltzmann_coarse_entropy_b4(g0)
                s_eq0 = exp20.boltzmann_coarse_entropy_b4(g_eq)

                # Full [0, 2L] forward and backward trajectories
                fwd_traj = exp20.evolve_lut_traj(g0, fwd_lut, T_2L, 0, False)
                bwd_traj = exp20.evolve_lut_traj(g0, inv_lut, T_2L, -1, True)
                g_ret_from_bwd = exp20.evolve_lut_final(bwd_traj[T_2L], fwd_lut, T_2L, -T_2L, False)
                err_bwd_fwd = int(np.sum(g_ret_from_bwd != g0))

                g_eq_end = exp20.evolve_lut_final(g_eq, fwd_lut, T_2L, 0, False)
                dS_eq = exp20.boltzmann_coarse_entropy_b4(g_eq_end) - s_eq0

                # Exact 2L diagonal line-momentum error at t = 2L (even!)
                max_dp, l1_dp = line_momentum_l1_error(g0, fwd_traj[T_2L])

                for ti, t in enumerate(even_ts):
                    fwd_ds_mat[s_idx, ti] = exp20.boltzmann_coarse_entropy_b4(fwd_traj[t]) - s0
                    bwd_ds_mat[s_idx, ti] = exp20.boltzmann_coarse_entropy_b4(bwd_traj[t]) - s0

                therm_rows.append({
                    "rule_id": rid,
                    "L": L,
                    "seed_idx": s_idx,
                    "err_bwd_fwd_2L": err_bwd_fwd,
                    "max_abs_line_mom_err": max_dp,
                    "l1_line_mom_err": l1_dp,
                    "dS_min_fwd_late": float(fwd_ds_mat[s_idx, late_mask].min()),
                    "dS_min_bwd_late": float(bwd_ds_mat[s_idx, late_mask].min()),
                    "dS_mean_fwd_late": float(fwd_ds_mat[s_idx, late_mask].mean()),
                    "dS_mean_bwd_late": float(bwd_ds_mat[s_idx, late_mask].mean()),
                    "dS_eq_2L": float(dS_eq),
                })

                # Multi-horizon 1-bit Loschmidt echo at T in {5L/4, 3L/2}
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

    boot_rng = np.random.default_rng(np.random.SeedSequence([20202, 43, 101]))
    summary: dict[str, Any] = {"thermalization": {}, "echo": {}}

    for L, grp_L in df_therm.groupby("L"):
        lkey = f"L{int(L)}"
        summary["thermalization"][lkey] = {}
        for rid, grp in grp_L.groupby("rule_id"):
            m_min_f = exp20.bootstrap_mean_ci(grp["dS_min_fwd_late"].to_numpy(), boot_rng)
            m_min_b = exp20.bootstrap_mean_ci(grp["dS_min_bwd_late"].to_numpy(), boot_rng)
            m_avg_f = exp20.bootstrap_mean_ci(grp["dS_mean_fwd_late"].to_numpy(), boot_rng)
            m_avg_b = exp20.bootstrap_mean_ci(grp["dS_mean_bwd_late"].to_numpy(), boot_rng)
            m_eq = exp20.bootstrap_mean_ci(grp["dS_eq_2L"].to_numpy(), boot_rng)
            m_l1 = exp20.bootstrap_mean_ci(grp["l1_line_mom_err"].to_numpy(), boot_rng)
            denom = max(abs(m_avg_f[0]), abs(m_avg_b[0]), 1e-12)
            summary["thermalization"][lkey][str(rid)] = {
                "n_seeds": int(len(grp)),
                "total_err_bwd_fwd_2L": int(grp["err_bwd_fwd_2L"].sum()),
                "max_abs_line_mom_err_all": int(grp["max_abs_line_mom_err"].max()),
                "min_l1_line_mom_err_all": float(grp["l1_line_mom_err"].min()),
                "l1_line_mom_err_mean": m_l1[0], "l1_line_mom_err_ci95": [m_l1[1], m_l1[2]],
                "dS_min_fwd_late_mean": m_min_f[0], "dS_min_fwd_late_ci95": [m_min_f[1], m_min_f[2]],
                "dS_min_bwd_late_mean": m_min_b[0], "dS_min_bwd_late_ci95": [m_min_b[1], m_min_b[2]],
                "dS_mean_fwd_late_mean": m_avg_f[0],
                "dS_mean_bwd_late_mean": m_avg_b[0],
                "t_symmetry_imbalance_late": float(abs(m_avg_f[0] - m_avg_b[0]) / denom),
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


# ---------------------------------------------------------------------------
# 3. Part B: L = 192, T = 80 Asymptotic Wrap-Free Classical OTOC
# ---------------------------------------------------------------------------

def run_otoc_192(rules: list[dict[str, Any]], ss_b: np.random.SeedSequence) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    L = 192
    T_max = 80
    n_seeds = 12
    densities = [(0.50, 0.10), (0.20, 0.05)]
    dist_map, shell_counts = exp20.precompute_chebyshev_shells(L, L // 2, L // 2)

    trial_rows: list[dict[str, Any]] = []
    curve_rows: list[dict[str, Any]] = []
    summary: dict[str, Any] = {}
    boot_rng = np.random.default_rng(np.random.SeedSequence([20202, 43, 202]))

    dens_streams = ss_b.spawn(len(densities))
    for d_idx, (p_dens, theta) in enumerate(densities):
        pkey = f"p{int(round(100 * p_dens)):02d}"
        summary[pkey] = {"L": L, "T": T_max, "density": p_dens, "theta": theta, "rules": {}}
        rule_streams = dens_streams[d_idx].spawn(len(rules))

        for r_idx, rule in enumerate(rules):
            rid = rule["rule_id"]
            fwd_lut = rule["fwd_lut"]
            seed_streams = rule_streams[r_idx].spawn(n_seeds)

            all_rmax = np.empty((n_seeds, T_max + 1), dtype=np.int32)
            all_mass = np.empty((n_seeds, T_max + 1), dtype=np.int32)
            all_rad_D = np.empty((n_seeds, T_max + 1, shell_counts.shape[0]), dtype=np.float64)

            for s_idx, s in enumerate(seed_streams):
                rng = np.random.default_rng(s)
                g0 = (rng.random((L, L)) < p_dens).astype(np.uint8)
                g0_pert = g0.copy()
                g0_pert[L // 2, L // 2] ^= np.uint8(1)
                rmax, mass, rad_D = exp20._decorrelator_profile_numba(g0, g0_pert, fwd_lut, T_max, dist_map, shell_counts)
                all_rmax[s_idx] = rmax
                all_mass[s_idx] = mass
                all_rad_D[s_idx] = rad_D

                lc_viol = int(np.sum(rmax > np.arange(T_max + 1, dtype=np.int32)))
                trial_rows.append({
                    "rule_id": rid,
                    "density": p_dens,
                    "seed_idx": s_idx,
                    "lc_violations": lc_viol,
                    "r_max_t80": int(rmax[T_max]),
                    "mass_t80": int(mass[T_max]),
                    "mass_min_all": int(mass.min()),
                    "mass_max_all": int(mass.max()),
                })

            mean_D = all_rad_D.mean(axis=0)
            mean_mass = all_mass.mean(axis=0)
            mean_rmax = all_rmax.mean(axis=0)

            # Check R_theta(t) <= R_max(t) <= t at EVERY tick 0..80
            all_fronts = np.zeros(T_max + 1, dtype=np.float64)
            front_lc_viol = 0
            for t in range(T_max + 1):
                idx = np.nonzero(mean_D[t] >= theta)[0]
                f_t = float(idx[-1]) if idx.size > 0 else 0.0
                all_fronts[t] = f_t
                if f_t > float(all_rmax[:, t].max()) or f_t > float(t):
                    front_lc_viol += 1

            # Asymptotic butterfly velocity on late window [40, 80]
            v_b_late, r2_vb_late, _ = exp20.compute_v_b_from_radial_D(mean_D, theta, 40, T_max)
            boot_vbs = np.empty(2000, dtype=np.float64)
            for bi in range(2000):
                b_idx = boot_rng.integers(0, n_seeds, size=n_seeds)
                b_D = all_rad_D[b_idx].mean(axis=0)
                boot_vbs[bi], _, _ = exp20.compute_v_b_from_radial_D(b_D, theta, 40, T_max)
            vb_lo, vb_hi = np.percentile(boot_vbs, [2.5, 97.5])

            # Delayed-onset 2D ballistic cone linearity: sqrt(M(t)) = s * (t - t0) on [20, 80]
            ts_20 = np.arange(20, T_max + 1, dtype=np.float64)
            sqrt_m_20 = np.sqrt(np.maximum(mean_mass[20 : T_max + 1], 0.0))
            s_cone, b_cone, r2_sqrt = exp20.ols_slope_r2(ts_20, sqrt_m_20)
            t0_onset = float(-b_cone / s_cone) if abs(s_cone) > 1e-12 else 0.0

            # Asymptotic log-log mass exponent alpha on [40, 80]
            ts_40 = np.arange(40, T_max + 1, dtype=np.float64)
            alpha_40, _, r2_alpha_40 = exp20.ols_slope_r2(np.log(ts_40), np.log(np.maximum(mean_mass[40 : T_max + 1], 1e-12)))

            m80_mean, m80_lo, m80_hi = exp20.bootstrap_mean_ci(all_mass[:, T_max], boot_rng)
            total_lc_viol = int(np.sum(all_rmax > np.arange(T_max + 1, dtype=np.int32)[None, :])) + front_lc_viol

            summary[pkey]["rules"][rid] = {
                "n_seeds": n_seeds,
                "total_lc_violations": total_lc_viol,
                "v_B_40_80": float(v_b_late),
                "v_B_40_80_ci95": [float(vb_lo), float(vb_hi)],
                "v_B_40_80_r2": float(r2_vb_late),
                "sqrt_m_slope_20_80": float(s_cone),
                "sqrt_m_t0_onset": t0_onset,
                "sqrt_m_r2_20_80": float(r2_sqrt),
                "mass_alpha_40_80": float(alpha_40),
                "mass_alpha_40_80_r2": float(r2_alpha_40),
                "mass_t80_mean": m80_mean,
                "mass_t80_ci95": [m80_lo, m80_hi],
                "mass_identically_1_all": bool(np.all(all_mass == 1)),
            }

            for t in range(T_max + 1):
                curve_rows.append({
                    "rule_id": rid,
                    "density": p_dens,
                    "t": t,
                    "mean_r_max": float(mean_rmax[t]),
                    "front_r_theta": float(all_fronts[t]),
                    "mean_mass": float(mean_mass[t]),
                })

    return pd.DataFrame(trial_rows), pd.DataFrame(curve_rows), summary


# ---------------------------------------------------------------------------
# 4. Part D: Real-Data Circular Disk Echo Animation Recording
# ---------------------------------------------------------------------------

def record_disk_echo_animation(rules: list[dict[str, Any]]) -> dict[str, Any]:
    L = 64
    T = 60
    radius = 18.0
    keep_rules = ["critters", "c4comp_1_1_0_3", "margolus_gas", "free_shift_null"]
    by_id = {r["rule_id"]: r for r in rules}
    rng = np.random.default_rng(np.random.SeedSequence([20202, 43, 303]))
    g0, _, mask = make_disk_and_eq(L, radius, rng, patch_density=0.80)

    out_rules: dict[str, Any] = {}
    for rid in keep_rules:
        rule = by_id[rid]
        fwd_traj = exp20.evolve_lut_traj(g0, rule["fwd_lut"], T, 0, False)
        rev_exact_traj = exp20.evolve_lut_traj(fwd_traj[T], rule["inv_lut"], T, T - 1, True)
        assert np.array_equal(rev_exact_traj[T], g0)

        g_pert_mid = fwd_traj[T].copy()
        g_pert_mid[L // 2, L // 2] ^= np.uint8(1)
        rev_pert_traj = exp20.evolve_lut_traj(g_pert_mid, rule["inv_lut"], T, T - 1, True)

        frames = []
        for idx_t in range(0, T + 1, 2):
            st = fwd_traj[idx_t]
            ys, xs = np.nonzero(st)
            frames.append({
                "t_display": idx_t,
                "phase": "forward",
                "S_B4": round(exp20.boltzmann_coarse_entropy_b4(st), 4),
                "damage_bits": 0,
                "live": [int(y * L + x) for y, x in zip(ys.tolist(), xs.tolist())],
                "diff": [],
            })
        for k in range(2, T + 1, 2):
            st = rev_pert_traj[k]
            ex = rev_exact_traj[k]
            ys, xs = np.nonzero(st)
            dy, dx = np.nonzero(st != ex)
            frames.append({
                "t_display": T + k,
                "phase": "echo_rewind",
                "S_B4": round(exp20.boltzmann_coarse_entropy_b4(st), 4),
                "damage_bits": int(dy.size),
                "live": [int(y * L + x) for y, x in zip(ys.tolist(), xs.tolist())],
                "diff": [int(y * L + x) for y, x in zip(dy.tolist(), dx.tolist())],
            })
        out_rules[rid] = {
            "rule_id": rid,
            "description": rule["description"],
            "final_echo_hamming": round(float(np.mean(rev_pert_traj[T] != g0)), 5),
            "final_f_out": round(float(rev_pert_traj[T][~mask].sum() / g0.sum()), 5),
            "frames": frames,
        }
    return {"L": L, "radius": radius, "T_fwd": T, "flip_site": [L // 2, L // 2], "rules": out_rules}


# ---------------------------------------------------------------------------
# 5. Main Entry Point & Pre-Registered 10-Gate Evaluation
# ---------------------------------------------------------------------------

def main() -> None:
    full_speed()
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rules = exp20.build_five_reversible_rules()
    t_rules = ["critters", "c4comp_1_1_0_3", "c4comp_1_0_0_3"]
    c_rules = ["margolus_gas", "free_shift_null"]

    ss = np.random.SeedSequence([20202, 43])
    ss_a, ss_b = ss.spawn(2)

    print("[EXP-020b] Running Non-Cartesian Disk [0, 2L] Thermalization, 2L Line Momenta & Multi-Horizon Echo...")
    df_therm, df_echo, df_trace, sum_disk = run_disk_suite(rules, ss_a)

    print("[EXP-020b] Running L=192, T=80 Asymptotic Wrap-Free Classical OTOC (p=0.50 & 0.20, 12 seeds)...")
    df_otoc_tr, df_otoc_cu, sum_otoc = run_otoc_192(rules, ss_b)

    print("[EXP-020b] Recording Real-Data Circular Disk Echo Animation (L=64, T=60)...")
    anim = record_disk_echo_animation(rules)

    # Evaluate Pre-Registered Gates H068a, H068b, H068c
    th = sum_disk["thermalization"]
    ec = sum_disk["echo"]
    all_cells = ("L64_T80", "L64_T96", "L96_T120", "L96_T144")

    g1 = (
        all(th[lk][r["rule_id"]]["total_err_bwd_fwd_2L"] == 0 for lk in ("L64", "L96") for r in rules)
        and all(ec[ck][r["rule_id"]]["total_err_fwd_bwd"] == 0 for ck in all_cells for r in rules)
    )
    g2 = all(sum_otoc[pk]["rules"][r["rule_id"]]["total_lc_violations"] == 0 for pk in ("p50", "p20") for r in rules)
    g3 = (
        all(th[lk][rid]["max_abs_line_mom_err_all"] == 0 for lk in ("L64", "L96") for rid in c_rules)
        and all(
            th[lk][rid]["l1_line_mom_err_mean"] >= 0.80 and th[lk][rid]["min_l1_line_mom_err_all"] > 0.0
            for lk in ("L64", "L96")
            for rid in t_rules
        )
    )
    th96 = th["L96"]
    g4 = (
        all(
            th96[rid]["dS_min_fwd_late_mean"] >= 0.20
            and th96[rid]["dS_min_bwd_late_mean"] >= 0.20
            and abs(th96[rid]["dS_eq_2L_mean"]) <= 0.015
            and th96[rid]["t_symmetry_imbalance_late"] <= 0.05
            for rid in t_rules
        )
        and th96["free_shift_null"]["dS_min_fwd_late_mean"] == 0.0
        and th96["margolus_gas"]["dS_min_fwd_late_mean"] < 0.15
    )
    h068a_pass = bool(g1 and g2 and g3 and g4)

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
    h068b_pass = bool(g5 and g6 and g7)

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
    g10 = bool(
        min_t_dse >= 5.0 * max(max_c_dse, 1e-12)
        and min_t_fout >= 3.0 * max(max_c_fout, 1e-12)
    )
    h068c_pass = bool(g8 and g9 and g10)

    elapsed = round(time.perf_counter() - t0, 2)
    summary = {
        "experiment": "EXP-020b",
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
            "H068a_g1_exact_reversibility": g1,
            "H068a_g2_strict_light_cone": g2,
            "H068a_g3_line_momentum_dichotomy": g3,
            "H068a_g4_non_reviving_t_symmetric_thermalization": g4,
            "H068a_pass": h068a_pass,
            "H068b_g5_free_shift_zero_chaos": g5,
            "H068b_g6_asymptotic_2d_ballistic_cones": g6,
            "H068b_g7_r2d_multiplier_replicated": g7,
            "H068b_pass": h068b_pass,
            "H068c_g8_free_shift_exact_zero_echo": g8,
            "H068c_g9_thermalizers_dominate_line_conserving_gas": g9,
            "H068c_g10_line_breaking_predicts_echo_separation": g10,
            "H068c_pass": h068c_pass,
        },
    }

    df_therm.to_csv(OUT_DIR / "disk_thermalization_trials.csv", index=False)
    df_echo.to_csv(OUT_DIR / "disk_echo_trials.csv", index=False)
    df_trace.to_csv(OUT_DIR / "disk_entropy_traces.csv", index=False)
    df_otoc_tr.to_csv(OUT_DIR / "otoc_192_trials.csv", index=False)
    df_otoc_cu.to_csv(OUT_DIR / "otoc_192_curves.csv", index=False)
    (OUT_DIR / "disk_echo_animation_data.json").write_text(json.dumps(anim, separators=(",", ":")), encoding="utf-8")
    save_json(OUT_DIR / "summary.json", summary)
    save_json(OUT_DIR / "provenance.json", collect_provenance({"experiment": "EXP-020b", "seed_root": [20202, 43]}))

    print(f"\n[EXP-020b] Completed in {elapsed:.2f}s.")
    print("\n--- Disk Thermalization & 2L Line Momenta (L=96, [0, 192]) ---")
    for r in rules:
        rid = r["rule_id"]
        x = th96[rid]
        e = ec96[rid]
        print(
            f"  {rid:16s}: max|dP|={x['max_abs_line_mom_err_all']:3d} L1_dP={x['l1_line_mom_err_mean']:5.2f} | "
            f"dS_min+={x['dS_min_fwd_late_mean']:+.4f} dS_min-={x['dS_min_bwd_late_mean']:+.4f} "
            f"(imb={x['t_symmetry_imbalance_late']:.4f}) | "
            f"Echo(T=120): H={e['echo_hamming_mean']:.4f} dS_e={e['dS_echo_mean']:+.4f} f_out={e['f_out_mean']:.4f}"
        )
    print("\n--- L=192 Asymptotic OTOC (T=80) ---")
    for pk in ("p50", "p20"):
        print(f"  Density {pk}:")
        for r in rules:
            rid = r["rule_id"]
            x = sum_otoc[pk]["rules"][rid]
            print(
                f"    {rid:16s}: v_B[40,80]={x['v_B_40_80']:.4f} [{x['v_B_40_80_ci95'][0]:.3f},{x['v_B_40_80_ci95'][1]:.3f}] "
                f"(R2={x['v_B_40_80_r2']:.4f}), sqrtM_R2={x['sqrt_m_r2_20_80']:.5f} (t0={x['sqrt_m_t0_onset']:.2f}), "
                f"alpha40={x['mass_alpha_40_80']:.3f}, M(80)={x['mass_t80_mean']:.1f}, lc_viol={x['total_lc_violations']}"
            )
    print("\n--- Gates ---")
    print(json.dumps(summary["gates"], indent=2))


if __name__ == "__main__":
    main()
