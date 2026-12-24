"""Exploratory: time to a perfect surface at fixed temperature. Low seeds only, never pooled."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import pilot_hold as h
from emergence.compute import full_speed

t, f, p = h.t, h.f, h.p


def job(a):
    n, beta, limit, seed = a
    T = time.time()
    nb = f.start(n, 4, seed)
    f.anneal(nb, np.array([1.]), 200, seed+1, h.LEVEL, True)
    done, low = 0, 1e9
    while done < limit:
        e = f.anneal(nb, np.array([beta]), 500, seed*10**6+done//500, h.LEVEL, True)[0, 0]
        done += 500
        low = min(low, e)
        if e < 1e-9:
            return a, f"PERFECT after {done} {t.surface(nb)} L {p.score(nb)[0]} {time.time()-T:.0f}s"
    return a, f"none, lowest {low} last {e} {time.time()-T:.0f}s"


if __name__ == "__main__":
    jobs = [(48, b, 10**6, s) for b in (2.6, 3.2) for s in (0, 1, 2)]+[(64, b, 10**6, s) for b in (2.6, 2.9, 3.2, 3.6) for s in (0, 1, 2)]
    with ProcessPoolExecutor(8, initializer=full_speed) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
