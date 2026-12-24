"""Exploratory: larger sheets and degree six. Low seeds only, never pooled."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import fast_gas as f


def job(a):
    d, n, sweeps, seed = a
    t = time.time()
    nb = f.start(n, d, seed)
    base, _ = f.balls(nb)
    f.anneal(nb, np.exp(np.linspace(-.5, 3.2, 30)), sweeps, seed+5, f.curvature_level(d), True)
    b, dist = f.balls(nb)
    sq = f.tables(nb)[1]
    s = np.bincount(np.array([sq[u, v] for u in range(n//2) for v in nb[u]]), minlength=d+1)/(n*d/2)
    m = min(9, len(b), len(base))
    return a, (f"E/N {f.curvature_level(d)[[*range(d+1)]] @ s*d/2:.3f} s {np.round(s, 2).tolist()} dist {dist.sum()/n/(n-1):.2f} diam {int(dist.max())} "
               f"balls {np.round(b[1:9], 1).tolist()} | off {np.round(base[1:6], 1).tolist()} {time.time()-t:.0f}s")


if __name__ == "__main__":
    jobs = [(6, 1000, 500, 0), (6, 512, 1000, 0), (6, 512, 1000, 1), (6, 216, 2000, 0), (6, 216, 2000, 1),
            (4, 900, 1000, 0), (4, 900, 1000, 1), (4, 400, 2000, 0), (4, 400, 2000, 1), (4, 196, 4000, 0), (4, 196, 4000, 1), (4, 100, 4000, 0)]
    with ProcessPoolExecutor(5) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
