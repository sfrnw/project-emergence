"""EXP-011 audit without its engine. Transport by linear programming, cycle enumeration, own classification,
and complete enumeration of connected cubic graphs with 10 and 12 vertices as a check on the theorem."""
import csv
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import beta

DATA = Path(__file__).resolve().parents[2]/"results/EXP-011"


def check(ok, label):
    if not ok:
        raise ValueError(label)


def curvature(g, u, v):
    """Equal degrees make optimal transport an assignment problem."""
    d = np.array([[nx.shortest_path_length(g, a, b) for b in g[v]] for a in g[u]])
    i, j = linear_sum_assignment(d)
    return 1-d[i, j].mean()


def short_cycles(g):
    """Cycles of length 3 to 5 as edge sets, grown vertex by vertex from their smallest label."""
    found = set()

    def grow(path):
        for w in g[path[-1]]:
            if w == path[0] and len(path) > 2:
                found.add(frozenset(frozenset(e) for e in zip(path, path[1:]+path[:1])))
            elif w > path[0] and w not in path and len(path) < 5:
                grow(path+[w])
    for v in g:
        grow([v])
    return found


def independent(cycles):
    return all(len(a & b) < 2 for a, b in combinations(cycles, 2))


def classify(g):
    """Ladders by their rails, tiles by their triangles and hub."""
    n = len(g)
    cycles = short_cycles(g)
    squares = [c for c in cycles if len(c) == 4]
    use = defaultdict(int)
    for c in squares:
        for e in c:
            use[e] += 1
    if n == 8 and len(squares) == 6 and nx.is_bipartite(g):
        return "P4"  # The cube is the only cubic bipartite graph on 8 vertices with six squares.
    if len(squares) == n//2 and n > 8 and len(cycles) == len(squares)+(0 if n != 10 else len([c for c in cycles if len(c) == 5])):
        rails = nx.Graph([tuple(e) for e, k in use.items() if k == 1])
        rungs = [e for e, k in use.items() if k == 2]
        if len(rungs) == n//2 and set(dict(rails.degree()).values()) == {2} and len(rails) == n:
            return {2: "P", 1: "M"}.get(nx.number_connected_components(rails), "other")+str(n//2)
    tri = [c for c in cycles if len(c) == 3]
    if n == 10 and len(tri) == 3 and len([c for c in cycles if len(c) == 5]) == 3:
        covered = {v for c in tri for e in c for v in e}
        if len(covered) == 9:
            return "tile"
    return f"other{n}"


def audit(item):
    key, nb = item
    g = nx.Graph((u, int(v)) for u, row in enumerate(nb) for v in row)
    check(len(g) == len(nb) and set(dict(g.degree()).values()) == {3}, key)
    check(independent(short_cycles(g)), key)
    action = -sum(curvature(g, u, v) for u, v in g.edges)
    parts = [g.subgraph(c).copy() for c in nx.connected_components(g)]
    kinds = sorted(classify(h) for h in parts)
    return key, action, kinds, nx.is_bipartite(g), sum(nx.triangles(g).values())//3


def enumerate_cubic(n):
    """All connected cubic graphs, reached by edge switches from one of them."""
    def label(g):
        a = nx.to_numpy_array(g)
        p = np.linalg.matrix_power(a, 4)
        return tuple(np.round(np.linalg.eigvalsh(a), 6)), tuple(sorted(map(tuple, np.sort(p, axis=1).astype(int))))
    first = nx.circular_ladder_graph(n//2)
    known, todo, seen = defaultdict(list), [first], set()
    known[label(first)].append(first)
    while todo:
        g = todo.pop()
        for (a, b), (c, d) in combinations(list(g.edges), 2):
            for x, y in ((c, d), (d, c)):
                if len({a, b, x, y}) < 4 or g.has_edge(a, x) or g.has_edge(b, y):
                    continue
                h = g.copy()
                h.remove_edges_from([(a, b), (x, y)])
                h.add_edges_from([(a, x), (b, y)])
                mark = frozenset(map(frozenset, h.edges))
                if mark in seen or not nx.is_connected(h):
                    continue
                seen.add(mark)
                key = label(h)
                if not any(nx.is_isomorphic(h, k) for k in known[key]):
                    known[key].append(h)
                    todo.append(h)
    return [g for v in known.values() for g in v]


def exhaustive(n):
    graphs = enumerate_cubic(n)
    allowed = [g for g in graphs if independent(short_cycles(g))]
    actions = [-sum(curvature(g, u, v) for u, v in g.edges) for g in allowed]
    low = [classify(g) for g, a in zip(allowed, actions) if a < -1e-9]
    return n, len(graphs), len(allowed), min(actions), low


def interval(k, n):
    return [float(beta.ppf(.025, k, n-k+1)) if k else 0., float(beta.ppf(.975, k+1, n-k)) if k < n else 1.]


def run():
    with np.load(DATA/"graphs.npz") as f:
        items = [(k, f[k].astype(int)) for k in f.files if not k.startswith("trace")]
    rows = {f"{r['arm']}_{r['n']}_{r['seed']}": r for r in csv.DictReader((DATA/"decisions.csv").open())}
    summary = json.loads((DATA/"summary.json").read_text())
    check(len(items) == len(rows) == 156 and {k for k, _ in items} == set(rows), "coverage")
    table, worst = {}, 0.
    with ProcessPoolExecutor(6) as pool:
        small = [pool.submit(exhaustive, n) for n in (10, 12)]
        for key, action, kinds, bip, tri in pool.map(audit, items, chunksize=8):
            r = rows[key]
            n = int(r["n"])
            worst = max(worst, abs(action-float(r["action"])))
            mine = "+".join(f"{kinds.count(k)}x{k}" for k in sorted(set(kinds)))
            check(mine == r["types"], (key, mine, r["types"]))
            check(int(r["components"]) == len(kinds) and int(r["triangles"]) == tri, key)
            check(r["arm"] in ("U", "B0") or len(kinds) == 1, (key, "connected"))
            check(r["arm"] in ("U", "Uc") or tri == 0, (key, "triangles"))
            check(r["arm"] not in ("B", "B0") or bip, (key, "bipartite"))
            check(action >= -n/(15 if r["arm"] == "Uc" else 10)-1e-9, (key, "bound"))
            table[key] = r["arm"], n, int(r["seed"]), action, kinds
        small = [f.result() for f in small]
    check(worst < 1e-8, worst)
    check([s[1] for s in small] == [19, 85], "Known counts of connected cubic graphs")
    check(small[0][3] > -1-1e-9 and small[0][4] == ["tile"] and small[1][3] > -12/15-1e-9, "Theorem at N=10, 12")
    p = [v for v in table.values() if v[2] < 1020]
    pick = lambda a, n: [v for v in p if v[0] == a and v[1] == n]
    lad = lambda kinds: all(k[0] in "PM" for k in kinds)
    a = {arm: dict(negative=sum(v[3] < -1e-9 for v in pick(arm, 60)), ladder_runs=sum(lad(v[4]) for v in pick(arm, 60)),
                   at_bound=sum(abs(v[3]-b) < 1e-9 for v in pick(arm, 60))) for arm, b in (("U", -6), ("Uc", -4))}
    zero = lambda a, n: [v[4][0] for v in pick(a, n) if abs(v[3]) < 1e-9]
    b = {n: (len(zero("B", n)), zero("B", n).count(k)) for n, k in ((40, "P20"), (42, "M21"))}
    g = {n: (zero("G", n).count(f"P{n//2}"), zero("G", n).count(f"M{n//2}")) for n in (40, 42)}
    split = sum(len(v[4]) > 1 for v in pick("B0", 60))
    verdict = dict(H058a=all(x["negative"] >= 18 and not x["ladder_runs"] and x["at_bound"] >= 10 for x in a.values()),
                   H058b=all(z >= 16 and z == k for z, k in b.values()), H058c=all(min(x) >= 4 for x in g.values()),
                   H058d=split >= 5)
    for h, v in verdict.items():
        check(v == summary[h]["passed"], h)
    for arm in a:
        check(np.allclose(interval(a[arm]["at_bound"], 20), summary["H058a"]["ci"][arm]), "ci")
    return dict(states=len(table), max_action_error=worst, exhaustive=[dict(n=s[0], connected_cubic=s[1], allowed=s[2],
                minimum_action=float(s[3]), negative=s[4]) for s in small], arms=a,
                bipartite={k: list(v) for k, v in b.items()}, both_types={k: list(v) for k, v in g.items()},
                split=split, **{k: bool(v) for k, v in verdict.items()})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False, default=int))
