"""Unit tests for EXP-028 exact integer min-cost-flow Ollivier-Ricci solver,
strict permutation invariance, Propositions 1 & 2, and exact connected MH detailed balance.
"""

from __future__ import annotations

import math
import sys
from itertools import combinations
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-028"))

from run_exp028 import (  # noqa: E402
    _all_edge_orc_numba,
    _exact_orc_edge_int_mcf,
    _is_connected_numba,
    _list_non_bridges_numba,
    eval_ccm_energy,
    exact_connected_add_del_step,
    exact_connected_switch_step,
)


def _scipy_exact_orc_edge(G: nx.Graph, u: int, v: int, alpha_orc: float = 0.5) -> float:
    """Independent reference exact 1-Wasserstein LP via scipy.optimize.linprog (HiGHS)."""
    nu = [u] + list(G.neighbors(u))
    nv = [v] + list(G.neighbors(v))
    du = G.degree(u)
    dv = G.degree(v)
    mu_u = np.array([alpha_orc] + [(1.0 - alpha_orc) / du] * du, dtype=np.float64)
    mu_v = np.array([alpha_orc] + [(1.0 - alpha_orc) / dv] * dv, dtype=np.float64)
    lu, lv = len(nu), len(nv)
    C = np.zeros((lu, lv), dtype=np.float64)
    for a, xa in enumerate(nu):
        dists = nx.single_source_shortest_path_length(G, xa, cutoff=3)
        for b, yb in enumerate(nv):
            C[a, b] = float(dists[yb])
    c = C.ravel()
    A_eq = np.zeros((lu + lv, lu * lv), dtype=np.float64)
    for a in range(lu):
        A_eq[a, a * lv : (a + 1) * lv] = 1.0
    for b in range(lv):
        A_eq[lu + b, b::lv] = 1.0
    b_eq = np.concatenate([mu_u, mu_v])
    res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
    assert res.success
    return 1.0 - float(res.fun)


def test_exact_orc_matches_scipy_linprog_and_permutation_invariance() -> None:
    """Verify exact LP parity (<1e-12) across 50 random edges AND 0.0 bit-exact relabeling invariance."""
    rng = np.random.default_rng(2026028)
    checked = 0
    for p in (0.18, 0.35, 0.70):
        G = nx.gnp_random_graph(18, p, seed=int(rng.integers(1, 10000)))
        if not nx.is_connected(G):
            comps = list(nx.connected_components(G))
            for k in range(len(comps) - 1):
                G.add_edge(next(iter(comps[k])), next(iter(comps[k + 1])))
        A = nx.to_numpy_array(G, nodelist=range(18), dtype=np.int32)
        A2 = A @ A
        deg = A.sum(axis=1).astype(np.int32)
        edges = list(G.edges())
        rng.shuffle(edges)
        for u, v in edges[:18]:
            k_mcf = _exact_orc_edge_int_mcf(A, A2, deg, u, v)
            k_lp = _scipy_exact_orc_edge(G, u, v, 0.5)
            assert abs(k_mcf - k_lp) < 1e-12
            checked += 1

        # Strict vertex-relabeling invariance (Week 1 Astra regression!)
        perm = rng.permutation(18)
        A_perm = A[np.ix_(perm, perm)].copy()
        A2_perm = A_perm @ A_perm
        deg_perm = A_perm.sum(axis=1).astype(np.int32)
        inv_perm = np.argsort(perm)
        for u, v in edges[:18]:
            k1 = _exact_orc_edge_int_mcf(A, A2, deg, u, v)
            k2 = _exact_orc_edge_int_mcf(A_perm, A2_perm, deg_perm, int(inv_perm[u]), int(inv_perm[v]))
            assert k1 == k2  # bit-for-bit identical!
    assert checked >= 50


