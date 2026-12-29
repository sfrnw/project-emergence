"""Pre-data unit tests for EXP-066b (interior-band J1=-108, symmetric 150s MILP, H100a/b/c)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066b"))

import run_exp066 as e66
import run_exp066b as e66b


def test_exp066b_frozen_interior_band_and_disjoint_seed_stream() -> None:
    assert e66b.SEED_STREAM == (660662, 137)
    assert e66b.SEED_STREAM != e66.SEED_STREAM
    assert e66b.MILP_TIME_LIMIT == 150.0
    assert e66b.MAX_WORKERS == 2

    arms = {a[0]: a[1:] for a in e66b.ARMS}
    j1, alpha1, eta1, beta1, j2 = arms["af_plaq_local"]
    assert j1 == -108.0 and alpha1 == 14.0 and eta1 == 4.0 and beta1 == 45.0 and j2 == -28.0
    # Strictly inside the degree-4 global optimality band (6*alpha1, 8*alpha1)
    assert 6.0 * alpha1 < abs(j1) < 8.0 * alpha1
    assert arms["hebb_pos_plaq"] == (+108.0, 14.0, 4.0, 45.0, +28.0)
    assert arms["af_ablate_b0"] == (-98.0, 14.0, 4.0, 0.0, -28.0)


def test_exp066b_tasks_paired_dense_starts_and_disjoint_from_exp066() -> None:
    tasks_b, init_b = e66b.build_tasks()
    tasks_a, init_a = e66.build_tasks()
    assert len(tasks_b) == 48
    assert not np.allclose(init_b["W0_N48_s0"], init_a["W0_N48_s0"])
    # All 3 arms share identical (W0, S0) on each (N, seed)
    t48_0 = [t for t in tasks_b if t["n"] == 48 and t["seed"] == 0]
    assert len(t48_0) == 3
    for t in t48_0[1:]:
        assert np.array_equal(t["W0"], t48_0[0]["W0"])
        assert np.array_equal(t["S0"], t48_0[0]["S0"])
    iu, iv = np.triu_indices(48, k=1)
    vals = t48_0[0]["W0"][iu, iv]
    assert float(vals.min()) >= 0.4 - 1e-12 and float(vals.max()) <= 0.6 + 1e-12


def test_exp066b_gradient_and_sn_equivariance_at_j1_minus_108() -> None:
    rng = np.random.default_rng(70662)
    n = 10
    W, S = e66.make_all_to_all_start(n, rng)
    E, G = e66.energy_and_grad_phase1(S, W, -108.0, 14.0, 4.0, 35.0, 45.0)
    eps = 1e-6
    for u, v in [(0, 1), (2, 7), (4, 9)]:
        Wp = W.copy(); Wp[u, v] = Wp[v, u] = W[u, v] + eps
        Wm = W.copy(); Wm[u, v] = Wm[v, u] = W[u, v] - eps
        fd = (e66.energy_and_grad_phase1(S, Wp, -108.0, 14.0, 4.0, 35.0, 45.0)[0]
              - e66.energy_and_grad_phase1(S, Wm, -108.0, 14.0, 4.0, 35.0, 45.0)[0]) / (2.0 * eps)
        assert abs(G[u, v] - fd) < 1e-5

    perm = rng.permutation(n)
    Ep, Gp = e66.energy_and_grad_phase1(S[:, perm], W[np.ix_(perm, perm)], -108.0, 14.0, 4.0, 35.0, 45.0)
    assert abs(E - Ep) < 1e-10
    assert float(np.max(np.abs(Gp - G[np.ix_(perm, perm)]))) < 1e-10
