"""Pre-data correctness, Lean 4 barrier ceiling, Boltzmann detailed-balance, and shuffle tests for EXP-066d.

Strictly disjoint unit-test seed stream: [660669, 77] (never intersects primary [660665, 443]).
"""

from __future__ import annotations

import ast
import inspect
import os
import sys
from pathlib import Path

os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(os.environ.get("TEMP", "C:/Temp")) / "numba_cache_exp066"))

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066c"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066d"))

import run_exp066 as base
import run_exp066c as e66c
import run_exp066d as exp

TEST_STREAM = (660669, 77)


def test_exp066d_frozen_constants_and_disjoint_seed() -> None:
    assert exp.SEED_STREAM == (660665, 443)
    assert exp.SEED_STREAM != base.SEED_STREAM
    assert exp.SEED_STREAM != e66c.SEED_STREAM
    assert exp.SEED_STREAM != TEST_STREAM
    assert exp.N_LIST == (48, 64)
    assert exp.N_SEEDS == 12
    assert exp.HEAL_CONFIG == {48: (0.35, 12_000_000), 64: (0.42, 18_000_000)}
    assert abs(exp.MU_CEILING_LEAN - 12.5) < 1e-12
    assert len(exp.ARMS) == 5
    specs = exp.build_pair_specs()
    assert len(specs) == 24
    assert len(specs) * len(exp.ARMS) == 120
    # Verify distinct starts across seeds and bounded W0 in [0.4, 0.6]
    for sp in specs:
        iu, iv = np.triu_indices(sp["n"], k=1)
        vals = sp["W0"][iu, iv]
        assert np.all(vals >= 0.4) and np.all(vals <= 0.6)
        assert np.array_equal(sp["W0"], sp["W0"].T)


def test_strictly_local_mem_source_has_no_global_moves_or_a1() -> None:
    src = inspect.getsource(exp.run_strictly_local_mem)
    tree = ast.parse(src)
    idents: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            idents.add(node.id.lower())
        elif isinstance(node, ast.Attribute):
            idents.add(node.attr.lower())
    for forbidden in ("tarjan", "bfs", "wolff", "is_connected", "non_bridge", "target_deg", "a1"):
        bad = [x for x in idents if forbidden == x or (len(forbidden) > 2 and forbidden in x)]
        assert not bad, f"Forbidden identifier(s) {bad} in run_strictly_local_mem"


def test_synaptic_inertia_lean4_barriers_interior_and_overpinned_witness() -> None:
    """Verify Lean 4 SynapticInertiaFlatBarrier.lean on C6 x C6 and C8 x C8:
      - At mu = 6.5 < 12.5, worst-case bounded disorder |W0_c| <= 0.1 preserves positive barriers
        on ALL 4 move families, with LS worst-case barrier >= 2.4 = 5.0 - 4*6.5*0.1.
      - At mu = 22.0 > 12.5, constructive bounded disorder W0_c in [-0.1, +0.1] yields an
        exact strictly downhill LS twist with Delta H_LS == -3.8 < 0!
    """
    delta = 0.1
    for side in (6, 8):
        G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(side, side, periodic=True))
        A = nx.to_numpy_array(G, dtype=np.int8)
        n = side * side
        colors = nx.bipartite.color(G)
        S = np.array([[1 if colors[i] == 0 else -1 for i in range(n)]], dtype=np.int8)
        # Worst-case bounded disorder: every existing edge has -delta, every non-edge has +delta
        W0_worst = np.where(A > 0, -delta, delta).astype(np.float64)
        np.fill_diagonal(W0_worst, 0.0)

        # 1. Interior mu = 6.5: all 4 moves strictly positive
        H0, k2_0, sc_0, _, _ = exp.total_mem_energy(A, S, W0_worst, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA, 6.5)
        assert k2_0 == 0.0 and sc_0 == 0

        nbrs0 = list(G.neighbors(0))
        # L2-add
        a, b = nbrs0[0], nbrs0[1]
        A_l2 = A.copy(); A_l2[a, b] = A_l2[b, a] = 1
        H_l2, _, _, _, _ = exp.total_mem_energy(A_l2, S, W0_worst, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA, 6.5)
        assert H_l2 - H0 >= 60.0 - 6.5 * delta - 1e-12

        # L3-add
        d0 = nx.single_source_shortest_path_length(G, 0)
        v3 = next(v for v, d in d0.items() if d == 3)
        A_l3a = A.copy(); A_l3a[0, v3] = A_l3a[v3, 0] = 1
        H_l3a, _, _, _, _ = exp.total_mem_energy(A_l3a, S, W0_worst, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA, 6.5)
        assert H_l3a - H0 >= 4.0 - 6.5 * delta - 1e-12

        # L3-del
        v1 = nbrs0[0]
        A_l3d = A.copy(); A_l3d[0, v1] = A_l3d[v1, 0] = 0
        H_l3d, _, _, _, _ = exp.total_mem_energy(A_l3d, S, W0_worst, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA, 6.5)
        assert abs((H_l3d - H0) - (6.5 - 6.5 * delta)) < 1e-12

        # All 34 LS twists around vertex 0: min at mu = 6.5 is exactly 5.0 - 4*6.5*0.1 = 2.4;
        # min at mu = 22.0 is exactly 5.0 - 4*22.0*0.1 = -3.8 < 0!
        H0_ov, _, _, _, _ = exp.total_mem_energy(A, S, W0_worst, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA, 22.0)
        ls_int, ls_ov = [], []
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
                        Hi, _, _, _, _ = exp.total_mem_energy(A_ls, S, W0_worst, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA, 6.5)
                        Ho, _, _, _, _ = exp.total_mem_energy(A_ls, S, W0_worst, exp.P2_J2, exp.P2_ALPHA, exp.P2_GAMMA, exp.P2_ETA, 22.0)
                        ls_int.append(Hi - H0)
                        ls_ov.append(Ho - H0_ov)
        assert len(ls_int) == 34
        assert abs(min(ls_int) - 2.4) < 1e-12
        assert abs(min(ls_ov) - (-3.8)) < 1e-12


