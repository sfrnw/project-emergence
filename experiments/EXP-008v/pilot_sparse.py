"""Exploratory map for EXP-008v on old seeds 0 to 2. Never pooled with a confirmatory run."""
import runpy
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"experiments/EXP-008u"))
import exact_information as x


@lru_cache
def rule():
    return runpy.run_path(str(ROOT/"experiments/EXP-008m/run_exp008m.py"))


def simulate(seed, slots, alpha, eta, steps=120, samples=3500, tag=991):
    m = rule()
    w, p = m["initialize"](seed)
    cap, cache, out = .85/slots, {}, []
    for t in range(steps+1):
        out.append(w)
        if t == steps:
            break
        k = 0.
        if eta:
            a = m["select"](w, p, "L")
            key = np.packbits(a).tobytes()
            if key not in cache:
                cache[key] = m["curvature"](a)
            k = cache[key]
        mi = x.information_matrix(w, p, samples, int(np.random.SeedSequence([tag, seed, t]).generate_state(1)[0]))[0]
        d = (mi+1e-6)**alpha*np.exp(-eta*k)*(p > 0)
        prop = .85*d/d.sum(1, keepdims=True)
        w = .65*w+.35*np.minimum(cap, np.minimum(prop, prop.T))
    return np.array(out), p, cap


def job(args):
    seed, slots, alpha, eta = args
    w, p, cap = simulate(seed, slots, alpha, eta)
    s = w[[80, 90, 100, 110, 120]] >= cap/2
    g = nx.from_numpy_array(s[-1])
    v = w[-1][np.triu(p, 1) > 0]
    return args, dict(deg=round(2*g.number_of_edges()/64, 2), maxdeg=int(s[-1].sum(1).max()),
                      lcc=max(map(len, nx.connected_components(g))), R=round(s.all(0).sum()/s[-1].sum(), 3),
                      mid=int(((v > .05*cap) & (v < .95*cap)).sum()), tri=sum(nx.triangles(g).values())//3)


if __name__ == "__main__":
    jobs = [(s, K, a, e) for K in (4, 5, 6, 8) for a in (1.5, 1., .75) for e in (1.6, 0.) for s in range(3)]
    with ProcessPoolExecutor(8) as pool:
        for args, r in pool.map(job, jobs):
            print(args, r, flush=True)
