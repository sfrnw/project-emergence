"""Pre-data unit tests for EXP-064 (Unified Zero-Target-4 + 100% Strictly Local Radius-3 Dynamics).

Tests:
  1. Exact 728-connected-graph N=5 Boltzmann verification for BOTH unified wedge-local AF
     (alpha_w > 0, lam4 = 0) AND spinless wedge-local control (J = 0, mu > 0) with ZERO Tarjan/Wolff.
  2. Exact frustrated-edge deletion barrier sign verification: wedge cost strictly negative
     (-|J| - alpha*(du+dv-2) < 0) vs target-4 quadratic cost (+2*lam - |J| > 0 at J=-3, lam=7.5).
  3. Bipartite magnetization-defect lower bound verification: sum |d_v - 4| >= 4*|M| across
     random imbalanced bipartite graphs.
  4. Source-code lock: ZERO Tarjan/BFS/Wolff/global-2switch/global-|E| in _run_stage_unified_local_numba,
     and ZERO target-4 (lam4 == 0.0) on all unified wedge arms.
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

from run_exp050 import _compute_full_state
from run_exp064 import ARM_SPECS, _run_stage_unified_local_numba, total_energy


def _exact_n5_connected_wedge(J: float, mu: float, alpha_w: float, gamma: float, eta: float, T: float) -> tuple[float, float]:
    n = 5
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1
    iu, iv = np.triu_indices(n, k=1)
    weights, ms, scs = [], [], []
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
        if J != 0.0:
            e_sp = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
            Z1 = float(np.sum(np.exp((J / T) * e_sp)))
        else:
            Z1 = float(1 << n)
        e_w = 0.5 * alpha_w * float(np.sum(deg * (deg - 1)))
        weights.append(Z1 * math.exp(-(-mu * m_e + e_w + gamma * sk2 + eta * sc) / T))
        ms.append(m_e)
        scs.append(sc)
    assert n_conn == 728
    w = np.array(weights, dtype=np.float64)
    w /= w.sum()
    return float(np.dot(w, ms)), float(np.dot(w, scs))


def test_exact_n5_728_connected_wedge_local_boltzmann() -> None:
    alpha_w, gamma, eta, T = 0.45, 0.80, 0.40, 2.20
    for label, J, mu, seed in [("wedge_AF", -1.40, 0.0, 64001), ("wedge_spinless", 0.0, 1.40, 64002)]:
        exp_m, exp_sc = _exact_n5_connected_wedge(J, mu, alpha_w, gamma, eta, T)
        n = 5
        A = np.zeros((n, n), dtype=np.int8)
        for i in range(n - 1):
            A[i, i + 1] = A[i + 1, i] = 1
        S = np.ones((1, n), dtype=np.int8)
        A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state(A)
        rs = np.uint64(seed)
        sk2, sc, _, _, rs = _run_stage_unified_local_numba(
            S, A, A2, adj, deg, kmat, sk2, sc, J, mu, alpha_w, 0.0, gamma, eta, T, 8000, 4, 0.25, 0.25, np.uint64(rs)
        )
        obs_m, obs_sc = [], []
        for _ in range(1800):
            sk2, sc, _, _, rs = _run_stage_unified_local_numba(
                S, A, A2, adj, deg, kmat, sk2, sc, J, mu, alpha_w, 0.0, gamma, eta, T, 35, 4, 0.25, 0.25, np.uint64(rs)
            )
            assert nx.is_connected(nx.from_numpy_array(A)), f"{label} disconnected!"
            obs_m.append(int(A.sum()) // 2)
            obs_sc.append(int(sc))
        am = np.array(obs_m, dtype=np.float64)
        asc = np.array(obs_sc, dtype=np.float64)
        zm = abs(am.mean() - exp_m) / (am.std(ddof=1) / math.sqrt(len(am)))
        zsc = abs(asc.mean() - exp_sc) / (asc.std(ddof=1) / math.sqrt(len(asc)))
        assert zm < 3.5, f"{label} E[|E|] mismatch: obs={am.mean():.4f} exp={exp_m:.4f} z={zm:.2f}"
        assert zsc < 3.5, f"{label} E[sc] mismatch: obs={asc.mean():.4f} exp={exp_sc:.4f} z={zsc:.2f}"


def test_frustrated_edge_deletion_barrier_sign() -> None:
    # Build K_5 (every vertex degree 4) with all spins +1 (every edge frustrated!)
    A = (np.ones((5, 5), dtype=np.int8) - np.eye(5, dtype=np.int8)).astype(np.int8)
    S = np.ones((1, 5), dtype=np.int8)
    A_del = A.copy()
    A_del[0, 1] = A_del[1, 0] = 0
    # Pure spin+degree energy (gamma=0, eta=0)
    H_w0, _, _, _ = total_energy(A, S, -28.0, 0.0, 4.0, 0.0, 0.0, 0.0)
    H_w1, _, _, _ = total_energy(A_del, S, -28.0, 0.0, 4.0, 0.0, 0.0, 0.0)
    assert math.isclose(H_w1 - H_w0, -28.0 - 4.0 * 6.0)  # -52.0 < 0 (barrier-free!)
    H_t0, _, _, _ = total_energy(A, S, -3.0, 0.0, 0.0, 7.5, 0.0, 0.0)
    H_t1, _, _, _ = total_energy(A_del, S, -3.0, 0.0, 0.0, 7.5, 0.0, 0.0)
    assert math.isclose(H_t1 - H_t0, 2.0 * 7.5 - 3.0)  # +12.0 > 0 (barrier!)


def test_bipartite_magnetization_defect_lower_bound() -> None:
    rng = np.random.default_rng(64003)
    for n_plus, n_minus in [(19, 17), (20, 16), (25, 23), (26, 22)]:
        M = abs(n_plus - n_minus)
        for _ in range(25):
            B = (rng.random((n_plus, n_minus)) < 0.25).astype(int)
            degs = np.concatenate([B.sum(axis=1), B.sum(axis=0)])
            assert int(np.sum(np.abs(degs - 4))) >= 4 * M


def test_unified_strictly_local_source_code_lock() -> None:
    src = inspect.getsource(_run_stage_unified_local_numba)
    for forbidden in ("is_connected", "tarjan", "bfs", "_wolff_fast", "cand_u", "m_edges", "math.log", "np.log"):
        assert forbidden not in src, f"Forbidden non-local token {forbidden!r} found!"
    wedge_arms = [sp for sp in ARM_SPECS if sp["arm"].startswith("unified_wedge")]
    assert len(wedge_arms) == 4
    for sp in wedge_arms:
        assert sp["alpha_w"] == 4.0 and sp["lam4"] == 0.0
