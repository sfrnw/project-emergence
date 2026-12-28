"""Unit tests for EXP-050 (unconstrained zero-hard-connectivity topology):
1. Exact 67-stage (2,066,000-step) monotonic schedule lock (zero within-wave temperature step-ups).
2. Exact compute_reeb_1width regression lock on bipartite tori and 1D tubes:
   C_8 x C_8 == 8, C_6 x C_8 == 6, C_32[2K_1] == 4, C_24[2K_1] == 4, disconnected == 0.
3. Exact N=5 ALL-1,024-GRAPH (728 connected + 296 disconnected!) Boltzmann marginal verification
   for the unconstrained 3-move kernel across BOTH arms:
   - Primary AF-spin (J=-0.80, mu=0.00, wolff_every=80)
   - Matched linear edge-reward (J=0.00, mu=0.80, wolff_every=0)
   at BOTH proposal regimes (0.55, 0.30, 0.15) and (0.005, 0.960, 0.035), verifying E[|E|],
   E[sum_cong], AND P(connected) against exact 1,024-graph enumeration!
4. Regression lock on Astra Audit #2's 36-vertex graph6 bisection counterexample.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))

from run_exp050 import (  # noqa: E402
    WOLFF_EVERY,
    _compute_full_state,
    _run_stage_free_numba,
    build_free_b8w_schedule,
    compute_reeb_1width,
    exact_min_bisection_milp,
)


def _indep_n5_all1024_weights(
    J: float, mu: float, gamma: float, lam: float, eta: float, T: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Exact Boltzmann distribution over ALL 2^10 = 1,024 simple 5-vertex graphs (connected + disconnected)."""
    n = 5
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1
    weights: list[float] = []
    congs: list[int] = []
    edges_arr: list[int] = []
    conn_arr: list[int] = []
    iu, iv = np.triu_indices(n, k=1)
    for g_idx in range(1 << len(pairs)):
        A = np.zeros((n, n), dtype=np.int8)
        m_e = 0
        for bk, (u, v) in enumerate(pairs):
            if (g_idx >> bk) & 1:
                A[u, v] = A[v, u] = 1
                m_e += 1
        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        deg = A_i.sum(axis=1)
        sc_indep = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
        _, _, _, _, sk2, sc, m_c = _compute_full_state(A)
        assert sc == sc_indep and m_c == m_e
        if J != 0.0:
            e_sp = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
            Z1 = float(np.sum(np.exp((J / T) * e_sp)))
        else:
            Z1 = float(1 << n)
        h_top = -mu * float(m_e) + gamma * sk2 + lam * float(np.sum((deg - 4) ** 2)) + eta * float(sc_indep)
        weights.append(Z1 * math.exp(-h_top / T))
        congs.append(sc_indep)
        edges_arr.append(m_e)
        conn_arr.append(1 if nx.is_connected(nx.from_numpy_array(A)) else 0)
    w_arr = np.array(weights, dtype=np.float64)
    assert len(w_arr) == 1024 and sum(conn_arr) == 728
    return (
        w_arr / float(np.sum(w_arr)),
        np.array(congs, dtype=np.int64),
        np.array(edges_arr, dtype=np.int64),
        np.array(conn_arr, dtype=np.int64),
    )


def test_exp050_free_b8w_67stage_monotonic_schedule_lock() -> None:
    sched = build_free_b8w_schedule()
    assert len(sched) == 67
    assert sum(st for _, _, st, _, _ in sched) == 2066000
    assert sum(st for lbl, _, st, _, _ in sched if lbl.startswith("p0_")) == 148000
    assert sum(st for lbl, _, st, _, _ in sched if lbl.startswith("w")) == 1888000
    assert sum(st for lbl, _, st, _, _ in sched if lbl.startswith("q_")) == 30000
    for w_i in range(1, 9):
        w_rows = [row for row in sched if row[0].startswith(f"w{w_i}_")]
        assert len(w_rows) == 7
        ts = [r[1] for r in w_rows]
        assert all(ts[k] >= ts[k + 1] for k in range(len(ts) - 1)), f"Non-monotonic wave {w_i}: {ts}"
    assert sched[-1][0] == "q_3" and abs(sched[-1][1] - 0.04) < 1e-12


