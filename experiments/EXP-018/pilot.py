"""Exploratory: hold graphs at one temperature under the energy derived from bits. Low seeds only."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import exact_bits as b
from emergence.compute import full_speed

t, f = b.t, b.f


def job(a):
    n, r, beta, limit, seed = a
    level = np.array([1., .5+r, 0., r-.5, 2.])
    T = time.time()
    nb = f.start(n, 4, seed)
    f.anneal(nb, np.ones(1), 200, seed+1, level, True)
    done = 0
    while done < limit:
        en = f.anneal(nb, np.array([beta]), 500, seed*10**6+done//500, level, True)[0, 0]
        done += 500
        if r > .5 and en < 1e-9:
            break
    s = b.squares(nb)[2]
    return a, f"{done} E {en:.1f} {t.surface(nb)} s {np.bincount(s, minlength=4).tolist()} {time.time()-T:.0f}s"


if __name__ == "__main__":
    jobs = [(48, r, beta, 1000000, s) for r, beta in ((1., 1.4), (1., 1.7), (1., 2.), (1., 2.3), (.6, 2.2), (.6, 2.6), (.6, 3.), (.75, 2.), (.75, 2.4)) for s in (0, 1)]
    with ProcessPoolExecutor(10, initializer=full_speed) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
