"""Exploratory: ratio of projective planes and spheres to flat surfaces in tempering. Low seeds only."""
import collections
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"EXP-018"))
import topology as top
from emergence.compute import full_speed

t = top.m.t
RULE = np.array([1., .5, 0., 1., 2.])
NAMES = {(0,): "flat", (1,): "projective", (2,): "sphere", (1, 1): "two_projective"}


def sort_state(nb):
    """Name of an even state made of closed surfaces only, or 'other'."""
    pieces, rest, _ = top.pieces(nb)
    return NAMES.get(tuple(sorted(x[1] for x in pieces)), "other") if rest == 0 else "other"


def ladder(a):
    n, seed, rounds, betas = a
    t.LEVEL = RULE
    seen = collections.Counter()

    def record(r, k, nb, e):
        if e < 4.1 and r >= rounds//10:
            seen[k, sort_state(nb), round(e, 1)] += 1
    _, trace, rate, trips = t.temper(n, seed, np.asarray(betas), rounds, 10, True, 850, record)
    return n, seed, dict(seen), int(trips.sum())


if __name__ == "__main__":
    betas = np.exp(np.linspace(np.log(.8), np.log(4.), 10)).tolist()
    T = time.time()
    with ProcessPoolExecutor(9, initializer=full_speed) as pool:
        runs = list(pool.map(ladder, [(n, s, 20000, betas) for n in (32, 34, 36) for s in range(3)]))
    for n in (32, 34, 36):
        for k in range(5, 10):
            c = collections.Counter()
            for m, _, seen, _ in runs:
                if m == n:
                    for (kk, name, e), v in seen.items():
                        if kk == k:
                            c[name] += v
            if c["flat"]:
                b = betas[k]
                print(n, round(b, 2), dict(c), "Omega2/0", round(c["projective"]/c["flat"]*np.exp(2*b), 1), "Omega4/0", round(c["sphere"]/c["flat"]*np.exp(4*b), 0), "2P/0", round(c["two_projective"]/c["flat"]*np.exp(4*b), 0))
        print(n, "trips", [r[3] for r in runs if r[0] == n])
    print(round(time.time()-T), "s")
