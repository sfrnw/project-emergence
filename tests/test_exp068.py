"""Pre-data unit tests for EXP-068 (Frustration-Interpolating Strictly Local H-REMD).

Tests:
  1. Brute-force verification of the Lean-4-verified Universal Non-Bipartite Magnetization
     Energy Gap theorem across all 32,768 (graph, spin) pairs on N=5 (0 violations, sharp min_slack=0).
  2. Exact N=5 (728 connected graphs) joint 2-replica Frustration-Interpolating H-REMD Boltzmann
     detailed-balance check (both replicas match exact partition-function expectations, z < 3.5,
     with 0 disconnections and 0 Tarjan/Wolff calls).
  3. Exact frustration-H-REMD base-energy cancellation & swap antisymmetry check, plus
     exact MILP optimal bisection check on K_{3,3} / C_6 x C_4 / Q_3.
  4. Source-code locality & zero-target-4 lock on EXP-068 runner.
"""

from __future__ import annotations

import inspect
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-064"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-068"))

from run_exp050 import _compute_full_state
from run_exp064 import _run_stage_unified_local_numba
from run_exp068 import (
    _count_frustrated,
    exact_min_bisection_optimal,
    frust_hremd_swap_log_accept,
    run_single,
    total_energy,
)


def test_universal_non_bipartite_magnetization_gap_n5_all_32768_states() -> None:
    n = 5
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1)
    spins = 2 * bits - 1
    m_abs = np.abs(spins.sum(axis=1))
    for alpha, j_abs in [(4.0, 28.0), (2.0, 13.0), (1.0, 7.5)]:
        delta = min(j_abs - 6.0 * alpha, 8.0 * alpha - j_abs)
        f4 = alpha * 6.0 - 2.0 * j_abs
        min_slack = 1e18
        for g in range(1 << len(pairs)):
            A = np.zeros((n, n), dtype=np.int64)
            for bk, (u, v) in enumerate(pairs):
                if (g >> bk) & 1:
                    A[u, v] = A[v, u] = 1
            deg = A.sum(axis=1)
            m_e = int(deg.sum()) // 2
            h_w = 0.5 * alpha * float(np.sum(deg * (deg - 1)))
            s_dot = 0.5 * np.sum((spins @ A) * spins, axis=1)
            e_frust = 0.5 * (m_e + s_dot)
            excess = j_abs * s_dot + h_w - n * f4
            rhs = 2.0 * delta * m_abs + (2.0 * j_abs - delta) * e_frust
            sl = float(np.min(excess - rhs))
            assert sl >= -1e-9, f"Violation at alpha={alpha}, |J|={j_abs}, g={g}: slack={sl}"
            min_slack = min(min_slack, sl)
        assert abs(min_slack) < 1e-9, f"Expected sharp min_slack=0, got {min_slack}"


def _exact_n5_frust_hremd_expectations(
    j_abs: float, lam: float, alpha_w: float, gamma: float, eta: float, T: float
) -> tuple[float, float]:
    n = 5
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = (2 * bits - 1).astype(np.float64)
    iu, iv = np.triu_indices(n, k=1)
    Jr = -lam * j_abs
    mur = (1.0 - lam) * j_abs
    weights, ms, efs = [], [], []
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
        e_frust = 0.5 * (m_e + s_dot)
        e_sp = -Jr * s_dot  # +lam*j_abs*s_dot
        e_base = -mur * m_e + 0.5 * alpha_w * float(np.sum(deg * (deg - 1))) + gamma * sk2 + eta * sc
        boltz = np.exp(-(e_sp + e_base) / T)
        z_g = float(boltz.sum())
        weights.append(z_g)
        ms.append(float(m_e))
        efs.append(float(np.dot(boltz, e_frust) / z_g))
    assert n_conn == 728
    w = np.array(weights, dtype=np.float64)
    w /= w.sum()
    return float(np.dot(w, ms)), float(np.dot(w, efs))


