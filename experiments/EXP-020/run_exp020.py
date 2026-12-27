"""EXP-020 (H067a / H067b / H067c): Multi-Class Reversible Light Cones, Classical OTOC
Butterfly Velocity (v_B <= c), T-Symmetric Droplet Entropy Growth & Loschmidt-Echo Irreversibility.

Pre-registered at commit c4e0816 (experiments/EXP-020/SPECIFICATION.md).
Fresh disjoint seed stream: np.random.SeedSequence([2020, 42]).
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from numba import njit
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.compute import full_speed
from emergence.provenance import collect_provenance, save_json

OUT_DIR = ROOT / "results" / "EXP-020"


# ---------------------------------------------------------------------------
# 1. Exact 16-Entry Bijective 2x2 Margolus LUTs
# ---------------------------------------------------------------------------

def popcount4(c: int) -> int:
    return bin(c & 0xF).count("1")


def rot90_code(c: int) -> int:
    """Clockwise 90-deg rotation of 2x2 block code (a<<3)|(b<<2)|(d<<1)|e."""
    a = (c >> 3) & 1
    b = (c >> 2) & 1
    d = (c >> 1) & 1
    e = c & 1
    return (d << 3) | (a << 2) | (e << 1) | b


def rot90_pow(c: int, k: int) -> int:
    out = c & 0xF
    for _ in range(k % 4):
        out = rot90_code(out)
    return out


def build_c4_comp_lut(r1: int, r2d: int, r2e: int, r3: int) -> np.ndarray:
    lut = np.empty(16, dtype=np.uint8)
    for c in range(16):
        k = popcount4(c)
        if k == 0:
            lut[c] = 15
        elif k == 4:
            lut[c] = 0
        elif k == 1:
            lut[c] = rot90_pow(15 ^ c, r1)
        elif k == 3:
            lut[c] = rot90_pow(15 ^ c, r3)
        else:
            lut[c] = rot90_pow(c, r2d if c in (6, 9) else r2e)
    return lut


def build_margolus_gas_lut() -> np.ndarray:
    lut = np.empty(16, dtype=np.uint8)
    for c in range(16):
        k = popcount4(c)
        if k in (0, 4):
            lut[c] = c
        elif k in (1, 3):
            lut[c] = rot90_pow(c, 2)
        else:
            lut[c] = rot90_pow(c, 1 if c in (6, 9) else 2)
    return lut


def build_free_shift_null_lut() -> np.ndarray:
    return np.array([rot90_pow(c, 2) for c in range(16)], dtype=np.uint8)


def invert_lut(lut: np.ndarray) -> np.ndarray:
    if len(set(int(x) for x in lut)) != 16:
        raise ValueError("LUT is not a bijection on {0..15}")
    inv = np.empty(16, dtype=np.uint8)
    for c in range(16):
        inv[int(lut[c])] = c
    for c in range(16):
        if int(inv[int(lut[c])]) != c or int(lut[int(inv[c])]) != c:
            raise ValueError("LUT inverse check failed")
    return inv


def build_five_reversible_rules() -> list[dict[str, Any]]:
    specs = [
        ("critters", build_c4_comp_lut(0, 0, 0, 2), True, "closed_1cell_chaotic"),
        ("c4comp_1_1_0_3", build_c4_comp_lut(1, 1, 0, 3), True, "open_1cell_r2d1_scatter"),
        ("c4comp_1_0_0_3", build_c4_comp_lut(1, 0, 0, 3), True, "open_1cell_r2d0_transparent"),
        ("margolus_gas", build_margolus_gas_lut(), False, "elastic_gas_control"),
        ("free_shift_null", build_free_shift_null_lut(), False, "free_streaming_null"),
    ]
    out: list[dict[str, Any]] = []
    for rid, fwd, alt_vac, desc in specs:
        inv = invert_lut(fwd)
        out.append({
            "rule_id": rid,
            "fwd_lut": fwd,
            "inv_lut": inv,
            "alt_vacuum": alt_vac,
            "is_involution": bool(np.array_equal(fwd, inv)),
            "description": desc,
        })
    return out


# ---------------------------------------------------------------------------
# 2. Fast Numba-Compiled Exact Bijective Stepper & Observables
# ---------------------------------------------------------------------------

@njit
def _step_lut_numba(grid: np.ndarray, lut: np.ndarray, offset: int) -> np.ndarray:
    H, W = grid.shape
    out = np.empty((H, W), dtype=np.uint8)
    for r in range(0, H, 2):
        r0 = (r + offset) % H
        r1 = (r + 1 + offset) % H
        for c in range(0, W, 2):
            c0 = (c + offset) % W
            c1 = (c + 1 + offset) % W
            code = (grid[r0, c0] << 3) | (grid[r0, c1] << 2) | (grid[r1, c0] << 1) | grid[r1, c1]
            nv = lut[code]
            out[r0, c0] = (nv >> 3) & 1
            out[r0, c1] = (nv >> 2) & 1
            out[r1, c0] = (nv >> 1) & 1
            out[r1, c1] = nv & 1
    return out


@njit
def evolve_lut_final(grid: np.ndarray, lut: np.ndarray, n_steps: int, start_step: int, backward: bool) -> np.ndarray:
    curr = grid.copy()
    for k in range(n_steps):
        step_idx = (start_step - k) if backward else (start_step + k)
        curr = _step_lut_numba(curr, lut, step_idx & 1)
    return curr


@njit
def evolve_lut_traj(grid: np.ndarray, lut: np.ndarray, n_steps: int, start_step: int, backward: bool) -> np.ndarray:
    H, W = grid.shape
    traj = np.empty((n_steps + 1, H, W), dtype=np.uint8)
    curr = grid.copy()
    traj[0] = curr
    for k in range(n_steps):
        step_idx = (start_step - k) if backward else (start_step + k)
        curr = _step_lut_numba(curr, lut, step_idx & 1)
        traj[k + 1] = curr
    return traj


def _make_lgamma_b4_table() -> np.ndarray:
    b2 = 16
    tbl = np.empty(b2 + 1, dtype=np.float64)
    for c in range(b2 + 1):
        tbl[c] = (math.lgamma(b2 + 1) - math.lgamma(c + 1) - math.lgamma(b2 - c + 1)) / math.log(2.0)
    return tbl


_LOG2_COMB_16 = _make_lgamma_b4_table()


def boltzmann_coarse_entropy_b4(grid: np.ndarray) -> float:
    """Exact Boltzmann macrostate entropy S_B4 = (1/L^2) sum_c log2(C(16, n_c)) bits/site."""
    H, W = grid.shape
    blocks = grid.reshape(H // 4, 4, W // 4, 4)
    counts = blocks.sum(axis=(1, 3), dtype=np.int64)
    return float(_LOG2_COMB_16[counts].sum() / (H * W))


def make_droplet_and_eq(L: int, rng: np.random.Generator, patch_density: float = 0.80) -> tuple[np.ndarray, np.ndarray]:
    half = L // 2
    r0 = L // 4
    n_patch = half * half
    n_particles = int(round(patch_density * n_patch))

    g_drop = np.zeros((L, L), dtype=np.uint8)
    flat_p = np.zeros(n_patch, dtype=np.uint8)
    flat_p[:n_particles] = 1
    rng.shuffle(flat_p)
    g_drop[r0 : r0 + half, r0 : r0 + half] = flat_p.reshape(half, half)

    flat_eq = np.zeros(L * L, dtype=np.uint8)
    flat_eq[:n_particles] = 1
    rng.shuffle(flat_eq)
    g_eq = flat_eq.reshape(L, L)
    return g_drop, g_eq


def bootstrap_mean_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    mean = float(np.mean(arr))
    if len(arr) <= 1 or np.all(arr == arr[0]):
        return mean, mean, mean
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return mean, float(lo), float(hi)


def ols_slope_r2(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    xf = np.asarray(x, dtype=np.float64)
    yf = np.asarray(y, dtype=np.float64)
    xm = xf.mean()
    ym = yf.mean()
    dx = xf - xm
    dy = yf - ym
    denom = float(np.dot(dx, dx))
    if denom == 0.0:
        return 0.0, float(ym), 1.0
    slope = float(np.dot(dx, dy) / denom)
    intercept = float(ym - slope * xm)
    ss_tot = float(np.dot(dy, dy))
    resid = yf - (slope * xf + intercept)
    ss_res = float(np.dot(resid, resid))
    r2 = 1.0 if ss_tot == 0.0 else float(1.0 - ss_res / ss_tot)
    return slope, intercept, r2


# ---------------------------------------------------------------------------
# 3. Part A: Reversibility, T-Symmetric Entropy & Loschmidt Echo
# ---------------------------------------------------------------------------

def run_part_a(rules: list[dict[str, Any]], ss_a: np.random.SeedSequence) -> tuple[pd.DataFrame, dict[str, Any]]:
    configs = [(64, 80), (96, 120)]
    n_seeds = 16
    rows: list[dict[str, Any]] = []
    cfg_streams = ss_a.spawn(len(configs))

    for c_idx, (L, T_fwd) in enumerate(configs):
        rule_streams = cfg_streams[c_idx].spawn(len(rules))
        for r_idx, rule in enumerate(rules):
            rid = rule["rule_id"]
            fwd_lut = rule["fwd_lut"]
            inv_lut = rule["inv_lut"]
            seed_streams = rule_streams[r_idx].spawn(n_seeds)
            for s_idx, s in enumerate(seed_streams):
                rng = np.random.default_rng(s)
                g0, g_eq = make_droplet_and_eq(L, rng, patch_density=0.80)
                s0 = boltzmann_coarse_entropy_b4(g0)
                s_eq0 = boltzmann_coarse_entropy_b4(g_eq)

                # Forward T and exact rewind
                g_fwd = evolve_lut_final(g0, fwd_lut, T_fwd, 0, False)
                g_rev_exact = evolve_lut_final(g_fwd, inv_lut, T_fwd, T_fwd - 1, True)
                err_fwd_bwd = int(np.sum(g_rev_exact != g0))

                # Backward T from t=0 (steps -1, -2, ..., -T) and exact forward return
                g_bwd = evolve_lut_final(g0, inv_lut, T_fwd, -1, True)
                g_fwd_from_bwd = evolve_lut_final(g_bwd, fwd_lut, T_fwd, -T_fwd, False)
                err_bwd_fwd = int(np.sum(g_fwd_from_bwd != g0))

                # Particle-matched equilibrium control
                g_eq_fwd = evolve_lut_final(g_eq, fwd_lut, T_fwd, 0, False)

                # 1-bit Loschmidt perturbation at center (L//2, L//2) at t = T_fwd
                g_fwd_pert = g_fwd.copy()
                g_fwd_pert[L // 2, L // 2] ^= np.uint8(1)
                g_echo = evolve_lut_final(g_fwd_pert, inv_lut, T_fwd, T_fwd - 1, True)

                s_fwd = boltzmann_coarse_entropy_b4(g_fwd)
                s_bwd = boltzmann_coarse_entropy_b4(g_bwd)
                s_eq_fwd = boltzmann_coarse_entropy_b4(g_eq_fwd)
                s_rev_exact = boltzmann_coarse_entropy_b4(g_rev_exact)
                s_echo = boltzmann_coarse_entropy_b4(g_echo)

                echo_hamming = float(np.mean(g_echo != g0))
                echo_bits = int(np.sum(g_echo != g0))

                rows.append({
                    "rule_id": rid,
                    "L": L,
                    "T": T_fwd,
                    "seed_idx": s_idx,
                    "err_fwd_bwd": err_fwd_bwd,
                    "err_bwd_fwd": err_bwd_fwd,
                    "S_B4_t0": s0,
                    "S_B4_fwd": s_fwd,
                    "S_B4_bwd": s_bwd,
                    "dS_fwd": s_fwd - s0,
                    "dS_bwd": s_bwd - s0,
                    "dS_eq": s_eq_fwd - s_eq0,
                    "dS_exact_rewind": s_rev_exact - s0,
                    "S_B4_echo": s_echo,
                    "dS_echo": s_echo - s0,
                    "echo_bits": echo_bits,
                    "echo_hamming": echo_hamming,
                })

    df = pd.DataFrame(rows)
    boot_rng = np.random.default_rng(np.random.SeedSequence([2020, 42, 101]))
    summary: dict[str, Any] = {}
    for (L, T_fwd), grp_cfg in df.groupby(["L", "T"]):
        ckey = f"L{L}_T{T_fwd}"
        summary[ckey] = {}
        for rid, grp in grp_cfg.groupby("rule_id"):
            ds_f = bootstrap_mean_ci(grp["dS_fwd"].to_numpy(), boot_rng)
            ds_b = bootstrap_mean_ci(grp["dS_bwd"].to_numpy(), boot_rng)
            ds_e = bootstrap_mean_ci(grp["dS_eq"].to_numpy(), boot_rng)
            ds_ec = bootstrap_mean_ci(grp["dS_echo"].to_numpy(), boot_rng)
            h_ec = bootstrap_mean_ci(grp["echo_hamming"].to_numpy(), boot_rng)
            denom = max(abs(ds_f[0]), abs(ds_b[0]), 1e-12)
            t_sym_imb = abs(ds_f[0] - ds_b[0]) / denom
            summary[ckey][str(rid)] = {
                "n_seeds": int(len(grp)),
                "total_err_fwd_bwd": int(grp["err_fwd_bwd"].sum()),
                "total_err_bwd_fwd": int(grp["err_bwd_fwd"].sum()),
                "max_abs_dS_exact_rewind": float(np.max(np.abs(grp["dS_exact_rewind"].to_numpy()))),
                "dS_fwd_mean": ds_f[0], "dS_fwd_ci95": [ds_f[1], ds_f[2]],
                "dS_bwd_mean": ds_b[0], "dS_bwd_ci95": [ds_b[1], ds_b[2]],
                "t_symmetry_imbalance": float(t_sym_imb),
                "dS_eq_mean": ds_e[0], "dS_eq_ci95": [ds_e[1], ds_e[2]],
                "dS_echo_mean": ds_ec[0], "dS_echo_ci95": [ds_ec[1], ds_ec[2]],
                "echo_hamming_mean": h_ec[0], "echo_hamming_ci95": [h_ec[1], h_ec[2]],
                "echo_bits_min": int(grp["echo_bits"].min()),
                "echo_bits_max": int(grp["echo_bits"].max()),
            }
    return df, summary


# ---------------------------------------------------------------------------
# 4. Part B: Classical OTOC (Decorrelator) & Butterfly Velocity (L=128, T=48)
# ---------------------------------------------------------------------------

def precompute_chebyshev_shells(L: int, r0: int, c0: int) -> tuple[np.ndarray, np.ndarray]:
    rr = np.arange(L)
    cc = np.arange(L)
    dr = np.minimum(np.abs(rr - r0), L - np.abs(rr - r0))
    dc = np.minimum(np.abs(cc - c0), L - np.abs(cc - c0))
    dist = np.maximum(dr[:, None], dc[None, :]).astype(np.int32)
    counts = np.bincount(dist.ravel(), minlength=L // 2 + 1).astype(np.float64)
    return dist, counts


@njit
def _decorrelator_profile_numba(
    g0: np.ndarray,
    g0_pert: np.ndarray,
    fwd_lut: np.ndarray,
    T_max: int,
    dist_map: np.ndarray,
    shell_counts: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (r_max[T+1], mass[T+1], radial_D[T+1, R_max+1]) for one trial."""
    H, W = g0.shape
    n_shells = shell_counts.shape[0]
    r_max_arr = np.zeros(T_max + 1, dtype=np.int32)
    mass_arr = np.zeros(T_max + 1, dtype=np.int32)
    rad_D = np.zeros((T_max + 1, n_shells), dtype=np.float64)

    a = g0.copy()
    b = g0_pert.copy()
    for t in range(T_max + 1):
        rmax = 0
        m = 0
        for r in range(H):
            for c in range(W):
                if a[r, c] != b[r, c]:
                    d = dist_map[r, c]
                    m += 1
                    if d > rmax:
                        rmax = d
                    rad_D[t, d] += 1.0
        r_max_arr[t] = rmax
        mass_arr[t] = m
        for sh in range(n_shells):
            if shell_counts[sh] > 0.0:
                rad_D[t, sh] /= shell_counts[sh]
        if t < T_max:
            a = _step_lut_numba(a, fwd_lut, t & 1)
            b = _step_lut_numba(b, fwd_lut, t & 1)
    return r_max_arr, mass_arr, rad_D


