"""EXP-014 audit without its engine. Squares from adjacency powers, own distances, regions and decisions."""
import csv
import json
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.sparse.csgraph import shortest_path

from check_011 import check

DATA = Path(__file__).resolve().parents[2]/"results/EXP-014"


def audit(nb):
    n = len(nb)
    a = np.zeros((n, n), int)
    a[np.repeat(np.arange(n), 4), nb.ravel()] = 1
    check(np.array_equal(a, a.T) and (a.sum(1) == 4).all() and not np.trace(a), "graph")
    two = a @ a
    np.fill_diagonal(two, 0)
    check(two.max() <= 2 and not (two*a).any(), "common neighbors")
    s = (a*(two @ a - 3*a))[np.triu(a) > 0]
    d = shortest_path(a, unweighted=True)
    check(np.isfinite(d).all() and nx.is_bipartite(nx.from_numpy_array(a)), "connected and bipartite")
    per = a*(two @ a - 3*a)
    flat = [v for v in range(n) if (per[v][a[v] > 0] == 2).all()]
    g = nx.from_numpy_array(a).subgraph(flat)
    return dict(action=float(np.maximum(0, 1-s/2).sum()), exactly_two=float((s == 2).mean()), three=float((s == 3).mean()),
                distance=float(d.sum()/n/(n-1)), diameter=float(d.max()), within4=float((d <= 4).sum(1).mean()),
                within8=float((d <= 8).sum(1).mean()), flat_region=max(map(len, nx.connected_components(g)), default=0))


def run():
    rows = {f"{r['n']}_{r['sweeps']}_{r['seed']}": r for r in csv.DictReader((DATA/"decisions.csv").open())}
    summary = json.loads((DATA/"summary.json").read_text())
    with np.load(DATA/"graphs.npz") as f:
        mine = {k: audit(f[k].astype(int)) for k in f.files}
    check(set(mine) == set(rows) and len(rows) == 30, "coverage")
    worst = max(abs(float(rows[k][name])-v) for k, m in mine.items() for name, v in m.items())
    check(worst < 1e-3, worst)
    get = lambda n, s, name: np.array([mine[f"{n}_{s}_{k}"][name] for k in range(4000, 4006)])
    med = [float(np.median(get(400, s, "within8"))) for s in (100, 1000, 8000)]
    torus = {196: 7*196/195, 400: 10*400/399}
    verdict = dict(H061a=med[0] > med[1] > med[2] and (get(400, 8000, "within8") <= 125).sum() >= 5,
                   H061b=min((get(n, 8000, "distance") >= 1.1*t).sum() for n, t in torus.items()) >= 5,
                   H061c=min((get(n, 8000, "exactly_two") >= .7).sum() for n in (100, 196, 400)) >= 5
                   and (get(400, 8000, "action") < get(400, 100, "action")).all())
    for h, v in verdict.items():
        check(bool(v) == summary[h]["passed"], h)
    return dict(graphs=30, max_difference=worst, median_within8=med, **{k: bool(v) for k, v in verdict.items()})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, default=float))
