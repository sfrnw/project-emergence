"""Unit tests for EXP-046:
1. Exact 63-stage (518,000-step) 8-wave 3-move schedule lock (70k @ 50/35/15 Phase 0 +
   448k @ 01/94/05 across 8 crisp damped waves W1 [0.70..0.12] -> W8 [0.44..0.04]).
2. Independent N=5 connected-graph enumeration (728 graphs INCLUDING K_{2,3}) verifying exact
   Boltzmann detailed balance of the 3-move kernel at BOTH proposal regimes:
   (0.50, 0.35, 0.15) AND (0.01, 0.94, 0.05) at wolff_every=10.
3. Regression lock on Astra Audit #2's 36-vertex graph6 counterexample proving exact_min_bisection_milp
   certifies exact_cut == 6 (dual_lb == 6 < 8).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-046"))

from run_exp046 import (  # noqa: E402
    WOLFF_EVERY,
    _compute_full_state,
    _is_connected_numba,
    _run_stage_numba,
    build_eight_wave_schedule,
    exact_min_bisection_milp,
)


def _indep_n5_exact_weights(
    J: float, gamma: float, lam: float, eta: float, T: float
) -> tuple[list[tuple[int, int]], dict[int, int], np.ndarray, np.ndarray]:
    n = 5
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1
    mask_to_idx: dict[int, int] = {}
    weights: list[float] = []
    congs: list[int] = []
    iu, iv = np.triu_indices(n, k=1)
    for g_idx in range(1 << len(pairs)):
        A = np.zeros((n, n), dtype=np.int8)
        for bk, (u, v) in enumerate(pairs):
            if (g_idx >> bk) & 1:
                A[u, v] = A[v, u] = 1
        if not _is_connected_numba(A):
            continue
        mask_to_idx[g_idx] = len(weights)
        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        deg = A_i.sum(axis=1)
        sc_indep = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
        _, _, _, sk2, sc = _compute_full_state(A)
        assert sc == sc_indep
        e_sp = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
        Z1 = float(np.sum(np.exp((J / T) * e_sp)))
        h_top = gamma * sk2 + lam * float(np.sum((deg - 4) ** 2)) + eta * float(sc_indep)
        weights.append(Z1 * math.exp(-h_top / T))
        congs.append(sc_indep)
    w_arr = np.array(weights, dtype=np.float64)
    return pairs, mask_to_idx, w_arr / float(np.sum(w_arr)), np.array(congs, dtype=np.int64)


def test_exp046_eight_wave_63stage_schedule_exact_lock() -> None:
    sched = build_eight_wave_schedule()
    assert len(sched) == 63
    exp_T = (
        [4.50, 2.00, 1.25, 1.00, 0.84, 0.70, 0.56]
        + [0.70, 0.58, 0.48, 0.39, 0.31, 0.23, 0.12]
        + [0.66, 0.55, 0.46, 0.38, 0.30, 0.22, 0.10]
        + [0.62, 0.52, 0.43, 0.36, 0.29, 0.21, 0.10]
        + [0.58, 0.49, 0.41, 0.34, 0.27, 0.20, 0.08]
        + [0.55, 0.46, 0.39, 0.32, 0.26, 0.19, 0.08]
        + [0.52, 0.44, 0.37, 0.30, 0.24, 0.17, 0.08]
        + [0.48, 0.41, 0.34, 0.28, 0.22, 0.15, 0.06]
        + [0.44, 0.37, 0.31, 0.25, 0.18, 0.11, 0.04]
    )
    exp_st = [10000] * 7 + [8000] * 56
    exp_ad = [0.50] * 7 + [0.01] * 56
    exp_loc = [0.35] * 7 + [0.94] * 56
    for (lbl, t_val, n_st, p_ad, p_loc), et, est, ead, eloc in zip(sched, exp_T, exp_st, exp_ad, exp_loc):
        assert abs(t_val - et) < 1e-12, f"{lbl}: T={t_val} != {et}"
        assert n_st == est
        assert abs(p_ad - ead) < 1e-12
        assert abs(p_loc - eloc) < 1e-12
    assert sum(st for _, _, st, _, _ in sched) == 518000
    assert sum(st for _, _, st, pad, _ in sched if abs(pad - 0.50) < 1e-12) == 70000
    assert sum(st for _, _, st, pad, ploc in sched if abs(pad - 0.01) < 1e-12 and abs(ploc - 0.94) < 1e-12) == 448000


def test_exp046_n5_k23_boltzmann_three_move_kernel_both_regimes_wolff10() -> None:
    """Verify exact N=5 Boltzmann marginal (728 connected graphs incl. K_{2,3}) for the 3-move
    kernel at BOTH (0.50, 0.35, 0.15) and (0.01, 0.94, 0.05) at wolff_every=10."""
    assert WOLFF_EVERY == 10
    J, gamma, lam, eta, T = -0.80, 1.50, 0.40, 0.50, 1.60
    pairs, mask_to_idx, p_exact, congs = _indep_n5_exact_weights(J, gamma, lam, eta, T)
    assert len(p_exact) == 728
    ex_cong = float(np.sum(p_exact * congs.astype(np.float64)))
    p_pos_ex = float(np.sum(p_exact[congs > 0]))

    for p_ad, p_loc, burn, thin, n_samp, seed_u64 in (
        (0.50, 0.35, 15000, 10, 40000, 460461),
        (0.01, 0.94, 50000, 60, 40000, 460469),
    ):
        A = np.zeros((5, 5), dtype=np.int8)
        for i in range(4):
            A[i, i + 1] = A[i + 1, i] = 1
        S = np.ones((1, 5), dtype=np.int8)
        A2, deg, kmat, sk2, sc = _compute_full_state(A)
        st = np.uint64(seed_u64)
        sk2, sc, _, _, st = _run_stage_numba(
            S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, burn, 4, WOLFF_EVERY, p_ad, p_loc, st
        )

        sc_sum = 0.0
        pos_cnt = 0
        for _ in range(n_samp):
            sk2, sc, _, _, st = _run_stage_numba(
                S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, thin, 4, WOLFF_EVERY, p_ad, p_loc, np.uint64(st)
            )
            sc_sum += float(sc)
            if sc > 0:
                pos_cnt += 1
        emp_cong = sc_sum / float(n_samp)
        p_pos_emp = pos_cnt / float(n_samp)
        assert abs(emp_cong - ex_cong) < 0.04, f"(p_ad={p_ad},p_loc={p_loc}): emp_cong={emp_cong:.4f} vs exact={ex_cong:.4f}"
        assert abs(p_pos_emp - p_pos_ex) < 0.015, f"(p_ad={p_ad},p_loc={p_loc}): P(cong>0)={p_pos_emp:.4f} vs exact={p_pos_ex:.4f}"


def test_exp046_exact_milp_catches_astra_n36_bisection_counterexample() -> None:
    g6 = b"c?nuF_AA??????OA_D_@k?M__[????C???????????F_??UC??k???k???????????????@?D??@????G??s?A??k???OK_???@s???GF?"
    G = nx.from_graph6_bytes(g6)
    A = nx.to_numpy_array(G, dtype=np.int8)
    exact_cut, dual_lb, certified = exact_min_bisection_milp(A, threshold=8)
    assert certified is True
    assert exact_cut == 6
    assert dual_lb == 6
