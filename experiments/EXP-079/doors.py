"""EXP-079, conditional excursions from all prepared perfect sheets."""
from emergence.compute import full_speed
full_speed()

from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import json
from pathlib import Path
import sys
import time

import networkx as nx
import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/p) for p in ("research/astra/A01", "reports/verification", "experiments/EXP-048")]
import census
import run_exp048 as law
from emergence.fast_growth import run, toggle, curvature, connected
from emergence.provenance import save_json
from surface import classify
from check_071 import flat


@lru_cache(None)
def decks(n):
    return sorted((d for d in census.candidates(n) if d.admissible and d.bipartite), key=lambda d: d.key)


def prepare(n, i):
    g = census.quotient(decks(n)[i])
    c = nx.bipartite.color(g)
    return (nx.to_numpy_array(g, nodelist=range(n), dtype=np.int8),
            np.array([[2*c[v]-1 for v in range(n)]], np.int8))


@njit
def first(A, S, edges, T):
    """Return one row per possible addition, deletion or switch, weighted by MH acceptance."""
    A2, adj, deg, k, k2, cong = law._compute_full_state(A)
    assert k2 == cong == 0
    n, m = len(A), len(edges)
    pairs = n*(n-1)//2
    free = pairs-m
    moves = np.empty((pairs+m*(m-1), 4), np.int64)
    weights = np.zeros((len(moves), 4))
    h = 0
    for u in range(n):
        for v in range(u+1, n):
            op = 1 if A[u, v] == 0 else -1
            dc = toggle(A, A2, adj, deg, u, v, op)
            # Even degree and connected originally. Every old edge lies on a cycle,
            # and the new edge does too, so no non-bridge correction beyond counts.
            energy = 15. + 3.*op*S[0, u]*S[0, v] + 2.*dc
            for w in range(n):
                for j in range(deg[w]):
                    z = adj[w, j]
                    if z > w:
                        energy += 10.*curvature(A, A2, adj, deg, w, z)**2
            if op == 1:
                weights[h, 0] = .0025/free*min(1., free/(m+1)*np.exp(-energy/T))
            else:
                weights[h, 1] = .0025/m*min(1., m/(free+1)*np.exp(-energy/T))
            moves[h] = (u, v, -1, op)
            h += 1
            toggle(A, A2, adj, deg, u, v, -op)
    for a in range(m):
        u, v = edges[a]
        for b in range(a):
            for side in range(2):
                x, y = edges[b, side], edges[b, 1-side]
                if u == x or u == y or v == x or v == y or A[u, x] or A[v, y]:
                    continue
                anchors = A2[u, y]+A2[v, x]
                dc = toggle(A, A2, adj, deg, u, v, -1)
                dc += toggle(A, A2, adj, deg, x, y, -1)
                dc += toggle(A, A2, adj, deg, u, x, 1)
                dc += toggle(A, A2, adj, deg, v, y, 1)
                if connected(adj, deg):
                    energy = 3.*(2+S[0, u]*S[0, x]+S[0, v]*S[0, y])+2.*dc
                    for w in range(n):
                        for j in range(4):
                            z = adj[w, j]
                            if z > w:
                                energy += 10.*curvature(A, A2, adj, deg, w, z)**2
                    accept = min(1., np.exp(-energy/T))
                    weights[h, 2] = .96*anchors/(54*n)*accept
                    weights[h, 3] = .035/(m*(m-1))*accept
                    moves[h] = (u, v, x, y)
                    h += 1
                toggle(A, A2, adj, deg, u, x, -1)
                toggle(A, A2, adj, deg, v, y, -1)
                toggle(A, A2, adj, deg, u, v, 1)
                toggle(A, A2, adj, deg, x, y, 1)
    return moves[:h], weights[:h]


def change(A, move):
    u, v, x, y = move
    B = A.copy()
    if x < 0:
        B[u, v] = B[v, u] = int(y > 0)
    else:
        B[u, v] = B[v, u] = B[x, y] = B[y, x] = 0
        B[u, x] = B[x, u] = B[v, y] = B[y, v] = 1
    return B


