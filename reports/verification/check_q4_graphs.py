"""Independent exact check of the graph inputs to the Q4 comparison.

Run from the repository root with python reports/verification/check_q4_graphs.py.
An optional argument points at a checkout containing all four archives.
No simulation or pre-existing curvature routine is used.
"""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

import networkx as nx
import numpy as np


def torus(a, b, c, d):
    """Quotient by columns (a,b), (c,d). Coordinates use the adjugate mod det."""
    det = a*d - b*c
    assert det > 0

    def key(x, y):
        return ((d*x - c*y) % det, (a*y - b*x) % det)

    g = nx.Graph()
    for x in range(det):
        for y in range(det):
            g.add_edge(key(x, y), key(x+1, y))
            g.add_edge(key(x, y), key(x, y+1))
    assert len(g) == det
    return nx.convert_node_labels_to_integers(g)


def admissible(g):
    return (not nx.number_of_selfloops(g)
            and all(deg == 4 for _, deg in g.degree)
            and nx.is_bipartite(g)
            and all(len(set(g[i]) & set(g[j])) <= 2 for i, j in nx.non_edges(g)))


def edge_quarters(g, dist, u, v):
    """Certify each transport optimum in eighths of mass by primal/dual equality."""
    x = set(g[u]) - {v}
    y = set(g[v]) - {u}
    matched = [(i, j) for i in x for j in y if g.has_edge(i, j)]
    tail = x - {i for i, _ in matched}
    head = y - {j for _, j in matched}
    m = len(matched)
    assert len(tail) == len(head) == 3-m
    # Leave one unit at each endpoint, send three units u -> v and pair the rest.
    plan = [(u, u), (v, v)] + [(u, v)] * 3 + matched + list(zip(sorted(tail), sorted(head)))
    assert Counter(i for i, _ in plan) == Counter([u]*4 + list(g[u]))
    assert Counter(j for _, j in plan) == Counter([v]*4 + list(g[v]))
    # On these eight sites f(j) - f(i) is a lower bound for each transport cost.
    f = {u: 0, v: 1, **dict.fromkeys(x, -1), **{j: 2 if j in head else 0 for j in y}}
    assert all(abs(f[i]-f[j]) <= dist[i][j] for i, j in combinations(f, 2))
    cost = sum(dist[i][j] for i, j in plan)
    assert cost == sum(f[j]-f[i] for i, j in plan) == 12 - 2*m
    return m - 2  # 4 times (1 - cost/8)


def invariants(g):
    assert admissible(g)
    dist = dict(nx.all_pairs_shortest_path_length(g))
    k = {(i, j): edge_quarters(g, dist, i, j) for i, j in g.edges}
    r = [0]*len(g)
    for (i, j), value in k.items():
        r[i] += value
        r[j] += value
    mu = [sum(r[j] for j in g[i]) for i in g]
    k2 = Q(sum(v*v for v in k.values()), 16)
    pos = Q(sum(max(v, 0) for v in k.values()), 4)
    return (k2, pos), r, mu, dist, Counter(k.values())


def record(values, i, j):
    base, r, mu, dist, _ = values
    return (*base, Q(r[i]+r[j], 4), Q(mu[i]+mu[j], 16), dist[i][j])


A = (1, Q(5, 2), 2, Q(1, 4), 4)
D = (Q(5, 4), Q(5, 2), 2, Q(1, 2), 1)
C = (2, 8, 2, 2)


def archive_check(root):
    hits = []
    for archive, count in zip("bcde", (84, 84, 120, 120)):
        eligible = Counter()
        with np.load(root / f"results/EXP-062{archive}/final_graphs.npz") as data:
            keys = [k[:-3] for k in data.files if k.endswith("__A")]
            assert len(keys) == count
            for key in keys:
                matrix = data[key + "__A"]
                assert np.array_equal(matrix, matrix.T) and np.isin(matrix, (0, 1)).all()
                g = nx.from_numpy_array(matrix)
                assert len(g) in (36, 48)
                if not admissible(g):
                    continue
                eligible[len(g)] += 1
                values = invariants(g)
                assert np.allclose(np.array(values[1])/4, data[key+"__R"], rtol=0, atol=1e-10)
                if values[0] not in (A[:2], D[:2]):
                    continue
                for i, j in combinations(g, 2):
                    row = record(values, i, j)
                    if row not in (A, D):
                        continue
                    assert nx.is_connected(g)
                    spins = data[key+"__S"].ravel()
                    assert all(spins[u]*spins[v] == -1 for u, v in g.edges)
                    assert np.flatnonzero(data[key+"__phi"]).tolist() == [i, j]
                    assert values[4] == (Counter({1: 10, -1: 6, 0: 56}) if row == A
                                         else Counter({1: 10, -1: 10, 0: 52}))
                    hits.append((archive, key, i, j, "A" if row == A else "D"))
        print(archive, count, "admissible records by size", dict(eligible))
    print("Matching assignments", hits)
    assert sorted(hits) == [('b', 'coupled_2p_N36_s0', 6, 24, 'D'),
                            ('c', 'coupled_2p_N36_s3', 19, 33, 'A')]


def geometric_checks():
    for tail in (torus(4, 2, -2, 4), torus(4, 4, -4, 4)):
        cube = nx.hypercube_graph(4)
        g = nx.disjoint_union(cube, tail)
        assert sorted(map(len, nx.connected_components(g))) == [16, len(tail)]
        values = invariants(g)
        assert values[4] == Counter({1: 32, 0: 2*len(tail)})
        assert {record(values, i, j) for i, j in combinations(range(16), 2)} == {
            (*C, d) for d in range(1, 5)}
        print("C", len(g), "all 120 cube pairs, distances 1 through 4")
    for shift, diameter in [(0, 6), (2, 5)]:
        g = torus(6, 0, shift, 6)
        assert nx.diameter(g) == diameter
        assert invariants(g)[4] == Counter({0: 72})
        print("Flat quotient", len(g), "shift", shift, "diameter", diameter)


def algebra():
    def energy(row, weight, t):
        k2, pos, r, mu = row[:4]
        return 5*k2 + 3*pos - weight*((1-t)*r+t*mu)
    assert [6*A[i]+C[i]-7*D[i] for i in range(4)] == [Q(-3, 4), Q(11, 2), 0, 0]
    assert [energy(row, 16, Q(2, 3)) for row in (A, D, C)] == [Q(-5, 6), Q(-9, 4), 2]
    assert 5 < 6 < Q(5, 2)+11
    assert energy(D, 6, 1) == Q(43, 4) > 0


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
    geometric_checks()
    archive_check(root)
    algebra()
    print("All checks passed.")
