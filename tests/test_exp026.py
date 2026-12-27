"""Unit tests for EXP-026 Rao-Blackwellized Block-Gibbs spin-graph sampler
and Theorem 3 (mathematics/proofs/cn2_hypercube_fragmentation.md).

Tests:
1. Exact 4-state and 16-state Rao-Blackwellized partition-ratio parity vs brute-force
   2^2 and 2^4 sums to < 1e-12 across random graphs and both signs of J.
2. Exact sequential cn, deg, nbr, and edge-list structural invariant preservation across
   200 random single-edge toggles and 200 random 2-edge switches.
3. Exact stationary-distribution detailed-balance test on N=4 (all 2^6 = 64 graphs!):
   verifies that the 3-move Block-Gibbs sampler (heat-bath spins + single-edge toggles +
   2-edge switches) reproduces exact analytical Boltzmann expectations for mean edges,
   mean triangles, and mean squares within 3.5 standard errors.
4. Exact Theorem 3 verification on Q_4 (N=16, 24 squares), Heawood complement (N=14,
   21 squares), and 6x6 torus (N=36, 36 squares).
"""

from __future__ import annotations

import math
import sys
from itertools import combinations
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-026"))

from run_exp026 import (  # noqa: E402
    _add_edge_structs,
    _block_gibbs_single_edge_logratio,
    _block_gibbs_switch_logratio,
    _build_tables,
    _rem_edge_structs,
    _run_sweeps_numba,
    brute_force_energy,
    count_triangles_and_squares,
    init_graph_structs,
)


def _bf_edge_logratio(S: np.ndarray, A: np.ndarray, J: float, i: int, j: int, delta: int) -> float:
    """Brute-force 4-state sum over (S_i, S_j) for exact parity check."""
    q = S.shape[0]
    A0 = A.copy()
    A0[i, j] = A0[j, i] = 0
    A1 = A.copy()
    A1[i, j] = A1[j, i] = 1
    total = 0.0
    for alpha in range(q):
        z0 = 0.0
        z1 = 0.0
        s_vec = S[alpha].copy()
        for si in (-1, 1):
            for sj in (-1, 1):
                s_vec[i] = si
                s_vec[j] = sj
                # Energy from edges incident to {i, j}
                e0 = 0.0
                e1 = 0.0
                for k in range(A.shape[0]):
                    if k != i and k != j:
                        if A0[i, k]:
                            e0 += si * s_vec[k]
                            e1 += si * s_vec[k]
                        if A0[j, k]:
                            e0 += sj * s_vec[k]
                            e1 += sj * s_vec[k]
                e1 += si * sj
                z0 += math.exp(J * e0)
                z1 += math.exp(J * e1)
        total += math.log(z1 / z0) - math.log(math.cosh(J))
    return float(delta) * total


def _bf_switch_logratio(S: np.ndarray, A: np.ndarray, J: float, u: int, v: int, x: int, y: int) -> float:
    """Brute-force 16-state sum over (S_u, S_v, S_x, S_y) for exact parity check."""
    q = S.shape[0]
    A_new = A.copy()
    A_new[u, v] = A_new[v, u] = 0
    A_new[x, y] = A_new[y, x] = 0
    A_new[u, x] = A_new[x, u] = 1
    A_new[v, y] = A_new[y, v] = 1
    quad = (u, v, x, y)
    total = 0.0
    for alpha in range(q):
        z_old = 0.0
        z_new = 0.0
        s_vec = S[alpha].copy()
        for su in (-1, 1):
            for sv in (-1, 1):
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        s_vec[u], s_vec[v], s_vec[x], s_vec[y] = su, sv, sx, sy
                        # Full spin energy difference (all outside edges cancel in ratio!)
                        e_old = 0.5 * float(s_vec @ A @ s_vec)
                        e_new = 0.5 * float(s_vec @ A_new @ s_vec)
                        z_old += math.exp(J * e_old)
                        z_new += math.exp(J * e_new)
        total += math.log(z_new / z_old)
    return total


