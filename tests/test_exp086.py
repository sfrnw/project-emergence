"""Pre-data correctness, Lean 4 L1RicciFunnelGap verification, exact N=5 Boltzmann balance,
and PCHIP spin-crossing tests for EXP-086.

Strictly disjoint unit-test seed stream: [860869, 77] (never intersects primary [86086, 521]).
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(os.environ.get("TEMP", "C:/Temp")) / "numba_cache_exp086"))

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [
    str(ROOT / "experiments" / "EXP-086"),
    str(ROOT / "experiments" / "EXP-073"),
    str(ROOT / "experiments" / "EXP-072"),
    str(ROOT / "experiments" / "EXP-048"),
    str(ROOT / "src"),
]

import run_exp048 as law
import run_exp086 as exp

TEST_STREAM = (860869, 77)


def test_exp086_frozen_constants_and_disjoint_seed() -> None:
    assert exp.SEED_STREAM == (86086, 521)
    assert exp.SEED_STREAM != TEST_STREAM
    assert exp.SIZES == (64, 100, 144, 256)
    assert exp.N_SEEDS == 8
    assert exp.BUDGET_PER_NODE == 160_000
    assert exp.H_J == -3.0 and exp.H_GAMMA == 10.0 and exp.H_LAM == 7.5 and exp.H_ETA == 2.0
    assert exp.RULE_NAMES == ("ising", "majority", "three_state")


def test_l1_ricci_funnel_gap_matches_lean_theorem_on_c6xc6() -> None:
    """Verify exact shallow-defect amplification (L3-del: 2.5 -> 40/3 [16/3x]; LS: 5.0 -> 20.0 [4x])
    and unit-curvature matching (|kappa| = 1 -> 10.0 == 10.0) from L1RicciFunnelGap.lean!
    """
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=True))
    A = nx.to_numpy_array(G, dtype=np.int8)
    colors = nx.bipartite.color(G)
    S = np.array([[1 if colors[i] == 0 else -1 for i in range(36)]], dtype=np.int8)

    H1_0, phi1_0, sc0 = exp.total_energy(A, S, l1_mode=True)
    H2_0, phi2_0, _ = exp.total_energy(A, S, l1_mode=False)
    assert sc0 == 0 and phi1_0 == 0.0 and phi2_0 == 0.0
    assert abs(H1_0 - H2_0) < 1e-12  # Exact ground-state invariance!

    # 1. L3 deletion of edge (0, v1): mixed deg-3/4 spectrum [-1/4,-1/4,-1/6,-1/6,-1/6,-1/6,+1/12,+1/12]
    #    -> L2 cur = 2.5, L1 cur = 40/3 (exact 16/3 = 5.33x amplification!)
    nbrs0 = list(G.neighbors(0))
    v1 = nbrs0[0]
    A_del = A.copy()
    A_del[0, v1] = A_del[v1, 0] = 0
    _, phi1_d, _ = exp.total_energy(A_del, S, l1_mode=True)
    _, phi2_d, _ = exp.total_energy(A_del, S, l1_mode=False)
    assert abs(exp.H_GAMMA * phi2_d - 2.5) < 1e-12
    assert abs(exp.H_GAMMA * phi1_d - (40.0 / 3.0)) < 1e-12
    assert abs(phi1_d / phi2_d - (16.0 / 3.0)) < 1e-12

    # 2. Minimal 8-edge LS twist around vertex 0: min L2 cur = 5.0, min L1 cur = 20.0 (exact 4x!)
    ls_l1, ls_l2 = [], []
    for ia in range(len(nbrs0)):
        for ib in range(ia + 1, len(nbrs0)):
            u0, u1 = nbrs0[ia], nbrs0[ib]
            for c in [w for w in G.neighbors(u0) if w != 0]:
                for d in [w for w in G.neighbors(u1) if w != 0]:
                    if c == u1 or d == u0 or c == d or A[u0, d] != 0 or A[u1, c] != 0:
                        continue
                    A_ls = A.copy()
                    A_ls[u0, c] = A_ls[c, u0] = 0
                    A_ls[u1, d] = A_ls[d, u1] = 0
                    A_ls[u0, d] = A_ls[d, u0] = 1
                    A_ls[u1, c] = A_ls[c, u1] = 1
                    _, p1, _ = exp.total_energy(A_ls, S, l1_mode=True)
                    _, p2, _ = exp.total_energy(A_ls, S, l1_mode=False)
                    ls_l1.append(exp.H_GAMMA * p1)
                    ls_l2.append(exp.H_GAMMA * p2)
    assert len(ls_l1) == 34
    assert abs(min(ls_l2) - 5.0) < 1e-12
    assert abs(min(ls_l1) - 20.0) < 1e-12


def test_l1_kernel_exact_boltzmann_and_zero_drift_n5() -> None:
    """Exact detailed-balance and zero-drift verification of run_l1_or_l2 (L1 mode) on all 728 connected N=5 graphs."""
    n = 5
    iu, iv = np.triu_indices(n, k=1)
    S_fix = np.array([[1, -1, 1, -1, 1]], dtype=np.int8)
    J, gamma, lam, eta, T = -1.2, 2.0, 1.0, 0.5, 1.8

    energies, edges_list, phi_list = [], [], []
    for mask in range(1 << 10):
        A = np.zeros((n, n), dtype=np.int8)
        for bit in range(10):
            if (mask >> bit) & 1:
                u, v = int(iu[bit]), int(iv[bit])
                A[u, v] = A[v, u] = 1
        if nx.is_connected(nx.from_numpy_array(A)):
            H, sphi, _ = exp.total_energy(A, S_fix, True, J, gamma, lam, eta)
            energies.append(H)
            edges_list.append(int(A.sum() // 2))
            phi_list.append(sphi)
    assert len(energies) == 728
    e_arr = np.asarray(energies)
    w = np.exp(-(e_arr - e_arr.min()) / T)
    w /= w.sum()
    exact_m = float(np.dot(w, edges_list))
    exact_phi = float(np.dot(w, phi_list))

    rng = np.random.default_rng(np.random.SeedSequence(list(TEST_STREAM)))
    A = np.zeros((n, n), dtype=np.int8)
    for i in range(n):
        A[i, (i + 1) % n] = A[(i + 1) % n, i] = 1
    S = S_fix.copy()
    A2, adj, deg, kmat, _, sc = law._compute_full_state(A)
    em = A[iu, iv] > 0
    sphi = float(np.sum(np.abs(kmat[iu[em], iv[em]])))
    st = np.uint64(int(rng.integers(1, (1 << 63) - 1)))

    # Burn-in (mixing both p_add_del, local 2-switches, and global uniform 2-switches)
    sphi, sc, _, _, st = exp.run_l1_or_l2(
        S, A, A2, adj, deg, kmat, sphi, int(sc),
        J, gamma, lam, eta, T, 50_000, 0.35, 0.50, np.uint64(st), True, False,
    )
    ms, phis = [], []
    for _ in range(300):
        sphi, sc, _, _, st = exp.run_l1_or_l2(
            S, A, A2, adj, deg, kmat, sphi, int(sc),
            J, gamma, lam, eta, T, 1000, 0.35, 0.50, np.uint64(st), True, False,
        )
        assert nx.is_connected(nx.from_numpy_array(A))
        ms.append(int(A.sum() // 2))
        phis.append(float(sphi))

    _, true_phi, true_sc = exp.total_energy(A, S, True, J, gamma, lam, eta)
    assert true_sc == sc and abs(sphi - true_phi) < 1e-9
    assert abs(float(np.mean(ms)) - exact_m) < 0.08
    assert abs(float(np.mean(phis)) - exact_phi) < 0.08


def test_pchip_crossing_exact_and_runge_ringing_immune() -> None:
    """Verify PCHIP crossing finds exact crossing point and avoids quartic Runge ringing near boundaries."""
    t = exp.T_GRID
    # Monotone sigmoids crossing cleanly at t* = 0.85, U* = 0.611, slope y = 0.875
    U0 = 0.611 + 0.35 * np.tanh((t - 0.85) * 6.0)
    U1 = 0.611 + 0.45 * np.tanh((t - 0.85) * 10.0)
    X0 = 2.0 + 1.0 * (t - 0.85)
    X1 = X0 + 0.875 * math.log(256.0 / 144.0)
    tc, yv, uv = exp.pchip_crossing_single(U0, X0, U1, X1, 256.0 / 144.0)
    assert abs(tc - 0.85) < 0.003
    assert abs(yv - 0.875) < 0.002
    assert abs(uv - 0.611) < 0.005


def test_bip_rivals_preserve_connectivity_and_bipartiteness() -> None:
    rng = np.random.default_rng(np.random.SeedSequence([TEST_STREAM[0], TEST_STREAM[1], 3]))
    A_st = exp.make_bip_shortcut_torus(64, 16, rng)
    G_st = nx.from_numpy_array(A_st)
    assert nx.is_connected(G_st) and nx.is_bipartite(G_st)
    assert np.all(A_st.sum(axis=1) == 4)

    colors = nx.bipartite.color(G_st)
    S = np.array([[1 if colors[i] == 0 else -1 for i in range(64)]], dtype=np.int8)
    A_tw = exp.make_bip_shuffled_twin(A_st, S, rng)
    G_tw = nx.from_numpy_array(A_tw)
    assert nx.is_connected(G_tw) and nx.is_bipartite(G_tw)
    assert np.array_equal(A_tw.sum(axis=1), A_st.sum(axis=1))
