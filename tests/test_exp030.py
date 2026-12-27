"""Unit tests for EXP-030 incremental local Ollivier-Ricci curvature updates,
coupled spin-graph detailed balance on N=4 (all 38 connected graphs), exact pentagon
counting, and Role 6's EXP-028 proof boundary regression checks (C5xC5 and girth-6 Levi).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-030"))

from run_exp030 import (  # noqa: E402
    _compute_full_orc_state,
    _eval_local_orc_delta,
    _is_connected_numba,
    _run_stage_numba,
    _toggle_edge_A2_deg,
    count_pentagons_numba,
)


def test_incremental_local_orc_matches_full_recomputation() -> None:
    """Verify bit-exact (<1e-13) agreement of incremental local ORC sum_k2 and kmat
    with full recomputation across 300 random single-edge toggles and 300 2-edge switches."""
    rng = np.random.default_rng(3003001)
    n = 18
    G = nx.random_regular_graph(4, n, seed=42)
    A = nx.to_numpy_array(G, nodelist=range(n), dtype=np.int8)
    A2, deg, kmat, sum_k2 = _compute_full_orc_state(A)
    in_U = np.zeros(n, dtype=np.int8)
    rem_u = np.empty(2, dtype=np.int32)
    rem_v = np.empty(2, dtype=np.int32)

    # 300 random single-edge toggles (maintaining min degree >= 1)
    for _ in range(300):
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

    # 300 random 2-edge switches
    sw_done = 0
    for _ in range(5000):
        if sw_done >= 300:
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
    assert sw_done == 300


def test_coupled_spin_ricci_exact_boltzmann_n4() -> None:
    """Verify exact detailed balance of _run_stage_numba over ALL 38 connected simple graphs
    on N=4 coupled to q=2 antiferromagnetic spins + exact LP Ricci flatness."""
    n, q = 4, 2
    J, gamma, lam, T = -0.50, 2.0, 0.50, 1.50
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1

    weights = []
    m_vals = []
    sk2_vals = []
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
    st = np.uint64(3003099)
    sum_k2, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sum_k2, J, gamma, lam, T, 4000, st)

    n_samp = 5000
    ms = np.empty(n_samp)
    sk2s = np.empty(n_samp)
    for k in range(n_samp):
        sum_k2, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sum_k2, J, gamma, lam, T, 4, np.uint64(st))
        ms[k] = int(A.sum()) // 2
        sk2s[k] = sum_k2

    assert abs(float(np.mean(ms)) - exact_m) < 0.04
    assert abs(float(np.mean(sk2s)) - exact_sk2) < 0.04


def test_pentagons_and_role6_proof_boundary_regressions() -> None:
    """Verify exact 5-cycle counter AND lock Role 6's EXP-028 proof boundary fixes:
    C5 x C5 has kappa = +1/8 (requiring a,b >= 6 for exact 0), and girth-6 PG(2,3) Levi
    graph has exact kappa = -1/2 on all 52 edges."""
    assert count_pentagons_numba(nx.to_numpy_array(nx.cycle_graph(5), dtype=np.int8)) == 1
    assert count_pentagons_numba(nx.to_numpy_array(nx.petersen_graph(), dtype=np.int8)) == 12
    assert count_pentagons_numba(nx.to_numpy_array(nx.complete_graph(5), dtype=np.int8)) == 12
    assert count_pentagons_numba(nx.to_numpy_array(nx.hypercube_graph(4), dtype=np.int8)) == 0

    # C5 x C5: exact kappa = +1/8 on 100% of edges
    A_c5 = nx.to_numpy_array(nx.grid_2d_graph(5, 5, periodic=True), dtype=np.int8)
    _, _, km5, _ = _compute_full_orc_state(A_c5)
    vals5 = [km5[i, j] for i in range(25) for j in range(i + 1, 25) if A_c5[i, j]]
    assert all(abs(v - 0.125) < 1e-12 for v in vals5)

    # C6 x C6: exact kappa = 0.0 on 100% of edges
    A_c6 = nx.to_numpy_array(nx.grid_2d_graph(6, 6, periodic=True), dtype=np.int8)
    _, _, km6, _ = _compute_full_orc_state(A_c6)
    vals6 = [km6[i, j] for i in range(36) for j in range(i + 1, 36) if A_c6[i, j]]
    assert all(abs(v) < 1e-12 for v in vals6)

    # PG(2, 3) point-line incidence (Levi) graph: 26 vertices, 4-regular, girth 6 -> exact -1/2 on all 52 edges!
    pts = []
    for x in range(3):
        for y in range(3):
            for z in range(3):
                if (x, y, z) == (0, 0, 0):
                    continue
                for v in (x, y, z):
                    if v != 0:
                        inv = 1 if v == 1 else 2
                        p = ((x * inv) % 3, (y * inv) % 3, (z * inv) % 3)
                        if p not in pts:
                            pts.append(p)
                        break
    assert len(pts) == 13
    A_levi = np.zeros((26, 26), dtype=np.int8)
    for i, p in enumerate(pts):
        for j, l in enumerate(pts):
            if (p[0] * l[0] + p[1] * l[1] + p[2] * l[2]) % 3 == 0:
                A_levi[i, 13 + j] = A_levi[13 + j, i] = 1
    assert int(A_levi.sum()) // 2 == 52
    _, _, km_l, _ = _compute_full_orc_state(A_levi)
    vals_l = [km_l[i, j] for i in range(26) for j in range(i + 1, 26) if A_levi[i, j]]
    assert all(abs(v - (-0.5)) < 1e-12 for v in vals_l)
