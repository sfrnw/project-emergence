"""Exploratory: finite cost for a third square instead of a ban. Low seeds only, never pooled."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
import patch as p
from emergence.compute import full_speed

t, f = p.t, p.t.f


def job(a):
    n, sweeps, seed, cost = a
    T = time.time()
    nb = f.start(n, 4, seed)
    level = np.array([1., .5, 0., cost, 2*cost])
    f.anneal(nb, np.exp(np.linspace(-.5, 3.2, 30)), sweeps, seed+5, level, True)
    sq = f.tables(nb)[1]
    s = np.bincount([sq[u, v] for u in range(n//2) for v in nb[u]], minlength=5)/(2*n)
    b, dist = f.balls(nb)
    size, flat = p.score(nb)
    return a, f"L {size} flat {flat:.2f} E {level@s*2*n:.1f} s {np.round(s, 3).tolist()} dist {dist.sum()/n/(n-1):.2f} B8 {b[min(8, len(b)-1)]:.1f} {t.surface(nb)} {time.time()-T:.0f}s"


if __name__ == "__main__":
    jobs = [(n, s, k, c) for n, s in ((100, 4000), (196, 4000), (400, 4000)) for c in (.25, 1.) for k in (0, 1)]
    with ProcessPoolExecutor(6, initializer=full_speed) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
