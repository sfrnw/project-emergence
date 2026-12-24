"""EXP-018 audit. Surfaces from own square lists, chi by counting cells, Ising sums over all states."""
import csv
import json
from collections import Counter
from pathlib import Path

import networkx as nx
import numpy as np

from check_011 import check
from emergence.compute import full_speed

DATA = Path(__file__).resolve().parents[2]/"results/EXP-018"


def cells(nb):
    n = len(nb)
    a = np.zeros((n, n), np.int64)
    a[np.repeat(np.arange(n), 4), np.asarray(nb).ravel()] = 1
    check(np.array_equal(a, a.T) and (a.sum(1) == 4).all(), "degree")
    two = a @ a
    np.fill_diagonal(two, 0)
    check(two.max() <= 2 and not (two*a).any(), "common neighbors")
    g = nx.from_numpy_array(a)
    check(nx.is_connected(g) and nx.is_bipartite(g), "connected and bipartite")
    s = a*(two @ a-3*a)
    faces = set()
    for u, w in zip(*np.nonzero(np.triu(two == 2))):
        faces.add(frozenset((int(u), int(w), *map(int, np.flatnonzero(a[u] & a[w])))))
    check(4*len(faces) == np.triu(s).sum(), "each square seen from both diagonals")
    return a, s, faces


def examine(nb):
    a, s, faces = cells(nb)
    n, up = len(a), np.triu(a) > 0
    even, links = bool((s[up] % 2 == 0).all()), int((s[up] == 0).sum())
    h = nx.from_numpy_array(((s > 0) & (a > 0)).astype(int))
    parts, chi = [], 0
    for c in nx.connected_components(h):
        sub = h.subgraph(c)
        inside = sum(1 for q in faces if q <= c)
        x = len(c)-sub.number_of_edges()+inside
        chi += x
        if len(c) > 1 and all(s[u, v] == 2 for u, v in sub.edges) and min(dict(sub.degree()).values()) >= 3:
            corners = sum(k == 3 for k in dict(sub.degree()).values())
            check(corners == 4*x, "corners")
            parts.append((len(c), x))
    return even, links, chi, sorted(parts, reverse=True)


def all_states(nb, t):
    """ln of the mean over all states of prod(1 + t s s'), with the first spin fixed, in blocks."""
    n = len(nb)
    edges = [(u, int(v)) for u in range(n) for v in nb[u] if u < v]
    low = 18
    bits = 1-2*((np.arange(2**low)[:, None] >> np.arange(low)) & 1).astype(np.int8)
    inner = np.zeros(2**low, np.int16)
    cross = [(u, v) if u < low else (v, u) for u, v in edges if (u < low) != (v < low)]
    for u, v in edges:
        if u < low and v < low:
            inner += bits[:, u]*bits[:, v]
    j, total = np.arctanh(t), 0.
    for high in range(2**(n-low-1)):
        top = [1-2*((high >> k) & 1) for k in range(n-low-1)]+[1]
        e = inner.astype(np.int32)+sum(top[u-low]*top[v-low] for u, v in edges if u >= low and v >= low)
        for u, v in cross:
            e += bits[:, u]*top[v-low]
        total += np.exp(j*e).sum()
    return float(np.log(total)-(n-1)*np.log(2)-len(edges)*np.log(np.cosh(j)))


def run():
    import sys
    sys.path.insert(0, str(DATA.parents[1]/"experiments/EXP-018"))
    import exact_bits as b
    summary = json.loads((DATA/"summary.json").read_text())
    rows = {f"{r['rule']}_{r['n']}_{r['seed']}": r for r in csv.DictReader((DATA/"decisions.csv").open())}
    even = holds = 0
    largest, total = {}, Counter()
    with np.load(DATA/"graphs.npz") as z:
        check(set(z.files) == set(rows) and len(rows) == 32, "coverage")
        for key, r in rows.items():
            e, links, chi, parts = examine(z[key].astype(int))
            check(e == (r["even"] == "True") and links == int(r["long_links"]) and [p[0] for p in parts] == json.loads(r["sizes"]), key)
            check((parts[0][0] if parts else 0) == int(r["largest"]), key)
            if e:
                check(links == 2*chi and float(r["chi"]) == chi, (key, links, chi))
            if r["rule"] == "bits":
                even += e
                holds += e and links == 2*chi
                total.update({2: "sphere", 1: "projective", 0: "flat"}[p[1]] for p in parts)
            largest.setdefault((r["rule"], int(r["n"])), []).append(int(r["largest"]))
    weights = list(csv.DictReader((DATA/"weights.csv").open()))
    # Independent sums for one flat surface and one other graph at N = 26.
    flat = next(nb for k, nb in b.catalog(26, 6) if k == "surface")
    other = next(nb for k, nb in b.catalog(26, 6) if k == "chain")
    gap = max(abs(all_states(nb, t)-b.log_ising(nb, t)) for nb in (flat, other) for t in (.2, .6))
    check(gap < 1e-9, gap)
    med = {k: float(np.median(largest[k, 196])) for k in ("bits", "two-square")}
    small = {n: sum(x <= .15*n for x in largest["bits", n]) for n in (196, 400)}
    verdict = dict(H065a=all(float(r["margin"]) > 1e-9 for r in weights if float(r["ratio"]) > 0)
                   and all(float(r["margin"]) < -1e-9 for r in weights if float(r["ratio"]) == 0) and len(weights) == 36,
                   H065b=even >= 20 and holds == even, H065c=min(small.values()) >= 7, H065d=med["two-square"] >= 2*med["bits"])
    for h, v in verdict.items():
        check(bool(v) == summary[h]["passed"], h)
    return dict(even_states=even, identity_holds=holds, pieces=dict(total), small=small, median_largest=med, ising_difference=gap,
                smallest_margin=min(float(r["margin"]) for r in weights if float(r["ratio"]) > 0), **{h: bool(v) for h, v in verdict.items()})


if __name__ == "__main__":
    full_speed()
    print(json.dumps(run(), indent=2, default=float))
