"""Session 13 verification tests: EXP-001e abstention-capable FWER calibration, Bartlett VIF, and disconnected-component fidelity."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_exp001e_seed_schedule_unique() -> None:
    m = _load("exp001e_mod", "experiments/EXP-001e/run_exp001e.py")
    count = m.validate_seeds()
    assert count == 204 * 3


def test_exp001e_bartlett_vif_matches_exact_ar1_formula() -> None:
    """Verify Bartlett VIF on independent phi=0.70 binary Markov chains matches (1 + 0.49)/(1 - 0.49) = 2.92."""
    m = _load("exp001e_mod", "experiments/EXP-001e/run_exp001e.py")
    hist = m.simulate_ar1_independent_null(n=12, n_samples=20000, flip_prob=0.15, seed=42)
    vif = m.bartlett_vif_matrix(hist)
    iu = np.triu_indices(12, 1)
    assert abs(float(np.mean(vif[iu])) - 2.9216) < 0.15


def test_exp001e_abstains_on_edgeless_nulls_and_is_permutation_equivariant() -> None:
    """Verify both abstention-capable estimators return 0 edges on a typical edgeless null and are permutation-equivariant."""
    m = _load("exp001e_mod", "experiments/EXP-001e/run_exp001e.py")
    rng = np.random.default_rng(1337)
    hist = (rng.random((3000, 24)) < 0.5).astype(np.uint8)
    G_p, z_p = m.reconstruct_bartlett_precision_bonf(hist, alpha=0.05)
    G_l, z_l = m.reconstruct_ising_logistic_wald_bonf(hist, alpha=0.05)
    assert G_p.number_of_edges() == 0
    assert G_l.number_of_edges() == 0

    perm = rng.permutation(24)
    hist_perm = hist[:, perm]
    _, z_p2 = m.reconstruct_bartlett_precision_bonf(hist_perm, alpha=0.05)
    _, z_l2 = m.reconstruct_ising_logistic_wald_bonf(hist_perm, alpha=0.05)
    assert np.allclose(z_p[np.ix_(perm, perm)], z_p2, atol=1e-9)
    assert np.allclose(z_l[np.ix_(perm, perm)], z_l2, atol=1e-6)
