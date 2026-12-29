"""Pre-data unit tests for EXP-070 (Curvature-Canceling lambda-Scale H-REMD).

Tests:
  1. Exact N=5 (728 connected graphs) joint 2-replica Curvature-Canceling lambda-Scale H-REMD
     Boltzmann detailed-balance test (both replicas match exact partition-function expectations
     E[|E|] and E[H_ws] with z < 3.5, 0 disconnections, 0 Tarjan/Wolff calls).
  2. Exact curvature & congestion cancellation identity, strict asymmetric downward |M| -> 0
     pumping inequality vs Frustration-H-REMD zero-bias contrast, and brute-force N=5 scaled
     magnetization energy gap verification across all 32,768 (graph, spin) pairs.
  3. Exact graph-permutation equivariance of H_ws, lambda-H-REMD swap log-weight, total_energy,
     and exact optimal MILP bisection.
  4. Source-code strictly-local / zero-target-4 / zero-Wolff / zero-Tarjan lock.
"""

from __future__ import annotations

import inspect
import math
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(tempfile.gettempdir()) / "nb_cache"))

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-064"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-068"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-070"))

from run_exp050 import _compute_full_state
from run_exp064 import _run_stage_unified_local_numba
from run_exp068 import exact_min_bisection_optimal, frust_hremd_swap_log_accept
from run_exp070 import (
    eval_H_ws,
    lambda_hremd_swap_log_accept,
    run_single,
    total_energy,
)


def _exact_n5_lambda_scale_expectations(
    j_abs: float, lam: float, alpha_w: float, gamma: float, eta: float, T: float
) -> tuple[float, float]:
    n = 5
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = (2 * bits - 1).astype(np.float64)
    iu, iv = np.triu_indices(n, k=1)
    weights, ms, hws_means = [], [], []
    n_conn = 0
    for g_idx in range(1 << len(pairs)):
        A = np.zeros((n, n), dtype=np.int8)
        m_e = 0
        for bk, (u, v) in enumerate(pairs):
            if (g_idx >> bk) & 1:
                A[u, v] = A[v, u] = 1
                m_e += 1
        if not nx.is_connected(nx.from_numpy_array(A)):
            continue
        n_conn += 1
        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        deg = A_i.sum(axis=1)
        sc = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
        _, _, _, _, sk2, _, _ = _compute_full_state(A)
        s_dot = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
        h_ws = j_abs * s_dot + 0.5 * alpha_w * float(np.sum(deg * (deg - 1)))
        e_tot = lam * h_ws + gamma * sk2 + eta * sc
        boltz = np.exp(-e_tot / T)
        z_g = float(boltz.sum())
        weights.append(z_g)
        ms.append(float(m_e))
        hws_means.append(float(np.dot(boltz, h_ws) / z_g))
    assert n_conn == 728
    w = np.array(weights, dtype=np.float64)
    w /= w.sum()
    return float(np.dot(w, ms)), float(np.dot(w, hws_means))


