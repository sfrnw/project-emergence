"""Exploratory: degree six under the same action. Low seeds only, never pooled."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import networkx as nx
import numpy as np

import run_exp012 as r

c = r.c


def job(a):
    n, sweeps, seed = a
    t = time.time()
    nb, side = c.start(n, 6, seed, True, True, True)
    base = nx.average_shortest_path_length(c.graph(nb))
    c.anneal(nb, np.exp(np.linspace(-.5, 3.2, 30)), sweeps, seed+5, side, True, True)
    g = c.graph(nb)
    s = np.bincount(r.edge_squares(g), minlength=6)/(3*n)
    d = np.asarray(nx.floyd_warshall_numpy(g))
    balls = [round(float((d <= k).sum(1).mean()), 1) for k in range(6)]
    return a, f"A/N {c.total_energy(nb)/n:.3f} squares/edge {np.round(s, 2).tolist()} dist {d.sum()/n/(n-1):.2f} (start {base:.2f}) balls {balls} {time.time()-t:.0f}s"


if __name__ == "__main__":
    jobs = [(int(n), int(sys.argv[1]), s) for n in sys.argv[2].split(",") for s in range(2)]
    with ProcessPoolExecutor(4) as pool:
        for a, out in pool.map(job, jobs):
            print(*a, out, flush=True)
