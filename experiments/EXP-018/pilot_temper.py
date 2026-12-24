"""Exploratory: tempering under the energy derived from bits. Low seeds only."""
import collections
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import exact_bits as b
from emergence.compute import full_speed

t = b.t


def job(a):
    n, r, low, high, k, rounds, seed = a
    T = time.time()
    t.LEVEL = np.array([1., .5+r, 0., r-.5, 2.])
    seen, first = collections.Counter(), [None]

    def record(i, j, nb, en):
        if en < 1e-9:
            seen[t.surface(nb)] += 1
            if first[0] is None:
                first[0] = i
    _, tr, acc, trips = t.temper(n, seed, np.exp(np.linspace(np.log(low), np.log(high), k)), rounds, 10, True, 848, record)
    return a, f"E {np.round(tr[rounds//3:].mean(0), 1).tolist()} acc {acc.min():.2f} trips {trips.sum()} first {first[0]} {dict(seen)} {time.time()-T:.0f}s"


if __name__ == "__main__":
    jobs = [(36, 1., .7, 5., 12, 20000, 0), (36, .75, .8, 5., 12, 20000, 0), (48, 1., .7, 5., 14, 20000, 0), (48, .75, .8, 5., 14, 20000, 0), (48, .6, .8, 5., 14, 20000, 0), (64, .75, .8, 5., 16, 15000, 0)]
    with ProcessPoolExecutor(6, initializer=full_speed) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
