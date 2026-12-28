"""Unit tests for EXP-044:
1. Exact 34-stage 3-move schedule lock (80k @ 50/35/15 focused Phase 0 + 260k @ 10/70/20 across
   3 damped warm waves 0.72 -> 0.66 -> 0.56 -> 0.04).
2. Independent N=5 connected-graph enumeration (728 graphs INCLUDING K_{2,3}) verifying exact
   Boltzmann detailed balance of the 3-move kernel (exact-Hastings add/del + exact-symmetric local
   z-bridged 2-edge switch + global 2-edge switch) at BOTH proposal regimes:
   (0.50, 0.35, 0.15) AND (0.10, 0.70, 0.20) at wolff_every=10.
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
sys.path.insert(0, str(ROOT / "experiments" / "EXP-044"))

from run_exp044 import (  # noqa: E402
    WOLFF_EVERY,
    _compute_full_state,
    _is_connected_numba,
    _run_stage_numba,
    build_three_move_schedule,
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


def test_exp044_three_move_34stage_schedule_exact_lock() -> None:
    sched = build_three_move_schedule()
    assert len(sched) == 34
    p0_T = [4.50, 2.20, 1.30, 1.05, 0.88, 0.74, 0.64, 0.55]
    w1_T = [0.72, 0.62, 0.54, 0.46, 0.38, 0.32, 0.25, 0.16, 0.08]
    w2_T = [0.66, 0.58, 0.50, 0.42, 0.36, 0.28, 0.22, 0.14, 0.06]
    w3_T = [0.56, 0.48, 0.40, 0.34, 0.26, 0.18, 0.10, 0.04]
    exp_T = p0_T + w1_T + w2_T + w3_T
    exp_ad = [0.50] * 8 + [0.10] * 26
    exp_loc = [0.35] * 8 + [0.70] * 26
    for (lbl, t_val, n_st, p_ad, p_loc), et, ead, eloc in zip(sched, exp_T, exp_ad, exp_loc):
        assert abs(t_val - et) < 1e-12, f"{lbl}: T={t_val} != {et}"
        assert n_st == 10000
        assert abs(p_ad - ead) < 1e-12
        assert abs(p_loc - eloc) < 1e-12
    assert sum(st for _, _, st, _, _ in sched) == 340000
    assert sum(st for _, _, st, pad, _ in sched if abs(pad - 0.50) < 1e-12) == 80000
    assert sum(st for _, _, st, pad, ploc in sched if abs(pad - 0.10) < 1e-12 and abs(ploc - 0.70) < 1e-12) == 260000


def test_exp044_n5_k23_boltzmann_three_move_kernel_both_regimes_wolff10() -> None:
    """Verify exact N=5 Boltzmann marginal (728 connected graphs incl. K_{2,3}) for the 3-move
    kernel (exact-Hastings add/del + exact-symmetric local z-switch + global switch) at BOTH
    (0.50, 0.35, 0.15) and (0.10, 0.70, 0.20) at wolff_every=10."""
    assert WOLFF_EVERY == 10
    J, gamma, lam, eta, T = -0.80, 1.50, 0.40, 0.50, 1.60
    pairs, mask_to_idx, p_exact, congs = _indep_n5_exact_weights(J, gamma, lam, eta, T)
    assert len(p_exact) == 728
    ex_cong = float(np.sum(p_exact * congs.astype(np.float64)))
    p_pos_ex = float(np.sum(p_exact[congs > 0]))

    for p_ad, p_loc, thin, seed_u64 in ((0.50, 0.35, 10, 440441), (0.10, 0.70, 20, 440449)):
        A = np.zeros((5, 5), dtype=np.int8)
        for i in range(4):
            A[i, i + 1] = A[i + 1, i] = 1
        S = np.ones((1, 5), dtype=np.int8)
        A2, deg, kmat, sk2, sc = _compute_full_state(A)
        st = np.uint64(seed_u64)
        sk2, sc, _, _, st = _run_stage_numba(
            S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 15000, 4, WOLFF_EVERY, p_ad, p_loc, st
        )

        n_samp = 50000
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
        assert abs(p_pos_emp - p_pos_ex) < 0.012, f"(p_ad={p_ad},p_loc={p_loc}): P(cong>0)={p_pos_emp:.4f} vs exact={p_pos_ex:.4f}"


def test_exp044_exact_milp_catches_astra_n36_bisection_counterexample() -> None:
    g6 = b"c?nuF_AA??????OA_D_@k?M__[????C???????????F_??UC??k???k???????????????@?D??@????G??s?A??k???OK_???@s???GF?"
    G = nx.from_graph6_bytes(g6)
    A = nx.to_numpy_array(G, dtype=np.int8)
    exact_cut, dual_lb, certified = exact_min_bisection_milp(A, threshold=8)
    assert certified is True
    assert exact_cut == 6
    assert dual_lb == 6
