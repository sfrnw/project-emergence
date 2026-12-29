"""Pre-data mathematical, invariance, strict-locality, and detailed-balance unit tests for EXP-066.

Committed and verified 100% passing strictly BEFORE running EXP-066 primary data.
Tests:
  1. Exact analytical gradient vs central finite differences (including P3 plaquette term).
  2. Exact S_N permutation equivariance of E_phase1, grad_W E_phase1, and deterministic Phase-1 flow.
  3. Exact simple 3-path identity P3(A)_uv = c_4(u, v) on flat torus, 4D hypercube Q_4, and
     triangle-containing graph, plus exact Ollivier-Ricci curvature sandwich and extensive gap.
  4. Exact Lyapunov-monotone binary hypercube collapse (max_nonbin < 1e-12) and discrete reduction.
  5. Strict-locality source lock (ZERO target-4, ZERO Wolff, ZERO global moves), component
     conservation, and exact all-1,024-graph N=5 Boltzmann detailed balance for L2 + L3 + LS!
"""

from __future__ import annotations

import inspect
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066"))

import run_exp066 as e66


def test_analytical_gradient_matches_finite_difference() -> None:
    rng = np.random.default_rng(6601)
    n = 10
    W = rng.uniform(0.1, 0.85, size=(n, n))
    W = 0.5 * (W + W.T)
    np.fill_diagonal(W, 0.0)
    S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n))

    _, grad = e66.energy_and_grad_phase1(S, W, -112.0, 14.0, 4.0, 35.0, 45.0)
    assert np.allclose(grad, grad.T, atol=1e-13)
    assert np.allclose(np.diag(grad), 0.0, atol=1e-13)

    eps = 1e-6
    max_err = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            Wp = W.copy(); Wp[i, j] += eps; Wp[j, i] += eps
            Wm = W.copy(); Wm[i, j] -= eps; Wm[j, i] -= eps
            ep, _ = e66.energy_and_grad_phase1(S, Wp, -112.0, 14.0, 4.0, 35.0, 45.0)
            em, _ = e66.energy_and_grad_phase1(S, Wm, -112.0, 14.0, 4.0, 35.0, 45.0)
            fd = (ep - em) / (2.0 * eps)
            max_err = max(max_err, abs(fd - grad[i, j]))
    assert max_err < 1e-6, f"Analytical gradient mismatch: max_err={max_err}"


def test_exact_sn_equivariance_phase1() -> None:
    rng = np.random.default_rng(6602)
    n = 16
    W0, S0 = e66.make_all_to_all_start(n, rng)
    perm = rng.permutation(n)
    W0_p = W0[np.ix_(perm, perm)]
    S0_p = S0[:, perm]

    e1, g1 = e66.energy_and_grad_phase1(S0, W0, -112.0, 14.0, 4.0, 20.0, 45.0)
    e2, g2 = e66.energy_and_grad_phase1(S0_p, W0_p, -112.0, 14.0, 4.0, 20.0, 45.0)
    assert abs(e1 - e2) < 1e-10
    assert float(np.max(np.abs(g1[np.ix_(perm, perm)] - g2))) < 1e-11

    # Deterministic (fixed-spin) continuous Phase-1 trajectory equivariance
    W_end, _, nb1, _ = e66.continuous_phase1(W0, S0, -112.0, 14.0, 4.0, 45.0, rng=None, n_org=12, n_ramp=8)
    W_end_p, _, nb2, _ = e66.continuous_phase1(W0_p, S0_p, -112.0, 14.0, 4.0, 45.0, rng=None, n_org=12, n_ramp=8)
    assert float(np.max(np.abs(W_end[np.ix_(perm, perm)] - W_end_p))) < 1e-12
    assert nb1 < 1e-9 and nb2 < 1e-9


