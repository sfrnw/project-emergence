"""Separate check of the surface readings, with sets, exhaustive search and homology in place of the integer program and Euler's formula.

For every measured network
1. each face is a closed walk along links, each link is a side of faces exactly twice, and the corners at each dot form one circle;
2. the numbers of independent closed walks and of closed surfaces, computed by elimination modulo two, are those of a closed surface
   with the stated Euler number;
3. the number of kept squares is the largest possible, by branch and bound within groups of conflicting squares;
4. mean distances and rank correlations are computed again."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys

import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from measure import networks
from read import read


def rank2(rows):
    """Rank modulo two of rows given as Python integers."""
    basis = {}
    for r in rows:
        while r:
            top = r.bit_length()
            if top not in basis:
                basis[top] = r
                break
            r ^= basis[top]
    return len(basis)


def is_surface(g, faces, chi):
    number = {frozenset(e): i for i, e in enumerate(g.edges)}
    uses, corners, boundary = Counter(), defaultdict(list), []
    for f in faces:
        mask = 0
        for i, v in enumerate(f):
            e = number[frozenset((v, f[(i+1) % len(f)]))]
            uses[e] += 1
            mask ^= 1 << e
            corners[v].append((f[i-1], f[(i+1) % len(f)]))
        boundary.append(mask)
    assert set(uses) == set(number.values()) and set(uses.values()) == {2}
    for v in g:
        ring = nx.MultiGraph(corners[v])
        assert set(ring) == set(g[v]) and ring.number_of_edges() == 4 and nx.is_connected(ring) and all(d == 2 for _, d in ring.degree)
    r = rank2(boundary)
    walks = g.number_of_edges()-len(g)+1-r
    assert len(faces)-r == 1 and walks == 2-chi


def most_squares(g):
    """Largest admissible set of squares, solved separately in each group of squares that share a broken rule."""
    cells = set()
    for u, v in combinations(g, 2):
        for a, b in combinations(sorted(set(g[u]) & set(g[v])), 2):
            cells.add(frozenset((frozenset((u, v)), frozenset((a, b)))))
    cells = [tuple(tuple(sorted(d)) for d in c) for c in cells]
    side, angle = defaultdict(set), defaultdict(set)
    for q, ((u, v), (a, b)) in enumerate(cells):
        for x in (u, v):
            for y in (a, b):
                side[frozenset((x, y))].add(q)
            angle[x, a, b].add(q)
        for y in (a, b):
            angle[y, u, v].add(q)
    rules = [(s, 2) for s in side.values() if len(s) > 2]+[(s, 1) for s in angle.values() if len(s) > 1]
    for v in g:
        for t in combinations(sorted(g[v]), 3):
            parts = [angle.get((v, *p), set()) for p in combinations(t, 2)]
            if all(parts):
                rules.append((set.union(*parts), 2))
    clash = nx.Graph()
    clash.add_nodes_from(range(len(cells)))
    for s, _ in rules:
        nx.add_path(clash, sorted(s))
    total = 0
    for group in nx.connected_components(clash):
        local = [(s, b) for s, b in rules if s <= group]
        order, best = sorted(group), 0

        def grow(i, chosen):
            nonlocal best
            if len(chosen)+len(order)-i <= best:
                return
            if i == len(order):
                best = len(chosen)
                return
            more = chosen | {order[i]}
            if all(len(s & more) <= b for s, b in local):
                grow(i+1, more)
            grow(i+1, chosen)
        grow(0, frozenset())
        total += best
    return total


def spearman(x, y):
    def ranks(v):
        v = np.asarray(v)
        return np.array([(np.sum(v < a)+np.sum(v <= a)-1)/2 for a in v])
    return float(np.corrcoef(ranks(x), ranks(y))[0, 1])


if __name__ == "__main__":
    kept = json.loads((HERE/"measured.json").read_text(encoding="utf-8"))
    rows = {(r["study"], r["key"]): r for r in kept["networks"]}
    trips = defaultdict(list)
    for study, _, key, A in networks():
        if (study, key) not in rows:
            continue
        old, g = rows[study, key], nx.from_numpy_array(A.astype(int))
        r = read(A)
        assert -r["chi"] == old["h"][0]
        is_surface(g, [list(c) for c in r["cells"]]+r["walks"], r["chi"])
        assert most_squares(g) == r["kept"]
        assert sum(len(f)-4 for f in r["walks"]) == -4*r["chi"] > 0
        d = nx.average_shortest_path_length(g)
        assert abs(d-old["distance"]) < 1e-9
        trips[study, len(g)].append((old["h"][0], old["bent"], d))
    for (study, n), name in ((("073", 144), "144 dots"), (("074", 100), "100 dots")):
        h, bent, d = zip(*trips[study, n])
        assert abs(spearman(h, d)-kept["trips"][name]["rho"]) < 1e-9 and abs(spearman(bent, d)-kept["trips"][name]["rho_bent"]) < 1e-9
    print("checked", len(rows), "networks")
