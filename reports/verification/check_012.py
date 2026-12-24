"""EXP-012 audit without its engine. Assignment curvature, square enumeration, own distances and index."""
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.sparse.csgraph import connected_components, shortest_path

from check_011 import check, curvature, independent, short_cycles

DATA = Path(__file__).resolve().parents[2]/"results/EXP-012"
SIZES, SEEDS = (36, 64, 100, 144, 196), range(2000, 2006)


def surface(a, squares, n):
    """Closed surface test: every edge in two squares and one ring of four squares around every vertex."""
    use = {}
    for q in squares:
        for e in q:
            use[e] = use.get(e, 0)+1
    if len(use) != 2*n or set(use.values()) != {2}:
        return None
    for v in range(n):
        ring = nx.Graph([tuple(next(iter(e-{v})) for e in q if v in e) for q in squares if any(v in e for e in q)])
        if len(ring) != 4 or ring.number_of_edges() != 4 or not nx.is_connected(ring):
            return None
    return len(squares)-n


def audit(item):
    key, nb = item
    n = len(nb)
    a = np.zeros((n, n))
    a[np.repeat(np.arange(n), 4), nb.ravel()] = 1
    check(np.array_equal(a, a.T) and (a.sum(1) == 4).all() and not np.diag(a).any(), key)
    check(connected_components(a, directed=False)[0] == 1, (key, "connected"))
    g = nx.from_numpy_array(a)
    cycles = short_cycles(g)
    check(independent(cycles), (key, "short cycles"))
    d = shortest_path(a, unweighted=True)
    odd = any((d[u, v] % 2) == 0 for u, v in g.edges) or any(len(c) % 2 for c in cycles)
    color = d[0] % 2
    bip = all(color[u] != color[v] for u, v in g.edges)
    check(key.startswith("X") or (bip and not odd), (key, "bipartite"))
    squares = [c for c in cycles if len(c) == 4]
    per_edge = {frozenset(e): 0 for e in g.edges}
    for q in squares:
        for e in q:
            per_edge[e] += 1
    counts = np.bincount(list(per_edge.values()), minlength=4)/(2*n)
    lam = np.sort(np.linalg.eigvals(a/4).real)[-2]
    return key, dict(action=-sum(curvature(g, u, v) for u, v in g.edges), distance=d.sum()/(n*(n-1)), diameter=d.max(),
                     index=(1-lam)*d.mean(), exactly_two=counts[2], fewer=counts[0]+counts[1], three=counts[3]), surface(a, squares, n)


def run():
    with np.load(DATA/"graphs.npz") as f:
        items = [(k, f[k].astype(int)) for k in f.files if not k.startswith("trace")]
    rows = {f"{r['arm']}_{r['n']}_{r['seed']}": r for r in csv.DictReader((DATA/"decisions.csv").open())}
    summary = json.loads((DATA/"summary.json").read_text())
    check(len(items) == len(rows) == 66 and set(rows) == {k for k, _ in items}, "coverage")
    worst, mine, closed = 0., {}, []
    with ProcessPoolExecutor(6) as pool:
        for key, m, euler in pool.map(audit, items):
            for name, val in m.items():
                worst = max(worst, abs(float(rows[key][name])-float(val)))
            mine[key] = m
            if euler is not None:
                closed.append([key, int(euler)])
    check(worst < 1e-8, worst)
    get = lambda arm, n, name: np.array([mine[f"{arm}_{n}_{s}"][name] for s in SEEDS])
    floor = {64: 1.2, 100: 1.3, 144: 1.3, 196: 1.3}
    a = {n: int((get("T", n, "distance")/get("R", n, "distance").mean() >= v).sum()) for n, v in floor.items()}
    flat = {n: int((get("T", n, "exactly_two") >= .6).sum()) for n in floor}
    x = np.log(np.repeat(SIZES, 6))
    fit = {arm: float(np.linalg.lstsq(np.c_[x, np.ones(30)], np.log(np.concatenate([get(arm, n, "distance") for n in SIZES])),
                                      rcond=None)[0][0]) for arm in "TR"}
    fall = {arm: float(np.median(get(arm, 196, "index"))/np.median(get(arm, 36, "index"))) for arm in "TR"}
    verdict = dict(H059a=min(a.values()) >= 5, H059b=.4 <= fit["T"] <= .75 and fit["R"] <= .3,
                   H059c=min(flat.values()) >= 5, H059d=fall["T"] <= .6 and fall["R"] >= .95)
    for h, v in verdict.items():
        check(bool(v) == summary[h]["passed"], h)
    check(all(abs(fit[k]-summary["H059b"]["slopes"][k]["value"]) < 1e-9 for k in "TR"), "slope")
    return dict(graphs=len(mine), max_difference=worst, ratio_counts=a, flat_counts=flat, slopes=fit, index_ratio=fall,
                closed_surfaces=closed, **{k: bool(v) for k, v in verdict.items()})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False, default=float))
