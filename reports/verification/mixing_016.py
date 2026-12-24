"""Follow-up to H063b, run after its result. Class frequencies under the two-square rule at N = 24 and 36.

All six registered ladders at N = 36 had a torus share below the exact value. This run resolves every
class with new seeds to tell slow mixing from a bias in the sampler.
"""
import collections
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-016"), str(ROOT/"experiments/EXP-015")]
import patch as p
import sampling as s
from emergence.compute import full_speed

t = p.t


def job(a):
    n, seed, rounds = a
    t.LEVEL = np.array([1., .5, 0., 1., 2.])
    out = collections.Counter()

    def record(r, k, nb, e):
        if e < 1e-9 and r >= rounds//10:
            out[s.fingerprint(nb)] += 1
    trips = t.temper(n, seed, np.exp(np.linspace(np.log(.8), np.log(3.2), 8)), rounds, 10, True, 900, record)[3]
    return n, out, int(trips.sum())


if __name__ == "__main__":
    result = {}
    with ProcessPoolExecutor(6, initializer=full_speed) as pool:
        runs = list(pool.map(job, [(n, k, 30000) for n in (24, 36) for k in range(3)]))
    for n in (24, 36):
        surfaces = [c for c in s.classes(n) if c[0] != "chain"]
        total = sum(1/c[2] for c in surfaces)
        mine = [r for r in runs if r[0] == n]
        rows = [dict(family=c[0], width=c[1], symmetries=c[2], exact=1/c[2]/total,
                     sampled=[r[1].get(c[3], 0)/sum(r[1].values()) for r in mine]) for c in surfaces]
        pooled = sum((r[1] for r in mine), collections.Counter())
        torus = sum(pooled.get(c[3], 0) for c in surfaces if c[0] == "torus")/sum(pooled.values())
        result[str(n)] = dict(classes=rows, round_trips=[r[2] for r in mine], torus_share=torus,
                              exact_torus_share=sum(r["exact"] for r in rows if r["family"] == "torus"))
    print(json.dumps(result, indent=1))