def test_propositions_1_and_2_exact_values() -> None:
    """Verify exact closed-form Ollivier-Ricci curvatures and K_N CCM energy from Propositions 1 & 2."""
    # Prop 1: K_32 exact curvature N / (2(N-1)) and H_CCM
    G_k32 = nx.complete_graph(32)
    A_k32 = nx.to_numpy_array(G_k32, dtype=np.int8)
    H_k32, lam2, sum_ro, sum_k2, m = eval_ccm_energy(A_k32, 1.0, 0.0091, 0.15)
    assert abs(lam2 - 32.0) < 1e-10
    expected_k = 32.0 / (2.0 * 31.0)
    assert abs(sum_ro - 32.0 * expected_k) < 1e-12
    expected_H = -32.0 + 0.0091 * (32 * 31 // 2) + 0.15 * 32.0 * expected_k
    assert abs(H_k32 - expected_H) < 1e-10

    # Prop 2: K5 (+5/8), K44 (+1/4), Q4 (+1/4), Heawood complement (+1/4), 6x6 torus (0), tree-like (-1/2)
    cases = [
        (nx.complete_graph(5), 5.0 / 8.0),
        (nx.complete_bipartite_graph(4, 4), 1.0 / 4.0),
        (nx.hypercube_graph(4), 1.0 / 4.0),
        (nx.grid_2d_graph(6, 6, periodic=True), 0.0),
    ]
    # Add 14-vertex Heawood complement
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
    cases.append((G_h, 1.0 / 4.0))

    for G, k_exp in cases:
        A = nx.to_numpy_array(G, dtype=np.int8)
        _, sum_k, sum_k2, m_e = _all_edge_orc_numba(A)
        assert abs(sum_k / m_e - k_exp) < 1e-12
        assert abs(sum_k2 / m_e - k_exp * k_exp) < 1e-12

    # Girth >= 5 4-regular graph (Robertson graph N=19 or cage? Use random girth-5 check on Petersen? No, 3-regular;
    # construct explicit 4-regular edge with no 3- or 4-cycles: depth-2 4-regular tree + extra leaf closure)
    # Build edge (0,1) with 3 neighbors each at distance 3 -> exact -1/2
    G_t = nx.Graph()
    G_t.add_edge(0, 1)
    for a in (2, 3, 4):
        G_t.add_edge(0, a)
    for b in (5, 6, 7):
        G_t.add_edge(1, b)
    # Give leaves extra distinct leaves so deg(0)=deg(1)=4 and d(a, b)=3
    A_t = nx.to_numpy_array(G_t, nodelist=range(8), dtype=np.int32)
    k_tree = _exact_orc_edge_int_mcf(A_t, A_t @ A_t, A_t.sum(axis=1).astype(np.int32), 0, 1)
    assert abs(k_tree - (-0.5)) < 1e-12


def test_connected_mh_exact_boltzmann_n4() -> None:
    """Verify exact detailed balance of our connected add/del (with Hastings ratio) + connected
    2-edge switch over ALL 38 connected simple graphs on N=4 against exact Boltzmann weights."""
    n = 4
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    T = 1.2
    alpha, beta, gamma = 0.8, 0.5, 0.9

    def _efn(A_arr: np.ndarray) -> float:
        return eval_ccm_energy(A_arr, alpha, beta, gamma)[0]

    # Exact analytical distribution over all 38 connected simple graphs on N=4
    conn_weights = []
    conn_m = []
    conn_H = []
    for g_idx in range(64):
        A = np.zeros((n, n), dtype=np.int8)
        for bit_k, (u, v) in enumerate(pairs):
            if (g_idx >> bit_k) & 1:
                A[u, v] = A[v, u] = 1
        if _is_connected_numba(A):
            H = _efn(A)
            conn_weights.append(math.exp(-H / T))
            conn_m.append(int(A.sum()) // 2)
            conn_H.append(H)
    assert len(conn_weights) == 38
    probs = np.array(conn_weights) / np.sum(conn_weights)
    exact_m = float(np.sum(probs * np.array(conn_m)))
    exact_H = float(np.sum(probs * np.array(conn_H)))

    rng = np.random.default_rng(2802801)
    A = np.zeros((n, n), dtype=np.int8)
    A[0, 1] = A[1, 0] = A[1, 2] = A[2, 1] = A[2, 3] = A[3, 2] = 1
    H_cur = _efn(A)
    for _ in range(1500):
        H_cur, _ = exact_connected_add_del_step(A, H_cur, T, _efn, rng, True)

    ms = []
    Hs = []
    for _ in range(12000):
        if rng.random() < 0.7:
            H_cur, _ = exact_connected_add_del_step(A, H_cur, T, _efn, rng, True)
        else:
            H_cur, _ = exact_connected_switch_step(A, H_cur, T, _efn, rng)
        ms.append(int(A.sum()) // 2)
        Hs.append(H_cur)

    assert abs(float(np.mean(ms)) - exact_m) < 0.04
    assert abs(float(np.mean(Hs)) - exact_H) < 0.05
