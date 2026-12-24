"""Run EXP-006d (H044a & H044b): Pre-Registered Cross-Substrate 2D Ising Universality
& Hard-T_eff Finite-Size Scaling vs Mean-Field Curie-Weiss & Disordered Controls.

Pre-registered in experiments/EXP-006d/SPECIFICATION.md (commit 9f72efc).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np
from numba import njit
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json

OUT = ROOT / "results" / "EXP-006d"
BETA_C_2D = 0.5 * math.log(1.0 + math.sqrt(2.0))
U4_2D_ISING = 0.6106924
U4_MF_CW = 1.0 - (math.gamma(0.25) ** 4) / (24.0 * math.pi * math.pi)  # 0.270520...


# ---------------------------------------------------------------------------
# 1. Collision-Free Seed Schedule & Exact Sokal T_eff (FFT-Accelerated)
# ---------------------------------------------------------------------------

def stream(sub_id: int, L: int, chain_idx: int) -> int:
    return int(np.random.SeedSequence([604, sub_id, L, chain_idx]).generate_state(1, dtype=np.uint64)[0])


def validate_seeds() -> int:
    vals = []
    for sub_id in range(1, 6):
        for L in (16, 24, 32, 40):
            for c in range(8):
                vals.append(stream(sub_id, L, c))
    if len(vals) != len(set(vals)) or min(vals) <= 60000:
        raise ValueError("Seed collision or low seed in EXP-006d")
    return len(vals)


def teff_1d_sokal_fft(x: np.ndarray) -> tuple[float, float]:
    """Exact Sokal initial-positive-sequence integrated autocorrelation time tau_int and T_eff via zero-padded FFT."""
    T = int(len(x))
    xc = x.astype(np.float64) - float(np.mean(x))
    var = float(np.dot(xc, xc))
    if var <= 1e-15:
        return 0.5, float(T)
    max_lag = min(T // 4, 8000)
    n_fft = 1 << (2 * T - 1).bit_length()
    F = np.fft.rfft(xc, n=n_fft)
    ac_raw = np.fft.irfft(F * np.conj(F), n=n_fft)[: max_lag + 1]
    ac = ac_raw / var  # exact dot(xc[:-lag], xc[lag:]) / dot(xc, xc)
    tau = 0.5
    for lag in range(1, max_lag):
        if ac[lag] <= 0.0:
            break
        tau += float(ac[lag])
    t_eff = float(T / max(2.0 * tau, 1.0))
    return float(tau), t_eff


# ---------------------------------------------------------------------------
# 2. Fast Exact Numba PRNG (SplitMix64 + Xorshift64*) & 4 Spin Simulators
# ---------------------------------------------------------------------------

@njit
def _splitmix64_init(seed: np.uint64) -> np.uint64:
    z = np.uint64(seed) + np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    if z == np.uint64(0):
        z = np.uint64(0x9E3779B97F4A7C15)
    return z


@njit
def _xorshift64star(state: np.uint64) -> tuple[np.uint64, np.uint64]:
    x = state
    x ^= x >> np.uint64(12)
    x ^= x << np.uint64(25)
    x ^= x >> np.uint64(27)
    return x, x * np.uint64(2685821657736338717)


@njit
def _rand_f64(state: np.uint64) -> tuple[np.uint64, float]:
    state, r = _xorshift64star(state)
    # Use top 53 bits for exact uniform [0, 1) float64
    return state, float(r >> np.uint64(11)) * (1.0 / 9007199254740992.0)


@njit
def _rand_int(state: np.uint64, bound: int) -> tuple[np.uint64, int]:
    state, r = _xorshift64star(state)
    return state, int(r % np.uint64(bound))


@njit
def sim_ising_2d_wolff_mag(L: int, beta: float, n_burn: int, n_samples: int, cps: int, seed: np.uint64) -> np.ndarray:
    """Exact Wolff single-cluster MCMC on periodic L x L torus returning m(t)."""
    st = _splitmix64_init(seed)
    N = L * L
    spins = np.empty((L, L), dtype=np.int8)
    m_sum = 0
    for r in range(L):
        for c in range(L):
            st, u = _rand_f64(st)
            s = 1 if u < 0.5 else -1
            spins[r, c] = s
            m_sum += s

    p_add = 1.0 - math.exp(-2.0 * beta)
    q_r = np.empty(N, dtype=np.int32)
    q_c = np.empty(N, dtype=np.int32)
    m_out = np.empty(n_samples, dtype=np.float64)
    total = n_burn + n_samples

    for step in range(total):
        for _ in range(cps):
            st, sr = _rand_int(st, L)
            st, sc = _rand_int(st, L)
            old_s = spins[sr, sc]
            new_s = -old_s
            spins[sr, sc] = new_s
            q_r[0] = sr
            q_c[0] = sc
            head = 0
            tail = 1
            while head < tail:
                cr = q_r[head]
                cc = q_c[head]
                head += 1
                # 4 periodic neighbors
                nr0 = cr - 1 if cr > 0 else L - 1
                nr1 = cr + 1 if cr + 1 < L else 0
                nc0 = cc - 1 if cc > 0 else L - 1
                nc1 = cc + 1 if cc + 1 < L else 0

                if spins[nr0, cc] == old_s:
                    st, u = _rand_f64(st)
                    if u < p_add:
                        spins[nr0, cc] = new_s
                        q_r[tail] = nr0
                        q_c[tail] = cc
                        tail += 1
                if spins[nr1, cc] == old_s:
                    st, u = _rand_f64(st)
                    if u < p_add:
                        spins[nr1, cc] = new_s
                        q_r[tail] = nr1
                        q_c[tail] = cc
                        tail += 1
                if spins[cr, nc0] == old_s:
                    st, u = _rand_f64(st)
                    if u < p_add:
                        spins[cr, nc0] = new_s
                        q_r[tail] = cr
                        q_c[tail] = nc0
                        tail += 1
                if spins[cr, nc1] == old_s:
                    st, u = _rand_f64(st)
                    if u < p_add:
                        spins[cr, nc1] = new_s
                        q_r[tail] = cr
                        q_c[tail] = nc1
                        tail += 1
            m_sum += 2 * new_s * tail

        if step >= n_burn:
            m_out[step - n_burn] = float(m_sum) / float(N)
    return m_out


@njit
def sim_ising_2d_glauber_mag(L: int, beta: float, n_burn: int, n_samples: int, seed: np.uint64) -> np.ndarray:
    """Strictly local asynchronous single-spin-flip Glauber heat-bath MCMC on periodic L x L torus."""
    st = _splitmix64_init(seed)
    N = L * L
    spins = np.empty((L, L), dtype=np.int8)
    m_sum = 0
    for r in range(L):
        for c in range(L):
            st, u = _rand_f64(st)
            s = 1 if u < 0.5 else -1
            spins[r, c] = s
            m_sum += s

    # Precompute heat-bath P(s_i = +1 | sum_nbr in {-4, -2, 0, +2, +4}) indexed by (sum_nbr + 4) >> 1
    p_plus = np.empty(5, dtype=np.float64)
    for idx in range(5):
        h = float(2 * idx - 4)
        p_plus[idx] = 1.0 / (1.0 + math.exp(-2.0 * beta * h))

    m_out = np.empty(n_samples, dtype=np.float64)
    total = n_burn + n_samples
    for sw in range(total):
        for _ in range(N):
            st, pos = _rand_int(st, N)
            r = pos // L
            c = pos - r * L
            rm = r - 1 if r > 0 else L - 1
            rp = r + 1 if r + 1 < L else 0
            cm = c - 1 if c > 0 else L - 1
            cp = c + 1 if c + 1 < L else 0
            s_nbr = spins[rm, c] + spins[rp, c] + spins[r, cm] + spins[r, cp]
            st, u = _rand_f64(st)
            new_s = 1 if u < p_plus[(s_nbr + 4) >> 1] else -1
            old_s = spins[r, c]
            if new_s != old_s:
                spins[r, c] = new_s
                m_sum += 2 * new_s
        if sw >= n_burn:
            m_out[sw - n_burn] = float(m_sum) / float(N)
    return m_out


@njit
def sim_majority_2d_noisy_mag(L: int, noise_q: float, n_burn: int, n_samples: int, seed: np.uint64) -> np.ndarray:
    """Non-equilibrium asynchronous isotropic 4-neighbor Majority-Vote CA on periodic L x L torus."""
    st = _splitmix64_init(seed)
    N = L * L
    spins = np.empty((L, L), dtype=np.int8)
    m_sum = 0
    for r in range(L):
        for c in range(L):
            st, u = _rand_f64(st)
            s = 1 if u < 0.5 else -1
            spins[r, c] = s
            m_sum += s

    # Exact transition P(new_s = +1 | s_nbr): >0 -> 1-q, <0 -> q, ==0 -> 0.5
    p_plus = np.empty(5, dtype=np.float64)
    p_plus[0] = noise_q        # s_nbr = -4
    p_plus[1] = noise_q        # s_nbr = -2
    p_plus[2] = 0.5            # s_nbr =  0
    p_plus[3] = 1.0 - noise_q  # s_nbr = +2
    p_plus[4] = 1.0 - noise_q  # s_nbr = +4

    m_out = np.empty(n_samples, dtype=np.float64)
    total = n_burn + n_samples
    for sw in range(total):
        for _ in range(N):
            st, pos = _rand_int(st, N)
            r = pos // L
            c = pos - r * L
            rm = r - 1 if r > 0 else L - 1
            rp = r + 1 if r + 1 < L else 0
            cm = c - 1 if c > 0 else L - 1
            cp = c + 1 if c + 1 < L else 0
            s_nbr = spins[rm, c] + spins[rp, c] + spins[r, cm] + spins[r, cp]
            st, u = _rand_f64(st)
            new_s = 1 if u < p_plus[(s_nbr + 4) >> 1] else -1
            old_s = spins[r, c]
            if new_s != old_s:
                spins[r, c] = new_s
                m_sum += 2 * new_s
        if sw >= n_burn:
            m_out[sw - n_burn] = float(m_sum) / float(N)
    return m_out


@njit
def sim_ising_meanfield_cw_mag(N: int, beta: float, n_burn: int, n_samples: int, seed: np.uint64) -> np.ndarray:
    """Exact asynchronous single-spin-flip Glauber dynamics for complete-graph Curie-Weiss Ising H = -M^2/(2N)."""
    st = _splitmix64_init(seed)
    n_plus = 0
    for _ in range(N):
        st, u = _rand_f64(st)
        if u < 0.5:
            n_plus += 1

    # Precompute exact heat-bath probabilities P(s_i = +1 | M_other) for all possible M_other in [-(N-1)..+(N-1)]
    # M_other = 2*k - (N - 1) for k = 0..N-1
    p_table = np.empty(N, dtype=np.float64)
    inv_N = 1.0 / float(N)
    for k in range(N):
        m_other = float(2 * k - (N - 1))
        p_table[k] = 1.0 / (1.0 + math.exp(-2.0 * beta * m_other * inv_N))

    m_out = np.empty(n_samples, dtype=np.float64)
    total = n_burn + n_samples
    for sw in range(total):
        for _ in range(N):
            st, idx = _rand_int(st, N)
            if idx < n_plus:
                # Picked a +1 spin; remaining +1 count is n_plus - 1
                k_rem = n_plus - 1
                st, u = _rand_f64(st)
                if u >= p_table[k_rem]:
                    n_plus -= 1
            else:
                # Picked a -1 spin; remaining +1 count is n_plus
                k_rem = n_plus
                st, u = _rand_f64(st)
                if u < p_table[k_rem]:
                    n_plus += 1
        if sw >= n_burn:
            m_out[sw - n_burn] = float(2 * n_plus - N) * inv_N
    return m_out


def exact_curie_weiss_moments(N: int, beta: float = 1.0) -> dict[str, float]:
    """Exact analytical Curie-Weiss equilibrium moments from log-domain partition sum Z_N."""
    ks = np.arange(N + 1, dtype=np.float64)
    ms = (2.0 * ks - float(N)) / float(N)
    # log C(N, k) + beta * N * m^2 / 2
    lg_N1 = math.lgamma(N + 1)
    log_w = np.array([lg_N1 - math.lgamma(k + 1.0) - math.lgamma(N - k + 1.0) for k in ks]) + 0.5 * beta * float(N) * (ms * ms)
    log_w -= float(np.max(log_w))
    w = np.exp(log_w)
    p = w / float(np.sum(w))
    abs_m = float(np.sum(p * np.abs(ms)))
    m2 = float(np.sum(p * (ms ** 2)))
    m4 = float(np.sum(p * (ms ** 4)))
    u4 = 1.0 - m4 / (3.0 * m2 * m2)
    return {
        "abs_m": abs_m,
        "chi_full": float(N) * m2,
        "chi_conn": float(N) * (m2 - abs_m * abs_m),
        "binder_u4": float(u4),
    }


# ---------------------------------------------------------------------------
# 3. Bootstrap Finite-Size Scaling & Gate Evaluation
# ---------------------------------------------------------------------------

def _ols_slope(x: np.ndarray, y: np.ndarray) -> float:
    xc = x - float(np.mean(x))
    yc = y - float(np.mean(y))
    return float(np.dot(xc, yc) / np.dot(xc, xc))


def fit_substrate_fss_bootstrap(sub_df: pd.DataFrame, sizes: list[int], boot_seed: int, n_boot: int = 2000) -> dict[str, Any]:
    """Compute point estimates and nonparametric chain-level bootstrap 95% CIs across sizes."""
    log_L = np.log(np.array(sizes, dtype=np.float64))
    by_L = {L: sub_df[sub_df["L"] == L] for L in sizes}

    chi_full_means = np.array([float(by_L[L]["chi_full"].mean()) for L in sizes])
    chi_conn_means = np.array([float(by_L[L]["chi_conn"].mean()) for L in sizes])
    abs_m_means = np.array([float(by_L[L]["abs_m"].mean()) for L in sizes])
    u4_means = {int(L): float(by_L[L]["binder_u4"].mean()) for L in sizes}

    g_full = _ols_slope(log_L, np.log(chi_full_means))
    g_conn = _ols_slope(log_L, np.log(chi_conn_means))
    b_nu = _ols_slope(log_L, -np.log(abs_m_means))

    # Chain-level bootstrap (resample the 8 independent chains with replacement at each L)
    rng = np.random.default_rng(boot_seed)
    arr_cf = [by_L[L]["chi_full"].to_numpy() for L in sizes]
    arr_cc = [by_L[L]["chi_conn"].to_numpy() for L in sizes]
    arr_am = [by_L[L]["abs_m"].to_numpy() for L in sizes]
    arr_u4_40 = by_L[sizes[-1]]["binder_u4"].to_numpy()
    n_ch = len(arr_cf[0])

    boot_gf = np.empty(n_boot, dtype=np.float64)
    boot_gc = np.empty(n_boot, dtype=np.float64)
    boot_bn = np.empty(n_boot, dtype=np.float64)
    boot_u4 = np.empty(n_boot, dtype=np.float64)

    for b in range(n_boot):
        cf_b = np.empty(len(sizes), dtype=np.float64)
        cc_b = np.empty(len(sizes), dtype=np.float64)
        am_b = np.empty(len(sizes), dtype=np.float64)
        for j in range(len(sizes)):
            idx = rng.integers(0, n_ch, size=n_ch)
            cf_b[j] = float(np.mean(arr_cf[j][idx]))
            cc_b[j] = float(np.mean(arr_cc[j][idx]))
            am_b[j] = float(np.mean(arr_am[j][idx]))
            if j == len(sizes) - 1:
                boot_u4[b] = float(np.mean(arr_u4_40[idx]))
        boot_gf[b] = _ols_slope(log_L, np.log(cf_b))
        boot_gc[b] = _ols_slope(log_L, np.log(cc_b))
        boot_bn[b] = _ols_slope(log_L, -np.log(am_b))

    return {
        "gamma_over_nu_full": g_full,
        "gamma_over_nu_full_ci95": [float(np.percentile(boot_gf, 2.5)), float(np.percentile(boot_gf, 97.5))],
        "gamma_over_nu_conn": g_conn,
        "gamma_over_nu_conn_ci95": [float(np.percentile(boot_gc, 2.5)), float(np.percentile(boot_gc, 97.5))],
        "beta_over_nu": b_nu,
        "beta_over_nu_ci95": [float(np.percentile(boot_bn, 2.5)), float(np.percentile(boot_bn, 97.5))],
        "binder_u4_by_L": u4_means,
        "binder_u4_L40_ci95": [float(np.percentile(boot_u4, 2.5)), float(np.percentile(boot_u4, 97.5))],
        "min_T_eff": float(sub_df["T_eff_abs_m"].min()),
        "mean_T_eff_L40": float(by_L[sizes[-1]]["T_eff_abs_m"].mean()),
    }


def main() -> None:
    t0 = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    n_seeds = validate_seeds()
    print(f"[EXP-006d] Validated {n_seeds} collision-free chain seeds. Running 5 substrates x 4 sizes x 8 chains...")

    sizes = [16, 24, 32, 40]
    local_sched = {
        16: (4000, 36000),
        24: (9000, 72000),
        32: (16000, 120000),
        40: (25000, 180000),
    }
    cw_sched = {
        16: (4000, 40000),
        24: (4000, 50000),
        32: (4000, 65000),
        40: (4000, 80000),
    }

    substrates = [
        (1, "ising_2d_wolff", "ising_2d_class", BETA_C_2D),
        (2, "ising_2d_glauber", "ising_2d_class", BETA_C_2D),
        (3, "majority_2d_noisy", "ising_2d_class", 0.0750),
        (4, "ising_2d_disordered", "disordered_ctrl", 0.30),
        (5, "ising_meanfield_cw", "meanfield_ctrl", 1.0),
    ]

    chain_rows: list[dict[str, Any]] = []
    for sub_id, sname, sgroup, param in substrates:
        t_sub = time.perf_counter()
        for L in sizes:
            N = L * L
            for ch in range(8):
                seed_u64 = np.uint64(stream(sub_id, L, ch))
                if sname == "ising_2d_wolff":
                    n_burn, n_samp = 600, 4000
                    m = sim_ising_2d_wolff_mag(L, BETA_C_2D, n_burn, n_samp, 6, seed_u64)
                elif sname == "ising_2d_glauber":
                    n_burn, n_samp = local_sched[L]
                    m = sim_ising_2d_glauber_mag(L, BETA_C_2D, n_burn, n_samp, seed_u64)
                elif sname == "majority_2d_noisy":
                    n_burn, n_samp = local_sched[L]
                    m = sim_majority_2d_noisy_mag(L, 0.0750, n_burn, n_samp, seed_u64)
                elif sname == "ising_2d_disordered":
                    n_burn, n_samp = 400, 4000
                    m = sim_ising_2d_wolff_mag(L, 0.30, n_burn, n_samp, 12, seed_u64)
                elif sname == "ising_meanfield_cw":
                    n_burn, n_samp = cw_sched[L]
                    m = sim_ising_meanfield_cw_mag(N, 1.0, n_burn, n_samp, seed_u64)
                else:
                    raise ValueError(sname)

                abs_m_series = np.abs(m)
                abs_m = float(np.mean(abs_m_series))
                m2 = float(np.mean(m * m))
                m4 = float(np.mean((m * m) ** 2))
                chi_full = float(N) * m2
                chi_conn = float(N) * max(m2 - abs_m * abs_m, 1e-15)
                u4 = 1.0 - m4 / max(3.0 * m2 * m2, 1e-15)
                tau_int, t_eff = teff_1d_sokal_fft(abs_m_series)

                chain_rows.append({
                    "substrate": sname,
                    "group": sgroup,
                    "param": param,
                    "L": L,
                    "N": N,
                    "chain": ch,
                    "seed": int(seed_u64),
                    "n_burn": n_burn,
                    "n_samples": n_samp,
                    "abs_m": abs_m,
                    "m2": m2,
                    "m4": m4,
                    "chi_full": chi_full,
                    "chi_conn": chi_conn,
                    "binder_u4": u4,
                    "tau_int_abs_m": tau_int,
                    "T_eff_abs_m": t_eff,
                })
        print(f"  [EXP-006d] Finished {sname} (32 chains) in {time.perf_counter() - t_sub:.1f}s")

    df = pd.DataFrame(chain_rows)
    df.to_csv(OUT / "chains.csv", index=False)

    # Aggregate table per (substrate, L)
    agg_rows: list[dict[str, Any]] = []
    for (sname, sgroup, L), grp in df.groupby(["substrate", "group", "L"], sort=False):
        agg_rows.append({
            "substrate": sname,
            "group": sgroup,
            "L": int(L),
            "N": int(L * L),
            "n_chains": int(len(grp)),
            "abs_m_mean": float(grp["abs_m"].mean()),
            "chi_full_mean": float(grp["chi_full"].mean()),
            "chi_full_sd": float(grp["chi_full"].std(ddof=1)),
            "chi_conn_mean": float(grp["chi_conn"].mean()),
            "chi_conn_sd": float(grp["chi_conn"].std(ddof=1)),
            "binder_u4_mean": float(grp["binder_u4"].mean()),
            "binder_u4_sd": float(grp["binder_u4"].std(ddof=1)),
            "T_eff_min": float(grp["T_eff_abs_m"].min()),
            "T_eff_mean": float(grp["T_eff_abs_m"].mean()),
        })
    sum_df = pd.DataFrame(agg_rows)
    sum_df.to_csv(OUT / "summary_table.csv", index=False)

    # Bootstrap FSS fits
    fss: dict[str, Any] = {}
    boot_seeds = np.random.SeedSequence([604, 999]).spawn(5)
    for idx, (_, sname, _, _) in enumerate(substrates):
        b_seed = int(boot_seeds[idx].generate_state(1)[0])
        fss[sname] = fit_substrate_fss_bootstrap(df[df["substrate"] == sname], sizes, boot_seed=b_seed, n_boot=2000)

    # Evaluate Pre-Registered H044a & H044b Gates
    ising_names = ("ising_2d_wolff", "ising_2d_glauber", "majority_2d_noisy")
    min_teff_global = float(df["T_eff_abs_m"].min())
    n_teff_pass = int((df["T_eff_abs_m"] >= 80.0).sum())
    g1_teff_ok = (n_teff_pass == len(df)) and (min_teff_global >= 80.0)

    u4_40_ising = [fss[s]["binder_u4_by_L"][40] for s in ising_names]
    u4_pair_spread = float(max(u4_40_ising) - min(u4_40_ising))
    g2_binder_ok = all(
        all(0.585 <= fss[s]["binder_u4_by_L"][L] <= 0.635 for L in sizes)
        for s in ising_names
    ) and (u4_pair_spread <= 0.025)

    g3_chi_ok = all(
        (1.65 <= fss[s]["gamma_over_nu_full"] <= 1.85)
        and (fss[s]["gamma_over_nu_full_ci95"][0] <= 1.80 and fss[s]["gamma_over_nu_full_ci95"][1] >= 1.70)
        for s in ising_names
    )

    g4_beta_ok = all(0.08 <= fss[s]["beta_over_nu"] <= 0.17 for s in ising_names)
    h044a_pass = bool(g1_teff_ok and g2_binder_ok and g3_chi_ok and g4_beta_ok)

    # H044b negative control & rival universality separation
    dis = fss["ising_2d_disordered"]
    cw = fss["ising_meanfield_cw"]
    g5_dis_ok = (dis["binder_u4_by_L"][40] <= 0.05) and (dis["gamma_over_nu_full"] <= 0.25)

    min_ising_u4_ci_lo = min(fss[s]["binder_u4_L40_ci95"][0] for s in ising_names)
    min_ising_gn_ci_lo = min(fss[s]["gamma_over_nu_full_ci95"][0] for s in ising_names)
    g6_cw_ok = (
        (0.22 <= cw["binder_u4_by_L"][40] <= 0.32)
        and (cw["binder_u4_L40_ci95"][1] < min_ising_u4_ci_lo)
        and (0.85 <= cw["gamma_over_nu_full"] <= 1.15)
        and (cw["gamma_over_nu_full_ci95"][1] < min_ising_gn_ci_lo)
        and (0.40 <= cw["beta_over_nu"] <= 0.60)
    )
    h044b_pass = bool(h044a_pass and g5_dis_ok and g6_cw_ok)

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-006d",
        "elapsed_seconds": round(elapsed, 2),
        "n_chains_total": int(len(df)),
        "n_chains_teff_ge_80": n_teff_pass,
        "min_T_eff_global": min_teff_global,
        "ising_L40_binder_spread": u4_pair_spread,
        "exact_theory": {
            "2d_ising_gamma_over_nu": 1.75,
            "2d_ising_beta_over_nu": 0.125,
            "2d_ising_binder_u4": U4_2D_ISING,
            "meanfield_cw_gamma_over_nu": 1.0,
            "meanfield_cw_beta_over_nu": 0.50,
            "meanfield_cw_binder_u4": U4_MF_CW,
            "exact_cw_N1600": exact_curie_weiss_moments(1600, 1.0),
        },
        "fss_fits": fss,
        "gates": {
            "H044a_g1_teff_100pct": g1_teff_ok,
            "H044a_g2_binder_collapse": g2_binder_ok,
            "H044a_g3_chi_full_scaling": g3_chi_ok,
            "H044a_g4_beta_over_nu": g4_beta_ok,
            "H044a_pass": h044a_pass,
            "H044b_g5_disordered_ctrl": g5_dis_ok,
            "H044b_g6_meanfield_cw_separation": g6_cw_ok,
            "H044b_pass": h044b_pass,
        },
    }
    save_json(OUT / "summary.json", summary)
    save_json(OUT / "provenance.json", collect_provenance({"experiment": "EXP-006d", "n_chains": len(df)}))

    print(f"[EXP-006d] Completed in {elapsed:.2f}s (min T_eff={min_teff_global:.1f}, {n_teff_pass}/{len(df)} >= 80).")
    for _, sname, _, _ in substrates:
        f = fss[sname]
        print(
            f"  {sname:20s}: g/nu_full={f['gamma_over_nu_full']:.3f} {f['gamma_over_nu_full_ci95']}, "
            f"g/nu_conn={f['gamma_over_nu_conn']:.3f}, b/nu={f['beta_over_nu']:.3f}, "
            f"U4(40)={f['binder_u4_by_L'][40]:.4f}, min_Teff={f['min_T_eff']:.1f}"
        )
    print(json.dumps(summary["gates"], indent=2))


if __name__ == "__main__":
    main()
