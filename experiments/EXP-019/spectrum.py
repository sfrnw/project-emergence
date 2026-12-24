"""Exact numbers of low-energy graphs: flat surfaces, one projective plane, one sphere, two projective planes.

Omega(state) is the number of labelled graphs divided by N!. For a surface with corners it is the sum
over classes of (number of allowed ways to pair the corners by long links) / (symmetry order). A
pairing is allowed when long links join different colors, close no square and give no two vertices a
third common neighbor.
"""
import pickle
import sys
from fractions import Fraction
from pathlib import Path

import networkx as nx
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corner_surfaces as cs
import exact_shapes as shapes


def pairings(tables):
    """Allowed pairings of all corners of the disjoint surfaces, requiring a connected graph."""
    shift, near, color = 0, [], []
    for nb in tables:
        g = nx.Graph((u, int(v)) for u, r in enumerate(nb) for v in r if v >= 0)
        side = nx.bipartite.color(g)
        near += [{shift+int(v) for v in r if v >= 0} for r in nb]
        color.append([side[u] for u in range(len(nb))])
        shift += len(nb)
    total = 0
    # Each further surface may be colored in two ways relative to the first.
    for flip in range(2**(len(tables)-1)):
        shade = [c ^ ((flip >> (k-1)) & 1 if k else 0) for k, part in enumerate(color) for c in part]
        start = np.cumsum([0]+[len(t) for t in tables])
        free = [u for u in range(shift) if len(near[u]) == 3]
        black, white = [u for u in free if shade[u] == 0], [u for u in free if shade[u] == 1]
        if len(black) != len(white):
            continue
        links = []

        def place(k):
            if k == len(black):
                if len(tables) > 1:
                    h = nx.Graph([(int(np.searchsorted(start, a, "right")), int(np.searchsorted(start, b, "right"))) for a, b in links])
                    h.add_nodes_from(range(1, len(tables)+1))
                    if not nx.is_connected(h):
                        return 0
                return 1
            u, count = black[k], 0
            for w in white:
                if len(near[w]) == 4 or w in near[u]:
                    continue
                # A long link closes a square when a neighbor of u is adjacent to a neighbor of w.
                if any(near[x] & near[w] for x in near[u]):
                    continue
                near[u].add(w)
                near[w].add(u)
                links.append((u, w))
                ok = all(len(near[u] & near[x]) <= 1 for x in near[w] if x != u) and all(len(near[w] & near[x]) <= 1 for x in near[u] if x != w)
                if ok:
                    count += place(k+1)
                links.pop()
                near[u].discard(w)
                near[w].discard(u)
            return count
        total += place(0)
    return total


def omega(n, table):
    """Omega for energy 0, 2 and 4 at n vertices, given all surfaces with corners up to n vertices."""
    zero = shapes.weights(n, [])
    one = {1: Fraction(0), 2: Fraction(0)}
    for nb, order, chi in table.get(n, []):
        one[chi] += Fraction(pairings([nb]), order)
    two = Fraction(0)
    planes = {k: [(nb, order) for nb, order, chi in v if chi == 1] for k, v in table.items()}
    for a in planes:
        b = n-a
        if a > b or b not in planes:
            continue
        for i, (x, p) in enumerate(planes[a]):
            for j, (y, q) in enumerate(planes[b]):
                if a == b and j < i:
                    continue
                two += Fraction(pairings([x, y]), p*q*(2 if a == b and i == j else 1))
    return dict(flat=zero["torus"]+zero["klein"], projective=one[1], sphere=one[2], two_projective=two)


def modular(n):
    """Leading count of spheres with n vertices from Engel and Smillie (2018), n - 2 squares, both orientations merged."""
    sigma = lambda m: sum(d**5 for d in range(1, m+1) if m % d == 0)
    k = n-2
    return Fraction(sigma(k)+(8*sigma(k//2) if k % 2 == 0 else 0), 2**13*9*2)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    from emergence.compute import full_speed
    limit = int(sys.argv[1])
    with ProcessPoolExecutor(10, initializer=full_speed) as pool:
        table, stats = cs.classes(limit, 4000000, 200, pool)
    pickle.dump({n: [(nb.astype(np.int8), o, c) for nb, o, c in v] for n, v in table.items()}, open(sys.argv[2], "wb"))
    print(stats.tolist(), {n: len(v) for n, v in table.items()})
