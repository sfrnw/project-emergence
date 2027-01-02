"""Zero-LP exact primal-dual Kantorovich verification of the strictly connected Q4-handle
C_conn(N) at N in {36, 48, 64} alongside archived A, D, and D* (Theorem 29 / Paper XV).

Run from the repository root with assertions enabled:
    python reports/verification/check_connected_q4_graphs.py
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

import networkx as nx
import numpy as np

THIS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(THIS_DIR))
import check_q4_graphs as cq


def make_connected_q4_handle(torus_params: tuple[int, int, int, int]) -> tuple[nx.Graph, tuple[int, int]]:
    """Construct the connected bipartite 4-regular zero-congestion Q4-handle C_conn(N)
    by removing one edge from Q4 and one edge from a bipartite flat torus T_{N-16} and
    adding the two bipartition-preserving bridge edges.
    """
    cube = nx.convert_node_labels_to_integers(nx.hypercube_graph(4), ordering="sorted")
    tail = cq.torus(*torus_params)
    tail = nx.relabel_nodes(tail, lambda i: i + 16)
    g = nx.compose(cube, tail)

    c_q = nx.bipartite.color(cube)
    c_t = nx.bipartite.color(tail)
    u0, v0 = next(iter(cube.edges()))
    a0, b0 = next(iter(tail.edges()))
    if c_q[u0] != 0:
        u0, v0 = v0, u0
    if c_t[a0] != 0:
        a0, b0 = b0, a0

    g.remove_edge(u0, v0)
    g.remove_edge(a0, b0)
    g.add_edge(u0, b0)
    g.add_edge(v0, a0)

    dist_bridge = {
        x: min(nx.shortest_path_length(g, x, u0), nx.shortest_path_length(g, x, v0))
        for x in range(16)
    }
    max_d = max(dist_bridge.values())
    far = sorted(x for x in range(16) if dist_bridge[x] == max_d)
    assert len(far) == 2 and g.has_edge(far[0], far[1])
    return g, (far[0], far[1])


def verify_all(root: Path) -> dict:
    # 1. Verify strictly connected Q4-handles at N = 36, 48, 64
    conn_records = {}
    for n_exp, params in [(36, (4, 2, -2, 4)), (48, (4, 4, -4, 4)), (64, (6, 0, 0, 8))]:
        g, pair = make_connected_q4_handle(params)
        assert len(g) == n_exp and nx.is_connected(g) and cq.admissible(g)
        vals = cq.invariants(g)
        rec = cq.record(vals, pair[0], pair[1])
        assert rec == (Q(9, 4), Q(11, 2), Q(2, 1), Q(2, 1), 1), f"N={n_exp} mismatch: {rec}"
        assert vals[4] == Counter({-2: 2, -1: 6, 0: 2 * (n_exp - 16) + 2, 1: 22})
        # Also verify exact alternating antiferromagnetic spin assignment exists (bipartite)
        colors = nx.bipartite.color(g)
        assert all(colors[u] != colors[v] for u, v in g.edges())
        conn_records[n_exp] = {"pair": pair, "invariants": rec, "hist": dict(sorted(vals[4].items()))}
        print(f"C_conn(N={n_exp}): connected=True, bipartite=True, 4-regular=True, cong=0, pair={pair}, (K,P,X,Y,d)={rec}")

    # 2. Verify archived A, D, D* from EXP-062b and EXP-062c
    archived = [
        ("A", root / "results/EXP-062c/final_graphs.npz", "coupled_2p_N36_s3", (1, Q(5, 2), 2, Q(1, 4), 4)),
        ("D", root / "results/EXP-062b/final_graphs.npz", "coupled_2p_N36_s0", (Q(5, 4), Q(5, 2), 2, Q(1, 2), 1)),
        ("D*", root / "results/EXP-062c/final_graphs.npz", "coupled_2p_N36_s4", (Q(13, 8), Q(9, 4), 2, Q(5, 8), 1)),
    ]
    for label, path, key, expected in archived:
        with np.load(path) as data:
            g = nx.from_numpy_array(data[key + "__A"])
            spins = data[key + "__S"].ravel()
            phi_idx = np.flatnonzero(data[key + "__phi"]).tolist()
            R_arch = data[key + "__R"]
        assert len(phi_idx) == 2 and nx.is_connected(g) and cq.admissible(g)
        assert all(int(spins[u]) * int(spins[v]) == -1 for u, v in g.edges())
        vals = cq.invariants(g)
        assert np.allclose(np.array(vals[1]) / 4.0, R_arch, rtol=0.0, atol=1e-10)
        rec = cq.record(vals, phi_idx[0], phi_idx[1])
        assert rec == expected, f"{label} mismatch: got {rec}, expected {expected}"
        print(f"Archived {label} ({key}): pair={phi_idx}, (K,P,X,Y,d)={rec}")

    # 3. Verify exact rational algebra of Theorem 29
    A = (Q(1), Q(5, 2), Q(2), Q(1, 4))
    D = (Q(5, 4), Q(5, 2), Q(2), Q(1, 2))
    Ds = (Q(13, 8), Q(9, 4), Q(2), Q(5, 8))
    Cc = (Q(9, 4), Q(11, 2), Q(2), Q(2))
    Cd = (Q(2), Q(8), Q(2), Q(2))

    def E(cfg, gamma, alpha, B, t):
        K, P, X, Y = cfg
        return gamma * K + alpha * P - B * ((1 - t) * X + t * Y)

    # Connected convex obstructions at alpha = 0
    for gamma, B, t in [(Q(5), Q(16), Q(2, 3)), (Q(7), Q(11), Q(1, 3)), (Q(1), Q(0), Q(0))]:
        assert Q(6, 7) * E(A, gamma, 0, B, t) + Q(1, 7) * E(Cc, gamma, 0, B, t) == E(D, gamma, 0, B, t) - Q(1, 14) * gamma
        assert Q(11, 14) * E(A, gamma, 0, B, t) + Q(3, 14) * E(Cc, gamma, 0, B, t) == E(Ds, gamma, 0, B, t) - Q(5, 14) * gamma

    # Paper XIII witness violates connected handle; interior point (5, 3, 16, 1/2) beats all
    assert E(Cc, 5, 3, 16, Q(2, 3)) == Q(-17, 4) < E(D, 5, 3, 16, Q(2, 3)) == Q(-9, 4)
    assert E(D, 5, 3, 16, Q(1, 2)) == Q(-25, 4)
    assert E(Ds, 5, 3, 16, Q(1, 2)) == Q(-49, 8)
    assert E(A, 5, 3, 16, Q(1, 2)) == Q(-11, 2)
    assert E(Cc, 5, 3, 16, Q(1, 2)) == Q(-17, 4)
    assert E(Cd, 5, 3, 16, Q(1, 2)) == Q(2)
    assert E(D, 5, 3, 16, Q(1, 2)) < E(Ds, 5, 3, 16, Q(1, 2)) < E(A, 5, 3, 16, Q(1, 2)) < E(Cc, 5, 3, 16, Q(1, 2)) < 0 < E(Cd, 5, 3, 16, Q(1, 2))
    print("All Theorem 29 primal-dual graph and exact rational identities PASSED.")
    return conn_records


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled (no -O).")
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
    verify_all(root)
