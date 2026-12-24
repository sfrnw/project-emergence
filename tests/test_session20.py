"""Unit tests for Session 20 (EXP-006d): exact Curie-Weiss analytical benchmark,
Wolff vs Glauber detailed-balance agreement on 2D Ising L=16, and exact Sokal FFT T_eff."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

_spec = importlib.util.spec_from_file_location("run_exp006d", ROOT / "experiments" / "EXP-006d" / "run_exp006d.py")
assert _spec is not None and _spec.loader is not None
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_seed_schedule_and_sokal_fft_exact():
    """Verify 160 collision-free seeds and exact Sokal FFT T_eff against direct dot-product formula."""
    assert mod.validate_seeds() == 160
    rng = np.random.default_rng(2001)
    T = 2000
    x = np.empty(T, dtype=np.float64)
    x[0] = rng.standard_normal()
    for t in range(1, T):
        x[t] = 0.8 * x[t - 1] + rng.standard_normal()

    tau_fft, teff_fft = mod.teff_1d_sokal_fft(x)
    # Direct dot-product reference
    xc = x - float(np.mean(x))
    var = float(np.dot(xc, xc))
    tau_ref = 0.5
    for lag in range(1, T // 4):
        ac = float(np.dot(xc[:-lag], xc[lag:])) / var
        if ac <= 0.0:
            break
        tau_ref += ac
    teff_ref = float(T / max(2.0 * tau_ref, 1.0))
    assert abs(tau_fft - tau_ref) < 1e-11
    assert abs(teff_fft - teff_ref) < 1e-10


def test_curie_weiss_glauber_matches_exact_analytical_partition_sum():
    """Golden Library Rule #4: Curie-Weiss Glauber MCMC agrees with exact analytical Z_256 partition sum."""
    N = 256
    exact = mod.exact_curie_weiss_moments(N, beta=1.0)
    m = mod.sim_ising_meanfield_cw_mag(N, 1.0, 5000, 80000, np.uint64(20261224))
    abs_m = float(np.mean(np.abs(m)))
    m2 = float(np.mean(m * m))
    m4 = float(np.mean((m * m) ** 2))
    u4 = 1.0 - m4 / (3.0 * m2 * m2)
    assert abs(abs_m - exact["abs_m"]) / exact["abs_m"] < 0.03
    assert abs(N * m2 - exact["chi_full"]) / exact["chi_full"] < 0.05
    assert abs(u4 - exact["binder_u4"]) < 0.03


def test_wolff_and_glauber_2d_ising_agree_on_L16():
    """Non-local Wolff cluster and strictly local Glauber heat-bath converge to the same 2D Ising L=16 equilibrium."""
    m_w = mod.sim_ising_2d_wolff_mag(16, mod.BETA_C_2D, 600, 4000, 6, np.uint64(2026001))
    m_g = mod.sim_ising_2d_glauber_mag(16, mod.BETA_C_2D, 4000, 36000, np.uint64(2026002))
    u4_w = 1.0 - float(np.mean(m_w ** 4)) / (3.0 * float(np.mean(m_w ** 2)) ** 2)
    u4_g = 1.0 - float(np.mean(m_g ** 4)) / (3.0 * float(np.mean(m_g ** 2)) ** 2)
    assert abs(u4_w - u4_g) < 0.025
    assert 0.58 <= u4_w <= 0.64 and 0.58 <= u4_g <= 0.64
