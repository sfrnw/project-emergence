"""Exploratory: hold random graphs at one temperature near melting, then quench. Low seeds only."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"src"), str(ROOT/"experiments/EXP-016")]
import patch as p
from emergence.compute import full_speed

t, f = p.t, p.t.f
LEVEL = np.array([1., .5, 0., 1., 2.])


def job(a):
    n, beta, sweeps, seed = a
    T = time.time()
    nb = f.start(n, 4, seed)
    f.anneal(nb, np.array([1.]), 500, seed+1, LEVEL, True)
    trace, best = [], None
    for k in range(20):
        e = f.anneal(nb, np.array([beta]), sweeps//20, seed*1000+k, LEVEL, True)[0, 0]
        trace.append(round(float(e)))
    cold = nb.copy()
    e = f.anneal(cold, np.array([4., 8., 20.]), 300, seed+7, LEVEL, True)[-1, 0]
    return a, f"trace {trace} quenched {e:.1f} L {p.score(cold)} {t.surface(cold)} {time.time()-T:.0f}s"


if __name__ == "__main__":
    jobs = [(n, b, s, k) for n, s in ((64, 1500000), (100, 1000000)) for b in (2.6, 2.9, 3.2) for k in (0,)]
    with ProcessPoolExecutor(6, initializer=full_speed) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
