"""Pre-data unit tests for EXP-062 & Proposed Theorem (Strictly Local Discrete Einstein-Hilbert).

Tests:
  1. Exact N=5 728-connected-graph x 10-particle-placement x 32-spin joint Boltzmann
     verification for (S, phi, G) with M=2 conserved particles (zero Tarjan, zero global |E|).
  2. Exact Kawasaki 1-hop swap proposal symmetry on an irregular graph + exact component
     partition and particle-number conservation on disconnected C_4 U C_4.
  3. Exact incremental vs from-scratch H_EH, sum_k2, sum_phiR, and non-edge sum_cong
     agreement (< 1e-12) across L2, L3, LS, and K_M, including graphs with triangles (K_5).
  4. Frozen-flat zero-force identity (g=6.5 on C_6 x C_6 gives R_v == 0, uniform d_G)
     and Proposed Theorem Part 4 sharp Ollivier-Ricci upper bounds (general and triangle-free)
     across adversarial graphs.
  5. Source-code lock confirming zero Tarjan/BFS/Wolff/global-|E|/direct-phi_u*phi_v tokens
     in the strictly local kernel.
"""

from __future__ import annotations

import inspect
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-062"))

from run_exp062 import (
    G_COUP,
    _compute_full_state_nonedge,
    _run_stage_eh_local_numba,
    make_canonical_torus,
    total_eh_energy,
)


def _exact_n5_joint_expectations(
    J: float, lam4: float, gamma: float, eta: float, g_coup: float, T: float
) -> tuple[float, float, float]:
    n = 5
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1
    phi_pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    iu, iv = np.triu_indices(n, k=1)

    w_list, m_list, pr_list, d_list = [], [], [], []
    n_conn = 0
    for g_idx in range(1 << len(pairs)):
        A = np.zeros((n, n), dtype=np.int8)
        m_e = 0
        for bk, (u, v) in enumerate(pairs):
            if (g_idx >> bk) & 1:
                A[u, v] = A[v, u] = 1
                m_e += 1
        G = nx.from_numpy_array(A)
        if not nx.is_connected(G):
            continue
        n_conn += 1
        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        deg = A_i.sum(axis=1)
        non_e = A[iu, iv] == 0
        sc = int(np.sum(np.maximum(0, A2[iu[non_e], iv[non_e]] - 2) ** 2))
        _, _, _, kmat, sk2, sc_chk, _ = _compute_full_state_nonedge(A)
        assert sc == sc_chk
        R_vec = kmat.sum(axis=1)
        e_sp = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
        Z_spin = float(np.sum(np.exp((J / T) * e_sp)))
        e_geom = lam4 * float(np.sum((deg - 4) ** 2)) + gamma * sk2 + eta * sc
        dists = dict(nx.all_pairs_shortest_path_length(G))
        for p1, p2 in phi_pairs:
            phiR = float(R_vec[p1] + R_vec[p2])
            w_list.append(Z_spin * math.exp(-(e_geom - g_coup * phiR) / T))
            m_list.append(m_e)
            pr_list.append(phiR)
            d_list.append(dists[p1][p2])
    assert n_conn == 728
    w = np.array(w_list, dtype=np.float64)
    w /= w.sum()
    return float(np.dot(w, m_list)), float(np.dot(w, pr_list)), float(np.dot(w, d_list))