def compute_v_b_from_radial_D(mean_D: np.ndarray, theta: float, t_lo: int = 12, t_hi: int = 48) -> tuple[float, float, np.ndarray]:
    ts = np.arange(t_lo, t_hi + 1, dtype=np.float64)
    fronts = np.zeros(len(ts), dtype=np.float64)
    for i, t in enumerate(range(t_lo, t_hi + 1)):
        idx = np.nonzero(mean_D[t] >= theta)[0]
        fronts[i] = float(idx[-1]) if idx.size > 0 else 0.0
    slope, _, r2 = ols_slope_r2(ts, fronts)
    return slope, r2, fronts


def run_part_b(rules: list[dict[str, Any]], ss_b: np.random.SeedSequence) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    L = 128
    T_max = 48
    n_seeds = 16
    densities = [(0.50, 0.10), (0.20, 0.05)]  # (p, theta)
    dist_map, shell_counts = precompute_chebyshev_shells(L, L // 2, L // 2)

    trial_rows: list[dict[str, Any]] = []
    curve_rows: list[dict[str, Any]] = []
    summary: dict[str, Any] = {}
    boot_rng = np.random.default_rng(np.random.SeedSequence([2020, 42, 202]))

    dens_streams = ss_b.spawn(len(densities))
    for d_idx, (p_dens, theta) in enumerate(densities):
        pkey = f"p{int(round(100 * p_dens)):02d}"
        summary[pkey] = {"density": p_dens, "theta": theta, "rules": {}}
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
                rmax, mass, rad_D = _decorrelator_profile_numba(g0, g0_pert, fwd_lut, T_max, dist_map, shell_counts)
                all_rmax[s_idx] = rmax
                all_mass[s_idx] = mass
                all_rad_D[s_idx] = rad_D

                lc_viol = int(np.sum(rmax > np.arange(T_max + 1, dtype=np.int32)))
                trial_rows.append({
                    "rule_id": rid,
                    "density": p_dens,
                    "seed_idx": s_idx,
                    "lc_violations": lc_viol,
                    "r_max_t48": int(rmax[T_max]),
                    "mass_t48": int(mass[T_max]),
                    "mass_min_all": int(mass.min()),
                    "mass_max_all": int(mass.max()),
                })

            mean_D = all_rad_D.mean(axis=0)
            mean_mass = all_mass.mean(axis=0)
            mean_rmax = all_rmax.mean(axis=0)

            v_b, r2_vb, fronts = compute_v_b_from_radial_D(mean_D, theta, 12, T_max)

            # Seed-level bootstrap 95% CI on v_B (resampling the 16 seed radial_D profiles!)
            boot_vbs = np.empty(2000, dtype=np.float64)
            for bi in range(2000):
                b_idx = boot_rng.integers(0, n_seeds, size=n_seeds)
                b_D = all_rad_D[b_idx].mean(axis=0)
                boot_vbs[bi], _, _ = compute_v_b_from_radial_D(b_D, theta, 12, T_max)
            vb_lo, vb_hi = np.percentile(boot_vbs, [2.5, 97.5])

            # Cone-growth mass exponent alpha on t in [12, 48]
            ts_win = np.arange(12, T_max + 1, dtype=np.float64)
            alpha, _, r2_alpha = ols_slope_r2(np.log(ts_win), np.log(np.maximum(mean_mass[12 : T_max + 1], 1e-12)))

            # Outer front speed v_front on mean R_max(t) over t in [12, 48]
            v_front, _, r2_front = ols_slope_r2(ts_win, mean_rmax[12 : T_max + 1])
            m48_mean, m48_lo, m48_hi = bootstrap_mean_ci(all_mass[:, T_max], boot_rng)
            total_lc_viol = int(np.sum(all_rmax > np.arange(T_max + 1, dtype=np.int32)[None, :]))

            summary[pkey]["rules"][rid] = {
                "n_seeds": n_seeds,
                "total_lc_violations": total_lc_viol,
                "v_B": float(v_b),
                "v_B_ci95": [float(vb_lo), float(vb_hi)],
                "v_B_r2": float(r2_vb),
                "v_front": float(v_front),
                "v_front_r2": float(r2_front),
                "mass_alpha": float(alpha),
                "mass_alpha_r2": float(r2_alpha),
                "mass_t48_mean": m48_mean,
                "mass_t48_ci95": [m48_lo, m48_hi],
                "mass_identically_1_all": bool(np.all(all_mass == 1)),
            }

            for t in range(0, T_max + 1):
                front_t = float(fronts[t - 12]) if t >= 12 else float(
                    np.nonzero(mean_D[t] >= theta)[0][-1] if np.any(mean_D[t] >= theta) else 0.0
                )
                curve_rows.append({
                    "rule_id": rid,
                    "density": p_dens,
                    "t": t,
                    "mean_r_max": float(mean_rmax[t]),
                    "front_r_theta": front_t,
                    "mean_mass": float(mean_mass[t]),
                })

    return pd.DataFrame(trial_rows), pd.DataFrame(curve_rows), summary


# ---------------------------------------------------------------------------
# 5. Part C: Real-Data Animation Recording (Show It Moving Rule)
# ---------------------------------------------------------------------------

def record_echo_animation(rules: list[dict[str, Any]]) -> dict[str, Any]:
    """Record exact seed=0 L=64 T=60 forward -> 1-bit flip -> 60 backward trajectories
    for 4 rules (critters, c4comp_1_1_0_3, margolus_gas, free_shift_null).
    Stores sparse coordinates of (a) foreground bits and (b) damage bits vs exact unperturbed trajectory.
    """
    L = 64
    T = 60
    keep_rules = ["critters", "c4comp_1_1_0_3", "margolus_gas", "free_shift_null"]
    by_id = {r["rule_id"]: r for r in rules}
    rng = np.random.default_rng(np.random.SeedSequence([2020, 42, 303]))
    g0, _ = make_droplet_and_eq(L, rng, patch_density=0.80)

    out_rules: dict[str, Any] = {}
    for rid in keep_rules:
        rule = by_id[rid]
        fwd_traj = evolve_lut_traj(g0, rule["fwd_lut"], T, 0, False)
        rev_exact_traj = evolve_lut_traj(fwd_traj[T], rule["inv_lut"], T, T - 1, True)
        assert np.array_equal(rev_exact_traj[T], g0), f"Animation exact rewind failed for {rid}"

        g_pert_mid = fwd_traj[T].copy()
        g_pert_mid[L // 2, L // 2] ^= np.uint8(1)
        rev_pert_traj = evolve_lut_traj(g_pert_mid, rule["inv_lut"], T, T - 1, True)

        # Sample every 2nd tick (even ticks -> consistent foreground vacuum=0!)
        frames = []
        for idx_t in range(0, T + 1, 2):
            state = fwd_traj[idx_t]
            ys, xs = np.nonzero(state)
            frames.append({
                "t_display": idx_t,
                "phase": "forward",
                "S_B4": round(boltzmann_coarse_entropy_b4(state), 4),
                "damage_bits": 0,
                "live": [int(y * L + x) for y, x in zip(ys.tolist(), xs.tolist())],
                "diff": [],
            })
        for k in range(2, T + 1, 2):
            state = rev_pert_traj[k]
            exact_s = rev_exact_traj[k]
            ys, xs = np.nonzero(state)
            dy, dx = np.nonzero(state != exact_s)
            frames.append({
                "t_display": T + k,
                "phase": "echo_rewind",
                "S_B4": round(boltzmann_coarse_entropy_b4(state), 4),
                "damage_bits": int(dy.size),
                "live": [int(y * L + x) for y, x in zip(ys.tolist(), xs.tolist())],
                "diff": [int(y * L + x) for y, x in zip(dy.tolist(), dx.tolist())],
            })
        out_rules[rid] = {
            "rule_id": rid,
            "description": rule["description"],
            "final_echo_hamming": round(float(np.mean(rev_pert_traj[T] != g0)), 5),
            "frames": frames,
        }
    return {"L": L, "T_fwd": T, "flip_site": [L // 2, L // 2], "rules": out_rules}


# ---------------------------------------------------------------------------
# 6. Main Entry Point & Pre-Registered Gate Evaluation
# ---------------------------------------------------------------------------

def main() -> None:
    full_speed()
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rules = build_five_reversible_rules()

    ss = np.random.SeedSequence([2020, 42])
    ss_a, ss_b = ss.spawn(2)

    print("[EXP-020] Running Part A: Reversibility, T-Symmetric Droplet Entropy & 1-Bit Loschmidt Echo (L=64,96; 16 seeds)...")
    df_a, sum_a = run_part_a(rules, ss_a)

    print("[EXP-020] Running Part B: Classical OTOC / Decorrelator Butterfly Velocity (L=128, T=48, p=0.50 & 0.20; 16 seeds)...")
    df_b_trials, df_b_curves, sum_b = run_part_b(rules, ss_b)

    print("[EXP-020] Recording Part C: Exact Real-Data Loschmidt Echo Animation (L=64, T=60)...")
    anim = record_echo_animation(rules)

    # Evaluate Pre-Registered Gates H067a, H067b, H067c
    g1 = all(
        sum_a[ck][r["rule_id"]]["total_err_fwd_bwd"] == 0 and sum_a[ck][r["rule_id"]]["total_err_bwd_fwd"] == 0
        for ck in ("L64_T80", "L96_T120")
        for r in rules
    )
    g2 = all(
        sum_b[pk]["rules"][r["rule_id"]]["total_lc_violations"] == 0
        for pk in ("p50", "p20")
        for r in rules
    )
    interacting = ["critters", "c4comp_1_1_0_3", "c4comp_1_0_0_3", "margolus_gas"]
    g3 = all(
        sum_a["L96_T120"][rid]["dS_fwd_mean"] >= 0.20
        and sum_a["L96_T120"][rid]["dS_bwd_mean"] >= 0.20
        and abs(sum_a["L96_T120"][rid]["dS_eq_mean"]) <= 0.015
        and sum_a["L96_T120"][rid]["t_symmetry_imbalance"] <= 0.05
        for rid in interacting
    )
    h067a_pass = bool(g1 and g2 and g3)

    g4 = (
        sum_b["p50"]["rules"]["free_shift_null"]["mass_identically_1_all"]
        and sum_b["p20"]["rules"]["free_shift_null"]["mass_identically_1_all"]
    )
    cr50 = sum_b["p50"]["rules"]["critters"]
    mg50 = sum_b["p50"]["rules"]["margolus_gas"]
    g5 = (
        0.25 <= cr50["v_B"] <= 1.00
        and cr50["v_B_r2"] >= 0.97
        and 1.75 <= cr50["mass_alpha"] <= 2.25
        and cr50["mass_t48_mean"] >= 5.0 * mg50["mass_t48_mean"]
        and cr50["mass_t48_ci95"][0] > mg50["mass_t48_ci95"][1]
    )
    r11_20 = sum_b["p20"]["rules"]["c4comp_1_1_0_3"]
    r10_20 = sum_b["p20"]["rules"]["c4comp_1_0_0_3"]
    g6 = (
        r11_20["v_B"] <= 1.00 and r10_20["v_B"] <= 1.00
        and r11_20["mass_t48_ci95"][0] > r10_20["mass_t48_ci95"][1]
        and r11_20["v_B_ci95"][0] > r10_20["v_B_ci95"][1]
    )
    h067b_pass = bool(g4 and g5 and g6)

    g7 = all(
        sum_a[ck]["free_shift_null"]["dS_fwd_mean"] >= 0.20
        and sum_a[ck]["free_shift_null"]["echo_bits_min"] == 1
        and sum_a[ck]["free_shift_null"]["echo_bits_max"] == 1
        and abs(sum_a[ck]["free_shift_null"]["dS_echo_mean"]) <= 0.002
        for ck in ("L64_T80", "L96_T120")
    )
    g8 = all(
        sum_a[ck]["critters"]["echo_hamming_mean"] >= 0.15
        and sum_a[ck]["critters"]["dS_echo_mean"] >= 0.15
        and sum_a[ck]["critters"]["echo_hamming_mean"] >= 3.0 * sum_a[ck]["margolus_gas"]["echo_hamming_mean"]
        and sum_a[ck]["critters"]["echo_hamming_ci95"][0] > sum_a[ck]["margolus_gas"]["echo_hamming_ci95"][1]
        and sum_a[ck]["critters"]["dS_echo_mean"] >= 3.0 * sum_a[ck]["margolus_gas"]["dS_echo_mean"]
        and sum_a[ck]["critters"]["dS_echo_ci95"][0] > sum_a[ck]["margolus_gas"]["dS_echo_ci95"][1]
        and all(sum_a[ck][r["rule_id"]]["max_abs_dS_exact_rewind"] == 0.0 for r in rules)
        for ck in ("L64_T80", "L96_T120")
    )

    rule_order = [r["rule_id"] for r in rules]
    m20_vec = [sum_b["p20"]["rules"][rid]["mass_t48_mean"] for rid in rule_order]
    he96_vec = [sum_a["L96_T120"][rid]["echo_hamming_mean"] for rid in rule_order]
    rho_s = float(spearmanr(m20_vec, he96_vec).statistic)
    g9 = bool(rho_s >= 0.80)
    h067c_pass = bool(g7 and g8 and g9)

    elapsed = round(time.perf_counter() - t0, 2)
    summary = {
        "experiment": "EXP-020",
        "elapsed_seconds": elapsed,
        "rules": [
            {
                "rule_id": r["rule_id"],
                "fwd_lut": [int(x) for x in r["fwd_lut"]],
                "inv_lut": [int(x) for x in r["inv_lut"]],
                "alt_vacuum": r["alt_vacuum"],
                "is_involution": r["is_involution"],
                "description": r["description"],
            }
            for r in rules
        ],
        "part_a_reversibility_and_echo": sum_a,
        "part_b_butterfly_otoc": sum_b,
        "cross_rule_spearman_m20_vs_echo96": rho_s,
        "gates": {
            "H067a_g1_exact_reversibility": g1,
            "H067a_g2_strict_light_cone": g2,
            "H067a_g3_t_symmetric_entropy_growth": g3,
            "H067a_pass": h067a_pass,
            "H067b_g4_free_shift_zero_chaos": g4,
            "H067b_g5_critters_ballistic_cone": g5,
            "H067b_g6_r2d_scattering_boosts_dilute_chaos": g6,
            "H067b_pass": h067b_pass,
            "H067c_g7_dispersion_vs_chaos": g7,
            "H067c_g8_chaotic_echo_gap_across_scales": g8,
            "H067c_g9_butterfly_echo_monotone_rank": g9,
            "H067c_pass": h067c_pass,
        },
    }

    df_a.to_csv(OUT_DIR / "part_a_echo_trials.csv", index=False)
    df_b_trials.to_csv(OUT_DIR / "part_b_otoc_trials.csv", index=False)
    df_b_curves.to_csv(OUT_DIR / "part_b_otoc_curves.csv", index=False)
    (OUT_DIR / "echo_animation_data.json").write_text(json.dumps(anim, separators=(",", ":")), encoding="utf-8")
    save_json(OUT_DIR / "summary.json", summary)
    save_json(OUT_DIR / "provenance.json", collect_provenance({"experiment": "EXP-020", "seed_root": [2020, 42]}))

    print(f"\n[EXP-020] Completed in {elapsed:.2f}s. Cross-rule Spearman(M_p20, H_echo96) = {rho_s:.4f}")
    print("\n--- Part A (L=96, T=120) ---")
    for rid in rule_order:
        x = sum_a["L96_T120"][rid]
        print(
            f"  {rid:16s}: dS+={x['dS_fwd_mean']:+.4f} dS-={x['dS_bwd_mean']:+.4f} "
            f"(imb={x['t_symmetry_imbalance']:.4f}) dS_eq={x['dS_eq_mean']:+.4f} | "
            f"H_echo={x['echo_hamming_mean']:.4f} dS_echo={x['dS_echo_mean']:+.4f}"
        )
    print("\n--- Part B (L=128, T=48) ---")
    for pk in ("p50", "p20"):
        print(f"  Density {pk}:")
        for rid in rule_order:
            x = sum_b[pk]["rules"][rid]
            print(
                f"    {rid:16s}: v_B={x['v_B']:.4f} [{x['v_B_ci95'][0]:.3f},{x['v_B_ci95'][1]:.3f}] "
                f"(R2={x['v_B_r2']:.4f}), alpha={x['mass_alpha']:.3f}, M(48)={x['mass_t48_mean']:.1f} "
                f"[{x['mass_t48_ci95'][0]:.1f},{x['mass_t48_ci95'][1]:.1f}], lc_viol={x['total_lc_violations']}"
            )
    print("\n--- Gates ---")
    print(json.dumps(summary["gates"], indent=2))


if __name__ == "__main__":
    main()
