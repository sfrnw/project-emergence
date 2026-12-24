"""Replay chosen EXP-017 runs with the same random numbers and store frames for an animated view.

Checks that every new lowest energy and the final graph equal the archived ones. The frames add states
between them. Layouts use only the links of the frame itself.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/"experiments/EXP-018")]
import run_exp017 as r
import topology as top
from emergence.compute import full_speed

f = r.f
LIMIT = {(k[0], k[1]): k[3] for k in r.ARMS}


def replay(job):
    n, seed = job
    rule = "two-square"
    level = r.RULES[rule]
    rng = np.random.default_rng([845, n, seed, 0])
    nb = f.start(n, 4, seed)
    with np.load(r.OUT/"paths.npz") as z:
        path, when = z[f"{rule}_{n}_{seed}"], z[f"when_{rule}_{n}_{seed}"]
    frames, energy = [(0, None, nb.copy())], []
    f.anneal(nb, np.ones(1), 200, int(rng.integers(2**32)), level, True)
    done, low, hit = 0, np.inf, 0
    trace = []
    while True:
        e = float(f.anneal(nb, r.BETA, r.CHECK, int(rng.integers(2**32)), level, True)[0, 0])
        done += r.CHECK
        trace.append(e)
        if e < low:
            low = e
            if when[hit, 0] != done or when[hit, 1] != e or not (path[hit] == nb).all():
                raise ValueError("Replay differs from the archive")
            hit += 1
        frames.append((done, e, nb.astype(np.uint8).copy()))
        if e < 1e-9:
            break
    return n, seed, frames, np.array(trace)


def choose(frames, trace, count=26):
    """Frames evenly spread in log time, plus changes of the closed pieces, plus the end."""
    last = len(frames)-1
    pick = {0, 1, 2, 3, last}
    pick |= {int(round(x)) for x in np.geomspace(1, last, count)}
    kinds = [None]*len(frames)
    for k in sorted(pick):
        kinds[k] = tuple(sorted(x[1] for x in top.pieces(frames[k][2])[0]))
    return sorted(pick)


def layout(nb, before):
    """Three-dimensional positions from the links that lie in squares, turned to match the previous frame."""
    nb = np.asarray(nb, np.int64)
    n, sq = len(nb), f.tables(np.asarray(nb, np.int64))[1]
    g = nx.empty_graph(n)
    g.add_edges_from((u, int(v), dict(weight=1.)) for u in range(n) for v in nb[u] if u < v and sq[u, v] > 0)
    parts = list(nx.connected_components(g))
    if len(parts) > 1:
        # Loose links tie the pieces together without pulling them into one ball.
        g.add_edges_from((u, int(v), dict(weight=3.)) for u in range(n) for v in nb[u] if u < v and sq[u, v] == 0)
    dist = np.array([[d.get(v, 9.) for v in range(n)] for _, d in sorted(nx.all_pairs_dijkstra_path_length(g))])
    start = before if before is not None else np.random.default_rng(1).normal(size=(n, 3))*2
    x = start.copy()
    want = 1/np.maximum(dist, 1)**2
    np.fill_diagonal(want, 0)
    lap = np.diag(want.sum(1))-want
    inv = np.linalg.pinv(lap)
    for _ in range(400):
        gap = x[:, None]-x
        size = np.sqrt((gap**2).sum(2))
        np.fill_diagonal(size, 1)
        b = -want*dist/size
        np.fill_diagonal(b, 0)
        np.fill_diagonal(b, -b.sum(1))
        x = inv @ (b @ x)
    x -= x.mean(0)
    if before is not None:
        u, _, vt = np.linalg.svd(x.T @ before)
        x = x @ (u @ vt)
    return x


def make(job):
    n, seed, frames, trace = replay(job)
    keep, pos, out = choose(frames, trace), None, []
    order = keep[::-1]
    for k in order:
        pos = layout(frames[k][2], pos)
        out.append(pos)
    out = np.array(out[::-1])
    return n, seed, np.array([frames[k][2] for k in keep]), np.array([[frames[k][0], -1 if frames[k][1] is None else frames[k][1]] for k in keep]), out, trace


if __name__ == "__main__":
    data = {}
    with ProcessPoolExecutor(3, initializer=full_speed) as pool:
        for n, seed, graphs, when, pos, trace in pool.map(make, [(80, 6009), (80, 6001), (64, 6018)]):
            key = f"{n}_{seed}"
            data["g_"+key], data["t_"+key], data["x_"+key] = graphs.astype(np.uint8), when, pos.astype(np.float32)
            step = max(1, len(trace)//240)
            data["e_"+key] = trace[::step].astype(np.float32)
            data["d_"+key] = np.array([step*r.CHECK])
            print(key, len(when), when[:, 1].tolist(), [tuple(sorted(x[1] for x in top.pieces(g)[0])) for g in graphs])
    np.savez_compressed(ROOT/"results/EXP-017/film.npz", **data)
