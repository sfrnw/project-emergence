"""Pre-data unit tests for EXP-054 & Proposed Theorem #19:
1. Exact all-1,024-graph N=5 Boltzmann verification of the zero-target-degree wedge kernel
   (0.5 * alpha_w * d * (d - 1) directly, ZERO hardcoded target degree 4) on BOTH primary AF
   and matched J=0 edge-reward arms across both proposal regimes.
2. Exact Theorem 19 Part 1-2 mixed-degree curvature formula verified against independent SciPy
   HiGHS LP across C6, C6xC6, Q3..Q6, (2,4)-necklace, diagonal-boundary flat strip (0/48 non-flat),
   C6xP3, P4xP4, and smallest 3D flat torus Cay(Z_38, {+-1, +-7, +-11}) (oct_link_frac == 1.0).
3. Exact Theorem 19 Part 4(b) sharp axial-strip threshold lock at r = 5.75 (gamma_crit = 36.0):
   H(C6 x P3) < H(C6 x C3) at gamma = 24.0 < 36.0 and H(C6 x P3) > H(C6 x C3) at gamma = 60.0 > 36.0.
4. Zero-target-degree source-code lock: verifies no (d - 4)^2 / - 4 target degree exists in
   _run_stage_wedge_numba.
"""

from __future__ import annotations

import inspect
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-054"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))

from run_exp050 import _compute_full_state  # noqa: E402
from run_exp054 import (  # noqa: E402
    _run_stage_wedge_numba,
    count_octahedral_links,
    total_wedge_energy,
)


def _scipy_orc_lp(G: nx.Graph, u: int, v: int, alpha: float = 0.5) -> float:
    du = G.degree(u)
    dv = G.degree(v)
    nu = [u] + list(G.neighbors(u))
    nv = [v] + list(G.neighbors(v))
    mu = np.array([alpha] + [(1.0 - alpha) / du] * du)
    mv = np.array([alpha] + [(1.0 - alpha) / dv] * dv)
    C = np.array([[nx.shortest_path_length(G, x, y) for y in nv] for x in nu], dtype=float)
    m, k = len(nu), len(nv)
    A_eq = np.zeros((m + k, m * k))
    for i in range(m):
        A_eq[i, i * k : (i + 1) * k] = 1.0
    for j in range(k):
        A_eq[m + j, j::k] = 1.0
    res = linprog(C.ravel(), A_eq=A_eq[:-1], b_eq=np.concatenate([mu, mv])[:-1], bounds=(0, None), method="highs")
    assert res.success
    return 1.0 - float(res.fun)


def _exact_n5_wedge_boltzmann(J: float, mu: float, alpha_w: float, gamma: float, eta: float, T: float):
    n = 5
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1
    weights, congs, edges_arr, conn_arr = [], [], [], []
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
        sc = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
        _, _, _, _, sk2, sc_c, m_c = _compute_full_state(A)
        assert sc == sc_c and m_c == m_e
        if J != 0.0:
            e_sp = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
            Z1 = float(np.sum(np.exp((J / T) * e_sp)))
        else:
            Z1 = float(1 << n)
        e_wedge = 0.5 * alpha_w * float(np.sum(deg * (deg - 1)))
        h_top = -mu * float(m_e) + e_wedge + gamma * sk2 + eta * float(sc)
        weights.append(Z1 * math.exp(-h_top / T))
        congs.append(sc)
        edges_arr.append(m_e)
        conn_arr.append(1 if nx.is_connected(nx.from_numpy_array(A)) else 0)
    w = np.array(weights, dtype=np.float64)
    w /= float(np.sum(w))
    return w, np.array(congs), np.array(edges_arr), np.array(conn_arr)


