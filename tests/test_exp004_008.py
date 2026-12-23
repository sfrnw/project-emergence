"""Automated unit tests for EXP-004 (observers) and EXP-008 (permutation-symmetric plasticity)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load_mod(rel_path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_exp004_micro_observer_is_exact_on_deterministic_margolus_gas() -> None:
    m4 = _load_mod("experiments/EXP-004/run_exp004.py", "run_exp004")
    df = m4.run_reversible_ca_observers(L=16, n_seeds=2)
    micro = df[df["observer"] == "Obs_Micro_Exact_2x2"]
    coarse = df[df["observer"] == "Obs_Coarse_Density_dt2"]
    assert float(micro["test_accuracy"].mean()) > 0.999
    assert float(micro["test_cross_entropy_bits"].mean()) < 0.01
    assert float(coarse["test_accuracy"].mean()) < 0.85
    assert float(coarse["test_cross_entropy_bits"].mean()) > 0.50


def test_exp008_sinkhorn_symmetry_and_capacity_conservation() -> None:
    m8 = _load_mod("experiments/EXP-008/run_exp008.py", "run_exp008")
    rng = np.random.default_rng(0)
    W0 = rng.uniform(0.1, 1.0, size=(12, 12))
    W = m8.sinkhorn_symmetric_normalize(W0, capacity=1.5, n_iter=30)
    assert np.allclose(W, W.T, atol=1e-6)
    assert np.allclose(np.diag(W), 0.0)
    assert np.allclose(W.sum(axis=1), 1.5, atol=1e-3)
    # Uniform all-to-all must have k_eff == N - 1
    U = np.ones((12, 12)) - np.eye(12)
    assert abs(m8.effective_degree(U) - 11.0) < 1e-6
