"""Deterministic independent challenges of the count. No Monte Carlo claims."""
from collections import Counter
import csv
from fractions import Fraction
import json
from pathlib import Path
import random
import sys

import networkx as nx
import numpy as np
from scipy.optimize import linear_sum_assignment

import frames
import pairs

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent))
import cooling
sys.path.pop(0)


def transport():
    # Keep both centers and all distance-two routes in the full eight-token optimum.
    rows = []
    for s in range(4):
        g = nx.Graph([(0, 1)] + [(0, i) for i in range(2, 5)]
                     + [(1, i) for i in range(5, 8)] + [(2+i, 5+i) for i in range(s)])
        left, right = [0]*4+list(g[0]), [1]*4+list(g[1])
        matrix = np.array([[nx.shortest_path_length(g, u, v) for v in right] for u in left])
        assert (matrix == 2).any()
        cost = int(matrix[linear_sum_assignment(matrix)].sum())
        assert cost == 12-2*s
        rows.append(dict(cross_pairs=s, cost_eighths=cost))
    return rows


def fixtures():
    for name, g, signs in cooling.fixtures():
        labels = dict(zip(g, range(len(g))))
        yield name, nx.relabel_nodes(g, labels), {labels[u]: v for u, v in signs.items()}
    for side in (6, 12):
        grid = nx.grid_2d_graph(side, side, periodic=True)
        g = nx.disjoint_union(grid, grid)
        g.add_edge(0, side**2)
        yield "bridge_"+str(side), g, {v: (-1)**c for v, c in nx.bipartite.color(g).items()}


def archived():
    for suite, count in (("EXP-036", 64), ("EXP-038", 48)):
        with np.load(ROOT/"results"/suite/"final_graphs.npz") as data:
            keys = sorted(k[2:] for k in data if k.startswith("A_"))
            assert len(keys) == count
            for key in keys:
                a = data["A_"+key]
                s = data["S_"+key].ravel()
                assert np.isin(a, (0, 1)).all() and not a.diagonal().any()
                assert np.array_equal(a, a.T) and len(a) == len(s)
                g = nx.from_numpy_array(a, edge_attr=None)
                yield suite+"/"+key, g, dict(enumerate(map(int, s)))


def independent_good(g):
    # Enumerate squares as opposite pairs, without the frame routine.
    corners = {v: Counter() for v in g}
    for v in g:
        for w in nx.single_source_shortest_path_length(g, v, cutoff=2):
            if w == v:
                continue
            common = sorted(set(g[v]).intersection(g[w]))
            for i, x in enumerate(common):
                for y in common[i+1:]:
                    corners[v][x, y] += 1
    return {v for v in g if len(g[v]) == 4 and len(corners[v]) == 4
            and all(a == 1 for a in corners[v].values())
            and all(sum(x in edge for edge in corners[v]) == 2 for x in g[v])}


def check(g, signs, gap, seed, reverse):
    code = frames.encode(g, signs, random.Random(seed), reverse)
    recovered, spins = frames.decode(code)
    assert set(g) == set(recovered) and spins == signs
    assert {frozenset(e) for e in recovered.edges} == {frozenset(e) for e in g.edges}
    good = independent_good(g)
    x, y = code["full"]
    assert len(x) == len(y) == 8*len(good)
    assert set(code["labels"][:len(good)]) == good
    boundary = len(list(nx.edge_boundary(g, good)))
    components = nx.number_connected_components(g.subgraph(good))
    h, c = len(code["tags"]), len(code["images"])
    closed = pairs.components(x, y)
    errors = sum(x[y[i]] != y[x[i]] for i in range(len(x)))
    b = len(g)-len(good)
    D = sum(len(g[v]) for v in set(g)-good)
    assert b <= 68*gap and D <= 273*gap
    assert len(code["fringe"]) <= D and 6*len(code["improper"]) <= gap
    assert h == 4*boundary <= 4*D
    assert closed <= c <= 8*components <= 8*(1+D)
    assert errors <= 2*h
    assert len({len(cycle) for cycle in pairs.cycles(x)}) <= errors+closed
    if gap:
        j = int(2*gap)
        assert j >= 1 and c <= 2200*j and errors <= 2200*j and h <= 1100*j
    else:
        assert b == h == errors == 0 and c <= 8
    return b, components, h, c, closed, errors


def run():
    with (HERE.parent/"defects.csv").open(newline="", encoding="utf-8") as file:
        baseline = {r["graph"]: Fraction(r["gap"]) for r in csv.DictReader(file)}
    rows = []
    for i, (name, g, signs) in enumerate([*fixtures(), *archived()]):
        gap = (baseline[name] if name in baseline
               else Fraction(cooling.audit(name, g, signs)["gap"]))
        assert nx.is_connected(g) and set(signs.values()) <= {-1, 1}
        perm = list(g)
        random.Random(73000+i).shuffle(perm)
        perm = dict(zip(g, perm))
        rebuilt = nx.Graph()
        rebuilt.add_nodes_from(sorted(g))
        rebuilt.add_edges_from(sorted(tuple(sorted((perm[u], perm[v]))) for u, v in g.edges))
        renamed = {perm[u]: s for u, s in signs.items()}
        cases = []
        for j, (graph, s) in enumerate(((g, signs), (rebuilt, renamed))):
            for reverse in (False, True):
                cases.append(check(graph, s, gap, 51000+2*i+j, reverse))
        b, components, h, c = cases[0][:4]
        assert all(row[:4] == cases[0][:4] for row in cases)
        rows.append(dict(name=name, n=len(g), gap=str(gap), bad_vertices=b,
                         good_components=components, holes=h, partial_orbits=c,
                         completed_orbits=[r[4] for r in cases],
                         errors=[r[5] for r in cases]))
    assert len(rows) == 121 and len({r["name"] for r in rows}) == 121
    assert set(baseline) <= {r["name"] for r in rows}
    assert any(r["bad_vertices"] == r["n"] for r in rows)
    assert any(r["good_components"] > 1 for r in rows)
    assert any(max(r["errors"]) > 0 for r in rows)
    assert sum(r["gap"] == "0" and r["name"].startswith("EXP") for r in rows) == 4
    return dict(pairs=pairs.run(), transport=transport(), graphs=rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    result = run()
    path = HERE/"checks.json"
    if path.exists():
        if result != json.loads(path.read_text(encoding="utf-8")):
            raise RuntimeError("Archived checks differ")
    else:
        with path.open("x", encoding="utf-8") as file:
            json.dump(result, file, indent=1)
            file.write("\n")
    print("Pairs", [(r["m"], r["labelled"], r["classes"]) for r in result["pairs"]])
    print("Transport", result["transport"])
    print("Graph inputs", len(result["graphs"]))
    for r in result["graphs"][:9]:
        print(r["name"], r["bad_vertices"], r["good_components"], r["holes"], r["errors"])
