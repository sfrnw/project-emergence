"""Unit tests for EXP-040 (Amendment 1):
1. Exact 31-stage damped 3-wave cyclic warm schedule lock (all 31 (stage, T, steps) entries verbatim,
   180,000/280,000 = 64.29% in T in [0.28, 0.80] and 200,000/280,000 = 71.43% in [0.24, 0.80]).
2. Exact N=4 coupled Boltzmann smoke test (TVD < 0.012 across 38 connected graphs).
3. Independent N=5 connected-graph enumeration (728 graphs INCLUDING K_{2,3} with cn=3, sum_cong=1)
   testing exact eta-sensitive Boltzmann marginal & exact K_{2,3} relative-weight shift exp(-0.5/T)
   between eta=0.50 and eta=1.00 at the actual wolff_every=10 cadence!
4. Regression lock on Astra Audit #2's 36-vertex graph6 counterexample proving exact_min_bisection_milp
   certifies exact_cut == 6 (dual_lb == 6 < 8) where the Fiedler-KL heuristic false-passed at 8.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-040"))

from run_exp040 import (  # noqa: E402
    P_ADD_DEL,
    WOLFF_EVERY,
    _compute_full_state,
    _is_connected_numba,
    _run_stage_numba,
    build_cyclic_warm_schedule,
    compute_balanced_cuts,
    exact_min_bisection_milp,
)


def _indep_n_graph_exact_weights(
    n: int, J: float, gamma: float, lam: float, eta: float, T: float
) -> tuple[list[tuple[int, int]], dict[int, int], np.ndarray, np.ndarray]:
    """Independent exact enumeration of all connected labelled graphs on n vertices."""
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    m_pairs = len(pairs)
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1

    mask_to_idx: dict[int, int] = {}
    weights: list[float] = []
    congs: list[int] = []
    for g_idx in range(1 << m_pairs):
        A = np.zeros((n, n), dtype=np.int8)
        for bk, (u, v) in enumerate(pairs):
            if (g_idx >> bk) & 1:
                A[u, v] = A[v, u] = 1
        if not _is_connected_numba(A):
            continue
        mask_to_idx[g_idx] = len(weights)
        # Independently compute A2, deg, sum_cong (using _compute_full_state only for ORC sum_k2)
        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        deg = A_i.sum(axis=1)
        iu, iv = np.triu_indices(n, k=1)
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


def test_exp040_damped_cyclic_warm_schedule_exact_lock() -> None:
    """Lock all 31 explicit (stage, T, steps) entries and exact window fractions from Amendment 1."""
    sched = build_cyclic_warm_schedule()
    assert len(sched) == 31
    p0_expected = [float(x) for x in np.geomspace(6.50, 0.85, 6)]
    w1_expected = [0.80, 0.72, 0.64, 0.56, 0.48, 0.40, 0.32, 0.14]
    w2_expected = [0.66, 0.58, 0.50, 0.44, 0.38, 0.32, 0.24, 0.10]
    w3_expected = [0.54, 0.48, 0.42, 0.37, 0.32, 0.26, 0.18, 0.10, 0.04]
    expected_T = p0_expected + w1_expected + w2_expected + w3_expected
    expected_steps = [5000] * 6 + [10000] * 25
    for (lbl, t_val, n_st), exp_t, exp_s in zip(sched, expected_T, expected_steps):
        assert abs(t_val - exp_t) < 1e-12, f"Stage {lbl} T={t_val} != {exp_t}"
        assert n_st == exp_s, f"Stage {lbl} steps={n_st} != {exp_s}"
    tot_steps = sum(st for _, _, st in sched)
    assert tot_steps == 280000
    steps_028_080 = sum(st for _, T, st in sched if 0.28 <= T <= 0.80)
    steps_024_080 = sum(st for _, T, st in sched if 0.24 <= T <= 0.80)
    assert steps_028_080 == 180000
    assert steps_024_080 == 200000


def test_exp040_n4_boltzmann_smoke() -> None:
    """Verify exact N=4 Boltzmann marginal (38 connected graphs) with 80/20 kernel at wolff_every=10."""
    assert abs(P_ADD_DEL - 0.20) < 1e-12
    assert WOLFF_EVERY == 10
    n, J, gamma, lam, eta, T = 4, -1.20, 2.0, 0.70, 0.50, 1.50
    pairs, mask_to_idx, p_exact, _ = _indep_n_graph_exact_weights(n, J, gamma, lam, eta, T)
    assert len(p_exact) == 38

    A = np.zeros((n, n), dtype=np.int8)
    A[0, 1] = A[1, 0] = A[1, 2] = A[2, 1] = A[2, 3] = A[3, 2] = 1
    S = np.ones((1, n), dtype=np.int8)
    A2, deg, kmat, sk2, sc = _compute_full_state(A)
    st = np.uint64(4004051)
    sk2, sc, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 6000, 4, WOLFF_EVERY, P_ADD_DEL, st)

    n_samp = 40000
    counts = np.zeros(len(p_exact), dtype=np.int64)
    for _ in range(n_samp):
        sk2, sc, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 10, 4, WOLFF_EVERY, P_ADD_DEL, np.uint64(st))
        gm = 0
        for bk, (u, v) in enumerate(pairs):
            if A[u, v] != 0:
                gm |= 1 << bk
        counts[mask_to_idx[gm]] += 1
    tvd = 0.5 * float(np.sum(np.abs(counts / float(n_samp) - p_exact)))
    assert tvd < 0.012, f"N=4 TVD={tvd:.4f} >= 0.012"


def test_exp040_n5_k23_eta_sensitive_boltzmann_wolff10() -> None:
    """Verify exact eta-sensitive Boltzmann sampling on ALL 728 connected N=5 graphs (including K_{2,3}
    with sum_cong=1) at the actual wolff_every=10 cadence for BOTH eta=0.50 and eta=1.00."""
    n, J, gamma, lam, T = 5, -0.80, 1.50, 0.40, 1.60
    # Construct canonical K_{2,3} mask: parts {0,1} and {2,3,4}
    pairs5 = [(i, j) for i in range(n) for j in range(i + 1, n)]
    k23_mask = 0
    for bk, (u, v) in enumerate(pairs5):
        if (u in (0, 1) and v in (2, 3, 4)) or (v in (0, 1) and u in (2, 3, 4)):
            k23_mask |= 1 << bk

    emp_k23_ratio = {}
    exact_k23_ratio = {}
    for eta, seed_u64 in ((0.50, 500501), (1.00, 500509)):
        pairs, mask_to_idx, p_exact, congs = _indep_n_graph_exact_weights(n, J, gamma, lam, eta, T)
        assert len(p_exact) == 728
        k23_idx = mask_to_idx[k23_mask]
        assert congs[k23_idx] == 1, "K_{2,3} must have exact sum_cong == 1 (one pair with cn=3)"
        assert np.sum(congs > 0) > 0

        A = np.zeros((n, n), dtype=np.int8)
        for i in range(n - 1):
            A[i, i + 1] = A[i + 1, i] = 1
        S = np.ones((1, n), dtype=np.int8)
        A2, deg, kmat, sk2, sc = _compute_full_state(A)
        st = np.uint64(seed_u64)
        sk2, sc, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 10000, 4, WOLFF_EVERY, P_ADD_DEL, st)

        n_samp = 60000
        counts = np.zeros(len(p_exact), dtype=np.int64)
        sc_sum = 0.0
        for _ in range(n_samp):
            sk2, sc, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 10, 4, WOLFF_EVERY, P_ADD_DEL, np.uint64(st))
            gm = 0
            for bk, (u, v) in enumerate(pairs):
                if A[u, v] != 0:
                    gm |= 1 << bk
            counts[mask_to_idx[gm]] += 1
            sc_sum += float(sc)

        p_emp = counts.astype(np.float64) / float(n_samp)
        ex_cong = float(np.sum(p_exact * congs.astype(np.float64)))
        emp_cong = sc_sum / float(n_samp)
        assert abs(emp_cong - ex_cong) < 0.035, f"N=5 eta={eta}: emp_cong={emp_cong:.4f} vs exact={ex_cong:.4f}"

        # Compare total probability of congestion>0 states vs congestion==0 states
        p_pos_ex = float(np.sum(p_exact[congs > 0]))
        p_pos_emp = float(np.sum(p_emp[congs > 0]))
        assert abs(p_pos_emp - p_pos_ex) < 0.010, f"N=5 eta={eta}: P(cong>0)={p_pos_emp:.4f} vs exact={p_pos_ex:.4f}"

        # Compare exact K_{2,3} orbit (all sum_cong==1 graphs vs sum_cong==0 graphs)
        p_c1_ex = float(np.sum(p_exact[congs == 1]))
        p_c0_ex = float(np.sum(p_exact[congs == 0]))
        p_c1_emp = float(np.sum(p_emp[congs == 1]))
        p_c0_emp = float(np.sum(p_emp[congs == 0]))
        exact_k23_ratio[eta] = p_c1_ex / p_c0_ex
        emp_k23_ratio[eta] = p_c1_emp / p_c0_emp

    # Exact ratio of (P(cong==1)/P(cong==0)) between eta=1.00 and eta=0.50 MUST equal exp(-0.5 / T)
    expected_shift = math.exp(-0.50 / T)
    assert abs((exact_k23_ratio[1.00] / exact_k23_ratio[0.50]) - expected_shift) < 1e-12
    assert abs((emp_k23_ratio[1.00] / emp_k23_ratio[0.50]) - expected_shift) < 0.04


def test_exp040_exact_milp_catches_astra_n36_bisection_counterexample() -> None:
    """Lock Astra Audit #2's 36-vertex connected bipartite 4-regular counterexample where the old
    Fiedler-KL heuristic false-passed at 8 while the true minimum bisection is 6."""
    g6 = b"c?nuF_AA??????OA_D_@k?M__[????C???????????F_??UC??k???k???????????????@?D??@????G??s?A??k???OK_???@s???GF?"
    G = nx.from_graph6_bytes(g6)
    A = nx.to_numpy_array(G, dtype=np.int8)
    assert G.number_of_nodes() == 36 and G.number_of_edges() == 72
    assert nx.is_connected(G) and nx.is_bipartite(G) and nx.node_connectivity(G) == 3

    heur_cut, _ = compute_balanced_cuts(A)
    assert heur_cut >= 8  # Confirms why heuristic alone was unsafe!

    exact_cut, dual_lb, certified = exact_min_bisection_milp(A, threshold=8)
    assert certified is True
    assert exact_cut == 6
    assert dual_lb == 6
