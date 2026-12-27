"""Unit tests for EXP-032: incremental local Ollivier-Ricci curvature updates,
exact q=1 coupled spin-Ricci Boltzmann detailed balance on N=4 (all 38 connected graphs),
permutation-invariant discrete Reeb/Urysohn 1-width & balanced cut diagnostics,
and late-time local spectral dimension 2D-vs-1D-tube separation.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-032"))

from run_exp032 import (  # noqa: E402
    _compute_full_orc_state,
    _eval_local_orc_delta,
    _is_connected_numba,
    _run_stage_numba,
    _toggle_edge_A2_deg,
    compute_balanced_cuts,
    compute_reeb_1width,
    exact_local_spectral_dims,
)


def test_exp032_incremental_local_orc_parity() -> None:
    """Verify bit-exact (<1e-13) incremental local ORC across 200 toggles + 200 switches."""
    rng = np.random.default_rng(3203201)
    n = 18
    G = nx.random_regular_graph(4, n, seed=77)
    A = nx.to_numpy_array(G, nodelist=range(n), dtype=np.int8)
    A2, deg, kmat, sum_k2 = _compute_full_orc_state(A)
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
        _toggle_edge_A2_deg(A, A2, deg, u, v, delta)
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
        A2_ex, deg_ex, kmat_ex, sk2_ex = _compute_full_orc_state(A)
        assert np.array_equal(A2, A2_ex)
        assert np.array_equal(deg, deg_ex)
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
        _toggle_edge_A2_deg(A, A2, deg, u, v, -1)
        _toggle_edge_A2_deg(A, A2, deg, x, y, -1)
        _toggle_edge_A2_deg(A, A2, deg, u, x, 1)
        _toggle_edge_A2_deg(A, A2, deg, v, y, 1)
        rem_u[0], rem_v[0] = u, v
        rem_u[1], rem_v[1] = x, y
        d_k2, au, av, ak, na = _eval_local_orc_delta(A, A2, deg, kmat, in_U, rem_u, rem_v, 2)
        sum_k2 += d_k2
        kmat[u, v] = kmat[v, u] = 0.0
        kmat[x, y] = kmat[y, x] = 0.0
        for idx in range(na):
            kmat[au[idx], av[idx]] = ak[idx]
            kmat[av[idx], au[idx]] = ak[idx]
        A2_ex, deg_ex, kmat_ex, sk2_ex = _compute_full_orc_state(A)
        assert abs(sum_k2 - sk2_ex) < 1e-13
        assert np.max(np.abs(kmat - kmat_ex)) < 1e-14
        sw_done += 1
    assert sw_done == 200


def test_exp032_coupled_q1_spin_ricci_exact_boltzmann_n4() -> None:
    """Verify exact detailed balance of _run_stage_numba over ALL 38 connected simple graphs
    on N=4 coupled to q=1 antiferromagnetic spin + exact LP Ricci flatness."""
    n, q = 4, 1
    J, gamma, lam, T = -1.20, 2.0, 0.50, 1.80
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1

    weights, m_vals, sk2_vals = [], [], []
    for g_idx in range(64):
        A = np.zeros((n, n), dtype=np.int8)
        for bk, (u, v) in enumerate(pairs):
            if (g_idx >> bk) & 1:
                A[u, v] = A[v, u] = 1
        if not _is_connected_numba(A):
            continue
        _, deg_g, _, sk2 = _compute_full_orc_state(A)
        e_spins = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
        Z1 = float(np.sum(np.exp((J / T) * e_spins)))
        h_topo = gamma * sk2 + lam * float(np.sum((deg_g - 4) ** 2))
        weights.append((Z1 ** q) * math.exp(-h_topo / T))
        m_vals.append(int(A.sum()) // 2)
        sk2_vals.append(sk2)

    assert len(weights) == 38
    probs = np.array(weights) / np.sum(weights)
    exact_m = float(np.sum(probs * np.array(m_vals)))
    exact_sk2 = float(np.sum(probs * np.array(sk2_vals)))

    A = np.zeros((n, n), dtype=np.int8)
    A[0, 1] = A[1, 0] = A[1, 2] = A[2, 1] = A[2, 3] = A[3, 2] = 1
    S = np.ones((q, n), dtype=np.int8)
    A2, deg, kmat, sum_k2 = _compute_full_orc_state(A)
    st = np.uint64(3203299)
    sum_k2, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sum_k2, J, gamma, lam, T, 4000, 8, st)

    n_samp = 5000
    ms = np.empty(n_samp)
    sk2s = np.empty(n_samp)
    for k in range(n_samp):
        sum_k2, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sum_k2, J, gamma, lam, T, 4, 8, np.uint64(st))
        ms[k] = int(A.sum()) // 2
        sk2s[k] = sum_k2

    assert abs(float(np.mean(ms)) - exact_m) < 0.04
    assert abs(float(np.mean(sk2s)) - exact_sk2) < 0.04


def test_exp032_reeb_1width_bal_cut_and_permutation_invariance() -> None:
    """Verify exact Reeb/Urysohn 1-width reference separation (2D torus vs 1D tube),
    pinched-dumbbell balanced cut detection, and strict vertex-permutation invariance."""
    G_torus_48 = nx.cartesian_product(nx.cycle_graph(6), nx.cycle_graph(8))
    G_torus_64 = nx.cartesian_product(nx.cycle_graph(8), nx.cycle_graph(8))
    G_tube_64 = nx.cartesian_product(nx.cycle_graph(4), nx.cycle_graph(16))

    assert compute_reeb_1width(G_torus_48) == 6
    assert compute_reeb_1width(G_torus_64) == 8
    assert compute_reeb_1width(G_tube_64) == 6
    assert compute_reeb_1width(G_torus_64) / nx.diameter(G_torus_64) == 1.0
    assert abs(compute_reeb_1width(G_tube_64) / nx.diameter(G_tube_64) - 0.60) < 1e-12

    # Pinched dumbbell: two K_6 cliques joined by 2 bridge edges -> exact bal_cut == 2
    A_db = np.zeros((12, 12), dtype=np.int8)
    for i in range(6):
        for j in range(i + 1, 6):
            A_db[i, j] = A_db[j, i] = 1
            A_db[6 + i, 6 + j] = A_db[6 + j, 6 + i] = 1
    A_db[0, 6] = A_db[6, 0] = 1
    A_db[1, 7] = A_db[7, 1] = 1
    bc_db, sw_db = compute_balanced_cuts(A_db)
    assert bc_db == 2 and sw_db == 2

    # Strict permutation invariance of ORC and reeb_1width
    rng = np.random.default_rng(3203209)
    G_r = nx.random_regular_graph(4, 24, seed=19)
    A_r = nx.to_numpy_array(G_r, nodelist=range(24), dtype=np.int8)
    perm = rng.permutation(24)
    A_p = A_r[np.ix_(perm, perm)]
    _, _, _, sk2_r = _compute_full_orc_state(A_r)
    _, _, _, sk2_p = _compute_full_orc_state(A_p)
    assert abs(sk2_r - sk2_p) < 1e-14
    assert compute_reeb_1width(nx.from_numpy_array(A_r)) == compute_reeb_1width(nx.from_numpy_array(A_p))


def test_exp032_spectral_dim_15_separates_2d_torus_from_1d_tube() -> None:
    """Verify exact late-time local spectral dimension d_s_loc(15) cleanly separates
    2D flat torus C8xC8 (~1.99) from 1D tube C4xC16 (~1.22)."""
    A_t = nx.to_numpy_array(nx.cartesian_product(nx.cycle_graph(8), nx.cycle_graph(8)), dtype=np.int8)
    A_u = nx.to_numpy_array(nx.cartesian_product(nx.cycle_graph(4), nx.cycle_graph(16)), dtype=np.int8)
    st = exact_local_spectral_dims(A_t)
    su = exact_local_spectral_dims(A_u)
    assert st["d_s_loc_15"] > 1.90
    assert su["d_s_loc_15"] < 1.30
    assert st["p6_over_inv_n"] > 2.0
