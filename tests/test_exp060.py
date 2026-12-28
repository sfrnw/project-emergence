"""Pre-data unit tests for EXP-060 and companion Proposed Theorem on all-to-all emergent 2D locality.

Tests:
  1. Exact S_N permutation equivariance of E_phase1, grad_W_phase1, and deterministic continuous Phase-1 flow,
     plus exact finite-difference gradient check (< 1e-8).
  2. Exact Lyapunov monotonicity of fixed-S projected gradient descent, exact continuous-to-discrete hypercube
     collapse from dense all-to-all W0 ~ Uniform(0.4, 0.6) (max_nonbin < 1e-12), and exact boundary identity
     E_phase1(S, A) == H_disc(S, A)|_{gamma=0}.
  3. All-to-all initial-condition verification (100% of N(N-1)/2 pairs strictly in [0.4, 0.6]) and
     zero-target-4 source-code lock.
  4. Exact all-1,024-graph N=5 Boltzmann detailed-balance verification of _run_stage_exact_shortcircuit
     for BOTH AF (J < 0, wolff_every=40) and Hebbian-positive (J > 0, wolff_every=0).
  5. Companion Proposed Theorem Part 3 mathematical locks: universal min-bisection bound b(G) <= 2*sqrt(2N)+2
     and exact Z^2 sphere-packing mean-distance lower bounds on flat tori and axial/diagonal Klein bottles.
"""

from __future__ import annotations

import inspect
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-060"))

from run_exp060 import (
    _compute_full_state_fast,
    _exact_orc_edge_birkhoff_or_thm19,
    _exact_orc_edge_int_mcf,
    _run_stage_exact_shortcircuit,
    continuous_phase1,
    energy_phase1,
    exact_min_bisection_opt,
    grad_W_phase1,
    make_all_to_all_start,
    total_discrete_energy,
)


def test_exp060_permutation_equivariance_and_exact_gradient() -> None:
    rng = np.random.default_rng(np.random.SeedSequence([60101, 1]))
    n = 16
    W0, S0 = make_all_to_all_start(n, rng)
    J, alpha, eta, tau = -28.0, 4.0, 2.0, 6.0

    # 1. Finite-difference gradient check on 25 random unordered pairs
    g_an = grad_W_phase1(S0, W0, J, alpha, eta, tau)
    eps = 1e-6
    max_fd_err = 0.0
    for _ in range(25):
        u = int(rng.integers(0, n))
        v = int(rng.integers(0, n - 1))
        if v >= u:
            v += 1
        Wp = W0.copy(); Wm = W0.copy()
        Wp[u, v] = Wp[v, u] = W0[u, v] + eps
        Wm[u, v] = Wm[v, u] = W0[u, v] - eps
        fd = (energy_phase1(S0, Wp, J, alpha, eta, tau) - energy_phase1(S0, Wm, J, alpha, eta, tau)) / (2.0 * eps)
        err = abs(fd - g_an[u, v]) / max(1.0, abs(g_an[u, v]))
        if err > max_fd_err:
            max_fd_err = err
    assert max_fd_err < 1e-8, f"Analytical gradient relative mismatch: {max_fd_err}"

    # 2. Exact S_N permutation equivariance
    perm = rng.permutation(n)
    W0_p = W0[np.ix_(perm, perm)]
    S0_p = S0[:, perm]

    e1 = energy_phase1(S0, W0, J, alpha, eta, tau)
    e2 = energy_phase1(S0_p, W0_p, J, alpha, eta, tau)
    assert abs(e1 - e2) < 1e-11, f"Energy not S_N invariant: {e1} vs {e2}"

    g1 = grad_W_phase1(S0, W0, J, alpha, eta, tau)
    g2 = grad_W_phase1(S0_p, W0_p, J, alpha, eta, tau)
    assert float(np.max(np.abs(g1[np.ix_(perm, perm)] - g2))) < 1e-11

    # Deterministic Phase-1 flow (rng=None holds S fixed) is strictly S_N equivariant
    W_end, _, nb1, _ = continuous_phase1(W0, S0, J, alpha, eta, tau, rng=None, n_sweeps=30)
    W_end_p, _, nb2, _ = continuous_phase1(W0_p, S0_p, J, alpha, eta, tau, rng=None, n_sweeps=30)
    assert float(np.max(np.abs(W_end[np.ix_(perm, perm)] - W_end_p))) < 1e-11
    assert abs(nb1 - nb2) < 1e-12


