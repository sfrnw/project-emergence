"""Pre-data correctness, detailed-balance, S_N equivariance, and barrier tests for EXP-066c."""

from __future__ import annotations

import inspect
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066c"))

import run_exp066 as base
import run_exp066c as exp


def test_exp066c_frozen_constants_and_disjoint_seed() -> None:
    assert exp.SEED_STREAM == (660663, 149)
    assert exp.SEED_STREAM != base.SEED_STREAM
    assert exp.N_LIST_COOL == (48, 64, 80)
    assert exp.N_LIST_HEAL == (48, 64)
    assert exp.P2_J2 == -28.0
    assert exp.P2_ALPHA == 4.0
    assert abs(exp.P2_J2) / exp.P2_ALPHA == 7.0
    assert exp.HEAL_CONFIG == {48: (0.32, 6_000_000), 64: (0.38, 10_000_000)}
    tasks, _ = exp.build_tasks()
    assert len(tasks) == 48
    # Paired starts share identical W0 and S0 across af_plaq and af_ablate_b0
    for i in range(0, len(tasks), 2):
        assert tasks[i]["n"] == tasks[i + 1]["n"]
        assert tasks[i]["seed"] == tasks[i + 1]["seed"]
        assert np.array_equal(tasks[i]["W0"], tasks[i + 1]["W0"])
        assert np.array_equal(tasks[i]["S0"], tasks[i + 1]["S0"])


def test_strictly_local_fast_source_has_no_global_moves() -> None:
    import ast
    src = inspect.getsource(exp.run_strictly_local_fast)
    tree = ast.parse(src)
    idents = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            idents.add(node.id.lower())
        elif isinstance(node, ast.Attribute):
            idents.add(node.attr.lower())
    for forbidden in ("tarjan", "bfs", "wolff", "is_connected", "non_bridge", "target_deg"):
        assert all(forbidden not in ident for ident in idents), f"Forbidden identifier matching {forbidden!r}"


def test_flat_sheet_local_barriers_match_lean_theorem() -> None:
    """Verify exact L2-add, L3-add, L3-del, and LS barriers from FlatSheetLocalBarrier.lean on C6 x C6."""
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=True))
    A = nx.to_numpy_array(G, dtype=np.int8)
    colors = nx.bipartite.color(G)
    S = np.array([[1 if colors[i] == 0 else -1 for i in range(36)]], dtype=np.int8)
    H0, k2_0, sc_0, _ = base.total_discrete_energy(A, S, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA)
    assert k2_0 == 0.0 and sc_0 == 0

    nbrs0 = list(G.neighbors(0))
    # 1. L2-add (same color at distance 2): Delta H >= |J| + 8*alpha = 60.0
    a, b = nbrs0[0], nbrs0[1]
    assert A[a, b] == 0 and S[0, a] == S[0, b]
    A_l2 = A.copy(); A_l2[a, b] = A_l2[b, a] = 1
    H_l2, _, _, _ = base.total_discrete_energy(A_l2, S, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA)
    assert H_l2 - H0 >= abs(exp.P2_J2) + 8.0 * exp.P2_ALPHA - 1e-12

    # 2. L3-add (opposite color at distance 3): Delta H >= 8*alpha - |J| = 4.0
    dist0 = nx.single_source_shortest_path_length(G, 0)
    v3 = next(v for v, d in dist0.items() if d == 3)
    assert S[0, 0] == -S[0, v3]
    A_l3a = A.copy(); A_l3a[0, v3] = A_l3a[v3, 0] = 1
    H_l3a, _, _, _ = base.total_discrete_energy(A_l3a, S, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA)
    assert H_l3a - H0 >= 8.0 * exp.P2_ALPHA - abs(exp.P2_J2) - 1e-12

    # 3. L3-del (existing edge): exact Delta H = (|J| - 6*alpha) + (1/4)*gamma = 6.5
    v1 = nbrs0[0]
    A_l3d = A.copy(); A_l3d[0, v1] = A_l3d[v1, 0] = 0
    H_l3d, k2_d, sc_d, _ = base.total_discrete_energy(A_l3d, S, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA)
    assert sc_d == 0
    assert abs(k2_d - 0.25) < 1e-12
    assert abs((H_l3d - H0) - ((abs(exp.P2_J2) - 6.0 * exp.P2_ALPHA) + 0.25 * exp.P2_GAMMA)) < 1e-12

    # 4. All LS moves around vertex 0: exact min Delta H = (1/2)*gamma = 5.0
    ls_dHs = []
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
                    H_ls, _, _, _ = base.total_discrete_energy(A_ls, S, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA)
                    ls_dHs.append(H_ls - H0)
    assert len(ls_dHs) == 34
    assert abs(min(ls_dHs) - 0.5 * exp.P2_GAMMA) < 1e-12


