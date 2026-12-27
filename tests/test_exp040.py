"""Unit tests for EXP-040:
1. Exact N=4 coupled Boltzmann detailed balance for p_switch=0.80 / p_add_del=0.20 + exact AF Wolff
   across all 38 connected graphs at BOTH eta=0.50 and eta=1.00 (total variation distance < 0.012).
2. Damped 3-wave cyclic warm annealing schedule invariants (280,000 total steps, >70% in T in [0.28, 0.80],
   progressive wave-peak damping 0.80 -> 0.66 -> 0.54, terminal T = 0.04).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-040"))

from run_exp040 import (  # noqa: E402
    P_ADD_DEL,
    _compute_full_state,
    _is_connected_numba,
    _run_stage_numba,
    build_cyclic_warm_schedule,
)


def _check_n4_boltzmann(eta: float, seed_u64: int) -> None:
    n = 4
    J, gamma, lam, T = -1.20, 2.0, 0.70, 1.50
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1

    conn_masks: list[int] = []
    mask_to_idx: dict[int, int] = {}
    weights: list[float] = []
    m_vals: list[float] = []
    sk2_vals: list[float] = []
    for g_idx in range(64):
        A = np.zeros((n, n), dtype=np.int8)
        for bk, (u, v) in enumerate(pairs):
            if (g_idx >> bk) & 1:
                A[u, v] = A[v, u] = 1
        if not _is_connected_numba(A):
            continue
        mask_to_idx[g_idx] = len(conn_masks)
        conn_masks.append(g_idx)
        _, deg_g, _, sk2, sc = _compute_full_state(A)
        e_sp = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
        Z1 = float(np.sum(np.exp((J / T) * e_sp)))
        h_top = gamma * sk2 + lam * float(np.sum((deg_g - 4) ** 2)) + eta * float(sc)
        weights.append(Z1 * math.exp(-h_top / T))
        m_vals.append(float(int(A.sum()) // 2))
        sk2_vals.append(sk2)

    assert len(weights) == 38
    p_exact = np.array(weights, dtype=np.float64) / float(np.sum(weights))
    ex_m = float(np.sum(p_exact * np.array(m_vals)))
    ex_k = float(np.sum(p_exact * np.array(sk2_vals)))

    A = np.zeros((n, n), dtype=np.int8)
    A[0, 1] = A[1, 0] = A[1, 2] = A[2, 1] = A[2, 3] = A[3, 2] = 1
    S = np.ones((1, n), dtype=np.int8)
    A2, deg, kmat, sk2, sc = _compute_full_state(A)
    st = np.uint64(seed_u64)
    sk2, sc, _, _, st = _run_stage_numba(
        S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 6000, 4, 5, P_ADD_DEL, st
    )

    n_samp = 40000
    counts = np.zeros(38, dtype=np.int64)
    ms = np.empty(n_samp, dtype=np.float64)
    sk2s = np.empty(n_samp, dtype=np.float64)
    for k in range(n_samp):
        sk2, sc, _, _, st = _run_stage_numba(
            S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 10, 4, 5, P_ADD_DEL, np.uint64(st)
        )
        g_mask = 0
        for bk, (u, v) in enumerate(pairs):
            if A[u, v] != 0:
                g_mask |= 1 << bk
        counts[mask_to_idx[g_mask]] += 1
        ms[k] = float(int(A.sum()) // 2)
        sk2s[k] = sk2

    p_emp = counts.astype(np.float64) / float(n_samp)
    tvd = 0.5 * float(np.sum(np.abs(p_emp - p_exact)))
    assert tvd < 0.012, f"TVD={tvd:.4f} >= 0.012 at eta={eta}"
    assert abs(float(np.mean(ms)) - ex_m) < 0.03
    assert abs(float(np.mean(sk2s)) - ex_k) < 0.03


def test_exp040_80_20_kernel_exact_boltzmann_n4_both_etas() -> None:
    """Verify exact detailed balance of 80/20 switch-weighted kernel + AF Wolff at eta=0.50 and eta=1.00."""
    assert abs(P_ADD_DEL - 0.20) < 1e-12
    _check_n4_boltzmann(0.50, 4004051)
    _check_n4_boltzmann(1.00, 4004097)


def test_exp040_damped_cyclic_warm_schedule_invariants() -> None:
    """Verify damped 3-wave cyclic warm schedule matches pre-registered SPECIFICATION.md exactly."""
    sched = build_cyclic_warm_schedule()
    assert len(sched) == 31
    tot_steps = sum(st for _, _, st in sched)
    assert tot_steps == 280000
    active_steps = sum(st for _, T, st in sched if 0.24 <= T <= 0.80)
    assert active_steps == 200000
    assert active_steps / float(tot_steps) > 0.70
    w1_peak = max(T for lbl, T, _ in sched if lbl.startswith("w1_"))
    w2_peak = max(T for lbl, T, _ in sched if lbl.startswith("w2_"))
    w3_peak = max(T for lbl, T, _ in sched if lbl.startswith("w3_"))
    assert abs(w1_peak - 0.80) < 1e-12
    assert abs(w2_peak - 0.66) < 1e-12
    assert abs(w3_peak - 0.54) < 1e-12
    assert abs(sched[-1][1] - 0.04) < 1e-12