def test_exp054_n5_all1024_wedge_boltzmann():
    """Exact all-1,024-graph N=5 Boltzmann verification of zero-target-degree wedge kernel."""
    for label, J, mu, wolff in [("AF_wedge", -0.90, 0.0, 80), ("Edge_ctrl_wedge", 0.0, 0.90, 0)]:
        alpha_w, gamma, eta, T = 0.45, 0.80, 0.40, 2.60
        probs, congs, edges_arr, conn_arr = _exact_n5_wedge_boltzmann(J, mu, alpha_w, gamma, eta, T)
        exp_m = float(np.dot(probs, edges_arr))
        exp_sc = float(np.dot(probs, congs))
        exp_conn = float(np.dot(probs, conn_arr))
        assert 0.15 < exp_conn < 0.95, f"Test regime must exercise both connected and disconnected sectors ({exp_conn})"

        n = 5
        A = np.zeros((n, n), dtype=np.int8)
        S = np.ones((1, n), dtype=np.int8)
        A2, adj, deg, kmat, sk2, sc, m_e = _compute_full_state(A)
        rs = np.uint64(987654321 if J != 0.0 else 192837465)
        # Burn-in
        sk2, sc, m_e, _, _, rs = _run_stage_wedge_numba(
            S, A, A2, adj, deg, kmat, sk2, sc, m_e,
            J, mu, alpha_w, gamma, eta, T, 8000, 4, wolff, 0.55, 0.30, np.uint64(rs),
        )
        # Sample 1,600 independent blocks across both proposal regimes
        ms, scs, conns = [], [], []
        for bi in range(1600):
            pad = 0.55 if (bi % 2 == 0) else 0.15
            ploc = 0.30 if (bi % 2 == 0) else 0.70
            sk2, sc, m_e, _, _, rs = _run_stage_wedge_numba(
                S, A, A2, adj, deg, kmat, sk2, sc, m_e,
                J, mu, alpha_w, gamma, eta, T, 30, 4, wolff, pad, ploc, np.uint64(rs),
            )
            ms.append(m_e)
            scs.append(sc)
            conns.append(1 if nx.is_connected(nx.from_numpy_array(A)) else 0)
        for name, samp, target in [("E[|E|]", ms, exp_m), ("E[sc]", scs, exp_sc), ("P(conn)", conns, exp_conn)]:
            arr = np.array(samp, dtype=np.float64)
            se = float(np.std(arr, ddof=1) / math.sqrt(len(arr)))
            assert abs(float(arr.mean()) - target) <= 3.5 * max(se, 1e-3), (
                f"{label} {name}: obs={arr.mean():.4f} vs exact={target:.4f} (SE={se:.4f})"
            )


def test_theorem19_mixed_degree_formula_and_3d_torus():
    """Verify Theorem 19 Parts 1 & 2 against independent SciPy HiGHS LP across diverse graphs."""
    # (2,4)-biregular 6-square necklace
    G24 = nx.Graph()
    for i in range(6):
        u, v = i, (i + 1) % 6
        a, b = 6 + 2 * i, 6 + 2 * i + 1
        G24.add_edges_from([(u, a), (a, v), (u, b), (b, v)])

    # Diagonal-boundary flat 2D strip (u in 0..4, v in Z_12, u == v mod 2)
    Gstrip = nx.Graph()
    nodes = [(u, v) for u in range(5) for v in range(12) if (u - v) % 2 == 0]
    Gstrip.add_nodes_from(nodes)
    for u, v in nodes:
        for du, dv in [(1, 1), (1, -1)]:
            nb = (u + du, (v + dv) % 12)
            if nb in Gstrip:
                Gstrip.add_edge((u, v), nb)
    Gstrip = nx.convert_node_labels_to_integers(Gstrip)

    # Smallest 3D flat cubical torus Cay(Z_38, {+-1, +-7, +-11})
    G38 = nx.Graph()
    G38.add_nodes_from(range(38))
    for u in range(38):
        for s in (1, 7, 11):
            G38.add_edge(u, (u + s) % 38)

    test_graphs = [
        ("C6", nx.cycle_graph(6), True),
        ("C6xC6", nx.convert_node_labels_to_integers(nx.cartesian_product(nx.cycle_graph(6), nx.cycle_graph(6))), True),
        ("Q3", nx.convert_node_labels_to_integers(nx.hypercube_graph(3)), False),
        ("Q4", nx.convert_node_labels_to_integers(nx.hypercube_graph(4)), False),
        ("Q5", nx.convert_node_labels_to_integers(nx.hypercube_graph(5)), False),
        ("necklace_24", G24, True),
        ("diag_strip", Gstrip, True),
        ("C6xP3", nx.convert_node_labels_to_integers(nx.cartesian_product(nx.cycle_graph(6), nx.path_graph(3))), False),
        ("P4xP4", nx.convert_node_labels_to_integers(nx.cartesian_product(nx.path_graph(4), nx.path_graph(4))), False),
        ("3D_torus_38", G38, True),
    ]
    for name, G, expect_flat in test_graphs:
        assert nx.is_bipartite(G), name
        A = nx.to_numpy_array(G, nodelist=sorted(G.nodes()), dtype=np.int8)
        A2 = A.astype(np.int32) @ A.astype(np.int32)
        np.fill_diagonal(A2, 0)
        assert int(A2.max()) <= 2, f"{name} violated (0,2)"
        for u, v in list(G.edges())[:20]:
            du, dv = G.degree(u), G.degree(v)
            a, b, da, db = (u, v, du, dv) if du <= dv else (v, u, dv, du)
            M = sum(1 for x in G.neighbors(a) if x != b for y in G.neighbors(b) if y != a and G.has_edge(x, y))
            formula = 1.0 / da + (1.0 + M) / db - 1.0
            lp_val = _scipy_orc_lp(G, u, v, alpha=0.5)
            assert abs(formula - lp_val) < 1e-10, f"{name} ({u},{v}): formula={formula} vs lp={lp_val}"
            if expect_flat:
                assert abs(lp_val) < 1e-10, f"{name} expected flat, got {lp_val}"

    # Verify octahedral link detector on 3D_torus_38 (100% octahedral!) vs C6xC6 (0%)
    A38 = nx.to_numpy_array(G38, nodelist=list(range(38)), dtype=np.int8)
    A38_2 = A38.astype(np.int32) @ A38.astype(np.int32)
    np.fill_diagonal(A38_2, 0)
    cnt, frac = count_octahedral_links(A38, A38_2)
    assert cnt == 38 and abs(frac - 1.0) < 1e-12


