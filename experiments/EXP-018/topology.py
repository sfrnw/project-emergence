"""Topology of a graph after removing the links that lie in no square."""
import collections
import sys
from pathlib import Path

import networkx as nx
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_moves as m

f = m.f


def pieces(nb):
    """[(vertices, Euler characteristic, corners, orientable)] of closed square surfaces, and the rest.

    Links in no square are removed. A component is a closed surface when every remaining link lies in
    exactly two squares and the squares around each vertex form one ring. A corner is a vertex with a
    ring of three squares.
    """
    nb = np.asarray(nb, np.int64)
    n = len(nb)
    sq = f.tables(nb)[1]
    near = [set(map(int, r)) for r in nb]
    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from((u, v) for u in range(n) for v in near[u] if u < v and sq[u, v] > 0)
    faces = set()
    for a in range(n):
        for c in {w for b in near[a] for w in near[b]}-{a}:
            both = near[a] & near[c]
            if a < c and len(both) == 2:
                faces.add(frozenset(((a, min(both)), (min(both), c), (c, max(both)), (max(both), a))))
    # Each square is found once from each diagonal.
    squares = {}
    for q in faces:
        squares[frozenset(x for e in q for x in e)] = [frozenset(e) for e in q]
    at = collections.defaultdict(list)
    for key, edges in squares.items():
        for v in key:
            at[v].append([next(iter(e-{v})) for e in edges if v in e])
    good, bad = [], 0
    for part in nx.connected_components(g):
        h = g.subgraph(part)
        rings = all(len(h) > 1 and nx.is_connected(r) and set(dict(r.degree()).values()) == {2} and len(r) == h.degree(v)
                    for v in part for r in [nx.Graph(at[v])] if True) if all(at[v] for v in part) else False
        two = all(sq[u, v] == 2 for u, v in h.edges)
        if not (rings and two):
            bad += len(part)
            continue
        count = sum(1 for key in squares if key <= part)
        chi = len(part)-h.number_of_edges()+count
        good.append((len(part), chi, sum(h.degree(v) == 3 for v in part)))
    return sorted(good, reverse=True), bad, int(sum(sq[u, v] == 0 for u in range(n) for v in near[u] if u < v))
