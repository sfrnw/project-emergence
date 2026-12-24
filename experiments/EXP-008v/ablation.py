"""Exploratory follow-up to EXP-008v, run after its results were known. Is measured information needed?

Replace each pair's information by its isolated-pair value MI(tanh w_ij). This removes every indirect
path and all sampling noise. The rest of the rule, starts and seeds match arms A and E.
"""
import json
from concurrent.futures import ProcessPoolExecutor

import networkx as nx
import numpy as np

import engine as g


def simulate(n, seed, slots, eta, steps=120):
    w, p = g.complete_start(n, seed, 833)
    base, cap, cache, hist = g.base(), g.BUDGET/slots, {}, []
    for t in range(steps+1):
        hist.append(w)
        if t == steps:
            return np.array(hist), cap
        k = 0.
        if eta:
            live = base["select"](w, p, "L") & (w >= .05*cap)
            key = np.packbits(live).tobytes()
            if key not in cache:
                cache[key] = base["curvature"](live) if live.any() else np.zeros_like(w)
            k = cache[key]
        d = (g.x.information(np.tanh(w))+g.FLOOR)**1.5*np.exp(-eta*k)
        np.fill_diagonal(d, 0)
        prop = g.BUDGET*d/d.sum(1, keepdims=True)
        w = (1-g.MIX)*w+g.MIX*np.minimum(cap, np.minimum(prop, prop.T))


def job(a):
    arm, seed = a
    hist, cap = simulate(64, seed, 16, 1.6 if arm == "A" else 0.)
    s = hist[[80, 90, 100, 110, 120]] >= cap/2
    with np.load(g.ROOT/f"results/EXP-008v/{arm}_{seed}.npz") as z:
        full = g.dense(z["W"][-1] >= cap/2, np.triu_indices(64, 1), 64)
    big = g.largest(s[-1])
    return dict(arm=arm, seed=seed, degree=float(s[-1].sum()/64), C=len(big)/64,
                R=float(s.all(0).sum()/max(1, s[-1].sum())), clustering=nx.average_clustering(big),
                triangles=sum(nx.triangles(big).values())//3,
                overlap_with_measured=float((s[-1] & full).sum()/(s[-1] | full).sum()))


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as pool:
        rows = list(pool.map(job, [(a, s) for a in "AE" for s in range(12)]))
    (g.ROOT/"reports/verification/ablation_008v.json").write_text(json.dumps(rows, indent=1))
    for a in "AE":
        r = [x for x in rows if x["arm"] == a]
        print(a, {k: [round(float(f([x[k] for x in r])), 3) for f in (min, np.median, max)] for k in r[0] if k not in ("arm", "seed")})
