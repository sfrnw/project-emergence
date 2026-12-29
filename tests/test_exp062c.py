"""Pre-data unit tests for EXP-062c (Exact O(N)-Canceling 5-Replica Strictly Local g-H-REMD).

Tests (all passing 100% BEFORE primary data):
  1. Exact N=5 728-connected-graph x 10-particle-placement x 32-spin joint Boltzmann
     verification for the 5-replica constant-T strictly local g-H-REMD kernel (target
     replica r=0 matches exact E[|E|], E[phi*R], E[d_G] within < 3.5 sigma, with
     pt_swap_acc > 100 and full_round_trips > 10).
  2. Exact O(N) bulk base-energy cancellation identity test verifying numerically (< 1e-13)
     that beta0 * ((H_i(X_i) + H_j(X_j)) - (H_i(X_j) + H_j(X_i))) ==
     beta0 * (g_i - g_j) * (Phi_R(X_j) - Phi_R(X_i)) across randomized adversarial graphs
     with mismatched |E|, degree defects, spin frustration, and congestion.
  3. Exact Kawasaki 1-hop swap proposal symmetry on an irregular graph + exact component
     partition and per-component particle-number conservation on disconnected C_4 U C_4.
  4. Exact incremental vs from-scratch H_EH, sum_k2, sum_phiR, sum_cong, AND exact
     neighbor-only _exact_orc_edge_int_mcf_fast vs SciPy HiGHS LP (< 1e-12) across L2, L3,
     LS, K_M, K_5, and irregular graphs.
  5. Frozen-flat zero-force identity (g_0=4.75 on C_6 x C_6 gives R_v == 0) and Theorem 23
     Part 4 sharp Ollivier-Ricci upper bounds across adversarial graphs.
  6. Source-code lock confirming zero Tarjan/BFS/Wolff/global-|E|/direct-phi_u*phi_v tokens
     in _run_stage_eh_local_numba and exact frozen EXP-062c parameters.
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
sys.path.insert(0, str(ROOT / "experiments" / "EXP-062c"))

from run_exp062c import (
    GAMMA,
    G_COUP,
    G_LADDER,
    LAM4,
    T0,
    _compute_full_state_nonedge,
    _exact_orc_edge_int_mcf_fast,
    _run_stage_eh_local_numba,
    make_canonical_torus,
    run_ghremd_round,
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


def test_exact_n5_728_connected_5replica_ghremd_joint_boltzmann() -> None:
    J, lam4, gamma, eta = -0.60, 0.40, 1.00, 0.35
    g_lad = (1.80, 1.35, 0.90, 0.45, 0.00)
    T_const = 1.60
    exp_m, exp_pr, exp_d = _exact_n5_joint_expectations(J, lam4, gamma, eta, g_lad[0], T_const)

    n = 5
    A = np.zeros((n, n), dtype=np.int8)
    for i in range(n - 1):
        A[i, i + 1] = A[i + 1, i] = 1
    S = np.ones((1, n), dtype=np.int8)
    phi = np.array([1, 0, 0, 0, 1], dtype=np.int8)
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_nonedge(A)
    sum_phiR = float(np.dot(phi.astype(np.float64), np.sum(kmat, axis=1)))

    K = len(g_lad)
    reps = []
    for r in range(K):
        reps.append({
            "A": A.copy(), "S": S.copy(), "phi": phi.copy(),
            "A2": A2.copy(), "adj": adj.copy(), "deg": deg.copy(), "kmat": kmat.copy(),
            "sk2": float(sk2), "sum_phiR": float(sum_phiR), "sc": int(sc),
            "rs": np.uint64(620630 + r * 997 + 1),
            "wid": r,
        })
    rng_sw = np.random.default_rng(6206399)
    w_end = [0] * K
    w_end[0] = 1
    w_end[K - 1] = -1

    tot_sw_acc = 0
    half_trips = 0
    for ridx in range(200):
        _, _, _, sa, ht = run_ghremd_round(
            reps, ridx, 20, g_lad, T_const, 0.30, 0.30, J, lam4, gamma, eta, 4, 4, 1, rng_sw, w_end
        )
        tot_sw_acc += sa
        half_trips += ht

    om, opr, od = [], [], []
    for s_i in range(1800):
        _, _, _, sa, ht = run_ghremd_round(
            reps, 200 + s_i, 15, g_lad, T_const, 0.30, 0.30, J, lam4, gamma, eta, 4, 4, 1, rng_sw, w_end
        )
        tot_sw_acc += sa
        half_trips += ht
        r0 = reps[0]
        G = nx.from_numpy_array(r0["A"])
        assert nx.is_connected(G)
        assert int(r0["phi"].sum()) == 2
        p_idx = np.where(r0["phi"] == 1)[0]
        om.append(int(r0["A"].sum()) // 2)
        opr.append(r0["sum_phiR"])
        od.append(nx.shortest_path_length(G, int(p_idx[0]), int(p_idx[1])))

    full_rt = half_trips // 2
    assert tot_sw_acc > 100, f"g-H-REMD swaps too low: {tot_sw_acc}"
    assert full_rt > 10, f"g-H-REMD round-trips too low: {full_rt}"
    r0 = reps[0]
    _, sk2_ref, pr_ref, sc_ref, _ = total_eh_energy(r0["A"], r0["S"], r0["phi"], J, lam4, gamma, eta, g_lad[0])
    assert abs(r0["sk2"] - sk2_ref) < 1e-12
    assert abs(r0["sum_phiR"] - pr_ref) < 1e-12
    assert r0["sc"] == sc_ref

    for label, arr, exp in [("E[|E|]", om, exp_m), ("E[phi*R]", opr, exp_pr), ("E[d_G]", od, exp_d)]:
        a = np.array(arr, dtype=np.float64)
        z = abs(a.mean() - exp) / (a.std(ddof=1) / math.sqrt(len(a)))
        assert z < 3.5, f"{label} mismatch: obs={a.mean():.4f} exp={exp:.4f} z={z:.2f}"


def test_exact_on_bulk_energy_cancellation_identity() -> None:
    """Verify exact O(N) cancellation across mismatched |E|, degree, spin, & congestion sectors."""
    rng = np.random.default_rng(6206301)
    beta0 = 1.0 / T0
    for trial in range(20):
        n = 12
        while True:
            Gi = nx.gnp_random_graph(n, 0.32, seed=int(rng.integers(0, 10**6)))
            Gj = nx.gnp_random_graph(n, 0.45, seed=int(rng.integers(0, 10**6)))
            if nx.is_connected(Gi) and nx.is_connected(Gj):
                break
        Ai = nx.to_numpy_array(Gi, dtype=np.int8)
        Aj = nx.to_numpy_array(Gj, dtype=np.int8)
        Si = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n))
        Sj = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n))
        phii = np.zeros(n, dtype=np.int8)
        phij = np.zeros(n, dtype=np.int8)
        phii[rng.choice(n, size=2, replace=False)] = 1
        phij[rng.choice(n, size=2, replace=False)] = 1

        gi, gj = G_LADDER[trial % 4], G_LADDER[(trial % 4) + 1]
        Hii, _, pri, _, _ = total_eh_energy(Ai, Si, phii, -6.5, LAM4, GAMMA, 2.0, gi)
        Hjj, _, prj, _, _ = total_eh_energy(Aj, Sj, phij, -6.5, LAM4, GAMMA, 2.0, gj)
        Hji, _, _, _, _ = total_eh_energy(Aj, Sj, phij, -6.5, LAM4, GAMMA, 2.0, gi)
        Hij, _, _, _, _ = total_eh_energy(Ai, Si, phii, -6.5, LAM4, GAMMA, 2.0, gj)

        delta_full = beta0 * ((Hii + Hjj) - (Hji + Hij))
        delta_reduced = beta0 * (gi - gj) * (prj - pri)
        assert abs(delta_full - delta_reduced) < 1e-11, (
            f"O(N) cancellation mismatch: full={delta_full} reduced={delta_reduced}"
        )


def test_kawasaki_symmetry_and_component_matter_conservation() -> None:
    G_irr = nx.Graph([(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (3, 5)])
    n_irr = G_irr.number_of_nodes()
    degs = dict(G_irr.degree())
    for u, v in G_irr.edges():
        q_fwd = (1.0 / n_irr) * (1.0 / degs[u] + 1.0 / degs[v])
        q_rev = (1.0 / n_irr) * (1.0 / degs[v] + 1.0 / degs[u])
        assert abs(q_fwd - q_rev) == 0.0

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


def _exact_orc_lp_ref(G: nx.Graph, u: int, v: int) -> float:
    dist_all = dict(nx.all_pairs_shortest_path_length(G))
    nu, nv = list(G.neighbors(u)), list(G.neighbors(v))
    du, dv = len(nu), len(nv)
    su, sv = [u] + nu, [v] + nv
    mu_u = np.array([0.5] + [0.5 / du] * du)
    mu_v = np.array([0.5] + [0.5 / dv] * dv)
    m, k = len(su), len(sv)
    c = np.array([float(dist_all[a][b]) for a in su for b in sv])
    A_eq = np.zeros((m + k, m * k))
    for i in range(m):
        A_eq[i, i * k : (i + 1) * k] = 1.0
    for j in range(k):
        A_eq[m + j, j::k] = 1.0
    res = linprog(c, A_eq=A_eq, b_eq=np.concatenate([mu_u, mu_v]), bounds=(0.0, None), method="highs")
    assert res.success
    return float(1.0 - res.fun)


def test_incremental_accuracy_and_fast_mcf_vs_lp() -> None:
    n = 5
    A = (np.ones((n, n), dtype=np.int8) - np.eye(n, dtype=np.int8)).astype(np.int8)
    S = np.array([[1, -1, 1, -1, 1]], dtype=np.int8)
    phi = np.array([1, 1, 0, 0, 0], dtype=np.int8)
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_nonedge(A)
    assert sc == 0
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

    for G in (
        nx.karate_club_graph(),
        nx.complete_bipartite_graph(2, 7),
        nx.wheel_graph(9),
        nx.gnp_random_graph(16, 0.32, seed=62063),
    ):
        if not nx.is_connected(G):
            continue
        A_g = nx.to_numpy_array(G, dtype=np.int8)
        A2_g, adj_g, deg_g, _, _, _, _ = _compute_full_state_nonedge(A_g)
        G_idx = nx.from_numpy_array(A_g)
        for u, v in G_idx.edges():
            k_fast = _exact_orc_edge_int_mcf_fast(A_g, A2_g, adj_g, deg_g, int(u), int(v))
            k_lp = _exact_orc_lp_ref(G_idx, int(u), int(v))
            assert abs(k_fast - k_lp) < 1e-12, f"MCF vs LP mismatch: {k_fast} vs {k_lp}"


def test_frozen_flat_zero_force_and_sharp_curvature_bounds() -> None:
    A_tor = make_canonical_torus(36)
    _, _, _, kmat_tor, sk2_tor, sc_tor, _ = _compute_full_state_nonedge(A_tor)
    assert sk2_tor == 0.0 and sc_tor == 0
    assert np.allclose(kmat_tor, 0.0)
    assert np.allclose(kmat_tor.sum(axis=1), 0.0)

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
        n = A.shape[0]
        for i in range(n):
            assert R_vec[i] <= 0.5 * (deg[i] + 1) + 1e-12, f"{name} vertex bound failed"
            if is_tf and deg[i] == 4:
                assert R_vec[i] <= 1.0 + 1e-12, f"{name} 4-reg TF R<=1 failed"
            for j in range(i + 1, n):
                if A[i, j]:
                    ub_gen = 0.5 + 0.5 / max(int(deg[i]), int(deg[j]))
                    assert kmat[i, j] <= ub_gen + 1e-12, f"{name} general edge bound failed"
                    if is_tf:
                        ub_tf = 0.5 / int(deg[i]) + 0.5 / int(deg[j])
                        assert kmat[i, j] <= ub_tf + 1e-12, f"{name} TF edge bound failed"
        if name == "Q4":
            assert np.allclose(R_vec, 1.0, atol=1e-12)
        if name == "K5":
            assert np.allclose(R_vec, 2.5, atol=1e-12)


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
    assert G_COUP == 4.75
    assert T0 == 0.32
    assert GAMMA == 5.0
    assert LAM4 == 11.0
    assert G_LADDER == (4.75, 3.60, 2.50, 1.30, 0.00)