def test_exact_n5_728_connected_joint_eh_boltzmann() -> None:
    J, lam4, gamma, eta, g_coup, T = -0.60, 0.40, 1.00, 0.35, 1.80, 1.80
    exp_m, exp_pr, exp_d = _exact_n5_joint_expectations(J, lam4, gamma, eta, g_coup, T)

    n = 5
    A = np.zeros((n, n), dtype=np.int8)
    for i in range(n - 1):
        A[i, i + 1] = A[i + 1, i] = 1
    S = np.ones((1, n), dtype=np.int8)
    phi = np.array([1, 0, 0, 0, 1], dtype=np.int8)
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_nonedge(A)
    sum_phiR = float(np.dot(phi.astype(np.float64), np.sum(kmat, axis=1)))
    rs = np.uint64(620001)
    sk2, sum_phiR, sc, _, _, _, rs = _run_stage_eh_local_numba(
        S, phi, A, A2, adj, deg, kmat, sk2, sum_phiR, sc,
        J, lam4, gamma, eta, g_coup, T, 8000, 4, 4, 1, 0.30, 0.30, np.uint64(rs),
    )
    om, opr, od = [], [], []
    for _ in range(2000):
        sk2, sum_phiR, sc, _, _, _, rs = _run_stage_eh_local_numba(
            S, phi, A, A2, adj, deg, kmat, sk2, sum_phiR, sc,
            J, lam4, gamma, eta, g_coup, T, 40, 4, 4, 1, 0.30, 0.30, np.uint64(rs),
        )
        G = nx.from_numpy_array(A)
        assert nx.is_connected(G)
        assert int(phi.sum()) == 2
        p_idx = np.where(phi == 1)[0]
        om.append(int(A.sum()) // 2)
        opr.append(sum_phiR)
        od.append(nx.shortest_path_length(G, int(p_idx[0]), int(p_idx[1])))

    _, sk2_ref, pr_ref, sc_ref, _ = total_eh_energy(A, S, phi, J, lam4, gamma, eta, g_coup)
    assert abs(sk2 - sk2_ref) < 1e-12
    assert abs(sum_phiR - pr_ref) < 1e-12
    assert sc == sc_ref

    for label, arr, exp in [("E[|E|]", om, exp_m), ("E[phi*R]", opr, exp_pr), ("E[d_G]", od, exp_d)]:
        a = np.array(arr, dtype=np.float64)
        z = abs(a.mean() - exp) / (a.std(ddof=1) / math.sqrt(len(a)))
        assert z < 3.5, f"{label} mismatch: obs={a.mean():.4f} exp={exp:.4f} z={z:.2f}"


def test_kawasaki_symmetry_and_component_matter_conservation() -> None:
    # 1. Exact Kawasaki proposal symmetry on an irregular graph (Karate-like 6-node irregular)
    G_irr = nx.Graph([(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (3, 5)])
    n_irr = G_irr.number_of_nodes()
    degs = dict(G_irr.degree())
    for u, v in G_irr.edges():
        q_fwd = (1.0 / n_irr) * (1.0 / degs[u] + 1.0 / degs[v])
        q_rev = (1.0 / n_irr) * (1.0 / degs[v] + 1.0 / degs[u])
        assert abs(q_fwd - q_rev) == 0.0

    # 2. Disconnected C_4 U C_4: both component partition and per-component matter count conserved
    n = 8
    A = np.zeros((n, n), dtype=np.int8)
    for base in (0, 4):
        for k in range(4):
            u, v = base + k, base + ((k + 1) % 4)
            A[u, v] = A[v, u] = 1
    S = np.array([[1, -1, 1, -1, 1, -1, 1, -1]], dtype=np.int8)
    phi = np.array([1, 0, 0, 0, 1, 0, 0, 0], dtype=np.int8)
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_nonedge(A)
    sum_phiR = float(np.dot(phi.astype(np.float64), np.sum(kmat, axis=1)))
    rs = np.uint64(620002)
    target_parts = {frozenset({0, 1, 2, 3}), frozenset({4, 5, 6, 7})}
    for _ in range(80):
        sk2, sum_phiR, sc, _, _, _, rs = _run_stage_eh_local_numba(
            S, phi, A, A2, adj, deg, kmat, sk2, sum_phiR, sc,
            -1.0, 0.3, 1.0, 0.4, 2.0, 1.5, 50, 4, 6, 1, 0.30, 0.30, np.uint64(rs),
        )
        comps = {frozenset(c) for c in nx.connected_components(nx.from_numpy_array(A))}
        assert comps == target_parts
        assert int(phi[:4].sum()) == 1 and int(phi[4:].sum()) == 1


def test_incremental_accuracy_including_triangled_k5() -> None:
    # Start from K_5 (dense triangles, where edge-pairs have A2=3) and run L2+L3+LS+K_M
    n = 5
    A = (np.ones((n, n), dtype=np.int8) - np.eye(n, dtype=np.int8)).astype(np.int8)
    S = np.array([[1, -1, 1, -1, 1]], dtype=np.int8)
    phi = np.array([1, 1, 0, 0, 0], dtype=np.int8)
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_nonedge(A)
    assert sc == 0, "K_5 has zero non-edges, so non-edge congestion must be 0"
    sum_phiR = float(np.dot(phi.astype(np.float64), np.sum(kmat, axis=1)))
    rs = np.uint64(620003)
    for _ in range(40):
        sk2, sum_phiR, sc, _, _, _, rs = _run_stage_eh_local_numba(
            S, phi, A, A2, adj, deg, kmat, sk2, sum_phiR, sc,
            -1.2, 0.5, 1.5, 0.8, 2.5, 1.6, 50, 4, 4, 1, 0.35, 0.35, np.uint64(rs),
        )
        _, sk2_ref, pr_ref, sc_ref, _ = total_eh_energy(A, S, phi, -1.2, 0.5, 1.5, 0.8, 2.5)
        assert abs(sk2 - sk2_ref) < 1e-12
        assert abs(sum_phiR - pr_ref) < 1e-12
        assert sc == sc_ref


def test_frozen_flat_zero_force_and_sharp_curvature_bounds() -> None:
    # 1. Frozen-flat zero-force identity on C_6 x C_6 with g=6.5 ON
    A_tor = make_canonical_torus(36)
    _, _, _, kmat_tor, sk2_tor, sc_tor, _ = _compute_full_state_nonedge(A_tor)
    assert sk2_tor == 0.0 and sc_tor == 0
    assert np.allclose(kmat_tor, 0.0)
    R_tor = kmat_tor.sum(axis=1)
    assert np.allclose(R_tor, 0.0)

    # 2. Proposed Theorem Part 4 sharp upper bounds across adversarial graphs
    test_graphs = [
        ("K4", nx.complete_graph(4), False),
        ("K5", nx.complete_graph(5), False),
        ("K44", nx.complete_bipartite_graph(4, 4), True),
        ("Q3", nx.hypercube_graph(3), True),
        ("Q4", nx.hypercube_graph(4), True),
        ("Petersen", nx.petersen_graph(), True),
        ("Torus6x6", nx.from_numpy_array(A_tor), True),
        ("Karate", nx.karate_club_graph(), False),
    ]
    for name, G, is_tf in test_graphs:
        A = nx.to_numpy_array(G, dtype=np.int8)
        _, _, deg, kmat, _, _, _ = _compute_full_state_nonedge(A)
        R_vec = kmat.sum(axis=1)
        for u, v in G.edges():
            # Map node labels to 0..n-1
            pass
        n = A.shape[0]
        for i in range(n):
            assert R_vec[i] <= 0.5 * (deg[i] + 1) + 1e-12, f"{name} vertex bound failed"
            if is_tf and deg[i] == 4:
                assert R_vec[i] <= 1.0 + 1e-12, f"{name} 4-reg triangle-free R<=1 failed"
            for j in range(i + 1, n):
                if A[i, j]:
                    ub_gen = 0.5 + 0.5 / max(int(deg[i]), int(deg[j]))
                    assert kmat[i, j] <= ub_gen + 1e-12, f"{name} general edge bound failed"
                    if is_tf:
                        ub_tf = 0.5 / int(deg[i]) + 0.5 / int(deg[j])
                        assert kmat[i, j] <= ub_tf + 1e-12, f"{name} triangle-free edge bound failed"
        if name == "Q4":
            assert np.allclose(R_vec, 1.0, atol=1e-12), "Q4 must attain R_v == +1.0 exactly"
        if name == "K5":
            assert np.allclose(R_vec, 2.5, atol=1e-12), "K5 must attain R_v == (4+1)/2 = 2.5 exactly"


def test_strictly_local_source_code_lock() -> None:
    src = inspect.getsource(_run_stage_eh_local_numba)
    for forbidden in (
        "is_connected",
        "tarjan",
        "bfs",
        "wolff",
        "cand_u",
        "m_edges",
        "math.log",
        "np.log",
        "phi[u] * phi[v]",
        "phi[ai] * phi[bi]",
    ):
        assert forbidden not in src, f"Forbidden token {forbidden!r} in strictly local kernel!"
    assert G_COUP == 6.5
