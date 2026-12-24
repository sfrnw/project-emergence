"""Exploratory: curvature strength between the clique and the random-graph regimes. Old tags only."""
import sys
from concurrent.futures import ProcessPoolExecutor

import networkx as nx
import numpy as np

import engine as g


def job(a):
    n, slots, eta, seed = a
    w, p = g.complete_start(n, seed, 1001)
    hist, edges, cap = g.run(w, p, slots, 1.5, eta, "linear", "live", keep_every=10,
                             stream=lambda t: int(np.random.SeedSequence([1002, n, seed, t]).generate_state(1)[0]))
    s = hist[8:13] >= cap/2
    big = g.largest(g.dense(s[-1], edges, n))
    path, ref = nx.average_shortest_path_length(big), np.nan
    if len(big) > slots+2:
        ref = np.mean([nx.average_shortest_path_length(g.rewired(big, i, 5)) for i in range(3)])
    return a, f"deg {2*s[-1].sum()/n:.2f} C {len(big)/n:.2f} R {s.all(0).sum()/s[-1].sum():.2f} clus {nx.average_clustering(big):.2f} path {path:.2f} ratio {path/ref:.2f}"


if __name__ == "__main__":
    n = int(sys.argv[1])
    jobs = [(n, K, e, s) for K in (6, 12) for e in (.05, .1, .2, .3, .45, .6) for s in range(2)]
    with ProcessPoolExecutor(6) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
