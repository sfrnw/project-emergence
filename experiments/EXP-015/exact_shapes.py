"""Exact list and weights of connected zero-action graphs on N vertices.

With all labelled graphs equally likely at zero action, a class has weight 1/|Aut|. Three families:
flat tori, flat Klein bottles, and chains (graphs with an edge in three squares). The first two follow
from counting discrete groups. The third comes from exhaustive search and is periodic in N.
"""
import collections
import sys
from fractions import Fraction
from pathlib import Path

import networkx as nx
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import closure_search as c


def tori(n, short=6):
    """{systole: number of sublattices}. Lattices of index n in Z^2 inside x+y even, shortest step length >= short."""
    out = collections.Counter()
    for a in range(1, n+1):
        if n % a:
            continue
        b = n//a
        if a % 2:
            continue
        for s in range(a):
            if (s+b) % 2:
                continue
            # Basis (a, 0), (s, b). Search rows j*b with the best multiple of a.
            best = a
            for j in range(1, a//b+2):
                r = (j*s) % a
                best = min(best, j*b+min(r, a-r))
                if j*b >= best:
                    break
            if best >= short:
                out[best] += 1
    return out


def klein(n, short=6):
    """[(systole, order of the symmetry group)] for one graph per class."""
    out = []
    for a in range(1, n+1):
        if n % a == 0:
            b = n//a
            glide = a if a % 2 == 0 else a+1
            if b % 2 == 0 and min(b, glide) >= short:
                out.append(("straight", a, b, min(b, glide), 8*a))
            if a % 2 == 0 and min(a, 2*b) >= short:
                out.append(("diagonal", a, b, min(a, 2*b), 4*a))
    return out


def build(kind, *p):
    """Neighbor table of a torus (a, b, s) or a Klein bottle (a, b) from its deck group."""
    if kind == "torus":
        a, b, s = p
        size, rep = a*b, lambda x, y: ((x-s*(y//b)) % a, y % b)
    elif kind == "straight":
        a, b = p
        shift = a % 2

        def rep(x, y):
            q = x//a
            return x-q*a, (y if q % 2 == 0 else shift-y) % b
        size = a*b
    else:
        m, t = p

        def rep(x, y):
            # Glide (x, y) -> (y+m/2, x+m/2) and translation (t, -t).
            h = m//2
            best = None
            for g in range(2):
                u, w = (x, y) if g == 0 else (y+h, x+h)
                k = (u+w)//(2*m)
                u, w = u-k*m, w-k*m
                j = u//t
                u, w = u-j*t, w+j*t
                best = min(best, (u, w)) if best else (u, w)
            return best
        size = m*t
    todo, g = [rep(0, 0)], nx.Graph()
    seen = {todo[0]}
    for x, y in todo:
        for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            r = rep(*q)
            g.add_edge((x, y), r)
            if r not in seen:
                seen.add(r)
                todo.append(r)
    if len(g) != size:
        raise ValueError((kind, p, len(g)))
    side = nx.bipartite.color(g)
    order = {v: i for i, v in enumerate(sorted(g, key=lambda v: (side[v], v)))}
    g = nx.relabel_nodes(g, order)
    return np.array([sorted(g[v]) for v in range(size)])


def symmetries(g):
    return sum(1 for _ in nx.isomorphism.GraphMatcher(g, g).isomorphisms_iter())


def chains(limit):
    """{N: [(neighbor table, |Aut|)]} for every graph with an edge in three squares and at most `limit` vertices."""
    pairs = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4)]
    root = [(0, a) for a in range(1, 5)]+[(a, 5+i) for i, p in enumerate(pairs) for a in p]
    stats, tables = c.search(limit, root, 10)
    if stats[1] > len(tables):
        raise ValueError("Raise the storage limit")
    reps = collections.defaultdict(list)
    for nb in tables:
        g = nx.Graph((u, int(v)) for u, row in enumerate(nb) for v in row)
        key = len(nb), tuple(np.round(np.sort(np.linalg.eigvalsh(nx.to_numpy_array(g, nodelist=range(len(nb))))), 4))
        if not any(nx.is_isomorphic(g, h) for h, _ in reps[key]):
            reps[key].append((g, nb))
    out = collections.defaultdict(list)
    for (n, _), items in reps.items():
        out[n] += [(nb, symmetries(g)) for g, nb in items]
    return dict(sorted(out.items())), stats


def weights(n, chain):
    t = tori(n)
    return dict(torus=Fraction(sum(t.values()), 8*n), klein=sum((Fraction(1, k[4]) for k in klein(n)), Fraction(0)),
                chain=sum((Fraction(1, a) for _, a in chain), Fraction(0)))


if __name__ == "__main__":
    limit = int(sys.argv[1])
    ch, stats = chains(limit)
    print("nodes", int(stats[0]), "stopped at limit", int(stats[2]))
    for n in range(14, limit+1, 2):
        w = weights(n, ch.get(n, []))
        total = sum(w.values()) or 1
        print(n, "chains", sorted(a for _, a in ch.get(n, [])), {k: str(v) for k, v in w.items()},
              {k: round(float(v/total), 3) for k, v in w.items()}, flush=True)
