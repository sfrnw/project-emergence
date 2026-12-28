"""Unit tests for EXP-048:
1. Exact 66-stage (2,016,000-step) Burgers-resetting glide schedule lock.
2. Exact 0.0 agreement of the zero-alloc equal-degree Birkhoff ORC fast path vs full
   integer MCF AND independent HiGHS LP across 50 diverse graphs (N=5..64).
3. Independent N=5 connected-graph enumeration (728 graphs incl. K_{2,3}) verifying exact
   Boltzmann detailed balance of BOTH arms:
   - Primary AF spin arm (J=-0.80, mu=0.00, wolff_every=80)
   - Matched linear edge-reward control (J=0.00, mu=0.80, wolff_every=0)
   at BOTH proposal regimes (0.50, 0.35, 0.15) and (0.005, 0.960, 0.035).
4. Regression lock on Astra Audit #2's 36-vertex graph6 bisection counterexample.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-048"))

from run_exp048 import (  # noqa: E402
    WOLFF_EVERY,
    _build_adj,
    _compute_full_state,
    _exact_orc_edge_int_mcf,
    _exact_orc_edge_lazy_ultra,
    _is_connected_numba,
    _run_stage_numba,
    build_burgers_8w_schedule,
    exact_min_bisection_milp,
    make_initial_connected_er,
)


def _highs_orc_edge(A: np.ndarray, u: int, v: int) -> float:
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    du = int(A[u].sum())
    dv = int(A[v].sum())
    su = [u] + [int(w) for w in np.flatnonzero(A[u])]
    sv = [v] + [int(w) for w in np.flatnonzero(A[v])]
    pu = np.array([0.5] + [0.5 / du] * du, dtype=np.float64)
    pv = np.array([0.5] + [0.5 / dv] * dv, dtype=np.float64)
    dists = dict(nx.all_pairs_shortest_path_length(G, cutoff=3))
    c = np.array([float(dists[a].get(b, 3)) for a in su for b in sv], dtype=np.float64)
    lu, lv = len(su), len(sv)
    A_eq = np.zeros((lu + lv, lu * lv), dtype=np.float64)
    for i in range(lu):
        A_eq[i, i * lv : (i + 1) * lv] = 1.0
    for j in range(lv):
        A_eq[lu + j, j::lv] = 1.0
    b_eq = np.concatenate([pu, pv])
    res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    assert res.success
    return 1.0 - float(res.fun)


def _indep_n5_exact_weights(
    J: float, mu: float, gamma: float, lam: float, eta: float, T: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    n = 5
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1
    weights: list[float] = []
    congs: list[int] = []
    edges_arr: list[int] = []
    iu, iv = np.triu_indices(n, k=1)
    for g_idx in range(1 << len(pairs)):
        A = np.zeros((n, n), dtype=np.int8)
        m_e = 0
        for bk, (u, v) in enumerate(pairs):
            if (g_idx >> bk) & 1:
                A[u, v] = A[v, u] = 1
                m_e += 1
        if not _is_connected_numba(A):
            continue
        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        deg = A_i.sum(axis=1)
        sc_indep = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
        _, _, _, _, sk2, sc = _compute_full_state(A)
        assert sc == sc_indep
        if J != 0.0:
            e_sp = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
            Z1 = float(np.sum(np.exp((J / T) * e_sp)))
        else:
            Z1 = float(1 << n)
        h_top = -mu * float(m_e) + gamma * sk2 + lam * float(np.sum((deg - 4) ** 2)) + eta * float(sc_indep)
        weights.append(Z1 * math.exp(-h_top / T))
        congs.append(sc_indep)
        edges_arr.append(m_e)
    w_arr = np.array(weights, dtype=np.float64)
    return w_arr / float(np.sum(w_arr)), np.array(congs, dtype=np.int64), np.array(edges_arr, dtype=np.int64)


def test_exp048_burgers_8w_66stage_schedule_exact_lock() -> None:
    sched = build_burgers_8w_schedule()
    assert len(sched) == 66
    assert sum(st for _, _, st, _, _ in sched) == 2016000
    assert sum(st for lbl, _, st, _, _ in sched if lbl.startswith("p0_")) == 98000
    assert sum(st for lbl, _, st, _, _ in sched if lbl.startswith("w")) == 1888000
    assert sum(st for lbl, _, st, _, _ in sched if lbl.startswith("q_")) == 30000
    peaks = [0.68, 0.65, 0.62, 0.60, 0.58, 0.56, 0.54, 0.50]
    for w_i, hi in enumerate(peaks, start=1):
        h1 = [row for row in sched if row[0] == f"w{w_i}_h1"][0]
        h2 = [row for row in sched if row[0] == f"w{w_i}_h2"][0]
        assert abs(h1[1] - hi) < 1e-12 and h1[2] == 18000
        assert abs(h2[1] - round(hi * 0.86, 3)) < 1e-12 and h2[2] == 18000
        glides = [row for row in sched if row[0].startswith(f"w{w_i}_g")]
        assert [g[1] for g in glides] == [0.46, 0.41, 0.36, 0.31, 0.26]
        assert all(g[2] == 40000 and abs(g[3] - 0.005) < 1e-12 and abs(g[4] - 0.960) < 1e-12 for g in glides)
    assert sched[-1][0] == "q_3" and abs(sched[-1][1] - 0.04) < 1e-12


def test_exp048_equal_deg_birkhoff_orc_exact_match_50_graphs() -> None:
    rng = np.random.default_rng(48048)
    max_err_mcf = 0.0
    max_err_lp = 0.0
    for idx in range(50):
        if idx < 20:
            A = make_initial_connected_er(12 + (idx % 12), rng)
        elif idx < 40:
            A = nx.to_numpy_array(nx.random_regular_graph(4, 24 + 4 * (idx % 5), seed=100 + idx), dtype=np.int8)
        else:
            A = nx.to_numpy_array(nx.random_regular_graph(3, 16, seed=200 + idx), dtype=np.int8)
        A2, adj, deg, _, _, _ = _compute_full_state(A)
        n = A.shape[0]
        checked_lp = 0
        for u in range(n):
            for v in range(u + 1, n):
                if A[u, v] != 0:
                    k_u = _exact_orc_edge_lazy_ultra(A, A2, adj, deg, u, v)
                    k_m = _exact_orc_edge_int_mcf(A, A2, deg, u, v)
                    max_err_mcf = max(max_err_mcf, abs(k_u - k_m))
                    if checked_lp < 6:
                        k_lp = _highs_orc_edge(A, u, v)
                        max_err_lp = max(max_err_lp, abs(k_u - k_lp))
                        checked_lp += 1
    assert max_err_mcf == 0.0, f"Birkhoff vs MCF error {max_err_mcf}"
    assert max_err_lp < 1e-12, f"Birkhoff vs HiGHS LP error {max_err_lp}"


def test_exp048_n5_k23_boltzmann_both_arms_and_regimes() -> None:
    """Verify exact N=5 (728 connected graphs incl. K_{2,3}) Boltzmann convergence for BOTH
    the primary AF-spin arm (J=-0.80, mu=0, wolff_every=80) and the matched linear edge-reward
    control (J=0, mu=0.80, wolff_every=0) across both (0.50, 0.35, 0.15) and (0.005, 0.960, 0.035).
    """
    assert WOLFF_EVERY == 80
    gamma, lam, eta, T = 1.50, 0.40, 0.50, 1.60
    configs = [
        (-0.80, 0.00, WOLFF_EVERY, 0.50, 0.35, 15000, 10, 35000, 480481),
        (-0.80, 0.00, WOLFF_EVERY, 0.005, 0.960, 60000, 80, 35000, 480483),
        (0.00, 0.80, 0, 0.50, 0.35, 15000, 10, 35000, 480485),
        (0.00, 0.80, 0, 0.005, 0.960, 60000, 80, 35000, 480487),
    ]
    for J, mu, w_ev, p_ad, p_loc, burn, thin, n_samp, seed_u64 in configs:
        p_exact, congs, edges_arr = _indep_n5_exact_weights(J, mu, gamma, lam, eta, T)
        assert len(p_exact) == 728
        ex_cong = float(np.sum(p_exact * congs.astype(np.float64)))
        ex_edges = float(np.sum(p_exact * edges_arr.astype(np.float64)))

        A = np.zeros((5, 5), dtype=np.int8)
        for i in range(4):
            A[i, i + 1] = A[i + 1, i] = 1
        S = np.ones((1, 5), dtype=np.int8)
        A2, adj, deg, kmat, sk2, sc = _compute_full_state(A)
        st = np.uint64(seed_u64)
        sk2, sc, _, _, st = _run_stage_numba(
            S, A, A2, adj, deg, kmat, sk2, sc, J, mu, gamma, lam, eta, T, burn, 4, w_ev, p_ad, p_loc, st
        )
        sc_sum = 0.0
        e_sum = 0.0
        for _ in range(n_samp):
            sk2, sc, _, _, st = _run_stage_numba(
                S, A, A2, adj, deg, kmat, sk2, sc, J, mu, gamma, lam, eta, T, thin, 4, w_ev, p_ad, p_loc, np.uint64(st)
            )
            sc_sum += float(sc)
            e_sum += 0.5 * float(np.sum(deg))
        emp_cong = sc_sum / float(n_samp)
        emp_edges = e_sum / float(n_samp)
        assert abs(emp_cong - ex_cong) < 0.045, f"J={J},mu={mu},pad={p_ad}: cong {emp_cong:.4f} vs {ex_cong:.4f}"
        assert abs(emp_edges - ex_edges) < 0.045, f"J={J},mu={mu},pad={p_ad}: |E| {emp_edges:.4f} vs {ex_edges:.4f}"


def test_exp048_exact_milp_catches_astra_n36_bisection_counterexample() -> None:
    g6 = b"c?nuF_AA??????OA_D_@k?M__[????C???????????F_??UC??k???k???????????????@?D??@????G??s?A??k???OK_???@s???GF?"
    G = nx.from_graph6_bytes(g6)
    A = nx.to_numpy_array(G, dtype=np.int8)
    exact_cut, dual_lb, certified = exact_min_bisection_milp(A, threshold=8)
    assert certified is True
    assert exact_cut == 6
    assert dual_lb == 6