def test_exact_n5_728_connected_2replica_lambda_scale_hremd_boltzmann() -> None:
    j_abs, alpha_w, gamma, eta, T = 1.75, 0.25, 0.70, 0.35, 2.00
    lams = (1.0, 0.40)
    exp0 = _exact_n5_lambda_scale_expectations(j_abs, lams[0], alpha_w, gamma, eta, T)
    exp1 = _exact_n5_lambda_scale_expectations(j_abs, lams[1], alpha_w, gamma, eta, T)

    n = 5
    rng = np.random.default_rng(70001)
    reps = []
    for _ in range(2):
        A = np.zeros((n, n), dtype=np.int8)
        for i in range(n - 1):
            A[i, i + 1] = A[i + 1, i] = 1
        S = np.ones((1, n), dtype=np.int8)
        A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state(A)
        reps.append([S, A, A2, adj, deg, kmat, float(sk2), int(sc)])

    def step_round(n_st: int) -> None:
        for r in range(2):
            lam = lams[r]
            Sr, Ar, A2r, adjr, degr, kmatr, sk2r, scr = reps[r]
            rs = np.uint64(rng.integers(1, 2**62, dtype=np.uint64))
            sk2r, scr, _, _, _ = _run_stage_unified_local_numba(
                Sr, Ar, A2r, adjr, degr, kmatr, float(sk2r), int(scr),
                -lam * j_abs, 0.0, lam * alpha_w, 0.0, gamma, eta,
                T, n_st, 4, 0.25, 0.25, rs,
            )
            reps[r][6] = float(sk2r)
            reps[r][7] = int(scr)
        hws0 = eval_H_ws(reps[0][1], reps[0][0], reps[0][4], j_abs, alpha_w, False)
        hws1 = eval_H_ws(reps[1][1], reps[1][0], reps[1][4], j_abs, alpha_w, False)
        d_log = lambda_hremd_swap_log_accept(T, lams[0], lams[1], hws0, hws1)
        if d_log >= 0.0 or float(rng.random()) < math.exp(d_log):
            reps[0], reps[1] = reps[1], reps[0]

    for _ in range(250):
        step_round(30)

    obs_m = [[], []]
    obs_hws = [[], []]
    for _ in range(2000):
        step_round(30)
        for r in range(2):
            assert nx.is_connected(nx.from_numpy_array(reps[r][1])), "Disconnected!"
            obs_m[r].append(int(reps[r][1].sum()) // 2)
            obs_hws[r].append(eval_H_ws(reps[r][1], reps[r][0], reps[r][4], j_abs, alpha_w, False))

    for r, (em, eh) in enumerate((exp0, exp1)):
        am = np.array(obs_m[r], dtype=np.float64)
        ah = np.array(obs_hws[r], dtype=np.float64)
        zm = abs(am.mean() - em) / (am.std(ddof=1) / math.sqrt(len(am)))
        zh = abs(ah.mean() - eh) / (ah.std(ddof=1) / math.sqrt(len(ah)))
        assert zm < 3.5, f"Replica {r} E[|E|] mismatch: obs={am.mean():.4f} exp={em:.4f} z={zm:.2f}"
        assert zh < 3.5, f"Replica {r} E[H_ws] mismatch: obs={ah.mean():.4f} exp={eh:.4f} z={zh:.2f}"


def test_curvature_cancellation_and_asymmetric_pumping_vs_frust_hremd() -> None:
    rng = np.random.default_rng(70002)
    # Cold imbalanced bipartite graph K_{5,3} (N=8, |M|=2, E_frust=0, H_ws - 8*f(4) = +16.0)
    G0 = nx.complete_bipartite_graph(5, 3)
    A0 = nx.to_numpy_array(G0, dtype=np.int8)
    S0 = np.array([[1, 1, 1, 1, 1, -1, -1, -1]], dtype=np.int8)
    # Warm ground-balanced bipartite 4-regular graph K_{4,4} (N=8, |M|=0, E_frust=0, H_ws - 8*f(4) = 0.0)
    G1 = nx.complete_bipartite_graph(4, 4)
    A1 = nx.to_numpy_array(G1, dtype=np.int8)
    S1 = np.array([[1, 1, 1, 1, -1, -1, -1, -1]], dtype=np.int8)

    lam0, lam1, T0, J_abs, alpha_w, gamma, eta = 1.0, 0.65, 0.65, 28.0, 4.0, 10.0, 2.0
    H00, _, _, _ = total_energy(A0, S0, -lam0 * J_abs, 0.0, lam0 * alpha_w, gamma, eta)
    H11, _, _, _ = total_energy(A1, S1, -lam1 * J_abs, 0.0, lam1 * alpha_w, gamma, eta)
    H01, _, _, _ = total_energy(A1, S1, -lam0 * J_abs, 0.0, lam0 * alpha_w, gamma, eta)
    H10, _, _, _ = total_energy(A0, S0, -lam1 * J_abs, 0.0, lam1 * alpha_w, gamma, eta)
    exact_dlog = ((H00 + H11) - (H01 + H10)) / T0

    hws0 = eval_H_ws(A0, S0, A0.sum(axis=1), J_abs, alpha_w, False)
    hws1 = eval_H_ws(A1, S1, A1.sum(axis=1), J_abs, alpha_w, False)
    fast_dlog = lambda_hremd_swap_log_accept(T0, lam0, lam1, hws0, hws1)
    assert math.isclose(exact_dlog, fast_dlog, rel_tol=1e-11, abs_tol=1e-11)

    # Strict asymmetric downward |M| -> 0 pumping: exact +2*beta*(l0-l1)*Delta*|M| = +8.615...
    expected_gap = (1.0 / T0) * (lam0 - lam1) * 16.0
    assert math.isclose(fast_dlog, expected_gap, rel_tol=1e-11, abs_tol=1e-11)
    assert fast_dlog > 8.0
    rev_dlog = lambda_hremd_swap_log_accept(T0, lam0, lam1, hws1, hws0)
    assert math.isclose(rev_dlog, -fast_dlog, rel_tol=1e-11, abs_tol=1e-11)
    assert math.exp(rev_dlog) < 2e-4

    # Contrast with Frustration-H-REMD on exact same pair of bipartite states: identically 0!
    dlog_frust = frust_hremd_swap_log_accept(T0, J_abs, lam0, lam1, 0, 0)
    assert dlog_frust == 0.0

    # Also test cancellation with arbitrary non-bipartite random graphs & arbitrary gamma, eta
    A_r0 = nx.to_numpy_array(nx.erdos_renyi_graph(10, 0.45, seed=71), dtype=np.int8)
    A_r1 = nx.to_numpy_array(nx.erdos_renyi_graph(10, 0.45, seed=72), dtype=np.int8)
    S_r0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, 10))
    S_r1 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, 10))
    e00, _, _, _ = total_energy(A_r0, S_r0, -lam0 * J_abs, 0.0, lam0 * alpha_w, gamma, eta)
    e11, _, _, _ = total_energy(A_r1, S_r1, -lam1 * J_abs, 0.0, lam1 * alpha_w, gamma, eta)
    e01, _, _, _ = total_energy(A_r1, S_r1, -lam0 * J_abs, 0.0, lam0 * alpha_w, gamma, eta)
    e10, _, _, _ = total_energy(A_r0, S_r0, -lam1 * J_abs, 0.0, lam1 * alpha_w, gamma, eta)
    assert math.isclose(
        ((e00 + e11) - (e01 + e10)) / T0,
        lambda_hremd_swap_log_accept(
            T0, lam0, lam1,
            eval_H_ws(A_r0, S_r0, A_r0.sum(axis=1), J_abs, alpha_w, False),
            eval_H_ws(A_r1, S_r1, A_r1.sum(axis=1), J_abs, alpha_w, False),
        ),
        rel_tol=1e-11,
        abs_tol=1e-11,
    )


