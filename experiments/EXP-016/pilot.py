"""Exploratory: a hard limit of two squares per edge, scored by the largest flat block. Low seeds only."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
import patch as p
from emergence.compute import full_speed

t, f = p.t, p.t.f
HARD = np.array([1., .5, 0., 1e6, 1e6])


def job(a):
    n, sweeps, seed, name = a
    T = time.time()
    nb = f.start(n, 4, seed)
    if name == "hard":
        # Remove third squares first by a quench on their number alone.
        f.anneal(nb, np.array([1e3]), 200, seed+1, np.array([0., 0., 0., 1., 2.]), True)
    f.anneal(nb, np.exp(np.linspace(-.5, 3.2, 30)), sweeps, seed+5, HARD if name == "hard" else t.LEVEL, True)
    b, dist = f.balls(nb)
    sq = f.tables(nb)[1]
    s = np.bincount([sq[u, v] for u in range(n//2) for v in nb[u]], minlength=5)/(2*n)
    size, flat = p.score(nb)
    return a, f"L {size} flat {flat:.2f} A {t.LEVEL@s*2*n:.1f} s {np.round(s, 3).tolist()} dist {dist.sum()/n/(n-1):.2f} B4 {b[4]:.1f} B8 {b[min(8, len(b)-1)]:.1f} {t.surface(nb)} {time.time()-T:.0f}s"


if __name__ == "__main__":
    jobs = [(100, 1000, k, h) for k in (0, 1, 2) for h in ("hard",)]+[(196, 1000, 0, "hard"), (196, 1000, 1, "hard"), (400, 1000, 0, "hard"), (400, 1000, 1, "hard"), (400, 4000, 0, "hard"), (196, 4000, 0, "hard")]
    with ProcessPoolExecutor(4, initializer=full_speed) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