def test_early_abort_kernel_exact_boltzmann_n5_connected() -> None:
    """Exact detailed-balance verification of run_strictly_local_fast over all 728 connected N=5 graphs."""
    n = 5
    iu, iv = np.triu_indices(n, k=1)
    T = 1.6
    J = -2.0
    alpha = 0.8
    gamma = 1.5
    eta = 0.5
    S_fix = np.array([[1, -1, 1, -1, 1]], dtype=np.int8)

    # Exact Boltzmann expectation of |E| and sum_k2 over all 728 connected N=5 graphs
    energies = []
    edges_list = []
    k2_list = []
    for mask in range(1 << 10):
        A = np.zeros((n, n), dtype=np.int8)
        for bit in range(10):
            if (mask >> bit) & 1:
                u, v = int(iu[bit]), int(iv[bit])
                A[u, v] = A[v, u] = 1
        if nx.is_connected(nx.from_numpy_array(A)):
            H, k2, _, me = base.total_discrete_energy(A, S_fix, J, alpha, gamma, eta)
            energies.append(H)
            edges_list.append(me)
            k2_list.append(k2)
    assert len(energies) == 728
    e_arr = np.array(energies)
    w = np.exp(-(e_arr - e_arr.min()) / T)
    w /= w.sum()
    exact_m = float(np.dot(w, edges_list))
    exact_k2 = float(np.dot(w, k2_list))

    # Run fast early-abort kernel (fixed spins via spin_picks=0) from C_5
    A = np.zeros((n, n), dtype=np.int8)
    for i in range(n):
        A[i, (i + 1) % n] = A[(i + 1) % n, i] = 1
    S = S_fix.copy()
    A2, adj, deg, kmat, sk2, sc, _ = exp._compute_full_state_fast(A)
    st = np.uint64(987654321)
    # Burn-in
    sk2, sc, _, _, _, _, _, st = exp.run_strictly_local_fast(
        S, A, A2, adj, deg, kmat, float(sk2), int(sc),
        J, alpha, gamma, eta, T, 40_000, 0, 0.25, 0.35, np.uint64(st), False,
    )
    ms, k2s = [], []
    for _ in range(300):
        sk2, sc, _, _, _, _, _, st = exp.run_strictly_local_fast(
            S, A, A2, adj, deg, kmat, float(sk2), int(sc),
            J, alpha, gamma, eta, T, 1000, 0, 0.25, 0.35, np.uint64(st), False,
        )
        assert nx.is_connected(nx.from_numpy_array(A))
        ms.append(int(A.sum() // 2))
        k2s.append(float(sk2))
    # Verify exact zero-drift
    _, tk2, tsc, _ = base.total_discrete_energy(A, S, J, alpha, gamma, eta)
    assert tsc == sc and abs(sk2 - tk2) < 1e-9
    assert abs(float(np.mean(ms)) - exact_m) < 0.08
    assert abs(float(np.mean(k2s)) - exact_k2) < 0.05


def test_geometric_memory_vertex_reversal_equivariance() -> None:
    """True numeric-order vertex-reversal equivariance of compute_geometric_memory."""
    G1 = nx.convert_node_labels_to_integers(nx.grid_2d_graph(4, 4, periodic=True))
    A1 = nx.to_numpy_array(G1, dtype=np.int8)
    colors = nx.bipartite.color(G1)
    S1 = np.array([[1 if colors[i] == 0 else -1 for i in range(16)]], dtype=np.int8)
    A2 = A1.copy()
    # Apply one edge switch
    A2[0, 1] = A2[1, 0] = 0
    A2[4, 5] = A2[5, 4] = 0
    A2[0, 5] = A2[5, 0] = 1
    A2[1, 4] = A2[4, 1] = 1
    r0, p0, md0, od0 = exp.compute_geometric_memory(A1, S1, A2)

    perm = np.arange(15, -1, -1)
    A1_r = A1[np.ix_(perm, perm)]
    A2_r = A2[np.ix_(perm, perm)]
    S1_r = S1[:, perm]
    r1, p1, md1, od1 = exp.compute_geometric_memory(A1_r, S1_r, A2_r)
    assert abs(r0 - r1) < 1e-12
    assert abs(md0 - md1) < 1e-12
    assert abs(od0 - od1) < 1e-12
    assert math.isfinite(p0) and math.isfinite(p1)
