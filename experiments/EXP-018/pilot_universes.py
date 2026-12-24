"""Exploratory: anneal under the bit-derived energy and list the closed pieces. Low seeds only."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import exact_bits as b
import topology as top
from emergence.compute import full_speed

f = b.f


def job(a):
    n, r, sweeps, seed = a
    T = time.time()
    level = np.array([1., .5+r, 0., r-.5, 2.])
    nb = f.start(n, 4, seed)
    tr = f.anneal(nb, np.exp(np.linspace(np.log(.3), np.log(12), 30)), sweeps, seed+3, level, True)
    good, bad, links = top.pieces(nb)
    s = np.bincount(b.squares(nb)[2], minlength=4)
    return a, f"E {tr[-1, 0]:.1f} s {s.tolist()} pieces {len(good)} sizes {[g[0] for g in good]} chi {sum(g[1] for g in good)} other {bad} {time.time()-T:.0f}s"


if __name__ == "__main__":
    jobs = [(n, r, sw, s) for n, r, sw in ((400, 1., 4000), (400, 1., 1000), (196, 1., 4000), (100, 1., 4000)) for s in (0, 1)]
    with ProcessPoolExecutor(8, initializer=full_speed) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