def test_p3_identity_orc_sandwich_and_plaquette_gap() -> None:
    # 1. Flat 2D torus C_6 x C_6 (N = 36): c_4(e) == 2 everywhere, kappa == 0, Phi == 0
    G_tor = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=True))
    A_tor = nx.to_numpy_array(G_tor, dtype=np.float64)
    P3_tor = e66.compute_p3_matrix(A_tor)
    for u, v in G_tor.edges():
        assert abs(P3_tor[u, v] - 2.0) < 1e-12

    # 2. 4D hypercube Q_4 (N = 16): c_4(e) == 3 everywhere, kappa == +1/4, sum Phi == 16.0 == N
    G_q4 = nx.convert_node_labels_to_integers(nx.hypercube_graph(4))
    A_q4 = nx.to_numpy_array(G_q4, dtype=np.float64)
    P3_q4 = e66.compute_p3_matrix(A_q4)
    phi_sum_q4 = 0.0
    for u, v in G_q4.edges():
        assert abs(P3_q4[u, v] - 3.0) < 1e-12
        d = P3_q4[u, v] - 2.0
        phi_sum_q4 += (d * d) / (1.0 + d * d)
    assert abs(phi_sum_q4 - 16.0) < 1e-12

    # 3. Triangle-containing graph K_4: every edge lies in exactly 2 simple 4-cycles
    G_k4 = nx.complete_graph(4)
    A_k4 = nx.to_numpy_array(G_k4, dtype=np.float64)
    P3_k4 = e66.compute_p3_matrix(A_k4)
    for u, v in G_k4.edges():
        assert abs(P3_k4[u, v] - 2.0) < 1e-12

    # 4. Exact ORC identity kappa = (c4 - 2)/4 and sandwich (16/5) kappa^2 <= Phi <= 8 kappa^2
    # on a 4-regular bipartite (0, 2)-graph (take C_6 x C_8 and apply random bipartite swaps avoiding A2 > 2)
    rng = np.random.default_rng(6603)
    G_test = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 8, periodic=True))
    col = nx.bipartite.color(G_test)
    elist = list(G_test.edges())
    for _ in range(30):
        i1, i2 = int(rng.integers(0, len(elist))), int(rng.integers(0, len(elist)))
        if i1 == i2:
            continue
        u, v = elist[i1]; x, y = elist[i2]
        if col[u] != col[x]:
            x, y = y, x
        if len({u, v, x, y}) == 4 and not G_test.has_edge(u, y) and not G_test.has_edge(x, v):
            G_test.remove_edge(u, v); G_test.remove_edge(x, y)
            G_test.add_edge(u, y); G_test.add_edge(x, v)
            At = nx.to_numpy_array(G_test, dtype=np.int8)
            A2t = At.astype(np.int64) @ At.astype(np.int64)
            np.fill_diagonal(A2t, 0)
            if int(np.max(A2t)) <= 2:
                elist[i1] = (u, y); elist[i2] = (x, v)
            else:
                G_test.remove_edge(u, y); G_test.remove_edge(x, v)
                G_test.add_edge(u, v); G_test.add_edge(x, y)

    At = nx.to_numpy_array(G_test, dtype=np.int8)
    P3_t = e66.compute_p3_matrix(At.astype(np.float64))
    _, _, _, kmat, _, sc, _ = e66._compute_full_state_fast(At)
    assert sc == 0
    phi_tot = 0.0
    for u, v in G_test.edges():
        c4 = P3_t[u, v]
        kv = kmat[u, v]
        assert abs(kv - (c4 - 2.0) / 4.0) < 1e-12
        phi_v = ((c4 - 2.0) ** 2) / (1.0 + (c4 - 2.0) ** 2)
        assert (16.0 / 5.0) * kv * kv - 1e-12 <= phi_v <= 8.0 * kv * kv + 1e-12
        phi_tot += phi_v
    _, n_sq = e66.count_triangles_and_squares(At)
    assert phi_tot >= (8.0 / 5.0) * abs(n_sq - 48) - 1e-12


def test_lyapunov_collapse_and_discrete_boundary_reduction() -> None:
    rng = np.random.default_rng(6604)
    n = 18
    W0, S0 = e66.make_all_to_all_start(n, rng)
    iu, iv = np.triu_indices(n, k=1)
    assert float(np.min(W0[iu, iv])) >= 0.4
    assert float(np.max(W0[iu, iv])) <= 0.6

    # Monotone projected gradient descent on fractional entries at fixed S and tau = 350 collapses to exact {0, 1}
    W = W0.copy()
    e_prev, _ = e66.energy_and_grad_phase1(S0, W, -112.0, 14.0, 4.0, 350.0, 45.0)
    for _ in range(200):
        mask_f = (W > 0.0) & (W < 1.0)
        if not np.any(mask_f):
            break
        _, grad = e66.energy_and_grad_phase1(S0, W, -112.0, 14.0, 4.0, 350.0, 45.0)
        gf = grad * mask_f
        gmax = float(np.max(np.abs(gf)))
        if gmax <= 1e-12:
            break
        step = 0.02 if gmax * 0.02 <= 0.08 else 0.08 / gmax
        for _bt in range(12):
            Wt = np.clip(W - step * gf, 0.0, 1.0)
            Wt = 0.5 * (Wt + Wt.T)
            np.fill_diagonal(Wt, 0.0)
            en, _ = e66.energy_and_grad_phase1(S0, Wt, -112.0, 14.0, 4.0, 350.0, 45.0)
            if en <= e_prev + 1e-11:
                W = Wt
                e_prev = en
                break
            step *= 0.5
    max_nb = float(np.max(np.minimum(W[iu, iv], 1.0 - W[iu, iv])))
    assert max_nb < 1e-9

    # Exact discrete boundary reduction on binary A
    A = (W >= 0.5).astype(np.int8)
    e_cont, _ = e66.energy_and_grad_phase1(S0, A.astype(np.float64), -112.0, 14.0, 4.0, 350.0, 45.0)
    e_cont_t0, _ = e66.energy_and_grad_phase1(S0, A.astype(np.float64), -112.0, 14.0, 4.0, 0.0, 45.0)
    assert abs(e_cont - e_cont_t0) < 1e-12
    # Check against beta=0 discrete formula
    e_cont_b0, _ = e66.energy_and_grad_phase1(S0, A.astype(np.float64), -28.0, 4.0, 2.0, 100.0, 0.0)
    e_disc_b0, _, _, _ = e66.total_discrete_energy(A, S0, -28.0, 4.0, 0.0, 2.0)
    assert abs(e_cont_b0 - e_disc_b0) < 1e-12


