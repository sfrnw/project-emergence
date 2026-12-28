"""EXP-019 follow-up, written after the results. Can edge switches leave and enter every flat surface?

For each class of flat surfaces: number of allowed switches, and the energies they lead to. A class
without allowed switches is never entered by the sampler, although the exact count includes it.
"""
import collections
import json
import sys
from fractions import Fraction
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"experiments/EXP-015"))
import exact_shapes as shapes

LEVEL = (1., .5, 0., 1., 2.)


def lattice_width(a, b, s):
    return min(abs(i*a+j*s)+abs(j*b) for i in range(-60, 61) for j in range(0, a//b+2) if (i, j) != (0, 0))


def classes(n):
    """[(name, graph, weight)] with one graph per class. Weight is the sum of 1/|Aut| from the lattice count."""
    found = []
    for a in range(2, n+1, 2):
        if n % a:
            continue
        b = n//a
        for s in range(a):
            if (s+b) % 2 or lattice_width(a, b, s) < 6:
                continue
            g = nx.Graph((u, int(v)) for u, r in enumerate(shapes.build("torus", a, b, s)) for v in r)
            for item in found:
                if nx.is_isomorphic(g, item[1]):
                    item[2] += Fraction(1, 8*n)
                    break
            else:
                found.append([f"torus {a}x{b} shift {s}, loop {lattice_width(a, b, s)}", g, Fraction(1, 8*n)])
    for kind, a, b, loop, order in shapes.klein(n):
        g = nx.Graph((u, int(v)) for u, r in enumerate(shapes.build(kind, a, b)) for v in r)
        found.append([f"klein {kind} {a}x{b}, loop {loop}", g, Fraction(1, order)])
    return found


def energy(g):
    total = 0
    for u, v in g.edges:
        total += LEVEL[sum(len(set(g[u]) & set(g[w]))-1 for w in g[v] if w != u)]
    return total


def exits(g):
    """Allowed switches out of g, by energy of the graph they lead to."""
    side = nx.bipartite.color(g)
    black = [v for v in g if side[v] == 0]
    out = collections.Counter()
    for u in black:
        for x in black:
            if x == u:
                continue
            for v in list(g[u]):
                for y in list(g[x]):
                    if v == y or g.has_edge(u, y) or g.has_edge(x, v):
                        continue
                    h = g.copy()
                    h.remove_edges_from([(u, v), (x, y)])
                    h.add_edges_from([(u, y), (x, v)])
                    near = {q: set(h[q]) for q in h}
                    if any(len(near[p] & near[w]) > 2 for p in (u, x) for q in near[p] for w in near[q] if w != p) or \
                       any(len(near[p] & near[w]) > 2 for p in (v, y) for q in near[p] for w in near[q] if w != p) or not nx.is_connected(h):
                        continue
                    out[energy(h)] += 1
    return dict(sorted(out.items()))


def main():
    report = {}
    for n in range(24, 41, 2):
        rows, total = [], Fraction(0)
        for name, g, w in classes(n):
            out = exits(g)
            total += w
            rows.append(dict(surface=name, weight=str(w), exits=sum(out.values()), lowest=min(out, default=None), by_energy=out))
        want = shapes.weights(n, [])
        assert total == want["torus"]+want["klein"], n
        stuck = sum((Fraction(r["weight"]) for r in rows if r["exits"] == 0), Fraction(0))
        report[n] = dict(flat=str(total), frozen=str(stuck), correction=float(total/(total-stuck)) if total != stuck else None, classes=rows)
        print(n, total, "frozen", stuck, report[n]["correction"], [(r["surface"], r["weight"], r["exits"], r["lowest"]) for r in rows], flush=True)
    Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