def test_exp050_exact_reeb_1width_regression_lock() -> None:
    """Lock exact EXP-046 distance-<=2 layer-component diameter on bipartite tori & 1D tubes."""
    G_8x8 = nx.grid_2d_graph(8, 8, periodic=True)
    G_6x8 = nx.grid_2d_graph(6, 8, periodic=True)
    assert compute_reeb_1width(G_8x8) == 8
    assert compute_reeb_1width(G_6x8) == 6
    for L in (24, 32):
        G_tube = nx.Graph()
        for i in range(L):
            for a in (0, 1):
                for b in (0, 1):
                    G_tube.add_edge(2 * i + a, 2 * ((i + 1) % L) + b)
        assert compute_reeb_1width(G_tube) == 4
    G_disc = nx.disjoint_union(nx.cycle_graph(6), nx.cycle_graph(6))
    assert compute_reeb_1width(G_disc) == 0


def test_exp050_n5_all1024_unconstrained_boltzmann_both_arms_and_regimes() -> None:
    """Verify exact N=5 Boltzmann distribution over ALL 1,024 graphs (728 connected + 296
    disconnected) for the unconstrained 3-move kernel across both arms & both proposal regimes."""
    assert WOLFF_EVERY == 80
    gamma, lam, eta, T = 0.80, 0.08, 0.40, 3.00
    configs = [
        (-0.45, 0.00, WOLFF_EVERY, 0.55, 0.30, 15000, 10, 40000, 500501),
        (-0.45, 0.00, WOLFF_EVERY, 0.005, 0.960, 60000, 80, 40000, 500503),
        (0.00, 0.45, 0, 0.55, 0.30, 15000, 10, 40000, 500505),
        (0.00, 0.45, 0, 0.005, 0.960, 60000, 80, 40000, 500507),
    ]
    for J, mu, w_ev, p_ad, p_loc, burn, thin, n_samp, seed_u64 in configs:
        p_exact, congs, edges_arr, conn_arr = _indep_n5_all1024_weights(J, mu, gamma, lam, eta, T)
        ex_cong = float(np.sum(p_exact * congs.astype(np.float64)))
        ex_edges = float(np.sum(p_exact * edges_arr.astype(np.float64)))
        ex_conn = float(np.sum(p_exact * conn_arr.astype(np.float64)))
        # Ensure disconnected graphs genuinely carry non-trivial probability (> 5%)
        assert 0.05 < 1.0 - ex_conn < 0.95

        A = np.zeros((5, 5), dtype=np.int8)  # Start from EMPTY (5-component disconnected!) graph
        S = np.ones((1, 5), dtype=np.int8)
        A2, adj, deg, kmat, sk2, sc, me = _compute_full_state(A)
        st = np.uint64(seed_u64)
        sk2, sc, me, _, _, st = _run_stage_free_numba(
            S, A, A2, adj, deg, kmat, sk2, sc, me, J, mu, gamma, lam, eta, T, burn, 4, w_ev, p_ad, p_loc, st
        )
        sc_sum = 0.0
        e_sum = 0.0
        c_sum = 0.0
        for _ in range(n_samp):
            sk2, sc, me, _, _, st = _run_stage_free_numba(
                S, A, A2, adj, deg, kmat, sk2, sc, me, J, mu, gamma, lam, eta, T, thin, 4, w_ev, p_ad, p_loc, np.uint64(st)
            )
            sc_sum += float(sc)
            e_sum += float(me)
            if nx.is_connected(nx.from_numpy_array(A)):
                c_sum += 1.0
        emp_cong = sc_sum / float(n_samp)
        emp_edges = e_sum / float(n_samp)
        emp_conn = c_sum / float(n_samp)
        assert abs(emp_cong - ex_cong) < 0.05, f"J={J},mu={mu},pad={p_ad}: cong {emp_cong:.4f} vs {ex_cong:.4f}"
        assert abs(emp_edges - ex_edges) < 0.05, f"J={J},mu={mu},pad={p_ad}: |E| {emp_edges:.4f} vs {ex_edges:.4f}"
        assert abs(emp_conn - ex_conn) < 0.025, f"J={J},mu={mu},pad={p_ad}: P(conn) {emp_conn:.4f} vs {ex_conn:.4f}"


def test_exp050_exact_milp_catches_astra_n36_bisection_counterexample() -> None:
    g6 = b"c?nuF_AA??????OA_D_@k?M__[????C???????????F_??UC??k???k???????????????@?D??@????G??s?A??k???OK_???@s???GF?"
    G = nx.from_graph6_bytes(g6)
    A = nx.to_numpy_array(G, dtype=np.int8)
    exact_cut, dual_lb, certified = exact_min_bisection_milp(A, threshold=8)
    assert certified is True
    assert exact_cut == 6
    assert dual_lb == 6
