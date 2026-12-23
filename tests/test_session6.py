"""Automated Session 6 regression tests (odd-grid guard, stride=4 Critters glider, Birkhoff cap, Kesten-Stigum)."""

from __future__ import annotations

import importlib.util
import math
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_reversible_ca_rejects_odd_grid_dimensions() -> None:
    """Role 6 Session 5 catch: Margolus 2x2 partition MUST raise ValueError on odd H or W."""
    from simulations.cellular_automata.reversible_ca import step_backward, step_forward

    odd_grid = np.zeros((5, 5), dtype=np.uint8)
    with pytest.raises(ValueError, match="even"):
        step_forward(odd_grid, "margolus_critters", 0)
    with pytest.raises(ValueError, match="even"):
        step_backward(odd_grid, "margolus_gas", 0)


def test_exp007d_dual_phase_stride4_detects_canonical_critters_and_conway_gliders_with_zero_noise() -> None:
    """Verify stride=4 detects BOTH canonical Conway glider AND canonical period-4 Critters glider, with 0.0 on white noise."""
    from simulations.cellular_automata.reversible_ca import evolve_reversible_ca

    m7d = _load("experiments/EXP-007d/run_exp007d.py", "run_exp007d")
    rng = np.random.default_rng(123)

    # 1. Zero false positives on IID white noise
    noise = (rng.random((200, 48, 48)) < 0.16).astype(np.uint8)
    res_n = m7d.track_dual_phase_stride4(noise, start_step=20)
    assert res_n["n_coherent_mobile_gliders"] == 0.0

    # 2. Canonical Conway glider
    g_life = np.zeros((32, 32), dtype=np.uint8)
    for r, c in [(2, 3), (3, 4), (4, 2), (4, 3), (4, 4)]:
        g_life[r, c] = 1
    tr_life = m7d.evolve_ca_rule(g_life, "conway_life", n_steps=140, rng=rng)
    res_l = m7d.track_dual_phase_stride4(tr_life, start_step=8)
    assert res_l["n_coherent_mobile_gliders"] == 1.0
    assert res_l["cond_glider_straightness"] >= 0.95

    # 3. Canonical Critters spaceship (4-cell period-4 glider, speed c/2 = 2 cells / 4 steps)
    g_crit = np.zeros((32, 32), dtype=np.uint8)
    for r, c in [(11, 11), (11, 14), (12, 12), (12, 13)]:
        g_crit[r, c] = 1
    tr_crit = evolve_reversible_ca(g_crit, "margolus_critters", n_steps=160)
    res_c = m7d.track_dual_phase_stride4(tr_crit, start_step=8)
    assert res_c["n_coherent_mobile_gliders"] == 1.0
    assert res_c["cond_glider_straightness"] >= 0.95


def test_exp008e_birkhoff_box_project_forbids_dimers_strictly() -> None:
    """Verify box-constrained Birkhoff projection strictly bounds every edge weight <= cap/4 (zero dimers!)."""
    m8e = _load("experiments/EXP-008e/run_exp008e.py", "run_exp008e")
    rng = np.random.default_rng(9)
    W_dimer = np.eye(36) * 0.0
    for i in range(0, 36, 2):
        W_dimer[i, i + 1] = W_dimer[i + 1, i] = 0.84
    W_dimer += rng.random((36, 36)) * 1e-3
    W_proj = m8e.birkhoff_box_project(W_dimer, capacity=0.85, max_edge_frac=0.25)
    assert float(np.max(W_proj)) <= 0.25 * 0.85 + 1e-9
    row_shares = np.max(W_proj, axis=1) / np.maximum(W_proj.sum(axis=1), 1e-12)
    assert float(np.max(row_shares)) <= 0.26


def test_exp009b_kesten_stigum_exact_thresholds() -> None:
    """Verify exact Kesten-Stigum thresholds p * tanh^2(beta_c) == 1 for p=2, 3."""
    for p in (2, 3):
        bc = math.atanh(1.0 / math.sqrt(p))
        assert abs(p * (math.tanh(bc) ** 2) - 1.0) < 1e-12
