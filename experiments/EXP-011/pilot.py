"""Exploratory runs on tags below 1000. Never pooled with the confirmatory run."""
import collections
import sys
from concurrent.futures import ProcessPoolExecutor

import networkx as nx
import numpy as np

import curvature_gas as c

ENSEMBLES = {"U": (False, True, False), "Uc": (False, True, True), "G": (False, False, True),
             "B": (True, False, True), "B0": (True, False, False)}


def kind(h):
    n = len(h)//2
    if n >= 4 and set(dict(h.degree()).values()) == {3}:
        for twisted in (False, True):
            if nx.is_isomorphic(h, c.ladder(n, twisted)):
                return ("M" if twisted else "P")+str(n)
    return "tile" if n == 5 and nx.is_isomorphic(h, c.tile()) else f"other{2*n}"


def job(a):
    name, n, seed = a
    bip, tri, conn = ENSEMBLES[name]
    nb, side = c.start(n, 3, seed, bip, tri, conn)
    c.anneal(nb, np.exp(np.linspace(-1, 4, 20)), 3*n//2, seed+77, side, tri, conn)
    g = c.graph(nb)
    parts = collections.Counter(kind(g.subgraph(k).copy()) for k in nx.connected_components(g))
    return name, n, round(c.total_energy(nb), 3), "+".join(f"{v}x{k}" for k, v in sorted(parts.items()))


if __name__ == "__main__":
    jobs = [(e, n, s) for e, n in (("U", 60), ("Uc", 60), ("G", 40), ("G", 42), ("B", 40), ("B", 42), ("B0", 60)) for s in range(8)]
    with ProcessPoolExecutor(6) as pool:
        out = collections.Counter(pool.map(job, jobs))
    for k, v in sorted(out.items()):
        print(k, v)
