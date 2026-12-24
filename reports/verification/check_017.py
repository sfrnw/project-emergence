"""EXP-017 audit. Surfaces are rebuilt from their squares and measured with homology modulo two."""
import csv
import json
from collections import Counter, deque
from pathlib import Path

import networkx as nx
import numpy as np

from check_011 import check, independent, short_cycles
from emergence.compute import full_speed

DATA = Path(__file__).resolve().parents[2]/"results/EXP-017"
COST = {"two-square": (1, .5, 0, 1), "curvature": (1, .5, 0, 0)}


def cohomology(edges, faces, n):
    """Basis of edge functions modulo two that vanish around every face, modulo vertex coboundaries."""
    col = {e: i for i, e in enumerate(edges)}
    rows = [sum(1 << col[e] for e in f) for f in faces]
    pivots = {}
    for r in rows:
        while r:
            top = r.bit_length()-1
            if top not in pivots:
                pivots[top] = r
                break
            r ^= pivots[top]
    free, solutions = [i for i in range(len(edges)) if i not in pivots], []
    for f in free:
        x = 1 << f
        for top in sorted(pivots):
            if bin(pivots[top] & x & ~(1 << top)).count("1") % 2:
                x |= 1 << top
        solutions.append(x)
    span = {}

    def reduce(r):
        while r:
            top = r.bit_length()-1
            if top not in span:
                return r
            r ^= span[top]
        return 0
    for v in range(n):
        r = reduce(sum(1 << i for e, i in col.items() if v in e))
        if r:
            span[r.bit_length()-1] = r
    basis = []
    for x in solutions:
        r = reduce(x)
        if r:
            span[r.bit_length()-1] = r
            basis.append(x)
    return basis, col


def width(g, basis, col):
    """Shortest closed walk with a nonzero class."""
    label = {}
    for e, i in col.items():
        a, b = tuple(e)
        label[a, b] = label[b, a] = sum(((x >> i) & 1) << k for k, x in enumerate(basis))
    best = len(g)
    for s in g:
        dist, todo = {(s, 0): 0}, deque([(s, 0)])
        while todo:
            v, c = todo.popleft()
            if dist[v, c]+1 > best:
                break
            for w in g[v]:
                q = w, c ^ label[v, w]
                if q not in dist:
                    dist[q] = dist[v, c]+1
                    todo.append(q)
                    if w == s and q[1]:
                        best = min(best, dist[q])
    return best


def orientable(faces, use):
    """Orient squares so that neighbors run through their common edge in opposite directions."""
    ring = []
    for f in faces:
        h = nx.Graph([tuple(e) for e in f])
        path = [next(iter(h))]
        while len(path) < 4:
            path.append(next(w for w in h[path[-1]] if w not in path[-2:]))
        ring.append(path)
    turn, todo = {0: 1}, [0]

    def direction(i, e):
        a, b = tuple(sorted(e))
        k = ring[i].index(a)
        return 1 if ring[i][(k+1) % 4] == b else -1
    while todo:
        i = todo.pop()
        for e in faces[i]:
            for j in use[e]:
                if j == i:
                    continue
                want = -turn[i]*direction(i, e)*direction(j, e)
                if j not in turn:
                    turn[j] = want
                    todo.append(j)
                elif turn[j] != want:
                    return False
    return True


def examine(nb, rule):
    g = nx.Graph((u, int(v)) for u, r in enumerate(nb) for v in r)
    check(len(g) == len(nb) and set(dict(g.degree()).values()) == {4} and nx.is_connected(g) and nx.is_bipartite(g), "graph")
    faces = list(short_cycles(g))
    check(all(len(c) == 4 for c in faces) and independent(faces), "short cycles")
    use = {frozenset(e): [] for e in g.edges}
    for i, c in enumerate(faces):
        for e in c:
            use[e].append(i)
    count = Counter(len(v) for v in use.values())
    energy = sum(COST[rule][k]*m for k, m in count.items())
    if energy:
        return energy, None, 0
    if count[3]:
        return energy, "chain", 0
    check(len(faces) == len(g), "Euler characteristic")
    basis, col = cohomology(list(use), faces, len(g))
    check(len(basis) == 2, "First homology of a torus or Klein bottle modulo two")
    return energy, "torus" if orientable(faces, use) else "klein", width(g, basis, col)


def run():
    rows = list(csv.DictReader((DATA/"decisions.csv").open()))
    summary = json.loads((DATA/"summary.json").read_text())
    check(len(rows) == 108, "coverage")
    checked, table = 0, Counter()
    with np.load(DATA/"paths.npz") as z:
        for r in rows:
            key = f"{r['rule']}_{r['n']}_{r['seed']}"
            graphs, when = z[key].astype(int), z["when_"+key]
            check((np.diff(when[:, 1]) < 0).all() and (np.diff(when[:, 0]) > 0).all(), (key, "path"))
            for nb, (_, e) in list(zip(graphs, when))[-3:]:
                energy, family, w = examine(nb, r["rule"])
                check(energy == e, (key, energy, e))
                checked += 1
            check((r["reached"] == "True") == (energy == 0) and float(r["lowest"]) == energy, key)
            if energy == 0:
                check((family, w) == (r["family"], int(r["width"])), (key, family, w, r["family"], r["width"]))
                check(int(when[-1, 0]) == int(r["sweeps"]), key)
            table[r["rule"], int(r["n"]), family or "none", w] += 1
    count = lambda rule, n, fam=None, least=0: sum(v for (a, b, c, w), v in table.items() if a == rule and b == n and w >= least
                                                   and (c in fam if fam else c != "none"))
    surf = ("torus", "klein")
    two = "two-square"
    total = sum(count(two, n) for n in (36, 48, 64, 80))
    verdict = dict(H064a=count(two, 36) >= 22 and count(two, 48) >= 18 and total == sum(count(two, n, surf) for n in (36, 48, 64, 80)),
                   H064b=count(two, 64) >= 10, H064d=count(two, 64) > 0 and count(two, 64, surf, 8) >= .7*count(two, 64),
                   H064e=count("curvature", 48) > 0 and count("curvature", 48, ("chain",)) >= .25*count("curvature", 48))
    med = {}
    for n in (48, 64):
        x = sorted(float(r["sweeps"]) if r["reached"] == "True" else np.inf for r in rows if r["rule"] == two and int(r["n"]) == n)
        med[n] = (x[11]+x[12])/2
    verdict["H064c"] = bool(np.isfinite(med[48]) and med[64] >= 3*med[48])
    for h, v in verdict.items():
        check(bool(v) == summary[h]["passed"], h)
    return dict(graphs_rebuilt=checked, table={" ".join(map(str, k)): v for k, v in sorted(table.items())},
                median={str(k): v if np.isfinite(v) else None for k, v in med.items()}, **{h: bool(v) for h, v in sorted(verdict.items())})


if __name__ == "__main__":
    full_speed()
    print(json.dumps(run(), indent=2, default=float))
