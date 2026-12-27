"""Unit tests for EXP-036:
1. Exact integer incremental sum_cong and <1e-13 incremental ORC parity across 200 toggles + 200 switches.
2. Exact N=4 coupled Boltzmann detailed balance over all 38 connected graphs INCLUDING eta=2.5 > 0 & AF Wolff.
3. Theorem 1 verification on flat 2D tori (C6xC6, C6xC8), an explicit flat bipartite Klein bottle (N=36),
   and exact excess congestion energy E_cong(C_{2L}[2K_1]) = 2*eta*N for L=3, 9, 12.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-036"))

from run_exp036 import (  # noqa: E402
    _compute_full_state,
    _eval_local_orc_delta,
    _is_connected_numba,
    _run_stage_numba,
    _toggle_edge_A2_deg_cong,
    classify_flat_surface_orientable,
    count_edge_square_multiplicities,
)


def test_exp036_incremental_cong_and_orc_parity() -> None:
    """Verify exact 0 integer drift on sum_cong and <1e-13 drift on sum_k2 across 200 toggles + 200 switches."""
    rng = np.random.default_rng(3603601)
    n = 18
    G = nx.random_regular_graph(4, n, seed=91)
    A = nx.to_numpy_array(G, nodelist=range(n), dtype=np.int8)
    A2, deg, kmat, sum_k2, sum_cong = _compute_full_state(A)
    in_U = np.zeros(n, dtype=np.int8)
    rem_u = np.empty(2, dtype=np.int32)
    rem_v = np.empty(2, dtype=np.int32)

    for _ in range(200):
        u, v = sorted(rng.choice(n, size=2, replace=False).tolist())
        delta = 1 if A[u, v] == 0 else -1
        if delta == -1 and (deg[u] <= 1 or deg[v] <= 1):
            continue
        in_U[:] = 0
        in_U[u] = in_U[v] = 1
        for w in range(n):
            if A[u, w] != 0 or A[v, w] != 0:
                in_U[w] = 1
        d_cong = _toggle_edge_A2_deg_cong(A, A2, deg, u, v, delta)
        sum_cong += d_cong
        if delta == -1:
            rem_u[0], rem_v[0] = u, v
            d_k2, au, av, ak, na = _eval_local_orc_delta(A, A2, deg, kmat, in_U, rem_u, rem_v, 1)
            kmat[u, v] = kmat[v, u] = 0.0
        else:
            d_k2, au, av, ak, na = _eval_local_orc_delta(A, A2, deg, kmat, in_U, rem_u, rem_v, 0)
        sum_k2 += d_k2
        for idx in range(na):
            kmat[au[idx], av[idx]] = ak[idx]
            kmat[av[idx], au[idx]] = ak[idx]
        A2_ex, deg_ex, kmat_ex, sk2_ex, sc_ex = _compute_full_state(A)
        assert np.array_equal(A2, A2_ex)
        assert np.array_equal(deg, deg_ex)
        assert sum_cong == sc_ex
        assert abs(sum_k2 - sk2_ex) < 1e-13
        assert np.max(np.abs(kmat - kmat_ex)) < 1e-14

    sw_done = 0
    for _ in range(5000):
        if sw_done >= 200:
            break
        iu, iv = np.triu_indices(n, k=1)
        m = A[iu, iv] != 0
        eu, ev = iu[m], iv[m]
        i1, i2 = rng.choice(len(eu), size=2, replace=False)
        u, v = int(eu[i1]), int(ev[i1])
        x, y = int(eu[i2]), int(ev[i2])
        if len({u, v, x, y}) < 4 or A[u, x] != 0 or A[v, y] != 0:
            continue
        in_U[:] = 0
        in_U[u] = in_U[v] = in_U[x] = in_U[y] = 1
        for w in range(n):
            if A[u, w] != 0 or A[v, w] != 0 or A[x, w] != 0 or A[y, w] != 0:
                in_U[w] = 1
        d_cong = (
            _toggle_edge_A2_deg_cong(A, A2, deg, u, v, -1)
            + _toggle_edge_A2_deg_cong(A, A2, deg, x, y, -1)
            + _toggle_edge_A2_deg_cong(A, A2, deg, u, x, 1)
            + _toggle_edge_A2_deg_cong(A, A2, deg, v, y, 1)
        )
        sum_cong += d_cong
        rem_u[0], rem_v[0] = u, v
        rem_u[1], rem_v[1] = x, y
        d_k2, au, av, ak, na = _eval_local_orc_delta(A, A2, deg, kmat, in_U, rem_u, rem_v, 2)
        sum_k2 += d_k2
        kmat[u, v] = kmat[v, u] = 0.0
        kmat[x, y] = kmat[y, x] = 0.0
        for idx in range(na):
            kmat[au[idx], av[idx]] = ak[idx]
            kmat[av[idx], au[idx]] = ak[idx]
        A2_ex, deg_ex, kmat_ex, sk2_ex, sc_ex = _compute_full_state(A)
        assert sum_cong == sc_ex
        assert abs(sum_k2 - sk2_ex) < 1e-13
        sw_done += 1
    assert sw_done == 200


def test_exp036_coupled_cn2_spin_ricci_exact_boltzmann_n4() -> None:
    """Verify exact detailed balance of _run_stage_numba across all 38 connected N=4 graphs
    with J=-1.0, gamma=2.0, lam=0.5, eta=2.5, and exact AF Wolff cluster flips."""
    n = 4
    J, gamma, lam, eta, T = -1.0, 2.0, 0.50, 2.50, 1.60
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1

    weights, m_vals, sc_vals = [], [], []
    for g_idx in range(64):
        A = np.zeros((n, n), dtype=np.int8)
        for bk, (u, v) in enumerate(pairs):
            if (g_idx >> bk) & 1:
                A[u, v] = A[v, u] = 1
        if not _is_connected_numba(A):
            continue
        _, deg_g, _, sk2, sc = _compute_full_state(A)
        e_sp = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
        Z1 = float(np.sum(np.exp((J / T) * e_sp)))
        h_top = gamma * sk2 + lam * float(np.sum((deg_g - 4) ** 2)) + eta * float(sc)
        weights.append(Z1 * math.exp(-h_top / T))
        m_vals.append(int(A.sum()) // 2)
        sc_vals.append(sc)

    assert len(weights) == 38
    p = np.array(weights) / np.sum(weights)
    ex_m = float(np.sum(p * np.array(m_vals)))
    ex_sc = float(np.sum(p * np.array(sc_vals)))

    A = np.zeros((n, n), dtype=np.int8)
    A[0, 1] = A[1, 0] = A[1, 2] = A[2, 1] = A[2, 3] = A[3, 2] = 1
    S = np.ones((1, n), dtype=np.int8)
    A2, deg, kmat, sk2, sc = _compute_full_state(A)
    st = np.uint64(3603699)
    sk2, sc, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 4000, 4, 5, st)

    n_samp = 5000
    ms = np.empty(n_samp)
    scs = np.empty(n_samp)
    for k in range(n_samp):
        sk2, sc, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 4, 4, 5, np.uint64(st))
        ms[k] = int(A.sum()) // 2
        scs[k] = sc

    assert abs(float(np.mean(ms)) - ex_m) < 0.04
    assert abs(float(np.mean(scs)) - ex_sc) < 0.04


def test_exp036_theorem1_flat_tori_klein_bottle_and_blowup() -> None:
    """Verify Theorem 1 on C6xC6, C6xC8 (torus), explicit 6x6 bipartite flat Klein bottle,
    and exact excess congestion E_cong(C_{2L}[2K_1]) = 2*eta*N for L=3, 9, 12."""
    # Flat 2D tori C6xC6 and C6xC8
    for a, b in ((6, 6), (6, 8)):
        G = nx.cartesian_product(nx.cycle_graph(a), nx.cycle_graph(b))
        G = nx.convert_node_labels_to_integers(G)
        A = nx.to_numpy_array(G, nodelist=range(a * b), dtype=np.int8)
        _, _, _, sk2, sc = _compute_full_state(A)
        f2, fgt2 = count_edge_square_multiplicities(A)
        assert sk2 == 0.0 and sc == 0 and f2 == 1.0 and fgt2 == 0.0
        assert classify_flat_surface_orientable(A) is True

    # Explicit bipartite flat Klein bottle (6 x 6: glue x=5 -> x=0 with reflection y -> (-y) mod 6;
    # parity preserved since x=5 -> x=0 flips parity by 5 (odd) and (-y) has same parity as y!)
    G_kb = nx.Graph()
    for x in range(6):
        for y in range(6):
            G_kb.add_edge((x, y), (x, (y + 1) % 6))
            if x < 5:
                G_kb.add_edge((x, y), (x + 1, y))
            else:
                G_kb.add_edge((5, y), (0, (-y) % 6))
    G_kb = nx.convert_node_labels_to_integers(G_kb)
    A_kb = nx.to_numpy_array(G_kb, nodelist=range(36), dtype=np.int8)
    assert nx.is_bipartite(G_kb)
    _, _, _, sk2_k, sc_k = _compute_full_state(A_kb)
    f2_k, fgt2_k = count_edge_square_multiplicities(A_kb)
    assert sk2_k == 0.0 and sc_k == 0 and f2_k == 1.0 and fgt2_k == 0.0
    assert classify_flat_surface_orientable(A_kb) is False

    # Exact E_cong(C_{2L}[2K_1]) = 2*eta*N -> sum_cong == 2*N for L=3, 9, 12
    for L in (3, 9, 12):
        n = 4 * L
        G_bl = nx.Graph()
        for t in range(2 * L):
            tn = (t + 1) % (2 * L)
            for i in (0, 1):
                for j in (0, 1):
                    G_bl.add_edge((t, i), (tn, j))
        G_bl = nx.convert_node_labels_to_integers(G_bl)
        A_bl = nx.to_numpy_array(G_bl, nodelist=range(n), dtype=np.int8)
        _, _, _, sk2_b, sc_b = _compute_full_state(A_bl)
        assert sk2_b == 0.0 and sc_b == 2 * n
