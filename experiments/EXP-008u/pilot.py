"""Exploratory pilot on the six old EXP-008m starts. Never pooled with the confirmatory run."""
import runpy
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import exact_information as x

ARMS = {"raw350": 350, "raw3500": 3500, "exact3500": 3500, "exact35000": 35000}


def run(job):
    arm, seed, steps = job
    m = runpy.run_path(str(ROOT/"experiments/EXP-008m/run_exp008m.py"))
    w, p = m["initialize"](seed)
    masks, weights = [], []
    cache = {}
    for t in range(steps+1):
        a = m["select"](w, p, "L")
        masks.append(np.packbits(a))
        if t % 10 == 0:
            weights.append(w)
        if t == steps:
            break
        key = masks[-1].tobytes()
        if key not in cache:
            cache[key] = m["curvature"](a)
        s = int(np.random.SeedSequence([990, list(ARMS).index(arm), seed, t]).generate_state(1)[0])
        if arm.startswith("raw"):
            h = m["base"]["_weighted_glauber_numba"](w, 50, ARMS[arm], 2, s)
            mi = m["base"]["compute_pairwise_information_stats"](h)["MI"]
        else:
            mi = x.information_matrix(w, p, ARMS[arm], s)[0]
        w = m["update"](w, p, mi, cache[key])
    masks = np.array([np.unpackbits(b).reshape(64, 64).astype(bool) for b in masks])
    return arm, seed, masks, np.array(weights), cache[key] if key in cache else None


def describe(masks, lo, hi):
    a = masks[lo:hi+1:10]
    common = a.all(0)
    flips = [(masks[t] ^ masks[t-1]).sum()//2 for t in range(lo+1, hi+1)]
    lcc = max(map(len, nx.connected_components(nx.from_numpy_array(common))))/64
    return dict(R=round(common.sum()/a[-1].sum(), 3), C=round(lcc, 3), edges=int(a[-1].sum()//2),
                flips=round(float(np.mean(flips)), 3), changed=int(np.count_nonzero(flips)))


if __name__ == "__main__":
    steps = int(sys.argv[1])
    out = Path(sys.argv[2])
    jobs = [(a, s, steps) for a in ARMS for s in range(6)]
    with ProcessPoolExecutor(12) as pool:
        for arm, seed, masks, weights, k in pool.map(run, jobs):
            np.savez_compressed(out/f"{arm}_{seed}.npz", masks=masks, W=weights)
            vals = [describe(masks, lo, lo+40) for lo in range(80, steps-39, 40)]
            print(arm, seed, vals, "meanS", weights[-1].sum(1).mean().round(4), flush=True)
