"""Independent check of EXP-074. The surface test and all statistics are written anew.

Curvature comes from a linear program for the transport distance. Growth of one short network per size is repeated.
"""
import json
from math import comb
from pathlib import Path
import sys

import networkx as nx
import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"reports/verification"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
from check_071 import distances, flat

DATA = ROOT/"results/EXP-074"
SIZE = dict(short=(64, 1, 24), long=(64, 8, 24), control=(64, 8, 24), large_short=(100, 1, 36), large_long=(100, 16, 36))


def check(ok, *what):
    if not ok:
        raise ValueError(" ".join(map(str, what)))


def curvature(D, near, u, v, known={}):
    """Half-lazy Ollivier curvature of a link by optimal transport."""
    a, b = [u, *near[u]], [v, *near[v]]
    cost = D[np.ix_(a, b)]
    key = (cost.shape, cost.tobytes())
    if key not in known:
        p, q = np.r_[.5, np.full(len(a)-1, .5/(len(a)-1))], np.r_[.5, np.full(len(b)-1, .5/(len(b)-1))]
        rows = [np.kron(np.eye(len(a))[i], np.ones(len(b))) for i in range(len(a))]+[np.kron(np.ones(len(a)), np.eye(len(b))[j]) for j in range(len(b))]
        known[key] = 1-linprog(cost.ravel(), A_eq=np.array(rows), b_eq=np.r_[p, q], method="highs").fun
    return known[key]


def oriented(A):
    """Carry a cyclic order of neighbors along links. A contradiction means a Klein bottle."""
    n, near = len(A), [list(np.flatnonzero(r)) for r in A]
    def ring(v):
        a = near[v][0]
        straight = next(w for w in near[v][1:] if (A[a] & A[w]).sum() == 1)
        side = [w for w in near[v] if w not in (a, straight)]
        return [a, side[0], straight, side[1]]
    base, sign, todo = [ring(v) for v in range(n)], {0: 1}, [0]
    def turn(v, x, y):
        i, j = base[v].index(x), base[v].index(y)
        return 1 if (j-i) % 4 == 1 else -1
    while todo:
        u = todo.pop()
        for v in near[u]:
            i = base[u].index(v)
            x = base[u][(i+1) % 4]
            z = next(w for w in np.flatnonzero(A[v] & A[x]) if w != u)
            # Around the face u v z x the turn at u from v to x and at v from z to u agree.
            s = sign[u]*turn(u, v, x)*turn(v, z, u)
            if v not in sign:
                sign[v] = s
                todo.append(v)
            elif sign[v] != s:
                return False
    return True


def tail(w, l):
    return sum(comb(w+l, k) for k in range(w, w+l+1))/2**(w+l) if w+l else 1.


def regrow(n, start, seed):
    import run_exp048 as law
    stages = law.build_burgers_8w_schedule()
    law.build_burgers_8w_schedule = lambda: [(s[0], s[1], int(s[2]*n/64), s[3], s[4]) for s in stages]
    rng = np.random.default_rng(start)
    A0 = law.make_initial_connected_er(n, rng)
    S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(law.Q_SPINS, n))
    arm = [q for q in law.ARMS if q[0] == "local_zsw_b8w_eta20"][0]
    out = law._run_single_job((*arm, n, 0, A0, S0, seed, False))[1]
    law.build_burgers_8w_schedule = lambda: stages
    return out


def main():
    report, z = json.loads((DATA/"summary.json").read_text(encoding="utf-8")), np.load(DATA/"graphs.npz")
    check(len(z.files) == 288, "count")
    closed, bent, shapes = {}, {}, {}
    for arm, (n, _, count) in SIZE.items():
        closed[arm], bent[arm], shapes[arm] = [], [], []
        for j in range(count):
            A, note = z[f"A_{arm}_{j}"].astype(int), report["runs"][arm][j]
            check(A.shape == (n, n) and (A == A.T).all() and not A.diagonal().any() and note["start"] == j, "links", arm, j)
            D = distances(A)
            check((D >= 0).all(), "connected", arm, j)
            near, G = [np.flatnonzero(r) for r in A], nx.from_numpy_array(A)
            crooked = [(u, v) for u, v in G.edges if abs(curvature(D, near, u, v)) > 1e-7]
            fine = flat(A)
            check(fine == note["closed"] and len(crooked) == note["bent"], "surface", arm, j, fine, len(crooked), note)
            check(not fine or (note["kind"] == "torus") == oriented(A), "kind", arm, j)
            groups = sorted((len(c) for c in nx.connected_components(nx.Graph(crooked))), reverse=True)
            check(groups == note["groups"] and note["links"] == A.sum()//2 and note["odd"] == (A.sum(1) != 4).sum() and note["two_colorable"] == nx.is_bipartite(G), "record", arm, j)
            check(abs(D.sum()/(n*(n-1))-note["distance"]) < 1e-9, "distance", arm, j)
            closed[arm].append(fine)
            bent[arm].append(len(crooked))
            if fine and not any(nx.is_isomorphic(G, H) for H in shapes[arm]):
                shapes[arm].append(G)
    def duel(a, b):
        return sum(x > y for x, y in zip(a, b)), sum(x < y for x, y in zip(a, b))
    pairs = dict(patience=duel(closed["long"], closed["short"]), rule=duel(closed["long"], closed["control"]), healing=duel(bent["large_short"], bent["large_long"]))
    check(all(tuple(report["pairs"][k]) == v and abs(report["p"][k]-tail(*v)) < 1e-12 for k, v in pairs.items()), "pairs", pairs)
    total = {a: sum(v) for a, v in closed.items()}
    gates = [total["long"] >= 12 and tail(*pairs["patience"]) <= .01, total["control"] <= 2 and tail(*pairs["rule"]) <= .01,
             total["large_long"] >= 1 and tail(*pairs["healing"]) <= .01]
    check(gates == [report[k] for k in ("H115a", "H115b", "H115c")], "gates", gates)
    a, b = np.random.SeedSequence([74074, 337]).spawn(2)
    later = b.spawn(5)
    for arm, group, k in (("short", 0, 24), ("large_short", 1, 36)):
        start = a.spawn(2)[group] if group == 0 else np.random.SeedSequence([74074, 337]).spawn(2)[0].spawn(2)[1]
        seed = int(later[list(SIZE).index(arm)].spawn(k)[0].generate_state(1, np.uint64)[0] >> np.uint64(1))
        check((regrow(SIZE[arm][0], start.spawn(k)[0], seed) == z[f"A_{arm}_0"]).all(), "growth", arm)
    print(json.dumps(dict(closed=total, distinct={a: len(v) for a, v in shapes.items()}, pairs=pairs, p={k: tail(*v) for k, v in pairs.items()}, gates=gates)))


if __name__ == "__main__":
    main()
