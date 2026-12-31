"""Independent check of EXP-076. States are sets of dots, the grid is unbounded, and nothing is imported from the experiment.

It repeats every lone particle on every network, and every collision on every closed sheet from its own frames.
"""
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
from pathlib import Path
import sys

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"reports/verification"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
from check_071 import distances, flat
from check_074 import curvature

BIRTH = {2, 3, 5, 6, 7}


def check(ok, *what):
    if not ok:
        raise ValueError(" ".join(map(str, what)))


def advance(old, new, around):
    count = {}
    for v in new:
        for w in around(v):
            count[w] = count.get(w, 0)+1
    return new, frozenset(w for w, c in count.items() if c in BIRTH and w not in new) ^ old


def plane(v):
    return [(v[0]+i, v[1]+j) for i, j in product((-1, 0, 1), repeat=2) if i or j]


def course(kind, gap, off):
    """Start at the origin moving along +y against a partner. Run until two lone particles are left again."""
    pair = lambda x, y, dx, dy: ({(x+k*(dx == 0), y+k*(dy == 0)) for k in (0, 1)}, {(x-dx+k*(dx == 0), y-dy+k*(dy == 0)) for k in (0, 1)})
    one, two = pair(0, 0, 0, 1), pair(off, gap, 0, -1) if kind == "head-on" else pair(-4, 4+off, 1, 0)
    old, new, trail, met = frozenset(one[1] | two[1]), frozenset(one[0] | two[0]), [], False
    first, seen = (old, new), set(old | new)
    while True:
        old, new = advance(old, new, plane)
        trail.append((old, new))
        seen |= old | new
        G = nx.Graph()
        G.add_nodes_from(old | new)
        G.add_edges_from((p, q) for p in old | new for q in plane(p) if q in old | new)
        parts = list(nx.connected_components(G))
        lone = len(parts) == 2 and all(single(old & p, new & p) for p in parts)
        met |= not lone
        if met and lone:
            return first, (old, new), len(trail), seen | {q for p in seen for q in plane(p)}
        check(len(trail) < 20, "no separation")


def single(a, b):
    if len(a) != 2 or len(b) != 2:
        return False
    (p, q), (r, s) = sorted(a), sorted(b)
    move, bar = (r[0]-p[0], r[1]-p[1]), (q[0]-p[0], q[1]-p[1])
    return move == (s[0]-q[0], s[1]-q[1]) and sorted(map(abs, move)) == [0, 1] == sorted(map(abs, bar)) and move[0]*bar[0]+move[1]*bar[1] == 0