def test_exhaustive_scaled_gap_n5() -> None:
    u, v = np.triu_indices(5, 1)
    spins = 2 * ((np.arange(32)[:, None] >> np.arange(5)) & 1) - 1
    for mask in range(1024):
        edges = (mask >> np.arange(10)) & 1
        degrees = np.bincount(np.concatenate([u[edges == 1], v[edges == 1]]), minlength=5)
        frust = (spins[:, u] == spins[:, v]) @ edges
        wedge = (degrees * (degrees - 1)).sum() // 2
        lhs = 28 * (2 * frust - edges.sum()) + 4 * wedge + 32 * 5
        rhs = 8 * abs(spins.sum(axis=1)) + 52 * frust
        assert np.all(lhs >= rhs)
        assert np.all(0.175 * lhs >= 0.175 * rhs)


def test_permutation_equivariance_and_exact_milp() -> None:
    rng = np.random.default_rng(70003)
    G = nx.hypercube_graph(3)
    A = nx.to_numpy_array(G, dtype=np.int8)
    S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, 8))
    perm = rng.permutation(8)
    Ap = A[np.ix_(perm, perm)]
    Sp = S[:, perm]

    hws_orig = eval_H_ws(A, S, A.sum(axis=1))
    hws_perm = eval_H_ws(Ap, Sp, Ap.sum(axis=1))
    assert math.isclose(hws_orig, hws_perm, rel_tol=1e-12, abs_tol=1e-12)
    B = nx.to_numpy_array(nx.path_graph(8), dtype=np.int8)
    Bp = B[np.ix_(perm, perm)]
    log_before = lambda_hremd_swap_log_accept(0.65, 1, 0.65, hws_orig, eval_H_ws(B, S, B.sum(1)))
    log_after = lambda_hremd_swap_log_accept(0.65, 1, 0.65, hws_perm, eval_H_ws(Bp, Sp, Bp.sum(1)))
    assert log_before == log_after != 0

    e_orig, sk2_o, sc_o, _ = total_energy(A, S, -28.0, 0.0, 4.0, 10.0, 2.0)
    e_perm, sk2_p, sc_p, _ = total_energy(Ap, Sp, -28.0, 0.0, 4.0, 10.0, 2.0)
    assert math.isclose(e_orig, e_perm, rel_tol=1e-11, abs_tol=1e-11)
    assert math.isclose(sk2_o, sk2_p, rel_tol=1e-11, abs_tol=1e-11)
    assert sc_o == sc_p

    ub_o, lb_o, opt_o = exact_min_bisection_optimal(A, time_limit=15.0)
    ub_p, lb_p, opt_p = exact_min_bisection_optimal(Ap, time_limit=15.0)
    assert opt_o and opt_p and ub_o == lb_o == 4 and ub_p == lb_p == 4


def test_strictly_local_zero_target4_source_lock() -> None:
    src_k = inspect.getsource(_run_stage_unified_local_numba)
    for forbidden in ("is_connected", "tarjan", "bfs", "_wolff_fast", "cand_u", "m_edges"):
        assert forbidden not in src_k, f"Forbidden token {forbidden!r} in kernel!"
    src_r = inspect.getsource(run_single)
    assert "wolff" not in src_r.lower()
    assert "tarjan" not in src_r.lower()
    assert '"lam4": 0.0' in src_r