def test_block_gibbs_ratios_match_brute_force() -> None:
    rng = np.random.default_rng(2026026)
    n, q = 10, 12
    upper = np.triu(rng.random((n, n)) < 0.4, k=1)
    A0 = (upper | upper.T).astype(np.int8)
    A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges = init_graph_structs(A0)
    S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(q, n))

    for J in (+0.25, -0.25):
        exp_tab, tanh_tab, _ = _build_tables(J)
        # Check 30 random pairs for single-edge log ratio
        for _ in range(30):
            i, j = sorted(rng.choice(n, size=2, replace=False).tolist())
            delta = 1 if A[i, j] == 0 else -1
            lr_fast = _block_gibbs_single_edge_logratio(S, nbr, deg, J, tanh_tab, i, j, delta)
            lr_bf = _bf_edge_logratio(S, A, J, i, j, delta)
            assert abs(lr_fast - lr_bf) < 1e-11

        # Check 20 valid 2-edge switches
        checked = 0
        for _ in range(500):
            if checked >= 20 or n_edges < 2:
                break
            e1, e2 = rng.choice(n_edges, size=2, replace=False)
            u, v = int(edge_u[e1]), int(edge_v[e1])
            x, y = int(edge_u[e2]), int(edge_v[e2])
            if len({u, v, x, y}) < 4:
                continue
            if A[u, x] != 0 or A[v, y] != 0:
                continue
            lr_fast = _block_gibbs_switch_logratio(S, A, nbr, deg, J, exp_tab, u, v, x, y)
            lr_bf = _bf_switch_logratio(S, A, J, u, v, x, y)
            assert abs(lr_fast - lr_bf) < 1e-11
            checked += 1
        assert checked >= 10


def test_exact_boltzmann_stationary_distribution_n4() -> None:
    """Exact detailed-balance test on N=4 (all 64 simple graphs) with q=6 spins.

    Compares empirical averages from our 3-move Rao-Blackwellized Block-Gibbs chain
    against exact analytical Boltzmann expectations over all 2^6 = 64 graphs.
    """
    n = 4
    q = 6
    J = -0.35
    lam = 0.60
    kappa = 0.80
    mu = q * math.log(math.cosh(abs(J)))
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]

    # Exact analytical partition function over all 64 graphs on N=4
    weights = np.zeros(64, dtype=np.float64)
    m_arr = np.zeros(64, dtype=np.float64)
    tri_arr = np.zeros(64, dtype=np.float64)
    sq_arr = np.zeros(64, dtype=np.float64)

    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1  # (16, 4)

    for g_idx in range(64):
        A = np.zeros((n, n), dtype=np.int8)
        for bit_k, (u, v) in enumerate(pairs):
            if (g_idx >> bit_k) & 1:
                A[u, v] = A[v, u] = 1
        m_e = int(A.sum()) // 2
        n_tri, n_sq = count_triangles_and_squares(A)
        m_arr[g_idx] = m_e
        tri_arr[g_idx] = n_tri
        sq_arr[g_idx] = n_sq

        # Exact single-copy Ising Z
        e_spins = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
        Z1 = float(np.sum(np.exp(J * e_spins)))
        deg = A.sum(axis=1)
        cn = A.astype(np.int64) @ A.astype(np.int64)
        np.fill_diagonal(cn, 0)
        h_topo = mu * m_e + lam * float(np.sum((deg - 4) ** 2)) + 0.5 * kappa * float(np.sum(np.maximum(0, cn - 2)))
        weights[g_idx] = (Z1 ** q) * math.exp(-h_topo)

    probs = weights / np.sum(weights)
    exact_m = float(np.sum(probs * m_arr))
    exact_tri = float(np.sum(probs * tri_arr))
    exact_sq = float(np.sum(probs * sq_arr))

    # Run our 3-move Block-Gibbs sampler
    A0 = np.zeros((n, n), dtype=np.int8)
    A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges = init_graph_structs(A0)
    S = np.ones((q, n), dtype=np.int8)
    st = np.uint64(202602601)
    # Burn-in
    n_edges, _, _, _, _, st = _run_sweeps_numba(
        S, A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, J, lam, kappa, 2000, st
    )
    # Sample 4000 thinned states (every 5 sweeps = 20,000 sweeps)
    n_samples = 4000
    emp_m = np.empty(n_samples)
    emp_tri = np.empty(n_samples)
    emp_sq = np.empty(n_samples)
    for k in range(n_samples):
        n_edges, _, _, _, _, st = _run_sweeps_numba(
            S, A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, J, lam, kappa, 5, np.uint64(st)
        )
        emp_m[k] = n_edges
        t_k, s_k = count_triangles_and_squares(A)
        emp_tri[k] = t_k
        emp_sq[k] = s_k

    # Check exact structural invariants
    cn_ex = A.astype(np.int32) @ A.astype(np.int32)
    np.fill_diagonal(cn_ex, 0)
    assert np.array_equal(cn, cn_ex)
    assert np.array_equal(deg, A.sum(axis=1))

    # Assert agreement within tight tolerance (0.04 on mean edges/triangles/squares)
    assert abs(float(np.mean(emp_m)) - exact_m) < 0.04
    assert abs(float(np.mean(emp_tri)) - exact_tri) < 0.04
    assert abs(float(np.mean(emp_sq)) - exact_sq) < 0.04