def network(job):
    A, row, twin, courses = job
    A = A.astype(int)
    n, near, D = len(A), [set(map(int, np.flatnonzero(r))) for r in A], distances(A)
    check(flat(A) == row["closed"], "surface", row["name"])

    def world(near):
        shared = lambda u, w: len(near[u] & near[w])
        close = [near[v] | {w for u in near[v] for w in near[u] if w != v and shared(v, w) >= 2} for v in range(len(near))]
        on = {(u, v): [w for w in near[v] if w != u and shared(u, w) == 1] for v in range(len(near)) for u in near[v]}
        return close, on

    def walk(near):
        """Life of every particle keyed by its first four dots."""
        close, on = world(near)
        out = {}
        for u in range(len(near)):
            for v, x in product(near[u], near[u]):
                if x <= u or x == v or x in near[v]:
                    continue
                for y in near[v] & near[x]:
                    if y == u or y in near[u] or len(near[v] & near[x]) != 2 or len(near[u] & near[y]) != 2:
                        continue
                    at, old, new, t = (u, x, v, y), frozenset((u, x)), frozenset((v, y)), 0
                    while t < 200:
                        old, new = advance(old, new, close.__getitem__)
                        p, q = on[at[0], at[2]], on[at[1], at[3]]
                        if not (len(p) == len(q) == 1 and p != q and new == {p[0], q[0]} and q[0] in near[p[0]]):
                            break
                        at, t = (at[2], at[3], p[0], q[0]), t+1
                    out[u, x, v, y] = t, {*at, *p, *q}
        return out, close
    lone, close = walk(near)
    check(sorted(t for t, _ in lone.values()) == sorted(row["life"]), "life", row["name"])
    result = dict(closed=row["closed"], life=[t for t, _ in lone.values()])
    if not row["closed"]:
        bent = {v for u in range(n) for w in near[u] if abs(curvature(D, [np.array(sorted(q)) for q in near], u, w)) > 1e-7 for v in (u, w)}
        dead = [bool((dots | {w for d in dots for w in close[d]}) & bent) for t, dots in lone.values() if t < 40]
        check(sum(dead) == sum(b for b, t in zip(row["near"], row["life"]) if t < 40), "deaths", row["name"])
        return dict(result, dead=dead)
    T = [set(map(int, np.flatnonzero(r))) for r in twin]
    check([len(q) for q in T] == [len(q) for q in near] and nx.is_connected(nx.from_numpy_array(twin)), "twin", row["name"])
    result["twin"] = [t for t, _ in walk(T)[0].values()]
    check(sorted(result["twin"]) == sorted(row["twin"]), "twin life", row["name"])
    _, on = world(near)
    hits = np.zeros((13, 4), int)
    for v in range(n):
        for a, b in product(near[v], near[v]):
            if a == b or on[a, v] == [b]:
                continue
            # Carry a frame (dot, next along x, next along y) over the sheet by breadth.
            frame, todo = {(0, 0): (v, a, b)}, [(0, 0)]
            while todo:
                i, j = todo.pop(0)
                w, p, q = frame[i, j]
                back, down = on[p, w][0], on[q, w][0]
                corner = lambda r, s: next(iter((near[r] & near[s])-{w}))
                for place, value in (((i+1, j), (p, on[w, p][0], corner(p, q))), ((i-1, j), (back, w, corner(back, q))),
                                     ((i, j+1), (q, corner(p, q), on[w, q][0])), ((i, j-1), (down, corner(p, down), w))):
                    if max(map(abs, place)) <= 9 and place not in frame:
                        frame[place] = value
                        todo.append(place)
            for k, (first, last, ticks, room) in enumerate(courses):
                lay = lambda cells: [frame[c][0] for c in cells]
                hits[k, 0] += 1
                wide = len(set(lay(room))) == len(room)
                hits[k, 1] += wide
                if any(len(set(lay(s))) < len(s) for s in (*first, *last)):
                    continue
                old, new = map(frozenset, map(lay, first))
                for _ in range(ticks):
                    old, new = advance(old, new, close.__getitem__)
                right = old == set(lay(last[0])) and new == set(lay(last[1]))
                hits[k, 2:] += right, right and wide
    check(hits.tolist() == row["collisions"], "collisions", row["name"], hits.tolist(), row["collisions"])
    return dict(result, hits=hits)


def main():
    report, z, twins = json.loads((ROOT/"results/EXP-076/summary.json").read_text(encoding="utf-8")), np.load(ROOT/"results/EXP-075/runs.npz"), np.load(ROOT/"results/EXP-076/twins.npz")
    kinds = [("head-on", g, o) for g in (4, 5) for o in range(-2, 3)]+[("crossing", 4, o) for o in (-1, 0, 1)]
    check([list(k) for k in kinds] == report["classes"], "classes")
    courses = [course(*k) for k in kinds]
    check([c[2] for c in courses] == report["ticks"], "ticks")
    check(sorted(r["name"] for r in report["networks"]) == sorted(k[2:] for k in z.files if k.startswith("A_")), "networks")
    jobs = [(z[f"A_{r['name']}"], r, twins[r["name"]].astype(int) if r["closed"] else None, courses) for r in report["networks"]]
    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(network, jobs))
    sheets, rest = [r for r in rows if r["closed"]], [r for r in rows if not r["closed"]]
    H, share = np.array([r["hits"] for r in sheets]), lambda life: np.mean([t >= 40 for t in life]) if life else 0
    head, dead = (H[:, :10, 2].sum(1)/H[:, :10, 0].sum(1)).mean(), [d for r in rest for d in r["dead"]]
    value = dict(open_long=np.mean([share(r["life"]) for r in rest]), twin_long=np.mean([share(r["twin"]) for r in sheets]), deaths_near_bent=np.mean(dead), head_on=head)
    check(all(abs(report[k]-v) < 1e-12 for k, v in value.items()), "averages", value)
    gates = [all(min(r["life"]) == 200 for r in sheets), H[..., 1].sum() == H[..., 3].sum() and (H[..., 1] > 0).all(1).sum() >= 10 and head >= .75,
             value["open_long"] <= .25 and value["twin_long"] <= .01 and value["deaths_near_bent"] >= .95]
    check([bool(g) for g in gates] == [report[k] for k in ("H117a", "H117b", "H117c")], "gates", gates)
    print(json.dumps(dict(gates=list(map(bool, gates)), sheets=len(sheets), open=len(rest), particles=sum(len(r["life"]) for r in rows), collisions=int(H[..., 0].sum()), **{k: round(float(v), 4) for k, v in value.items()})))


if __name__ == "__main__":
    main()