def boundary(A, S, state, threshold):
    bent = np.count_nonzero(np.triu(abs(state[3]) > 1e-9))
    if threshold and bent >= threshold:
        return "D"
    if not bent and not (A*(S.T == S)).any() and flat(A.astype(int)):
        return classify(nx.from_numpy_array(A)).key


def follow(B, S, state, seed, T, limit, threshold, check_start=True, prepared=None,
           sparse=False, save=None):
    watch = np.array([threshold, 0], np.int64)
    elapsed = 0
    hit = boundary(B, S, state, threshold) if check_start else None
    while hit is None and elapsed < limit:
        steps = min(1_000_000, limit-elapsed)
        watch[1] = 0
        state[4], state[5], _, _, seed = run(S, B, *state, -3., 10., 7.5, 2., T,
                                              steps, .005, .96, np.uint64(seed), watch, sparse)
        elapsed += int(watch[1]) or steps
        if watch[1]:
            if prepared is not None and np.array_equal(B, prepared[0]):
                return prepared[1], elapsed
            hit = boundary(B, S, state, threshold)
        if save is not None and hit is None and elapsed < limit:
            save(elapsed, seed)
    return hit, elapsed


@lru_cache(2)
def distribution(n, i, t):
    A, S = prepare(n, i)
    moves, w = first(A, S, np.argwhere(np.triu(A)), t/100)
    mass = dict(zip(("add", "delete", "local", "global"), w.sum(0).tolist()))
    return A, S, moves, mass, np.cumsum(w.sum(1))


def trial(job):
    namespace, folder, n, i, t, reps, *block = job
    tag = "_"+str(block[0]) if block else ""
    path = ROOT/"tmp"/folder/f"{n}_{i}_{t}{tag}.json"
    if path.exists():
        return json.loads(path.read_text())
    start = time.perf_counter()
    A, S, moves, mass, cumulative = distribution(n, i, t)
    offset = block[0]*reps if block else 0
    rows = []
    for j in range(offset, offset+reps):
        rng = np.random.default_rng([79079, namespace, n, t, i, j])
        move = moves[np.searchsorted(cumulative, rng.random()*cumulative[-1])]
        B = change(A, move)
        seed = rng.integers(1, 2**63-1)
        state = list(law._compute_full_state(B))
        limit = 100_000_000 if namespace == 2 else 2_000_000
        hit, steps = follow(B, S, state, seed, t/100, limit, (16*n+99)//100,
                            prepared=(A, decks(n)[i].key))
        rows.append([move.tolist(), int(seed), hit, steps])
        if steps > 2_000_000:
            print("Extended", n, i, j, hit, steps, flush=True)
        if hit is None:
            save_json(path.with_suffix(f".paused{limit}"), rows)
            raise RuntimeError("Unresolved excursion", job, j)
    result = dict(n=n, index=i, t=t, key=decks(n)[i].key, mass=mass, rows=rows, offset=offset,
                  seconds=time.perf_counter()-start)
    save_json(path, result)
    return result


def pilot():
    jobs = [(1, "pilot", n, i, t, reps) for n in (64, 100) for i in range(len(decks(n)))
            for t, reps in [(43, 32), (50, 8)]]
    with ProcessPoolExecutor(5) as pool:
        for d in pool.map(trial, jobs):
            print(d["key"], d["t"], 1e6*sum(d["mass"].values()), sum(r[2]=="D" for r in d["rows"]),
                  sum(r[3] for r in d["rows"]), d["seconds"], flush=True)


def production():
    jobs = []
    for n in (100, 64):
        for i in range(len(decks(n))):
            d = json.loads((ROOT/"tmp/pilot"/f"{n}_{i}_43.json").read_text())
            times = 4 if sum(d["mass"].values()) > 5e-6 else 1
            jobs.extend((2, "exits", n, i, 43, 512, j)
                        for j in range((8 if n == 100 else 4)*times))
    with ProcessPoolExecutor(5) as pool:
        for d in pool.map(trial, jobs, chunksize=4):
            print(d["key"], d["offset"], sum(r[2]=="D" for r in d["rows"]),
                  sum(r[3] for r in d["rows"]), d["seconds"], flush=True)


if __name__ == "__main__":
    production() if sys.argv[1:] == ["production"] else pilot()
