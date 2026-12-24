"""Exploratory: square-counting action, low seeds only, never pooled."""
import collections
import sys
from concurrent.futures import ProcessPoolExecutor

import networkx as nx
import numpy as np

import square_gas as q


def job(a):
    n, connected, sweeps, seed = a
    nb, side = q.start(n, 4, seed, True, True, connected)
    q.anneal(nb, np.exp(np.linspace(-.5, 3.2, 30)), sweeps, seed+5, side, True, connected)
    g = q.graph(nb)
    s = collections.Counter(round(2-2*q.edge_energy(nb, u, v)) for u, v in g.edges)
    parts = [g.subgraph(k) for k in nx.connected_components(g)]
    big = max(parts, key=len)
    return a, f"Q/N {sum(k*v for k, v in s.items())/4/n:.3f} edges {dict(sorted(s.items()))} parts {sorted(map(len, parts))[::-1]} dist {nx.average_shortest_path_length(big):.2f} diam {nx.diameter(big)}"


if __name__ == "__main__":
    jobs = [(n, k, int(sys.argv[1]), s) for n in (112, 64, 32) for k in (True, False) for s in range(3)]
    with ProcessPoolExecutor(6) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
