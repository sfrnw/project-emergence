"""Pre-data unit tests for EXP-056 & Proposed Theorem 20 (strictly local radius-3 dynamics).

Tests:
  1. Exact 728-connected-graph N=5 Boltzmann verification for BOTH active AF (J=-0.80, mu=0)
     and spinless matched edge-reward control (J=0, mu=0.80) with ZERO Tarjan/BFS & ZERO Hastings ratio.
  2. Theorem 20 Part 2: Exact connected-component partition conservation on a disconnected
     2-component graph C_4 U C_4 (N=8) over 5,000 strictly local steps (never merges, never splits).
  3. Theorem 20 Part 4: Star graph K_{1, N-1} (N=3 and N=5) is an isolated fixed point under
     L3 + LS alone (p_2 = 0), whereas p_2 > 0 escapes immediately and preserves connectivity.
  4. Source-code lock: _run_stage_strictly_local_numba contains ZERO Tarjan/BFS/global-2switch/
     global-edge-count Hastings terms, and all 3 strictly local arms enforce wolff_every == 0.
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
sys.path.insert(0, str(ROOT / "experiments" / "EXP-056"))

from run_exp050 import _compute_full_state
from run_exp056 import ARM_SPECS, _run_stage_strictly_local_numba


def _exact_n5_connected_expectations(J: float, mu: float, lam4: float, gamma: float, eta: float, T: float) -> tuple[float, float]:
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
        e_deg = lam4 * float(np.sum((deg - 4) ** 2))
        weights.append(Z1 * math.exp(-(-mu * m_e + e_deg + gamma * sk2 + eta * sc) / T))
        ms.append(m_e)
        scs.append(sc)
    assert n_conn == 728
    w = np.array(weights, dtype=np.float64)
    w /= w.sum()
    return float(np.dot(w, ms)), float(np.dot(w, scs))


def test_exact_n5_728_connected_boltzmann_both_af_and_spinless() -> None:
    lam4, gamma, eta, T = 0.35, 0.80, 0.40, 2.20
    for label, J, mu, seed in [("AF", -0.80, 0.0, 56001), ("spinless_mu", 0.0, 0.80, 56002)]:
        exp_m, exp_sc = _exact_n5_connected_expectations(J, mu, lam4, gamma, eta, T)
        n = 5
        A = np.zeros((n, n), dtype=np.int8)
        for i in range(n - 1):
            A[i, i + 1] = A[i + 1, i] = 1
        S = np.ones((1, n), dtype=np.int8)
        A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state(A)
        rs = np.uint64(seed)
        sk2, sc, _, _, rs = _run_stage_strictly_local_numba(
            S, A, A2, adj, deg, kmat, sk2, sc, J, mu, lam4, gamma, eta, T, 8000, 4, 0, 0.25, 0.25, np.uint64(rs)
        )
        obs_m, obs_sc = [], []
        for _ in range(1800):
            sk2, sc, _, _, rs = _run_stage_strictly_local_numba(
                S, A, A2, adj, deg, kmat, sk2, sc, J, mu, lam4, gamma, eta, T, 35, 4, 0, 0.25, 0.25, np.uint64(rs)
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


def test_theorem20_part2_disconnected_component_partition_conservation() -> None:
    n = 8
    A = np.zeros((n, n), dtype=np.int8)
    for base in (0, 4):
        for k in range(4):
            u, v = base + k, base + ((k + 1) % 4)
            A[u, v] = A[v, u] = 1
    S = np.array([[1, -1, 1, -1, 1, -1, 1, -1]], dtype=np.int8)
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state(A)
    rs = np.uint64(56003)
    target_partition = {frozenset({0, 1, 2, 3}), frozenset({4, 5, 6, 7})}
    for _ in range(100):
        sk2, sc, _, _, rs = _run_stage_strictly_local_numba(
            S, A, A2, adj, deg, kmat, sk2, sc, -1.0, 0.0, 0.2, 0.5, 0.2, 2.0, 50, 4, 0, 0.30, 0.30, np.uint64(rs)
        )
        comps = {frozenset(c) for c in nx.connected_components(nx.from_numpy_array(A))}
        assert comps == target_partition, f"Component partition changed: {comps}"


def test_theorem20_part4_star_graph_fixed_point_without_l2() -> None:
    for n in (3, 5):
        A = np.zeros((n, n), dtype=np.int8)
        for leaf in range(1, n):
            A[0, leaf] = A[leaf, 0] = 1
        A_orig = A.copy()
        S = np.ones((1, n), dtype=np.int8)
        A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state(A)
        sk2, sc, prop, acc, _ = _run_stage_strictly_local_numba(
            S, A, A2, adj, deg, kmat, sk2, sc, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 3000, 0, 0, 0.0, 0.5, np.uint64(56004 + n)
        )
        assert prop == 0 and acc == 0, f"K_{{1,{n-1}}} had unexpected L3/LS proposals: {prop}"
        assert np.array_equal(A, A_orig), f"K_{{1,{n-1}}} mutated with p_2=0!"

        # With p_2 > 0, escapes K_{1, n-1} immediately while staying connected
        sk2, sc, prop2, acc2, _ = _run_stage_strictly_local_numba(
            S, A, A2, adj, deg, kmat, sk2, sc, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 500, 0, 0, 0.5, 0.25, np.uint64(56010 + n)
        )
        assert prop2 > 0 and acc2 > 0
        assert nx.is_connected(nx.from_numpy_array(A))


def test_strictly_local_source_code_lock() -> None:
    src = inspect.getsource(_run_stage_strictly_local_numba)
    for forbidden in ("is_connected", "tarjan", "bfs", "cand_u", "m_edges", "math.log", "np.log"):
        assert forbidden not in src, f"Forbidden non-local token {forbidden!r} found in strictly local kernel!"
    strict_arms = [sp for sp in ARM_SPECS if sp["arm"].startswith("strictly_local")]
    assert len(strict_arms) == 5
    for sp in strict_arms:
        assert sp["wolff"] == 0, f"Strictly local arm {sp['arm']} must have wolff=0"