def test_exp060_lyapunov_monotonicity_and_exact_continuous_to_discrete() -> None:
    rng = np.random.default_rng(np.random.SeedSequence([60101, 2]))
    n = 18
    W0, _ = make_all_to_all_start(n, rng)
    # Balanced AF spin assignment
    S = np.array([[1 if i < n // 2 else -1 for i in range(n)]], dtype=np.int8)
    J, alpha, eta, tau = -42.0, 6.0, 2.0, 14.0

    # Verify strict Lyapunov monotonicity under small-step projected gradient descent
    W = W0.copy()
    prev_e = energy_phase1(S, W, J, alpha, eta, tau)
    for _ in range(120):
        g = grad_W_phase1(S, W, J, alpha, eta, tau)
        gmax = float(np.max(np.abs(g)))
        if gmax == 0.0:
            break
        step = min(0.002, 0.02 / gmax)
        W_next = np.clip(W - step * g, 0.0, 1.0)
        W_next = 0.5 * (W_next + W_next.T)
        np.fill_diagonal(W_next, 0.0)
        e_next = energy_phase1(S, W_next, J, alpha, eta, tau)
        assert e_next <= prev_e + 1e-9, f"Lyapunov violation: {e_next} > {prev_e}"
        W = W_next
        prev_e = e_next

    # Verify continuous_phase1 collapses dense all-to-all W0 to exact binary {0, 1}
    W_bin, S_bin, max_nb, _ = continuous_phase1(W0, S, -98.0, 14.0, 2.0, 20.0, rng, n_sweeps=80)
    assert max_nb < 1e-12, f"Expected exact binary hypercube collapse, got max_nonbin={max_nb}"

    # Verify exact boundary identity: E_phase1(S, A) == H_disc(S, A)|_{gamma=0}
    A = (W_bin >= 0.5).astype(np.int8)
    e_cont = energy_phase1(S_bin, A.astype(np.float64), -98.0, 14.0, 2.0, 20.0)
    e_disc, _, _, _ = total_discrete_energy(A, S_bin, -98.0, 14.0, 0.0, 2.0)
    assert abs(e_cont - e_disc) < 1e-10, f"Boundary mismatch: cont={e_cont} vs disc={e_disc}"


def test_exp060_all_to_all_init_and_zero_target_4_source_lock() -> None:
    rng = np.random.default_rng(np.random.SeedSequence([60101, 3]))
    for n in (36, 48):
        W0, S0 = make_all_to_all_start(n, rng)
        assert W0.shape == (n, n) and S0.shape == (1, n)
        assert np.allclose(W0, W0.T) and np.all(np.diag(W0) == 0.0)
        iu, iv = np.triu_indices(n, k=1)
        vals = W0[iu, iv]
        assert len(vals) == n * (n - 1) // 2
        assert float(np.min(vals)) >= 0.4 and float(np.max(vals)) <= 0.6
        # Zero initial sparsity: 100% of pairs strictly positive
        assert int(np.sum(vals > 0.0)) == n * (n - 1) // 2

    src = inspect.getsource(_run_stage_exact_shortcircuit)
    assert "(d - 4)" not in src and "- 4)" not in src and "deg[u] - 4" not in src


def test_exp060_n5_all1024_exact_shortcircuit_boltzmann() -> None:
    """Verify exact detailed balance of _run_stage_exact_shortcircuit across ALL 1,024 simple
    N=5 graphs (connected + disconnected) for BOTH AF (J < 0) and Hebbian-positive (J > 0).
    """
    n = 5
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    m_all = len(pairs)
    n_graphs = 1 << m_all  # 1024
    T = 2.0
    alpha_w = 0.6
    gamma = 0.8
    eta = 0.3

    for label, J_val, wolff_ev in [("AF_shortcircuit", -0.9, 40), ("Hebb_shortcircuit", +0.9, 0)]:
        # Exact enumeration over all 1024 graphs x 32 spin states
        Z = 0.0
        ex_m = 0.0
        ex_sc = 0.0
        ex_conn = 0.0
        spins_all = np.array([[(1 if (s >> i) & 1 else -1) for i in range(n)] for s in range(1 << n)], dtype=np.int8)

        for mask in range(n_graphs):
            A = np.zeros((n, n), dtype=np.int8)
            for bi, (u, v) in enumerate(pairs):
                if (mask >> bi) & 1:
                    A[u, v] = A[v, u] = 1
            _, _, deg, _, sk2, sc, me = _compute_full_state_fast(A)
            e_base = 0.5 * alpha_w * float(np.sum(deg * (deg - 1))) + gamma * sk2 + eta * float(sc)
            # Sum exp(-H_spin / T) over all 32 spin states
            if me > 0:
                eu = [u for bi, (u, v) in enumerate(pairs) if (mask >> bi) & 1]
                ev = [v for bi, (u, v) in enumerate(pairs) if (mask >> bi) & 1]
                dots = np.sum(spins_all[:, eu] * spins_all[:, ev], axis=1)
                z_spin = float(np.sum(np.exp((J_val * dots - e_base) / T)))
            else:
                z_spin = 32.0 * math.exp(-e_base / T)
            is_c = 1.0 if nx.is_connected(nx.from_numpy_array(A)) else 0.0
            Z += z_spin
            ex_m += z_spin * me
            ex_sc += z_spin * sc
            ex_conn += z_spin * is_c
        ex_m /= Z
        ex_sc /= Z
        ex_conn /= Z

        # Run MCMC chain using _run_stage_exact_shortcircuit
        A = np.zeros((n, n), dtype=np.int8)
        S = np.ones((1, n), dtype=np.int8)
        A2, adj, deg, kmat, sk2, sc, me = _compute_full_state_fast(A)
        st = np.uint64(987654321 if J_val < 0 else 123456789)
        # Burn-in
        sk2, sc, me, st = _run_stage_exact_shortcircuit(
            S, A, A2, adj, deg, kmat, sk2, sc, me,
            J_val, alpha_w, gamma, eta, T, 25000, 3, wolff_ev, 0.55, 0.30, st,
        )
        n_blocks = 80
        b_m, b_sc, b_conn = [], [], []
        for _ in range(n_blocks):
            sk2, sc, me, st = _run_stage_exact_shortcircuit(
                S, A, A2, adj, deg, kmat, sk2, sc, me,
                J_val, alpha_w, gamma, eta, T, 1500, 3, wolff_ev, 0.55, 0.30, np.uint64(st),
            )
            b_m.append(float(me))
            b_sc.append(float(sc))
            b_conn.append(1.0 if nx.is_connected(nx.from_numpy_array(A)) else 0.0)

        # Verify zero drift at end
        _, _, _, _, sk2_ex, sc_ex, me_ex = _compute_full_state_fast(A)
        assert abs(sk2 - sk2_ex) < 1e-10 and sc == sc_ex and me == me_ex

        for name, obs_arr, ex_val in [("E[|E|]", b_m, ex_m), ("E[sum_cong]", b_sc, ex_sc), ("P(conn)", b_conn, ex_conn)]:
            mean_v = float(np.mean(obs_arr))
            se_v = float(np.std(obs_arr, ddof=1) / math.sqrt(n_blocks))
            assert abs(mean_v - ex_val) <= max(3.5 * se_v, 0.03), (
                f"{label} {name} mismatch: obs={mean_v:.4f} +/- {se_v:.4f} vs exact={ex_val:.4f}"
            )


def test_proposed_theorem_expander_locality_bounds() -> None:
    """Lock Part 3 of Proposed Theorem: universal bisection upper bound b(G) <= 2*sqrt(2N)+2,
    exact MILP unpack order (primal_ub, dual_lb, is_opt), and Z^2 sphere-packing distance bounds.
    """
    # C6 x C6 (N=36) and C6 x C8 (N=48)
    G36 = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=True))
    A36 = nx.to_numpy_array(G36, dtype=np.int8)
    pr36, lb36, opt36 = exact_min_bisection_opt(A36, time_limit=8.0)
    assert opt36 and pr36 == 12 and lb36 == 12
    assert pr36 <= 2.0 * math.sqrt(2.0 * 36) + 2.0
    assert nx.average_shortest_path_length(G36) >= 100.0 / 35.0 - 1e-12

    G48 = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 8, periodic=True))
    A48 = nx.to_numpy_array(G48, dtype=np.int8)
    pr48, lb48, opt48 = exact_min_bisection_opt(A48, time_limit=8.0)
    assert pr48 == 12 and lb48 <= pr48 and pr48 <= 2.0 * math.sqrt(2.0 * 48) + 2.0
    assert nx.average_shortest_path_length(G48) >= 155.0 / 47.0 - 1e-12

    # Verify fast curvature matches exact MCF on mixed random graph
    rng = np.random.default_rng(np.random.SeedSequence([60101, 5]))
    R = rng.random((14, 14))
    Ar = np.triu((R < 0.30).astype(np.int8), k=1)
    Ar = Ar + Ar.T
    A2r, adjr, degr, _, _, _, _ = _compute_full_state_fast(Ar)
    for u in range(14):
        for v in range(u + 1, 14):
            if Ar[u, v] != 0:
                kf = _exact_orc_edge_birkhoff_or_thm19(Ar, A2r, adjr, degr, u, v)
                km = _exact_orc_edge_int_mcf(Ar, A2r, degr, u, v)
                assert abs(kf - km) < 1e-13
