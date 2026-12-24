"""Exact weight of a graph after summing out both kinds of bits, for small N."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-015"), str(ROOT/"src")]
import exact_shapes as e
import tempering as t

f = t.f


def edge_list(nb):
    return [(u, int(v)) for u in range(len(nb)) for v in nb[u] if u < v]


def log_ising(nb, tanh_j):
    """ln of the sum over vertex bits of prod(1 + t s s')/2^N, by eliminating one vertex at a time."""
    pair = np.array([[1+tanh_j, 1-tanh_j], [1-tanh_j, 1+tanh_j]])
    factors, left, out = [(list(x), pair) for x in edge_list(nb)], set(range(len(nb))), 0.
    while left:
        v = min(left, key=lambda x: (len({y for names, _ in factors if x in names for y in names}), x))
        mine, factors = [q for q in factors if v in q[0]], [q for q in factors if v not in q[0]]
        names = sorted({y for q in mine for y in q[0]}-{v})
        order = {y: i for i, y in enumerate([v]+names)}
        table = np.einsum(*[x for q in mine for x in (q[1], [order[y] for y in q[0]])], list(range(1, len(names)+1)), optimize="greedy")/2
        top = table.max()
        out += np.log(top)
        factors.append((names, table/top))
        left.remove(v)
    return out+sum(np.log(float(q[1])) for q in factors if not q[0])


def squares(nb):
    """Number of squares and number of edges in an odd number of squares."""
    sq = f.tables(nb)[1]
    s = np.array([sq[x] for x in edge_list(nb)])
    return int(s.sum()//4), int((s % 2).sum()), s


def score(nb, tanh_j, ratio):
    """ln W / beta for M = beta/t^4 vertex-bit copies and c = ratio * beta, up to a constant shared by all graphs."""
    return log_ising(nb, tanh_j)/tanh_j**4-ratio*squares(nb)[1]


def catalog(n, samples=60, seed=0):
    """All zero-action graphs on n vertices from the exact lists, plus graphs from short anneals of several rules."""
    out = []
    for a in range(2, n+1, 2):
        for s in range(a if n % a == 0 else 0):
            if (s+n//a) % 2:
                continue
            nb = e.build("torus", a, n//a, s)
            if len(nb[0]) == 4 and all(len(set(r)) == 4 for r in nb) and f.tables(nb)[0].max() <= 2 and t.surface(nb):
                out.append(("surface", nb))
    out += [("surface", e.build(k[0], k[1], k[2])) for k in e.klein(n)]
    out += [("chain", nb) for nb, _ in e.chains(n)[0].get(n, [])]
    rng = np.random.default_rng([847, n, seed])
    levels = [np.array([1., .5, 0., 1., 2.]), np.array([1., .5, 0., 0., 0.]), np.array([1., .5, 0., -.5, -1.])]
    for k in range(samples):
        nb = f.start(n, 4, int(rng.integers(2**31)))
        f.anneal(nb, np.array([rng.uniform(0, 4)]), 100, int(rng.integers(2**31)), levels[k % 3], True)
        out.append(("sample", nb))
    return out