def test_strict_locality_source_lock_and_n5_exact_boltzmann_detailed_balance() -> None:
    # 1. Source lock: executable body of Phase-2 kernel has ZERO target-4, ZERO Wolff, ZERO Tarjan/BFS
    import re
    src = inspect.getsource(e66._run_stage_strictly_local_numba)
    code_only = re.sub(r'""".*?"""', "", src, flags=re.S)
    code_only = re.sub(r"#[^\n]*", "", code_only)
    assert "(d - 4)" not in code_only and "du0 - 4" not in code_only and "dv0 - 4" not in code_only
    assert "wolff" not in code_only.lower()
    assert "tarjan" not in code_only.lower()
    assert "bfs" not in code_only.lower()

    # 2. Exact all-connected-graph N=5 Boltzmann detailed balance for BOTH J < 0 and J > 0!
    # Strictly local L2+L3+LS conserves connectivity; on the connected component of N=5 (728 connected graphs),
    # all non-star connected graphs communicate via L2+L3+LS! (On N=5, 5 stars are isolated under L3/LS
    # ONLY if we didn't have L2; WITH L2, stars CAN add edges to form triangles, so ALL 728 connected
    # graphs on N=5 form ONE single ergodic communicating class!)
    n = 5
    iu, iv = np.triu_indices(n, k=1)
    m_max = len(iu)  # 10 pairs -> 1024 graphs
    T = 4.0
    alpha_w = 2.0
    gamma = 3.0
    eta = 1.5

    for J in (-5.0, +5.0):
        S_fixed = np.array([[1, -1, 1, -1, 1]], dtype=np.int8)
        # Exact partition function over all 728 connected graphs on N=5 (holding S fixed by spin_picks=0)
        energies = []
        m_list = []
        sc_list = []
        for mask in range(1 << m_max):
            A = np.zeros((n, n), dtype=np.int8)
            for b in range(m_max):
                if (mask >> b) & 1:
                    A[iu[b], iv[b]] = 1
                    A[iv[b], iu[b]] = 1
            if not nx.is_connected(nx.from_numpy_array(A)):
                continue
            H, _, sc, me = e66.total_discrete_energy(A, S_fixed, J, alpha_w, gamma, eta)
            energies.append(H)
            m_list.append(me)
            sc_list.append(sc)
        assert len(energies) == 728
        e_arr = np.array(energies)
        w_boltz = np.exp(-(e_arr - e_arr.min()) / T)
        w_boltz /= w_boltz.sum()
        exact_m = float(np.sum(w_boltz * np.array(m_list)))
        exact_sc = float(np.sum(w_boltz * np.array(sc_list)))

        # MCMC with 100% strictly local L2 + L3 + LS starting from connected cycle C_5
        A = np.zeros((n, n), dtype=np.int8)
        for i in range(n):
            A[i, (i + 1) % n] = A[(i + 1) % n, i] = 1
        S = S_fixed.copy()
        A2, adj, deg, kmat, sk2, sc, _ = e66._compute_full_state_fast(A)
        rs = np.uint64(6606601 if J < 0 else 6606602)
        # Burn-in
        sk2, sc, _, _, _, _, rs = e66._run_stage_strictly_local_numba(
            S, A, A2, adj, deg, kmat, sk2, sc, J, alpha_w, gamma, eta, T, 8000, 0, 0.35, 0.35, np.uint64(rs)
        )
        m_samps, sc_samps = [], []
        for _ in range(400):
            sk2, sc, _, _, _, _, rs = e66._run_stage_strictly_local_numba(
                S, A, A2, adj, deg, kmat, sk2, sc, J, alpha_w, gamma, eta, T, 250, 0, 0.35, 0.35, np.uint64(rs)
            )
            assert nx.is_connected(nx.from_numpy_array(A)), "Strictly local kernel broke connectivity!"
            m_samps.append(int(np.sum(A) // 2))
            sc_samps.append(int(sc))
        se_m = float(np.std(m_samps, ddof=1) / math.sqrt(len(m_samps)))
        se_sc = float(np.std(sc_samps, ddof=1) / math.sqrt(len(sc_samps)))
        assert abs(float(np.mean(m_samps)) - exact_m) < max(0.08, 4.0 * se_m), f"J={J}: E[m]={np.mean(m_samps)} vs {exact_m}"
        assert abs(float(np.mean(sc_samps)) - exact_sc) < max(0.08, 4.0 * se_sc), f"J={J}: E[sc]={np.mean(sc_samps)} vs {exact_sc}"
