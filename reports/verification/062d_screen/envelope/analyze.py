"""Exact finite lower envelopes under the frozen cdf1d3d comparison."""
from fractions import Fraction as Q
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import screen

G = Q(21, 5)
GROUPS = ("adjacent", "separated")


def lines_for(key, row):
    archive, n, seed = key.split("/")
    with np.load(screen.ROOT / f"results/EXP-062{archive}/final_graphs.npz") as z:
        graph = nx.from_numpy_array(z[f"coupled_2p_N{n}_s{seed}__A"])
    distances = nx.floyd_warshall_numpy(graph).astype(int)
    r, _ = screen.curvature(graph, distances)
    mu = [sum(r[j] for j in graph[i])/graph.degree[i] for i in graph]
    base = Q(row["bulk"])
    lines = {k: [] for k in GROUPS}
    for i, j in combinations(graph, 2):
        d = int(distances[i, j])
        lines[GROUPS[int(d > 1)]].append(
            (-G*(mu[i]+mu[j]), base-G*(r[i]+r[j]), (key, i, j, d)))
    for k in GROUPS:
        assert minimum(lines[k], Q(2)) == Q(row["neighbor"][k])
    return lines


def minimum(lines, x):
    return min(a*x+b for a, b, _ in lines)


def hull(lines):
    """Minimum of affine functions, slopes decreasing along the real axis."""
    slopes = {}
    for a, b, witness in lines:
        if a not in slopes or b < slopes[a][0]:
            slopes[a] = (b, witness)
    out = []
    for a in sorted(slopes, reverse=True):
        b, witness = slopes[a]
        while out:
            prev, (m, c, _) = out[-1]
            cross = (b-c)/(m-a)
            if prev is None or cross > prev:
                break
            out.pop()
        out.append((cross if out else None, (a, b, witness)))
    while len(out) > 1 and out[1][0] <= 0:
        out.pop(0)
    out[0] = (Q(0), out[0][1])
    return out


def active(parts, x):
    return next(line for start, line in reversed(parts) if start <= x)


def cuts(parts):
    """Split at changes of witness and zeros of the difference."""
    points = sorted({x for p in parts for x, _ in p})
    result = set(points)
    for lo, hi in zip(points, points[1:]+[None]):
        (a, b, _), (c, d, _) = (active(p, lo) for p in parts)
        if a != c:
            root = (d-b)/(a-c)
            if lo < root and (hi is None or root < hi):
                result.add(root)
    return result


def compare(collection):
    if not collection or any(not v for g in collection.values() for v in g):
        return {"missing": True}
    parts = {n: [hull(lines) for lines in groups] for n, groups in collection.items()}
    points = sorted(set.union(*(cuts(p) for p in parts.values())))
    cells = []
    for lo, hi in zip(points, points[1:]+[None]):
        for label, x in [(f"{{{lo}}}", lo),
                         (f"({lo},{hi if hi is not None else 'inf'})",
                          (lo+hi)/2 if hi is not None else lo+1)]:
            margins = {}
            for n, groups in collection.items():
                values = []
                for p, lines in zip(parts[n], groups):
                    a, b, w = active(p, x)
                    value = a*x+b
                    assert value == minimum(lines, x)
                    assert (a, b, w) in lines
                    if hi is None and x > lo:
                        assert a == min(line[0] for line in lines)
                    values.append(value)
                margins[n] = values[1]-values[0]
            cells.append(dict(cell=label, sample=x, margins=margins,
                              contact=all(v > 0 for v in margins.values())))
    return {"envelopes": parts, "cells": cells,
            "strict": [r["cell"] for r in cells if r["contact"]]}


def controls():
    a, b = (Q(1), Q(0), "a"), (Q(0), Q(1), "b")
    assert compare({"test": [[a], [b]]})["strict"] == ["{0}", "(0,1)"]
    assert compare({"test": [[a], [a]]})["strict"] == []
    assert hull([a, b, (Q(1), Q(1), "c")]) == [(0, a), (1, b)]
    assert compare({"test": [[], [b]]}) == {"missing": True}


def main():
    start = perf_counter()
    controls()
    rows = json.loads((HERE.parent/"results.json").read_text())["graphs"]
    data = {key: lines_for(key, row) for key, row in rows.items()}
    output = {}
    for scope in ("restricted", "all", "b/48/5"):
        collection = {}
        for n in ([48] if scope == "b/48/5" else [36, 48]):
            keys = [k for k, row in rows.items() if row["n"] == n and
                    (scope == "all" or k == scope or (scope == "restricted" and row["restricted"]))]
            collection[n] = [[line for k in keys for line in data[k][g]] for g in GROUPS]
        output[scope] = compare(collection)
        print(scope, output[scope].get("strict", "missing"))
    with (HERE/"results.json").open("x", encoding="utf-8") as file:
        json.dump(output, file, indent=2, default=str)
        file.write("\n")
    print(f"{perf_counter()-start:.2f} seconds")


if __name__ == "__main__":
    main()
