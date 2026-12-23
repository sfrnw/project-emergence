"""Session 14 verification tests: EXP-010 exact 3-body O-information (XOR vs copy), cut-MI symmetry, and seed disjointness."""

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


def test_exp010_seed_schedule_unique() -> None:
    m = _load("exp010_mod", "experiments/EXP-010/run_exp010.py")
    assert m.validate_seeds() == 6 * 10 * 4


def test_exp010_exact_o_information_xor_vs_redundant_copy() -> None:
    """Verify exact analytical O-information values: XOR triple = -1.0 bit (synergy), copy triple = +1.0 bit (redundancy)."""
    m = _load("exp010_mod", "experiments/EXP-010/run_exp010.py")
    # Exact balanced 4-state XOR table repeated
    a = np.array([0, 0, 1, 1], dtype=np.uint8)
    b = np.array([0, 1, 0, 1], dtype=np.uint8)
    c = a ^ b
    hist_xor = np.column_stack([a, b, c])
    tc_x, dtc_x, om_x = m.triplet_information_metrics(hist_xor, 0, 1, 2)
    assert abs(tc_x - 1.0) < 1e-12
    assert abs(dtc_x - 2.0) < 1e-12
    assert abs(om_x - (-1.0)) < 1e-12

    # Exact redundant copy triple (A=B=C)
    hist_copy = np.column_stack([a, a, a])
    tc_c, dtc_c, om_c = m.triplet_information_metrics(hist_copy, 0, 1, 2)
    assert abs(tc_c - 2.0) < 1e-12
    assert abs(dtc_c - 1.0) < 1e-12
    assert abs(om_c - 1.0) < 1e-12


def test_exp010_gaussian_cut_mi_symmetric_and_zero_on_identity() -> None:
    """Verify I_Gauss(A : B) == I_Gauss(B : A) and equals 0 on independent identity correlation."""
    m = _load("exp010_mod", "experiments/EXP-010/run_exp010.py")
    n = 12
    assert abs(m.gaussian_cut_mi(np.eye(n), np.arange(5))) < 1e-12
    rng = np.random.default_rng(7)
    A = rng.normal(size=(n, n))
    C = A @ A.T + np.eye(n)
    d = np.sqrt(np.diag(C))
    R = C / np.outer(d, d)
    mi_a = m.gaussian_cut_mi(R, np.arange(5))
    mi_b = m.gaussian_cut_mi(R, np.arange(5, n))
    assert abs(mi_a - mi_b) < 1e-12 and mi_a > 0.0
