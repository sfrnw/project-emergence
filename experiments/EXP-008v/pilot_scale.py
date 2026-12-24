"""Exploratory sizes and caps with curvature on live links. Old tags only. Never pooled."""
import sys
from concurrent.futures import ProcessPoolExecutor

import networkx as nx
import numpy as np

import engine as g
import obstruction as o


def job(a):
    kind, n, seed, slots, alpha, eta = a
    w, p = (g.sparse_start if kind == "sparse" else g.complete_start)(n, seed, 996)
    W, edges, cap = g.run(w, p, slots, alpha, eta, "linear", "live", keep_every=10,
                          stream=lambda t: int(np.random.SeedSequence([997, n, seed, t]).generate_state(1)[0]))
    s = W[8:13] >= cap/2
    big = g.largest(g.dense(s[-1], edges, n))
    r = o.summary(big)
    ref = [o.summary(g.rewired(big, i)) for i in range(4)]
    return a, f"deg {2*s[-1].sum()/n:.2f} lcc {len(big)/n:.2f} R {s.all(0).sum()/s[-1].sum():.2f} core {r['core']/n:.2f} idx {r['index']:.3f} null {np.mean([v['index'] for v in ref]):.3f} dist {r['distance']:.2f}/{np.mean([v['distance'] for v in ref]):.2f}"


if __name__ == "__main__":
    jobs = [("sparse", n, s, K, 1.5, e) for n in (64, 256) for K in (8, 10) for e in (.8, 1.6) for s in range(2)]
    jobs += [("complete", n, s, K, 1.5, e) for n in (64, 128) for K in (8, 12, 16) for e in (.8, 1.6) for s in range(2)]
    jobs.sort(key=lambda j: -j[1]*(3 if j[0] == "complete" else 1))
    with ProcessPoolExecutor(8) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