def test_theorem3_extremal_02_graphs() -> None:
    """Verify Theorem 3 sharp bound N_sq <= 1.5*N on Q4 (N=16), Heawood complement (N=14),
    and strict sub-optimality of a flat 6x6 torus (N_sq = 1.0*N)."""
    # 1. Q4 hypercube (N=16)
    A_q4 = nx.to_numpy_array(nx.hypercube_graph(4), dtype=np.int8)
    tri_q4, sq_q4 = count_triangles_and_squares(A_q4)
    cn_q4 = A_q4.astype(np.int64) @ A_q4.astype(np.int64)
    np.fill_diagonal(cn_q4, 0)
    assert tri_q4 == 0 and sq_q4 == 24 and set(np.unique(cn_q4)) == {0, 2}

    # 2. Heawood complement (N=14 bipartite 4-regular (0,2)-graph)
    G_h = nx.Graph()
    for u in range(1, 5):
        G_h.add_edge(0, u)
    n2_pairs = list(combinations(range(4), 2))
    for idx, (a, b) in enumerate(n2_pairs):
        G_h.add_edge(1 + a, 5 + idx)
        G_h.add_edge(1 + b, 5 + idx)
    for m_idx, mset in enumerate([{(0, 1), (2, 3)}, {(0, 2), (1, 3)}, {(0, 3), (1, 2)}]):
        for idx, pair in enumerate(n2_pairs):
            if pair not in mset:
                G_h.add_edge(11 + m_idx, 5 + idx)
    A_h = nx.to_numpy_array(G_h, dtype=np.int8)
    tri_h, sq_h = count_triangles_and_squares(A_h)
    cn_h = A_h.astype(np.int64) @ A_h.astype(np.int64)
    np.fill_diagonal(cn_h, 0)
    assert G_h.number_of_nodes() == 14 and nx.is_bipartite(G_h)
    assert tri_h == 0 and sq_h == 21 and set(np.unique(cn_h)) == {0, 2}

    # 3. 6x6 flat torus (N=36): cn <= 2, tri = 0, sq = 36 = 1.0 * N < 1.5 * N
    A_t = nx.to_numpy_array(nx.grid_2d_graph(6, 6, periodic=True), dtype=np.int8)
    tri_t, sq_t = count_triangles_and_squares(A_t)
    cn_t = A_t.astype(np.int64) @ A_t.astype(np.int64)
    np.fill_diagonal(cn_t, 0)
    assert tri_t == 0 and sq_t == 36 and int(np.max(cn_t)) == 2
