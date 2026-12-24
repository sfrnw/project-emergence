"""EXP-013 audit without its engines. Squares by enumeration and Ising sums by vertex elimination."""
import csv
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import networkx as nx
import numpy as np

from check_011 import check, independent, short_cycles

DATA = Path(__file__).resolve().parents[2]/"results/EXP-013"


def eliminate(g, t):
    """ln Z / (2^N cosh^E) by summing out one spin at a time over tensors with entries 1 + t s s'."""
    pair = np.array([[1+t, 1-t], [1-t, 1+t]])
    factors = [([u, v], pair) for u, v in g.edges]
    logz = 0.
    left = set(g)
    while left:
        v = min(left, key=lambda x: len({y for names, _ in factors if x in names for y in names}))
        mine = [f for f in factors if v in f[0]]
        factors = [f for f in factors if v not in f[0]]
        names = sorted({y for f in mine for y in f[0]}-{v})
        order = {y: i for i, y in enumerate([v]+names)}
        args = [x for f in mine for x in (f[1], [order[y] for y in f[0]])]
        out = np.einsum(*args, list(range(1, len(names)+1)), optimize="greedy")/2
        top = out.max()
        logz += np.log(top)
        factors.append((names, out/top))
        left.remove(v)
    return logz+sum(np.log(float(f[1])) for f in factors if not f[0])


def audit(item):
    key, nb = item
    n = len(nb)
    g = nx.Graph((u, int(v)) for u, row in enumerate(nb) for v in row)
    check(len(g) == n and set(dict(g.degree()).values()) == {4} and nx.is_bipartite(g), key)
    cycles = short_cycles(g)
    check(independent(cycles) and all(len(c) == 4 for c in cycles), (key, "cycles"))
    use = Counter(e for c in cycles for e in c)
    s = np.array([use[frozenset(e)] for e in g.edges])
    parts = [set(k) for k in nx.connected_components(g)]
    closed = sum(1 for k in parts if len(k) in (14, 16) and all(use[frozenset(e)] == 3 for e in g.subgraph(k).edges))
    big = g.subgraph(max(parts, key=len))
    return key, dict(squares=len(cycles), three=float((s == 3).mean()), two=float((s == 2).mean()), closed=closed,
                     distance=nx.average_shortest_path_length(big), diameter=nx.diameter(big)), sorted(map(len, parts))[::-1], \
        nx.is_isomorphic(g, nx.hypercube_graph(4)) if n == 16 else None


def limit():
    """Own sample of allowed graphs on 16 vertices, own sum, same scaling limit."""
    with np.load(DATA/"graphs.npz") as f:
        base = [f[k].astype(int) for k in f.files if k.startswith("Z")][:1]
    g = nx.Graph((u, int(v)) for u, row in enumerate(base[0]) for v in row)
    side = nx.bipartite.color(g)
    rng = np.random.default_rng(4)
    pool = []
    while len(pool) < 12:
        for _ in range(60):
            e = list(g.edges)
            (a, b), (c, d) = e[rng.integers(len(e))], e[rng.integers(len(e))]
            if side[a] != side[c]:
                c, d = d, c
            if len({a, b, c, d}) < 4 or g.has_edge(a, d) or g.has_edge(c, b):
                continue
            h = g.copy()
            h.remove_edges_from([(a, b), (c, d)])
            h.add_edges_from([(a, d), (c, b)])
            if independent(short_cycles(h)):
                g = h
        pool.append((g, len(short_cycles(g))))
    worst = []
    for t in (.4, .3, .2, .1):
        z = np.array([eliminate(h, t) for h, _ in pool])
        k = np.array([q for _, q in pool])
        worst.append(float(abs(2/t**4*(z-z[0])-2*(k-k[0])).max()))
    return worst, sorted({q for _, q in pool})


def run():
    with np.load(DATA/"graphs.npz") as f:
        items = [(k, f[k].astype(int)) for k in f.files]
    rows = {f"{r['arm']}_{r['n']}_{r['seed']}": r for r in csv.DictReader((DATA/"decisions.csv").open())}
    summary = json.loads((DATA/"summary.json").read_text())
    check(len(items) == len(rows) == 68 and {k for k, _ in items} == set(rows), "coverage")
    out, cubes = {}, 0
    with ProcessPoolExecutor(6) as pool:
        own = pool.submit(limit)
        for key, m, parts, cube in pool.map(audit, items):
            r = rows[key]
            check(all(abs(float(r[k])-v) < 1e-9 for k, v in m.items()), (key, m))
            check(json.loads(r["pieces"]) == parts and m["squares"] <= 1.5*int(r["n"]), (key, "pieces"))
            if cube is not None:
                check((r["cube"] == "True") == cube, key)
                cubes += cube
            out[key] = m
        own, counts = own.result()
    get = lambda a, n, f: sum(bool(f(m)) for k, m in out.items() if k.startswith(f"{a}_{n}_"))
    pure = get("S0", 32, lambda m: m["closed"] == 2 and m["squares"] == 48)
    some = [get("S0", n, lambda m: m["closed"] >= 1) for n in (64, 112)]
    s = [get("S", n, lambda m: m["three"] >= .45) for n in (64, 112)]
    t = [get("T", n, lambda m: m["three"] <= .35) for n in (64, 112)]
    err = summary["H060c"]["errors"]
    check(all(a > b for a, b in zip(own, own[1:])), "Limit on own sample")
    verdict = dict(H060a=pure >= 7 and min(some) >= 7, H060b=min(s+t) >= 7,
                   H060c=all(a > b for a, b in zip(err, err[1:])) and err[-1] <= .25, H060d=cubes >= 10)
    for h, v in verdict.items():
        check(v == summary[h]["passed"], h)
    return dict(graphs=len(out), pure_N32=pure, some_closed=some, three_S=s, three_T=t, cubes=cubes,
                own_limit_errors=own, own_square_counts=counts, **verdict)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False, default=float))
