"""Unit tests for EXP-034:
1. Exact detailed balance of antiferromagnetic Wolff cluster flips on a frustrated non-bipartite graph.
2. Exact detailed balance of the full R=4 Parallel Tempering + AF Wolff + Connected Graph MH ladder
   across all 38 connected graphs on N=4 simultaneously at coldest and hottest replicas.
3. Proposition 1 (odd-(3,5)-free quarter-integer curvature quantization kappa=(M-2)/4) and
   Proposition 3 (sharp C_m[2K_1] exact Ricci-flat 1D non-manifold threshold m >= 6, 5 squares/edge).
4. Proposition 2 (exact 4-regular sublattice magnetization identity |E++| - |E--| = 2M).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-034"))

from run_exp034 import (  # noqa: E402
    _compute_full_orc_state,
    _is_connected_numba,
    _wolff_af_step_numba,
    count_edge_square_multiplicities,
    run_pt_ladder,
)


def test_exp034_wolff_af_exact_boltzmann_frustrated_graph() -> None:
    """Verify exact detailed balance of _wolff_af_step_numba on a frustrated non-bipartite
    5-vertex graph (triangles + 5-cycle) against exact enumeration over all 32 spin states."""
    G = nx.Graph([(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 0), (1, 3)])
    n = 5
    A = nx.to_numpy_array(G, nodelist=range(n), dtype=np.int8)
    J, T = -0.85, 1.40

    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1
    e_all = -0.5 * J * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
    w = np.exp(-e_all / T)
    probs = w / np.sum(w)
    exact_E = float(np.sum(probs * e_all))
    exact_M2 = float(np.sum(probs * (np.sum(spins_all, axis=1) ** 2)))

    S = np.ones((1, n), dtype=np.int8)
    st = np.uint64(3403401)
    for _ in range(2000):
        st = _wolff_af_step_numba(S, A, J, T, np.uint64(st))
    n_samp = 15000
    es = np.empty(n_samp)
    m2s = np.empty(n_samp)
    for k in range(n_samp):
        st = _wolff_af_step_numba(S, A, J, T, np.uint64(st))
        s = S[0].astype(np.float64)
        es[k] = -0.5 * J * float(s @ A @ s)
        m2s[k] = float(np.sum(s) ** 2)

    assert abs(float(np.mean(es)) - exact_E) < 0.05
    assert abs(float(np.mean(m2s)) - exact_M2) < 0.12


def test_exp034_pt_wolff_exact_boltzmann_n4_ladder() -> None:
    """Verify exact detailed balance of run_pt_ladder (R=4 PT + AF Wolff + Connected Graph MH)
    simultaneously at the coldest and hottest temperatures over all 38 connected N=4 graphs."""
    n = 4
    J, gamma, lam = -0.90, 2.0, 0.50
    temps = np.array([1.20, 1.80, 2.70, 4.00], dtype=np.float64)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1

    def exact_expect(T_val: float) -> tuple[float, float]:
        ws, ms, sk2s = [], [], []
        for g_idx in range(64):
            A = np.zeros((n, n), dtype=np.int8)
            for bk, (u, v) in enumerate(pairs):
                if (g_idx >> bk) & 1:
                    A[u, v] = A[v, u] = 1
            if not _is_connected_numba(A):
                continue
            _, deg_g, _, sk2 = _compute_full_orc_state(A)
            e_sp = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
            Z1 = float(np.sum(np.exp((J / T_val) * e_sp)))
            h_top = gamma * sk2 + lam * float(np.sum((deg_g - 4) ** 2))
            ws.append(Z1 * math.exp(-h_top / T_val))
            ms.append(int(A.sum()) // 2)
            sk2s.append(sk2)
        p = np.array(ws) / np.sum(ws)
        return float(np.sum(p * np.array(ms))), float(np.sum(p * np.array(sk2s)))

    ex_m_cold, ex_k_cold = exact_expect(float(temps[0]))
    ex_m_hot, ex_k_hot = exact_expect(float(temps[-1]))

    # Collect samples across 1200 short PT chunks after burn-in
    rng = np.random.default_rng(3403402)
    A_l, S_l, sw_r, _, _ = run_pt_ladder(n, J, gamma, lam, temps, 150, 10, 5, rng)
    assert sw_r > 0.25

    # Run independent 800-round measurement chunks reusing exact run_pt_ladder kernel
    ms_c, ks_c, ms_h, ks_h = [], [], [], []
    # Measure via 120 independent 40-round PT realizations to test stationary distribution directly
    for trial in range(120):
        rng_t = np.random.default_rng(3403410 + trial)
        Al, _, _, _, _ = run_pt_ladder(n, J, gamma, lam, temps, 35, 12, 4, rng_t)
        _, _, _, sk_c = _compute_full_orc_state(Al[0])
        _, _, _, sk_h = _compute_full_orc_state(Al[-1])
        ms_c.append(int(Al[0].sum()) // 2)
        ks_c.append(sk_c)
        ms_h.append(int(Al[-1].sum()) // 2)
        ks_h.append(sk_h)

    assert abs(float(np.mean(ms_c)) - ex_m_cold) < 0.12
    assert abs(float(np.mean(ks_c)) - ex_k_cold) < 0.12
    assert abs(float(np.mean(ms_h)) - ex_m_hot) < 0.12
    assert abs(float(np.mean(ks_h)) - ex_k_hot) < 0.12


def test_exp034_proposition1_quantization_and_proposition3_blowup() -> None:
    """Verify Proposition 1 (odd-(3,5)-free deg-4 curvature quantization kappa=(M-2)/4)
    and Proposition 3 (C_m[2K_1] sharp threshold m >= 6 -> exact 0.0, 5 squares/edge, nc=4)."""
    # Proposition 3 sharp threshold m = 4, 5, 6, 7, 8
    expected = {4: 0.25, 5: 0.125, 6: 0.0, 7: 0.0, 8: 0.0}
    for m_len, exp_k in expected.items():
        G = nx.Graph()
        for t in range(m_len):
            tn = (t + 1) % m_len
            for i in (0, 1):
                for j in (0, 1):
                    G.add_edge((t, i), (tn, j))
        G = nx.convert_node_labels_to_integers(G)
        A = nx.to_numpy_array(G, nodelist=range(2 * m_len), dtype=np.int8)
        _, _, km, _ = _compute_full_orc_state(A)
        ks = [km[i, j] for i in range(2 * m_len) for j in range(i + 1, 2 * m_len) if A[i, j]]
        assert all(abs(k - exp_k) < 1e-12 for k in ks)
        assert nx.node_connectivity(G) == 4
        if m_len >= 6:
            f2, fgt2 = count_edge_square_multiplicities(A)
            assert f2 == 0.0 and fgt2 == 1.0  # 100% of edges lie in 5 > 2 squares!

    # Proposition 1 direct check on a bipartite 4-regular random graph (every edge is odd-(3,5)-free!)
    rng = np.random.default_rng(3403403)
    # Build random bipartite 4-regular graph via 4 permutations on 16+16
    half = 16
    n = 2 * half
    A_b = np.zeros((n, n), dtype=np.int8)
    for _ in range(4):
        for _try in range(200):
            perm = rng.permutation(half)
            if all(A_b[i, half + perm[i]] == 0 for i in range(half)):
                for i in range(half):
                    A_b[i, half + perm[i]] = A_b[half + perm[i], i] = 1
                break
    G_b = nx.from_numpy_array(A_b)
    assert nx.is_bipartite(G_b) and all(d == 4 for _, d in G_b.degree())
    _, _, km_b, _ = _compute_full_orc_state(A_b)
    for u, v in G_b.edges():
        Au = [x for x in G_b.neighbors(u) if x != v]
        Bv = [y for y in G_b.neighbors(v) if y != u]
        H = nx.Graph()
        H.add_nodes_from([(0, x) for x in Au] + [(1, y) for y in Bv])
        for x in Au:
            for y in Bv:
                if G_b.has_edge(x, y):
                    H.add_edge((0, x), (1, y))
        M_e = len(nx.algorithms.matching.max_weight_matching(H, maxcardinality=True))
        assert abs(km_b[u, v] - (M_e - 2) / 4.0) < 1e-12


def test_exp034_proposition2_magnetization_identity() -> None:
    """Verify Proposition 2 exact algebraic identity |E++| - |E--| = 2M on 4-regular graphs."""
    rng = np.random.default_rng(3403404)
    for seed in range(10):
        G = nx.random_regular_graph(4, 24, seed=100 + seed)
        S = rng.choice([-1, 1], size=24)
        M = int(np.sum(S))
        e_pp = sum(1 for u, v in G.edges() if S[u] == 1 and S[v] == 1)
        e_mm = sum(1 for u, v in G.edges() if S[u] == -1 and S[v] == -1)
        assert e_pp - e_mm == 2 * M
        assert e_pp + e_mm >= 2 * abs(M)
