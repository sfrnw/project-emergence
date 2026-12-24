"""Exploratory: 4-regular bipartite graphs under the same action. Low seeds only, never pooled."""
import collections
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import networkx as nx
import numpy as np

import curvature_gas as c


def squares(g):
    """Number of squares on each edge."""
    return {(u, v): sum(1 for a in g[u] if a != v for b in g[v] if b != u and b != a and g.has_edge(a, b)) for u, v in g.edges}


def job(a):
    n, connected, sweeps, seed = a
    t = time.time()
    nb, side = c.start(n, 4, seed, True, True, connected)
    c.anneal(nb, np.exp(np.linspace(-.5, 3.2, 30)), sweeps, seed+5, side, True, connected)
    g = c.graph(nb)
    parts = [g.subgraph(k) for k in nx.connected_components(g)]
    hist = collections.Counter(squares(g).values())
    big = max(parts, key=len)
    return a, f"A {c.total_energy(nb):.1f} squares/edge {dict(sorted(hist.items()))} parts {sorted(map(len, parts))[::-1][:6]} dist {nx.average_shortest_path_length(big):.2f} diam {nx.diameter(big)} {time.time()-t:.0f}s"


if __name__ == "__main__":
    jobs = [(n, k, int(sys.argv[1]), s) for n in (100, 64, 36) for k in (True, False) for s in range(3)]
    with ProcessPoolExecutor(6) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
