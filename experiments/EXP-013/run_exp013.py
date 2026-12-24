"""EXP-013 actions induced by bits on degree-four graphs. Frozen design in SPECIFICATION.md."""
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
sys.path[:0] = [str(HERE), str(ROOT/"src"), str(ROOT/"experiments/EXP-011")]
import curvature_gas as c
import square_gas as q
from emergence.provenance import collect_provenance

OUT = ROOT/"results/EXP-013"
SEEDS = range(3000, 3008)
BETAS = np.exp(np.linspace(-.5, 3.2, 30))
JOBS = [("S0", n) for n in (32, 64, 112)]+[(a, n) for a in "ST" for n in (64, 112)]
STATES = 1-2*((np.arange(2**16)[:, None] >> np.arange(16)) & 1).astype(np.int8)


def edge_squares(nb):
    return [int(round(2-2*q.edge_energy(nb, u, int(v)))) for u in range(len(nb)) for v in nb[u] if u < v]


def describe(nb):
    g = c.graph(nb)
    s = np.array(edge_squares(nb))
    parts = [g.subgraph(k) for k in nx.connected_components(g)]
    closed = [len(h) for h in parts if len(h) in (14, 16) and all(
        round(2-2*q.edge_energy(nb, u, v)) == 3 for u, v in h.edges)]
    big = max(parts, key=len)
    d = np.asarray(nx.floyd_warshall_numpy(big))
    return dict(squares=int(s.sum()//4), per_vertex=float(s.sum()/4/len(nb)), three=float((s == 3).mean()),
                two=float((s == 2).mean()), fewer=float((s < 2).mean()), pieces=json.dumps(sorted(map(len, parts))[::-1]),
                closed=len(closed), distance=float(d.sum()/(len(big)*(len(big)-1))), diameter=int(d.max()),
                balls=json.dumps([round(float((d <= r).sum(1).mean()), 3) for r in range(int(d.max())+1)]))


def simulate(job):
    arm, n, seed = job
    m = c if arm == "T" else q
    connected = arm != "S0"
    nb, side = c.start(n, 4, seed, True, True, connected)
    stream = int(np.random.SeedSequence([837, n, seed, ("S0", "S", "T").index(arm)]).generate_state(1)[0])
    m.anneal(nb, BETAS, 100, stream, side, True, connected)
    return dict(arm=arm, n=n, seed=seed, **describe(nb)), nb


def log_z(nb, t):
    """ln Z of one Ising copy without the factor shared by all graphs of degree four."""
    e = np.array([(u, v) for u in range(16) for v in nb[u] if u < v])
    agree = (STATES[:, e[:, 0]]*STATES[:, e[:, 1]]).sum(1)
    counts = np.bincount(agree+32, minlength=65)
    level = np.arange(65)-32
    j = np.arctanh(t)
    top = j*level.max()
    return float(np.log((counts*np.exp(j*level-top)).sum())+top-32*np.log(np.cosh(j))-16*np.log(2))


def bits_run(seed, t=.3):
    """Edge swaps accepted on the exact weight Z^M. No square, curvature or distance is computed."""
    nb, side = c.start(16, 4, seed, True)
    rng = np.random.default_rng([838, seed])
    now, first = log_z(nb, t), edge_squares(nb)
    for beta in np.exp(np.linspace(np.log(.5), np.log(6), 12)):
        copies = round(beta/t**4)
        for _ in range(10*32):
            u, x = rng.integers(16, size=2)
            v, y = nb[u, rng.integers(4)], nb[x, rng.integers(4)]
            if side[u] == side[x] or u == y or v == x or x in nb[u] or y in nb[v]:
                continue
            c.switch(nb, u, v, x, y)
            if c.valid(nb):
                new = log_z(nb, t)
                if rng.random() < np.exp(min(0., copies*(new-now))):
                    now = new
                    continue
            c.switch(nb, u, x, v, y)
    s = edge_squares(nb)
    cube = nx.is_isomorphic(c.graph(nb), nx.hypercube_graph(4))
    return dict(arm="Z", n=16, seed=seed, start_squares=sum(first)//4, cube=bool(cube), **describe(nb)), nb


def limit_test(count=40, beta=2.):
    graphs = [c.start(16, 4, 5000+s, True)[0] for s in range(count)]
    for i, nb in enumerate(graphs):
        # Spread the sample over square counts with short anneals of increasing strength.
        q.anneal(nb, np.array([.05*i]), 20, i, np.repeat([0, 1], 8), True, False)
    counts = [sum(edge_squares(nb))//4 for nb in graphs]
    rows = []
    for t in (.4, .3, .2, .1):
        z = np.array([log_z(nb, t) for nb in graphs])
        rows.append(dict(t=t, copies=beta/t**4, max_error=float(abs(beta/t**4*(z-z[0])-beta*(np.array(counts)-counts[0])).max())))
    return counts, rows


def decide(df, limit):
    main = df[df.arm != "Z"]
    if main.groupby(["arm", "n"]).seed.nunique().to_dict() != {k: 8 for k in JOBS} or (df.arm == "Z").sum() != 12:
        raise ValueError("Incomplete runs")
    if (df.squares > 1.5*df.n).any():
        raise ValueError("Square bound violated")
    get = lambda a, n: main[(main.arm == a) & (main.n == n)]
    pure = int(((get("S0", 32).closed == 2) & (get("S0", 32).squares == 48)).sum())
    some = {n: int((get("S0", n).closed >= 1).sum()) for n in (64, 112)}
    three = {a: {n: int(((get(a, n).three >= .45) if a == "S" else (get(a, n).three <= .35)).sum()) for n in (64, 112)} for a in "ST"}
    err = [r["max_error"] for r in limit]
    cubes = int(df[df.arm == "Z"].cube.astype(bool).sum())
    return dict(H060a=dict(two_closed_N32=pure, some_closed=some, passed=pure >= 7 and min(some.values()) >= 7),
                H060b=dict(counts=three, passed=min(min(v.values()) for v in three.values()) >= 7),
                H060c=dict(errors=err, passed=all(a > b for a, b in zip(err, err[1:])) and err[-1] <= .25),
                H060d=dict(cubes=cubes, passed=cubes >= 10))


def main(workers=6):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows, tables = [], {}
    try:
        counts, limit = limit_test()
        jobs = [(a, n, s) for a, n in sorted(JOBS, key=lambda k: -k[1]) for s in SEEDS]
        with ProcessPoolExecutor(workers) as pool:
            exact = [pool.submit(bits_run, s) for s in range(3000, 3012)]
            for row, nb in pool.map(simulate, jobs):
                rows.append(row)
                tables[f"{row['arm']}_{row['n']}_{row['seed']}"] = nb.astype(np.uint8)
                if time.perf_counter()-start > 1500:
                    raise TimeoutError("Budget exceeded")
            for f in exact:
                row, nb = f.result()
                rows.append(row)
                tables[f"Z_16_{row['seed']}"] = nb.astype(np.uint8)
        df = pd.DataFrame(rows)
        summary = decide(df, limit)
        df.to_csv(OUT/"decisions.csv", index=False)
        pd.DataFrame(limit).to_csv(OUT/"limit.csv", index=False)
        np.savez_compressed(OUT/"graphs.npz", **tables)
        print(json.dumps(summary))
        summary.update(limit_square_counts=counts, elapsed_seconds=time.perf_counter()-start, provenance=collect_provenance())
        (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT/"partial.csv", index=False)
        raise


if __name__ == "__main__":
    main()
