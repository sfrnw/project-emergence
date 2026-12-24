"""Exploratory all-to-all starts for EXP-008v. Old seeds only. Never pooled with a confirmatory run."""
import sys
from concurrent.futures import ProcessPoolExecutor

import networkx as nx
import numpy as np


from pilot_sparse import rule, x


def start(n, seed, spread=.03):
    rng = np.random.default_rng(np.random.SeedSequence([992, n, seed]))
    i, j = np.triu_indices(n, 1)
    p, w = np.zeros((n, n), int), np.zeros((n, n))
    p[i, j] = rng.permutation(len(i))+1
    w[i, j] = .85/(n-1)*(1+spread*rng.uniform(-1, 1, len(i)))
    return w+w.T, p+p.T


def simulate(n, seed, slots, alpha, eta, steps=120, samples=3500, tag=993, budget=.85):
    m = rule()
    w, p = start(n, seed)
    cap, cache, out = budget/slots, {}, []
    for t in range(steps+1):
        out.append(w)
        if t == steps:
            break
        k = 0.
        if eta:
            a = m["select"](w, p, "L")
            key = np.packbits(a).tobytes()
            if key not in cache:
                cache[key] = m["curvature"](a) if a.any() else np.zeros_like(w)
            k = cache[key]
        s = int(np.random.SeedSequence([tag, n, seed, t]).generate_state(1)[0])
        mi = x.information_matrix(w, p, samples, s)[0]
        d = (mi+1e-6)**alpha*np.exp(-eta*k)*(p > 0)
        prop = budget*d/d.sum(1, keepdims=True)
        w = .65*w+.35*np.minimum(cap, np.minimum(prop, prop.T))
    return np.array(out), p, cap


def geometry(a, seed=0, nulls=10):
    g = nx.from_numpy_array(a)
    big = g.subgraph(max(nx.connected_components(g), key=len)).copy()
    def stats(h):
        s = nx.to_numpy_array(h)
        d = s.sum(1)
        c4 = (np.trace(np.linalg.matrix_power(s, 4))-2*(d*d).sum()+d.sum())/8
        return [sum(nx.triangles(h).values())/3, c4, nx.average_shortest_path_length(h), nx.diameter(h)]
    real = stats(big)
    ref = []
    for r in range(nulls):
        h = big.copy()
        if h.number_of_edges() < 4:
            continue
        try:
            nx.connected_double_edge_swap(h, 5*h.number_of_edges(), seed=r)
        except nx.NetworkXException:
            continue
        ref.append(stats(h))
    return dict(lcc=len(big), tri=int(real[0]), c4=int(real[1]), path=round(real[2], 2), diam=real[3],
                null=[round(float(v), 2) for v in np.mean(ref, 0)] if ref else None)


def job(args):
    n, seed, slots, alpha, eta = args
    w, p, cap = simulate(*args)
    s = w[[80, 90, 100, 110, 120]] >= cap/2
    v = w[-1][np.triu(p, 1) > 0]
    return args, dict(deg=round(float(s[-1].sum()/n), 2), comps=nx.number_connected_components(nx.from_numpy_array(s[-1])),
                      R=round(float(s.all(0).sum()/max(1, s[-1].sum())), 3),
                      mid=int(((v > .05*cap) & (v < .95*cap)).sum()), budget=round(float(w[-1].sum(1).mean()), 3),
                      **geometry(s[-1]))


if __name__ == "__main__":
    jobs = [(64, s, K, a, e) for K in (4, 6, 8) for a in (1.5, .75) for e in (1.6, 0.) for s in range(2)]
    with ProcessPoolExecutor(8) as pool:
        for args, r in pool.map(job, jobs):
            print(args, r, flush=True)
