"""EXP-014 annealing time against large-scale shape. Frozen design in SPECIFICATION.md."""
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
sys.path[:0] = [str(HERE), str(ROOT/"src")]
import fast_gas as f
from emergence.provenance import collect_provenance

OUT = ROOT/"results/EXP-014"
SEEDS = range(4000, 4006)
RUNS = [(400, 8000), (400, 1000), (196, 8000), (100, 8000), (400, 100)]
BETAS = np.exp(np.linspace(-.5, 3.2, 30))
LEVEL = f.curvature_level(4)


def torus_distance(n):
    side = round(n**.5)
    one = sum(min(k, side-k) for k in range(side))/side
    return 2*one*n/(n-1)


def flat_region(nb, sq):
    """Largest connected set of vertices whose four edges each lie in exactly two squares.

    With at most one square on each path of two edges this forces four squares in a ring around the vertex.
    """
    flat = [all(sq[u, v] == 2 for v in nb[u]) for u in range(len(nb))]
    g = f.graph(nb).subgraph([u for u, ok in enumerate(flat) if ok])
    return sum(flat), max(map(len, nx.connected_components(g)), default=0)


def measure(nb):
    n = len(nb)
    _, sq = f.tables(nb)
    s = np.bincount([sq[u, v] for u in range(n) for v in nb[u] if u < v], minlength=4)
    b, dist = f.balls(nb)
    if not np.isfinite(dist).all():
        raise ValueError("Disconnected")
    flat, region = flat_region(nb, sq)
    return dict(action=float(LEVEL[:4] @ s[:4]), exactly_two=float(s[2]/s.sum()), three=float(s[3]/s.sum()),
                fewer=float(s[:2].sum()/s.sum()), distance=float(dist.sum()/(n*(n-1))), diameter=int(dist.max()),
                within4=float(b[4]), within8=float(b[min(8, len(b)-1)]), flat_vertices=flat, flat_region=region,
                balls=json.dumps(np.round(b, 4).tolist()))


def simulate(job):
    n, sweeps, seed = job
    nb = f.start(n, 4, seed)
    stream = int(np.random.SeedSequence([839, n, seed, sweeps]).generate_state(1)[0])
    trace = f.anneal(nb, BETAS, sweeps, stream, LEVEL, True)
    row = dict(n=n, sweeps=sweeps, seed=seed, **measure(nb))
    if abs(row["action"]-trace[-1, 0]) > 1e-9:
        raise ValueError("Tracked energy drifted")
    return row, nb


def decide(df):
    if df.groupby(["n", "sweeps"]).seed.nunique().to_dict() != {k: 6 for k in RUNS} or len(df) != 30:
        raise ValueError("Incomplete runs")
    get = lambda n, s: df[(df.n == n) & (df.sweeps == s)].sort_values("seed")
    med = [float(get(400, s).within8.median()) for s in (100, 1000, 8000)]
    small = int((get(400, 8000).within8 <= 125).sum())
    far = {n: int((get(n, 8000).distance >= 1.1*torus_distance(n)).sum()) for n in (196, 400)}
    flat = {n: int((get(n, 8000).exactly_two >= .7).sum()) for n in (100, 196, 400)}
    lower = int((get(400, 8000).action.to_numpy() < get(400, 100).action.to_numpy()).sum())
    return dict(H061a=dict(median_within8=med, at_most_125=small, passed=med[0] > med[1] > med[2] and small >= 5),
                H061b=dict(counts=far, passed=min(far.values()) >= 5),
                H061c=dict(flat=flat, lower_action=lower, passed=min(flat.values()) >= 5 and lower == 6))


def controls():
    rows = []
    for a, b in ((10, 10), (14, 14), (20, 20), (4, 100)):
        g = nx.convert_node_labels_to_integers(nx.grid_2d_graph(a, b, periodic=True))
        side = nx.bipartite.color(g)
        order = {v: i for i, v in enumerate(sorted(g, key=lambda v: (side[v], v)))}
        g = nx.relabel_nodes(g, order)
        rows.append(dict(name=f"{a}x{b}", n=a*b, **measure(np.array([sorted(g[v]) for v in range(a*b)]))))
        ratio = rows[-1]["distance"]/torus_distance(a*b)
        if abs(rows[-1]["action"]) > 1e-9 or (ratio >= 1.1) != (a == 4) or (a == 20 and rows[-1]["within8"] != 145):
            raise ValueError(rows[-1])
    return rows


def main(workers=6):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows, tables = [], {}
    try:
        ref = controls()
        with ProcessPoolExecutor(workers) as pool:
            for row, nb in pool.map(simulate, [(n, s, k) for n, s in RUNS for k in SEEDS]):
                rows.append(row)
                tables[f"{row['n']}_{row['sweeps']}_{row['seed']}"] = nb.astype(np.uint16)
                if time.perf_counter()-start > 2400:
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
