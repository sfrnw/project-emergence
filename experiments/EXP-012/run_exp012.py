"""EXP-012 degree-four graphs under a curvature action. Frozen design in SPECIFICATION.md."""
import collections
import json
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/"src"), str(ROOT/"experiments/EXP-011"), str(ROOT/"experiments/EXP-008v")]
import curvature_gas as c
import obstruction as o
from emergence.provenance import collect_provenance

OUT = ROOT/"results/EXP-012"
SIZES, SEEDS = (36, 64, 100, 144, 196), range(2000, 2006)
BETAS = np.exp(np.linspace(-.5, 3.2, 30))
FLOOR = {64: 1.2, 100: 1.3, 144: 1.3, 196: 1.3}


def edge_squares(g):
    return [sum(1 for a in g[u] if a != v for b in g[v] if b not in (u, a) and g.has_edge(a, b)) for u, v in g.edges]


def measure(g):
    s = collections.Counter(edge_squares(g))
    d = np.asarray(nx.floyd_warshall_numpy(g))
    gap, dist = o.index(g)
    m = g.number_of_edges()
    return dict(action=c.total_energy(c.table(g)), distance=float(d.sum()/(len(g)*(len(g)-1))), diameter=int(d.max()),
                index=gap*dist, exactly_two=s[2]/m, fewer=(s[0]+s[1])/m, three=s[3]/m,
                balls=json.dumps([round(float((d <= r).sum(1).mean()), 4) for r in range(int(d.max())+1)]))


def simulate(job):
    arm, n, seed = job
    bipartite = arm != "X"
    nb, side = c.start(n, 4, seed, bipartite, True, True)
    stream = int(np.random.SeedSequence([836, n, seed, "TRX".index(arm)]).generate_state(1)[0])
    if arm == "R":
        trace = c.anneal(nb, np.zeros(1), 20, stream, side, True, True)
    else:
        trace = c.anneal(nb, BETAS, 150, stream, side, True, True)
    return dict(arm=arm, n=n, seed=seed, **measure(c.graph(nb))), nb, trace


def slope(d):
    return float(np.polyfit(np.log(d.n), np.log(d.distance), 1)[0])


def decide(df, draws=10000):
    main = df[df.arm != "X"]
    want = {(a, n): len(SEEDS) for a in "RT" for n in SIZES}
    if main.groupby(["arm", "n"]).seed.nunique().to_dict() != want or len(main) != 60:
        raise ValueError("Incomplete runs")
    t, r = main[main.arm == "T"], main[main.arm == "R"]
    null = r.groupby("n").distance.mean()
    ratio = t.distance/t.n.map(null)
    a = {n: int((ratio[t.n == n] >= FLOOR[n]).sum()) for n in FLOOR}
    flat = {n: int((t[t.n == n].exactly_two >= .6).sum()) for n in FLOOR}
    rng = np.random.default_rng(836)
    out, slopes = {}, {}
    for name, d in (("T", t), ("R", r)):
        x = np.log(np.repeat(SIZES, len(SEEDS))).reshape(len(SIZES), -1)
        y = np.log(np.array([d[d.n == n].sort_values("seed").distance for n in SIZES]))
        pick = rng.integers(len(SEEDS), size=(draws, *y.shape))
        ys = np.take_along_axis(np.broadcast_to(y, pick.shape), pick, axis=2)
        xc = x-x.mean()
        boot = (ys*xc).sum((1, 2))/(xc**2).sum()
        slopes[name] = dict(value=slope(d), ci=np.percentile(boot, [2.5, 97.5]).tolist())
    med = main.groupby(["arm", "n"])["index"].median()
    fall = {k: float(med[k, 196]/med[k, 36]) for k in "TR"}
    out["H059a"] = dict(counts=a, median_ratio={int(n): float(ratio[t.n == n].median()) for n in SIZES}, passed=min(a.values()) >= 5)
    out["H059b"] = dict(slopes=slopes, passed=.4 <= slopes["T"]["value"] <= .75 and slopes["R"]["value"] <= .3)
    out["H059c"] = dict(counts=flat, passed=min(flat.values()) >= 5)
    out["H059d"] = dict(index_ratio=fall, passed=fall["T"] <= .6 and fall["R"] >= .95)
    return out


def klein(a, b):
    """Square grid a by b, bipartite when a and b are even, with one direction glued by a reflection."""
    g = nx.Graph()
    for i in range(a):
        for j in range(b):
            g.add_edge((i, j), (i, (j+1) % b))
            g.add_edge((i, j), (i+1, j) if i+1 < a else (0, (-j) % b))
    return nx.convert_node_labels_to_integers(g)


def controls():
    rows = []
    for a, b in ((6, 6), (8, 8), (10, 10), (12, 12), (14, 14)):
        for name, g in (("torus", nx.convert_node_labels_to_integers(nx.grid_2d_graph(a, b, periodic=True))), ("klein", klein(a, b))):
            nb = c.table(g)
            if not c.valid(nb) or not nx.is_bipartite(g):
                raise ValueError(name)
            rows.append(dict(name=name, n=a*b, **measure(g)))
            if abs(rows[-1]["action"]) > 1e-9 or rows[-1]["exactly_two"] != 1:
                raise ValueError("Surface control")
    return rows


def main(workers=6):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows, tables = [], {}
    try:
        ref = controls()
        jobs = [("T", n, s) for n in SIZES[::-1] for s in SEEDS]+[("X", 64, s) for s in SEEDS]
        jobs += [("R", n, s) for n in SIZES for s in SEEDS]
        with ProcessPoolExecutor(workers) as pool:
            for row, nb, trace in pool.map(simulate, jobs):
                rows.append(row)
                key = f"{row['arm']}_{row['n']}_{row['seed']}"
                tables[key], tables["trace_"+key] = nb.astype(np.uint8), trace.astype(np.float32)
                if time.perf_counter()-start > 1500:
                    raise TimeoutError("Budget exceeded")
        df = pd.DataFrame(rows)
        summary = decide(df)
        df.to_csv(OUT/"decisions.csv", index=False)
        pd.DataFrame(ref).to_csv(OUT/"controls.csv", index=False)
        np.savez_compressed(OUT/"graphs.npz", **tables)
        print(json.dumps(summary))
        summary.update(elapsed_seconds=time.perf_counter()-start, provenance=collect_provenance())
        (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT/"partial.csv", index=False)
        raise


if __name__ == "__main__":
    main()
