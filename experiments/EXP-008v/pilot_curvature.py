"""Exploratory. Curvature on live couplings instead of the top-six graph. Old seeds only."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import engine as g


def job(a):
    kind, seed, slots, alpha, eta, pot, graph = a
    n = 64
    w, p = (g.sparse_start if kind == "sparse" else g.complete_start)(n, seed, 994)
    W, edges, cap = g.run(w, p, slots, alpha, eta, pot, graph,
                          stream=lambda t: int(np.random.SeedSequence([995, n, seed, t]).generate_state(1)[0]))
    s = W[[80, 90, 100, 110, 120]] >= cap/2
    a_ = g.dense(s[-1], edges, n)
    big = g.largest(a_)
    k = g.base()["curvature"](a_)[edges][s[-1]]
    out = dict(deg=round(2*s[-1].sum()/n, 2), lcc=len(big), R=round(s.all(0).sum()/max(1, s[-1].sum()), 2),
               kmean=round(k.mean(), 2), flat=round((abs(k) <= .15).mean(), 2), sd=round(k.std(), 2))
    if len(big) > 5:
        r = g.shape(big)
        ref = [g.shape(g.rewired(big, i)) for i in range(5)]
        out.update({key: (round(r[key], 1), round(np.mean([v[key] for v in ref]), 1)) for key in r})
    return a, out


if __name__ == "__main__":
    jobs = [(kind, s, K, al, eta, pot, "live") for kind in ("sparse", "complete") for K in (5, 8)
            for al in (1.5, 1.) for eta, pot in ((.8, "linear"), (1.6, "linear"), (3., "square"), (10., "square")) for s in range(2)]
    with ProcessPoolExecutor(8) as pool:
        for a, r in pool.map(job, jobs):
            print(*a, r, flush=True)
