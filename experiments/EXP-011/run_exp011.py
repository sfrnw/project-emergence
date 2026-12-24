"""EXP-011 curvature action on cubic graphs. Frozen design in SPECIFICATION.md."""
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
from scipy.optimize import linprog
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/"src"), str(ROOT/"experiments/EXP-008v")]
import curvature_gas as c
import obstruction as o
from emergence.provenance import collect_provenance

OUT = ROOT/"results/EXP-011"
# bipartite, triangles allowed, connected
ARMS = {"U": (False, True, False), "Uc": (False, True, True), "G": (False, False, True),
        "B": (True, False, True), "B0": (True, False, False)}
PRIMARY = [("U", 60), ("Uc", 60), ("G", 40), ("G", 42), ("B", 40), ("B", 42), ("B0", 60)]
BETAS = np.exp(np.linspace(-1, 4, 20))


def kind(h):
    n = len(h)//2
    if n >= 4:
        for twisted in (False, True):
            if nx.is_isomorphic(h, c.ladder(n, twisted)):
                return ("M" if twisted else "P")+str(n)
    return "tile" if n == 5 and nx.is_isomorphic(h, c.tile()) else f"other{2*n}"


def simulate(job):
    arm, n, seed = job
    bipartite, triangles, connected = ARMS[arm]
    nb, side = c.start(n, 3, seed, bipartite, triangles, connected)
    stream = int(np.random.SeedSequence([835, n, seed, list(ARMS).index(arm)]).generate_state(1)[0])
    trace = c.anneal(nb, BETAS, 3*n//2, stream, side, triangles, connected)
    g = c.graph(nb)
    parts = [g.subgraph(k).copy() for k in nx.connected_components(g)]
    types = collections.Counter(kind(h) for h in parts)
    return dict(arm=arm, n=n, seed=seed, action=round(c.total_energy(nb), 9)+0., components=len(parts),
                types="+".join(f"{v}x{k}" for k, v in sorted(types.items())),
                ladders_only=all(k[0] in "PM" for k in types), triangles=sum(nx.triangles(g).values())//3,
                last_acceptance=float(trace[-1, 1])), nb, trace


def exact_curvature(g, u, v):
    a, b = list(g[u]), list(g[v])
    dist = np.array([[nx.shortest_path_length(g, x, y) for y in b] for x in a], float)
    m, n = dist.shape
    eq = np.zeros((m+n, m*n))
    for i in range(m):
        eq[i, i*n:(i+1)*n] = 1
    for j in range(n):
        eq[m+j, j::n] = 1
    return 1-linprog(dist.ravel(), A_eq=eq, b_eq=np.r_[np.full(m, 1/m), np.full(n, 1/n)], method="highs").fun


def tile_network(count, seed):
    """Random simple 4-regular quotient with a tile at every node and two links cut in each tile."""
    q = nx.random_regular_graph(4, count, seed=seed)
    cut = c.tile()
    cut.remove_edges_from([(2, 6), (5, 9)])
    g = nx.disjoint_union_all([cut]*count)
    free = {i: [10*i+k for k in (2, 6, 5, 9)] for i in range(count)}
    for i, j in q.edges:
        g.add_edge(free[i].pop(), free[j].pop())
    return g


def controls():
    worst = 0.
    for d, n, bip in ((3, 30, False), (3, 32, True), (4, 60, False), (4, 64, True)):
        nb, side = c.start(n, d, 7, bip)
        for beta in (0., 2., 20.):
            c.anneal(nb, np.array([beta]), 5, 11, side)
            g = c.graph(nb)
            worst = max([worst]+[abs(exact_curvature(g, u, v)+c.edge_energy(nb, u, v)) for u, v in g.edges])
            sets = [{frozenset(e) for e in zip(q, q[1:]+q[:1])} for q in nx.simple_cycles(g, length_bound=5)]
            if not c.valid(nb) or any(len(x & y) > 1 for i, x in enumerate(sets) for y in sets[:i]):
                raise ValueError("Short-cycle condition")
    if worst > 1e-9:
        raise ValueError("Curvature formula")
    rows = [dict(name="tile", n=10, action=c.total_energy(c.table(c.tile())))]
    for k in (3, 5, 8):
        rows.append(dict(name="necklace", n=10*k, action=c.total_energy(c.table(c.necklace(k)))))
    for k in (12, 24, 48):
        for name, g in (("ladder", c.ladder(5*k, False)), ("tile network", tile_network(k, k))):
            nb = c.table(g)
            if not c.valid(nb) or not nx.is_connected(g):
                raise ValueError(name)
            index = o.summary(g)
            ref = []
            for s in range(5):
                h = g.copy()
                nx.connected_double_edge_swap(h, 10*h.number_of_edges(), seed=s)
                ref.append(nx.average_shortest_path_length(h))
            mean = nx.average_shortest_path_length(g)
            rows.append(dict(name=name, n=10*k, action=c.total_energy(nb), distance=mean,
                             distance_ratio=mean/np.mean(ref), index=index["index"]))
    for r in rows:
        want = {"tile": -1., "necklace": -r["n"]/15}.get(r["name"], 0.)
        if abs(r["action"]-want) > 1e-9:
            raise ValueError(f"Predicted action {r}")
    return worst, rows


def decide(df):
    p = df[df.seed < 1020]
    if p.groupby(["arm", "n"]).seed.nunique().to_dict() != {k: 20 for k in PRIMARY} or len(p) != 140:
        raise ValueError("Incomplete runs")
    get = lambda a, n: p[(p.arm == a) & (p.n == n)]
    ci = lambda k, n=20: list(binomtest(int(k), int(n)).proportion_ci()) if n else None
    a = {}
    for arm, bound in (("U", -6.), ("Uc", -4.)):
        d = get(arm, 60)
        a[arm] = dict(negative=int((d.action < -1e-9).sum()), ladder_runs=int(d.ladders_only.sum()),
                      at_bound=int((abs(d.action-bound) < 1e-9).sum()), below=int((d.action < bound-1e-9).sum()))
    b, g = {}, {}
    for n, want in ((40, "1xP20"), (42, "1xM21")):
        d = get("B", n)
        zero = d[abs(d.action) < 1e-9]
        b[n] = dict(zero=len(zero), expected_type=int((zero.types == want).sum()))
        d = get("G", n)
        zero = d[abs(d.action) < 1e-9]
        g[n] = dict(zero=len(zero), prisms=int((zero.types == f"1xP{n//2}").sum()),
                    mobius=int((zero.types == f"1xM{n//2}").sum()))
    split = int((get("B0", 60).components > 1).sum())
    return dict(H058a=dict(**a, passed=all(x["negative"] >= 18 and x["ladder_runs"] == 0 and x["at_bound"] >= 10
                                          and x["below"] == 0 for x in a.values()),
                           ci={k: ci(v["at_bound"]) for k, v in a.items()}),
                H058b=dict(sizes=b, passed=all(x["zero"] >= 16 and x["expected_type"] == x["zero"] for x in b.values())),
                H058c=dict(sizes=g, passed=all(min(x["prisms"], x["mobius"]) >= 4 for x in g.values()),
                           ci={n: ci(x["prisms"], x["zero"]) for n, x in g.items()}),
                H058d=dict(split=split, passed=split >= 5, ci=ci(split)))


def main(workers=6):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows, tables, traces = [], {}, {}
    try:
        worst, ref = controls()
        jobs = [(a, 120, s) for a in ("U", "Uc") for s in range(1100, 1108)]
        jobs += [(a, n, s) for a, n in PRIMARY for s in range(1000, 1020)]
        with ProcessPoolExecutor(workers) as pool:
            for row, nb, trace in pool.map(simulate, jobs):
                rows.append(row)
                key = f"{row['arm']}_{row['n']}_{row['seed']}"
                tables[key], traces["trace_"+key] = nb.astype(np.uint8), trace.astype(np.float32)
                if time.perf_counter()-start > 600:
                    raise TimeoutError("Budget exceeded")
        df = pd.DataFrame(rows)
        summary = decide(df)
        df.to_csv(OUT/"decisions.csv", index=False)
        pd.DataFrame(ref).to_csv(OUT/"controls.csv", index=False)
        np.savez_compressed(OUT/"graphs.npz", **tables, **traces)
        print(json.dumps(summary, indent=1))
        summary.update(max_curvature_error=worst, elapsed_seconds=time.perf_counter()-start, provenance=collect_provenance())
        (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT/"partial.csv", index=False)
        raise


if __name__ == "__main__":
    main()
