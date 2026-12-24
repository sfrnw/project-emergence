"""Exploratory for Session 39: forbid a third square on any edge. Low seeds only, never pooled."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import tempering as t

f = t.f
HARD = np.array([1., .5, 0., 1e6, 1e6])


def start(n, seed):
    """Random start with every third square removed by a quench on their number alone."""
    nb = f.start(n, 4, seed)
    f.anneal(nb, np.array([1e3]), 200, seed+1, np.array([0., 0., 0., 1., 2.]), True)
    return nb


def job(a):
    n, sweeps, seed, name = a
    T = time.time()
    nb = start(n, seed)
    level = HARD if name == "hard" else t.LEVEL
    f.anneal(nb, np.exp(np.linspace(-.5, 3.2, 30)), sweeps, seed+5, level, True)
    b, dist = f.balls(nb)
    sq = f.tables(nb)[1]
    s = np.bincount([sq[u, v] for u in range(n//2) for v in nb[u]], minlength=5)/(2*n)
    flat = np.mean([all(sq[u, v] == 2 for v in nb[u]) for u in range(n)])
    return a, f"A {t.LEVEL@s*2*n:.1f} s {np.round(s, 2).tolist()} flat {flat:.2f} dist {dist.sum()/n/(n-1):.2f} B4 {b[4]:.1f} B8 {b[min(8, len(b)-1)]:.1f} {t.surface(nb)} {time.time()-T:.0f}s"


if __name__ == "__main__":
    jobs = [(100, 4000, 0, "hard"), (100, 4000, 1, "hard"), (400, 1000, 0, "hard"), (400, 1000, 1, "hard")]
    with ProcessPoolExecutor(2) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