def test_run_strictly_local_mem_exact_boltzmann_and_zero_drift_n5() -> None:
    """Exact detailed-balance and zero-drift check on all 728 connected N=5 graphs WITH mu_mem = 6.5."""
    rng = np.random.default_rng(np.random.SeedSequence(list(TEST_STREAM)))
    n = 5
    iu, iv = np.triu_indices(n, k=1)
    W0_c = np.zeros((n, n), dtype=np.float64)
    vals = rng.uniform(-0.1, 0.1, size=len(iu))
    W0_c[iu, iv] = vals
    W0_c[iv, iu] = vals
    S_fix = np.array([[1, -1, 1, -1, 1]], dtype=np.int8)

    T = 1.6
    J = -2.0
    alpha = 0.8
    gamma = 1.5
    eta = 0.5
    mu = 6.5

    energies, edges_list, w0c_list = [], [], []
    for mask in range(1 << 10):
        A = np.zeros((n, n), dtype=np.int8)
        for bit in range(10):
            if (mask >> bit) & 1:
                u, v = int(iu[bit]), int(iv[bit])
                A[u, v] = A[v, u] = 1
        if nx.is_connected(nx.from_numpy_array(A)):
            H, _, _, me, sw = exp.total_mem_energy(A, S_fix, W0_c, J, alpha, gamma, eta, mu)
            energies.append(H)
            edges_list.append(me)
            w0c_list.append(sw)
    assert len(energies) == 728
    e_arr = np.asarray(energies)
    w = np.exp(-(e_arr - e_arr.min()) / T)
    w /= w.sum()
    exact_m = float(np.dot(w, edges_list))
    exact_sw = float(np.dot(w, w0c_list))

    A = np.zeros((n, n), dtype=np.int8)
    for i in range(n):
        A[i, (i + 1) % n] = A[(i + 1) % n, i] = 1
    S = S_fix.copy()
    A2, adj, deg, kmat, sk2, sc, _ = exp._compute_full_state_fast(A)
    sw0c = float(np.sum(W0_c[iu, iv][A[iu, iv] > 0]))
    st = np.uint64(int(rng.integers(1, (1 << 63) - 1)))

    # Burn-in
    sk2, sc, sw0c, _, _, _, _, _, st = exp.run_strictly_local_mem(
        S, A, A2, adj, deg, kmat, W0_c, float(sk2), int(sc), float(sw0c),
        J, alpha, gamma, eta, mu, T, 50_000, 0, 0.25, 0.35, np.uint64(st), False,
    )
    ms, sws = [], []
    for _ in range(300):
        sk2, sc, sw0c, _, _, _, _, _, st = exp.run_strictly_local_mem(
            S, A, A2, adj, deg, kmat, W0_c, float(sk2), int(sc), float(sw0c),
            J, alpha, gamma, eta, mu, T, 1000, 0, 0.25, 0.35, np.uint64(st), False,
        )
        assert nx.is_connected(nx.from_numpy_array(A))
        ms.append(int(A.sum() // 2))
        sws.append(float(sw0c))

    _, tk2, tsc, _, tsw = exp.total_mem_energy(A, S, W0_c, J, alpha, gamma, eta, mu)
    assert tsc == sc
    assert abs(sk2 - tk2) < 1e-10
    assert abs(sw0c - tsw) < 1e-10
    assert abs(float(np.mean(ms)) - exact_m) < 0.08
    assert abs(float(np.mean(sws)) - exact_sw) < 0.03


def test_make_bip_shuf_preserves_degree_bipartition_and_connectivity() -> None:
    rng = np.random.default_rng(np.random.SeedSequence([TEST_STREAM[0], TEST_STREAM[1], 9]))
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 8, periodic=True))
    A = nx.to_numpy_array(G, dtype=np.int8)
    colors = nx.bipartite.color(G)
    s = np.array([1 if colors[i] == 0 else -1 for i in range(48)], dtype=np.int8)
    A_shuf = exp.make_bip_shuf(A, s, rng)
    assert np.array_equal(A_shuf.sum(axis=1), A.sum(axis=1))
    assert nx.is_connected(nx.from_numpy_array(A_shuf))
    assert nx.is_bipartite(nx.from_numpy_array(A_shuf))
    # Every edge in A_shuf must connect opposite spins
    iu, iv = np.triu_indices(48, k=1)
    assert np.all(s[iu[A_shuf[iu, iv] > 0]] != s[iv[A_shuf[iu, iv] > 0]])
    # Must actually scramble most edges away from A
    ov = int(np.sum((A[iu, iv] > 0) & (A_shuf[iu, iv] > 0)))
    assert ov < 40
