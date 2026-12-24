"""Unit tests for Session 19 (EXP-001f): multi-lag Politis-White flat-top VIF,
exact vertex-permutation equivariance (full numeric-order rebuild), circular-shift invariance,
and sticky noisy-HMM analytical VIF accuracy."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

_spec = importlib.util.spec_from_file_location("run_exp001f", ROOT / "experiments" / "EXP-001f" / "run_exp001f.py")
assert _spec is not None and _spec.loader is not None
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_seed_schedule_and_fft_acf_exact():
    """Verify collision-free seeds and exact FFT biased autocorrelation against direct dot products."""
    assert mod.validate_seeds() == 630
    rng = np.random.default_rng(1901)
    X = mod.sim_null_ar2_osc(8, 500, seed=1902)
    Xs, _ = mod.standardize_history(X)
    acf = mod.sample_acf_fft(Xs, max_lag=20)
    for lag in (0, 1, 2, 5, 13, 20):
        direct = np.sum(Xs[: 500 - lag] * Xs[lag:], axis=0) / 500.0
        assert np.allclose(acf[lag], direct, atol=1e-12), f"FFT ACF mismatch at lag {lag}"


def test_flattop_pw_true_permutation_equivariance():
    """Golden Library Rule #2: full numeric-order vertex permutation rebuild gives identical edges."""
    G_true, X = mod.sim_connected_gauss_hmm_2d(4, 1500, seed=1903)
    N = X.shape[1]
    G1, _ = mod.reconstruct_flattop_pw_precision_bonf(X, alpha=0.05)

    rng = np.random.default_rng(1904)
    perm = rng.permutation(N)
    X_perm = X[:, perm]
    G2, _ = mod.reconstruct_flattop_pw_precision_bonf(X_perm, alpha=0.05)

    edges1 = {tuple(sorted(e)) for e in G1.edges()}
    edges2_unperm = {tuple(sorted((int(perm[u]), int(perm[v])))) for u, v in G2.edges()}
    assert edges1 == edges2_unperm, f"Permutation equivariance broken: symdiff={edges1 ^ edges2_unperm}"


def test_noisy_hmm_vif_recovery_and_circular_shift_preservation():
    """Politis-White flat-top detects high VIF (~7) on sticky noisy-HMM (where lag-1 Bartlett sees ~1.3),
    and circular shift preserves exact per-column marginal autocovariance."""
    X_hmm = mod.sim_null_noisy_hmm(16, 4000, seed=1905)
    _, meta_leg = mod.reconstruct_bartlett_lag1_legacy(X_hmm, alpha=0.05)
    _, meta_ft = mod.reconstruct_flattop_pw_precision_bonf(X_hmm, alpha=0.05)
    assert meta_leg["mean_vif"] < 2.0
    assert meta_ft["mean_vif"] > 4.5

    # Circular shift preserves exact marginal variance & lag-5 circular autocorrelation
    Xs, _ = mod.standardize_history(X_hmm)
    shifts = np.arange(16, dtype=np.int64) * 137
    out = np.empty_like(Xs)
    mod._circular_shift_columns(Xs, shifts, out)
    orig_c5 = np.mean(Xs * np.roll(Xs, 5, axis=0), axis=0)
    shft_c5 = np.mean(out * np.roll(out, 5, axis=0), axis=0)
    assert np.allclose(orig_c5, shft_c5, atol=1e-12)