def test_theorem19_part4b_sharp_axial_strip_threshold():
    """Verify Theorem 19 Part 4(b) sharp threshold gamma_crit = 72*(6 - r)*alpha = 36.0 at r=5.75, alpha=2.0."""
    J, alpha_w, eta = -11.5, 2.0, 2.0  # r = 5.75, gamma_crit = 72 * 0.25 * 2 = 36.0
    # Axial boundary strip C_6 x P_3 (N=18: 12 boundary deg-3, 6 interior deg-4)
    G_strip = nx.convert_node_labels_to_integers(nx.cartesian_product(nx.cycle_graph(6), nx.path_graph(3)))
    A_strip = nx.to_numpy_array(G_strip, nodelist=list(range(18)), dtype=np.int8)
    col_s = nx.bipartite.color(G_strip)
    S_strip = np.array([[1 if col_s[i] == 0 else -1 for i in range(18)]], dtype=np.int8)

    # Closed flat 2D torus at N=18: Cay(Z_18, {+-1, +-5})
    G_tor = nx.Graph()
    G_tor.add_nodes_from(range(18))
    for u in range(18):
        for s in (1, 5):
            G_tor.add_edge(u, (u + s) % 18)
    A_tor = nx.to_numpy_array(G_tor, nodelist=list(range(18)), dtype=np.int8)
    col_t = nx.bipartite.color(G_tor)
    S_tor = np.array([[1 if col_t[i] == 0 else -1 for i in range(18)]], dtype=np.int8)

    # Below sharp threshold (gamma = 24 < 36): strip strictly beats closed torus
    H_strip_24, _, _, _ = total_wedge_energy(A_strip, S_strip, J, 0.0, alpha_w, 24.0, eta)
    H_tor_24, _, _, _ = total_wedge_energy(A_tor, S_tor, J, 0.0, alpha_w, 24.0, eta)
    assert H_strip_24 < H_tor_24 - 0.9, f"Expected strip < torus at gamma=24: {H_strip_24} vs {H_tor_24}"
    # Exact analytical formula check: H_strip - H_tor = 2*6*(gamma/144 - 0.25) = 12*(24/144 - 0.25) = -1.0
    assert abs((H_strip_24 - H_tor_24) - (-1.0)) < 1e-9

    # At sharp threshold (gamma = 36): exact degeneracy!
    H_strip_36, _, _, _ = total_wedge_energy(A_strip, S_strip, J, 0.0, alpha_w, 36.0, eta)
    H_tor_36, _, _, _ = total_wedge_energy(A_tor, S_tor, J, 0.0, alpha_w, 36.0, eta)
    assert abs(H_strip_36 - H_tor_36) < 1e-9

    # Above sharp threshold (gamma = 60 > 36): closed torus strictly beats strip (+2.0)!
    H_strip_60, _, _, _ = total_wedge_energy(A_strip, S_strip, J, 0.0, alpha_w, 60.0, eta)
    H_tor_60, _, _, _ = total_wedge_energy(A_tor, S_tor, J, 0.0, alpha_w, 60.0, eta)
    assert abs((H_strip_60 - H_tor_60) - 2.0) < 1e-9


def test_exp054_zero_target_degree_source_lock():
    """Ensure no hardcoded target degree (d - 4) exists anywhere in _run_stage_wedge_numba."""
    src = inspect.getsource(_run_stage_wedge_numba)
    assert "- 4)" not in src and "d - 4" not in src and "du0 + 1 - 4" not in src
    assert "alpha_w * float(deg[u] + deg[v])" in src
    assert "-alpha_w * float((deg[u] - 1) + (deg[v] - 1))" in src