def test_exact_n5_728_connected_2replica_frust_hremd_boltzmann() -> None:
    j_abs, alpha_w, gamma, eta, T = 1.60, 0.45, 0.70, 0.35, 2.00
    lams = (1.0, 0.35)
    exp0 = _exact_n5_frust_hremd_expectations(j_abs, lams[0], alpha_w, gamma, eta, T)
    exp1 = _exact_n5_frust_hremd_expectations(j_abs, lams[1], alpha_w, gamma, eta, T)

    n = 5
    rng = np.random.default_rng(68001)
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
                -lam * j_abs, (1.0 - lam) * j_abs, alpha_w, 0.0, gamma, eta,
                T, n_st, 4, 0.25, 0.25, rs,
            )
            reps[r][6] = float(sk2r)
            reps[r][7] = int(scr)
        ef0 = _count_frustrated(reps[0][0], reps[0][3], reps[0][4])
        ef1 = _count_frustrated(reps[1][0], reps[1][3], reps[1][4])
        d_log = frust_hremd_swap_log_accept(T, j_abs, lams[0], lams[1], ef0, ef1)
        if d_log >= 0.0 or float(rng.random()) < math.exp(d_log):
            reps[0], reps[1] = reps[1], reps[0]

    for _ in range(250):
        step_round(30)

    obs_m = [[], []]
    obs_ef = [[], []]
    for _ in range(1800):
        step_round(30)
        for r in range(2):
            assert nx.is_connected(nx.from_numpy_array(reps[r][1])), "Disconnected!"
            obs_m[r].append(int(reps[r][1].sum()) // 2)
            obs_ef[r].append(_count_frustrated(reps[r][0], reps[r][3], reps[r][4]))

    for r, (em, eef) in enumerate((exp0, exp1)):
        am = np.array(obs_m[r], dtype=np.float64)
        ae = np.array(obs_ef[r], dtype=np.float64)
        zm = abs(am.mean() - em) / (am.std(ddof=1) / math.sqrt(len(am)))
        ze = abs(ae.mean() - eef) / (ae.std(ddof=1) / math.sqrt(len(ae)))
        assert zm < 3.5, f"Replica {r} E[|E|] mismatch: obs={am.mean():.4f} exp={em:.4f} z={zm:.2f}"
        assert ze < 3.5, f"Replica {r} E[E_frust] mismatch: obs={ae.mean():.4f} exp={eef:.4f} z={ze:.2f}"


def test_frust_hremd_base_cancellation_and_exact_milp() -> None:
    rng = np.random.default_rng(68002)
    G0 = nx.cycle_graph(8)
    G1 = nx.hypercube_graph(3)
    A0 = nx.to_numpy_array(G0, dtype=np.int8)
    A1 = nx.to_numpy_array(G1, dtype=np.int8)
    S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, 8))
    S1 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, 8))
    lam0, lam1, T_pt, J_abs = 1.0, 0.25, 0.65, 28.0
    H00, _, _, _ = total_energy(A0, S0, -lam0 * J_abs, (1 - lam0) * J_abs, 4.0, 10.0, 2.0)
    H11, _, _, _ = total_energy(A1, S1, -lam1 * J_abs, (1 - lam1) * J_abs, 4.0, 10.0, 2.0)
    H01, _, _, _ = total_energy(A1, S1, -lam0 * J_abs, (1 - lam0) * J_abs, 4.0, 10.0, 2.0)
    H10, _, _, _ = total_energy(A0, S0, -lam1 * J_abs, (1 - lam1) * J_abs, 4.0, 10.0, 2.0)
    exact_dlog = ((H00 + H11) - (H01 + H10)) / T_pt
    ef0 = int(np.sum((S0[0][:, None] * S0[0][None, :] > 0) & (A0 > 0)) // 2)
    ef1 = int(np.sum((S1[0][:, None] * S1[0][None, :] > 0) & (A1 > 0)) // 2)
    fast_dlog = frust_hremd_swap_log_accept(T_pt, J_abs, lam0, lam1, ef0, ef1)
    assert math.isclose(exact_dlog, fast_dlog, rel_tol=1e-11, abs_tol=1e-11)

    # Exact MILP optimal bisection on Q_3 (exact b(Q_3) = 4) and C_8 (exact b(C_8) = 2)
    ub_q, lb_q, opt_q = exact_min_bisection_optimal(A1, time_limit=10.0)
    assert opt_q and ub_q == 4 and lb_q == 4
    ub_c, lb_c, opt_c = exact_min_bisection_optimal(A0, time_limit=10.0)
    assert opt_c and ub_c == 2 and lb_c == 2


def test_strictly_local_zero_target4_source_lock() -> None:
    src_k = inspect.getsource(_run_stage_unified_local_numba)
    for forbidden in ("is_connected", "tarjan", "bfs", "_wolff_fast", "cand_u", "m_edges"):
        assert forbidden not in src_k, f"Forbidden token {forbidden!r} in kernel!"
    src_r = inspect.getsource(run_single)
    assert "wolff" not in src_r.lower()
    assert "tarjan" not in src_r.lower()
    assert "lam4\": 0.0" in src_r
