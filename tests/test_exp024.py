"""Unit tests for EXP-024 single-rule co-evolving spin-graph Hamiltonian and
exact numerical verification of Propositions 1 & 2 in
mathematics/proofs/coevolving_spin_graph_fragmentation.md.
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-024"))

from run_exp024 import (  # noqa: E402
    _apply_edge_toggle,
    _delta_edge,
    _delta_spin,
    _run_stage_numba,
    brute_force_energy,
    count_triangles_and_squares,
)


def _exact_ising_Z(A: np.ndarray, beta_J: float) -> float:
    """Exact 2^N Ising partition function sum_{S in {-1,1}^N} exp(beta_J sum_{i<j} A_ij S_i S_j)."""
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    mask = A[iu, iv] != 0
    eu, ev = iu[mask], iv[mask]
    # Enumerate all 2^n spin configurations
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins = 2 * bits - 1  # shape (2^n, n)
    if len(eu) == 0:
        return float(1 << n)
    pair_sum = np.sum(spins[:, eu] * spins[:, ev], axis=1, dtype=np.float64)
    return float(np.sum(np.exp(beta_J * pair_sum)))


def test_incremental_delta_H_matches_brute_force() -> None:
    """Verify incremental spin-flip and edge-toggle dH and cn updates to < 1e-12
    across 500 random spin flips and 500 random edge toggles."""
    rng = np.random.default_rng(20261227)
    n, q = 14, 4
    upper = np.triu(rng.random((n, n)) < 0.35, k=1)
    A = (upper | upper.T).astype(np.int8)
    S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(q, n))
    deg = A.sum(axis=1).astype(np.int32)
    cn = (A.astype(np.int32) @ A.astype(np.int32)).astype(np.int32)
    np.fill_diagonal(cn, 0)

    J, lam, kappa = -0.60, 2.50, 1.50
    E_cur = brute_force_energy(S, A, J, lam, kappa)

    # 500 random spin flips
    for _ in range(500):
        alpha = int(rng.integers(0, q))
        i = int(rng.integers(0, n))
        dH_inc = _delta_spin(S, A, J, alpha, i)
        S[alpha, i] = -S[alpha, i]
        E_new = brute_force_energy(S, A, J, lam, kappa)
        assert abs((E_new - E_cur) - dH_inc) < 1e-12
        E_cur = E_new

    # 500 random edge toggles
    for _ in range(500):
        i = int(rng.integers(0, n))
        j = int(rng.integers(0, n - 1))
        if j >= i:
            j += 1
        if i > j:
            i, j = j, i
        dH_inc = _delta_edge(S, A, deg, cn, J, lam, kappa, i, j)
        _apply_edge_toggle(A, deg, cn, i, j)
        E_new = brute_force_energy(S, A, J, lam, kappa)
        assert abs((E_new - E_cur) - dH_inc) < 1e-12
        E_cur = E_new

        cn_exact = A.astype(np.int32) @ A.astype(np.int32)
        np.fill_diagonal(cn_exact, 0)
        assert np.array_equal(cn, cn_exact)
        assert np.array_equal(deg, A.sum(axis=1))


def test_triangle_and_square_counts_exact() -> None:
    """Verify exact triangle and simple 4-cycle counts on C4, K5, K_{4,4}, and 4x4 torus."""
    # C4: 0 triangles, 1 square
    G_c4 = nx.cycle_graph(4)
    assert count_triangles_and_squares(nx.to_numpy_array(G_c4, dtype=np.int8)) == (0, 1)

    # K5: C(5,3)=10 triangles, C(5,4)*3=15 squares
    G_k5 = nx.complete_graph(5)
    assert count_triangles_and_squares(nx.to_numpy_array(G_k5, dtype=np.int8)) == (10, 15)

    # K_{4,4}: 0 triangles, C(4,2)^2 = 36 squares
    G_k44 = nx.complete_bipartite_graph(4, 4)
    assert count_triangles_and_squares(nx.to_numpy_array(G_k44, dtype=np.int8)) == (0, 36)

    # 4x4 periodic torus: 0 triangles, 16 plaquettes + 8 wrapping 4-cycles = 24 squares
    G_t4 = nx.grid_2d_graph(4, 4, periodic=True)
    # Verify via brute-force simple 4-cycle enumeration on 4x4 torus
    A_t4 = nx.to_numpy_array(G_t4, dtype=np.int8)
    n_tri, n_sq = count_triangles_and_squares(A_t4)
    assert n_tri == 0
    # Brute-force count of 4-cycles: unordered subsets of 4 vertices with 4-cycle
    bf_sq = 0
    nodes = list(range(16))
    for comb in itertools.combinations(nodes, 4):
        a, b, c, d = comb
        # 3 distinct cyclic orderings of 4 vertices
        for p0, p1, p2, p3 in ((a, b, c, d), (a, b, d, c), (a, c, b, d)):
            if A_t4[p0, p1] and A_t4[p1, p2] and A_t4[p2, p3] and A_t4[p3, p0]:
                bf_sq += 1
    assert n_sq == bf_sq == 24


def test_propositions_1_and_2_exact_partition_functions() -> None:
    """Exact 2^N partition function verification of Propositions 1 & 2 on small regular graphs.

    Proposition 1 (d0=2, N=6): disjoint 2*K_3 uniquely maximizes Z(G; +beta J)
    over all 2-regular 6-vertex graphs ({2*K_3, C_6}) at both small and large beta J.

    Proposition 2 (d0=3, N=6 and d0=2, N=8):
      - For d0=2, N=8, all 2-regular graphs are {C_8, C_5+C_3, 2*C_4}; 2*C_4 = 2*K_{2,2}
        uniquely maximizes Z(G; -beta |J|) at both small and large beta |J|.
      - For d0=3, N=6, all simple 3-regular graphs are {K_{3,3}, triangular prism};
        K_{3,3} uniquely maximizes Z(G; -beta |J|) at both small and large beta |J|.
    """
    # Proposition 1: d0=2, N=6 -> 2*K_3 vs C_6
    G_2k3 = nx.disjoint_union(nx.complete_graph(3), nx.complete_graph(3))
    G_c6 = nx.cycle_graph(6)
    A_2k3 = nx.to_numpy_array(G_2k3, dtype=np.int8)
    A_c6 = nx.to_numpy_array(G_c6, dtype=np.int8)
    for bJ in (0.05, 0.20, 1.50, 3.00):
        assert _exact_ising_Z(A_2k3, bJ) > _exact_ising_Z(A_c6, bJ)

    # Proposition 2 (d0=2, N=8): 2*K_{2,2} (= 2*C_4) vs C_8 vs C_5 + C_3
    G_2c4 = nx.disjoint_union(nx.cycle_graph(4), nx.cycle_graph(4))
    G_c8 = nx.cycle_graph(8)
    G_c5c3 = nx.disjoint_union(nx.cycle_graph(5), nx.cycle_graph(3))
    A_2c4 = nx.to_numpy_array(G_2c4, dtype=np.int8)
    A_c8 = nx.to_numpy_array(G_c8, dtype=np.int8)
    A_c5c3 = nx.to_numpy_array(G_c5c3, dtype=np.int8)
    for bJ in (-0.05, -0.20, -1.50, -3.00):
        z_2c4 = _exact_ising_Z(A_2c4, bJ)
        assert z_2c4 > _exact_ising_Z(A_c8, bJ)
        assert z_2c4 > _exact_ising_Z(A_c5c3, bJ)

    # Proposition 2 (d0=3, N=6): K_{3,3} vs triangular prism (only 2 simple 3-regular graphs on N=6)
    G_k33 = nx.complete_bipartite_graph(3, 3)
    G_prism = nx.circular_ladder_graph(3)
    A_k33 = nx.to_numpy_array(G_k33, dtype=np.int8)
    A_prism = nx.to_numpy_array(G_prism, dtype=np.int8)
    for bJ in (-0.05, -0.20, -1.50, -3.00):
        assert _exact_ising_Z(A_k33, bJ) > _exact_ising_Z(A_prism, bJ)


def test_numba_stage_preserves_cn_and_deg_invariants() -> None:
    """Verify _run_stage_numba compiles cleanly and preserves exact A symmetry, deg, and cn."""
    rng = np.random.default_rng(777)
    n, q = 12, 4
    upper = np.triu(rng.random((n, n)) < 0.3, k=1)
    A = (upper | upper.T).astype(np.int8)
    S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(q, n))
    deg = A.sum(axis=1).astype(np.int32)
    cn = (A.astype(np.int32) @ A.astype(np.int32)).astype(np.int32)
    np.fill_diagonal(cn, 0)
    sp, sa, ep, ea, st = _run_stage_numba(S, A, deg, cn, -0.6, 2.5, 1.5, 0.8, 25, np.uint64(98765))
    # Verify chained stage call with uint64 cast works even when MSB is set
    sp2, sa2, ep2, ea2, _ = _run_stage_numba(
        S, A, deg, cn, -0.6, 2.5, 1.5, 1.2, 5, np.uint64(int(st) | (1 << 63))
    )
    assert sp2 == 5 * q * n and ep2 == 5 * n
    assert 0 <= sa2 <= sp2 and 0 <= ea2 <= ep2
    assert sp == 25 * q * n
    assert ep == 25 * n
    assert 0 <= sa <= sp and 0 <= ea <= ep
    assert np.array_equal(A, A.T) and np.all(np.diag(A) == 0)
    assert np.array_equal(deg, A.sum(axis=1))
    cn_exact = A.astype(np.int32) @ A.astype(np.int32)
    np.fill_diagonal(cn_exact, 0)
    assert np.array_equal(cn, cn_exact)

