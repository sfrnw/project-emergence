"""Exploratory: tempering with a cost of one for each third square. Low seeds only, never pooled."""
import collections
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
import patch as p
from emergence.compute import full_speed

t = p.t


def job(a):
    n, seed, rounds, low, high, k = a
    T = time.time()
    t.LEVEL = np.array([1., .5, 0., 1., 2.])
    seen = collections.Counter()

    def record(r, i, nb, e):
        if e < 1e-9 and r % 4 == 0 and r > rounds//10:
            seen[t.surface(nb)] += 1
    st, tr, acc, trips = t.temper(n, seed, np.exp(np.linspace(np.log(low), np.log(high), k)), rounds, 10, True, 842, record)
    h = tr[rounds//5:].mean(0)
    return a, f"E {np.round(h, 1).tolist()} acc {acc.min():.2f} trips {trips.sum()} zero {sum(seen.values())} {seen.most_common(8)} {time.time()-T:.0f}s"


if __name__ == "__main__":
    jobs = [(36, 0, 8000, .8, 3.2, 8), (48, 0, 8000, .8, 3.2, 10), (64, 0, 8000, 1., 3.5, 12), (100, 0, 5000, 1., 3.5, 16)]
    with ProcessPoolExecutor(4, initializer=full_speed) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
