"""Exploratory: alternate two temperatures. Low seeds only, never pooled."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import pilot_hold as h
from emergence.compute import full_speed

t, f, p = h.t, h.f, h.p


def job(a):
    n, warm, cold, limit, seed = a
    T = time.time()
    nb = f.start(n, 4, seed)
    f.anneal(nb, np.array([1.]), 200, seed+1, h.LEVEL, True)
    done, low = 0, 1e9
    while done < limit:
        beta = warm if (done//5000) % 2 == 0 else cold
        e = f.anneal(nb, np.array([beta]), 500, seed*10**6+done//500, h.LEVEL, True)[0, 0]
        done += 500
        low = min(low, e)
        if e < 1e-9:
            return a, f"PERFECT after {done} {t.surface(nb)} L {p.score(nb)[0]} {time.time()-T:.0f}s"
    return a, f"none, lowest {low} last {e} {time.time()-T:.0f}s"


if __name__ == "__main__":
    jobs = [(100, 2.4, 3.2, 10**6, s) for s in range(4)]+[(64, 2.4, 3.2, 10**6, s) for s in range(8)]+[(64, 2.6, 2.6, 10**6, s) for s in range(3, 8)]
    with ProcessPoolExecutor(10, initializer=full_speed) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
