"""Independently replay EXP-084 development measurements from CSV and archived matrices.

The A01 shape generator and its vertex numbering are shared. Use igraph
shortest paths, sorted pair samples for transport, VF2 for exact membership,
Laplacian singular values and explicit three-step bypasses. No growth or
control sampling is repeated. Pass a directory containing the CSVs if needed.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "research/astra/A01")]
if __name__ == "__main__":
    from emergence.compute import full_speed
    full_speed()

import argparse
import csv
import gzip
from itertools import product
import json

import igraph as ig
import numpy as np
from census import candidates, quotient
from surface import shape


def require(condition, *details):
    if not condition:
        raise ValueError(details)


def rows(path):
    reader = gzip.open if path.suffix == ".gz" else open
    with reader(path, "rt", encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def check(row, **values):
    for field, value in values.items():
        raw = row[field]
        if isinstance(value, str):
            ok = raw == value
        else:
            ok = abs(float(raw) - value) < 1e-10
        require(ok, row, field, value)


def modes(g):
    # The combinatorial Laplacian is positive semidefinite.
    s = np.linalg.svd(np.asarray(g.laplacian(), float), compute_uv=False)[::-1]
    require(s[0] < 1e-10 < s[1], "unexpected nullity", s[:2])
    return s[1:9]


def bypasses(g):
    """Retain uv iff a path u-x-y-v on four distinct vertices exists."""
    neighbors = list(map(set, g.get_adjlist()))
    for u, v in g.get_edgelist():
        if any(neighbors[x] & (neighbors[v] - {u}) for x in neighbors[u] - {v}):
            yield u, v


def pairs(g):
    d = np.asarray(g.distances())
    return d[np.triu_indices(len(d), k=1)]


def catalog(n, table):
    refs = {}
    for deck in candidates(n):
        if not deck.admissible:
            continue
        key = deck.key
        g = ig.Graph(n, list(quotient(deck).edges))
        require(g.is_simple() and g.is_connected() and g.degree() == [4]*n, key)
        require(len(list(bypasses(g))) == 2*n, key, "clean sheet loses edges")
        spectrum = modes(g)
        check(table[key], n=n, bip=int(g.is_bipartite()), systole=deck.systole,
              shape=shape(n, deck.systole),
              **{f"mode{i}": value for i, value in enumerate(spectrum, 1)})
        refs[key] = g, spectrum, np.sort(pairs(g))
    require(len(refs) == {64: 33, 100: 60, 144: 129}[n], n)
    return refs


def measure(row, g, refs):
    n = g.vcount()
    require(g.is_connected() and g.is_simple(), row)
    d = pairs(g)
    reduced = ig.Graph(n, list(bypasses(g)))
    after = pairs(reduced)
    spectrum = modes(g)
    check(row, n=n, distance=d.mean(), low8=spectrum.mean(),
          removed=g.ecount()-reduced.ecount(), lost=np.isinf(after).mean(),
          saved=1-(d/after).mean())

    # Integral of the absolute quantile difference, in integer pair units.
    ordered = np.sort(d)
    costs = {k: int(np.abs(ordered-target).sum()) for k, (_, _, target) in refs.items()}
    hits = [k for k, cost in costs.items() if not cost and g.isomorphic_vf2(refs[k][0])]
    require(len(hits) <= 1, hits)
    check(row, exact=hits[0] if hits else "")

    def score(key):
        return np.abs(np.log(spectrum)-np.log(refs[key][1])).mean()

    check(row, oracle=score(row["parent"]) if "parent" in row else "")
    for prefix in ("", "all_"):
        pool = [k for k, (ref, _, _) in refs.items() if prefix or ref.is_bipartite() or k in hits]
        best, second = sorted({costs[k] for k in pool})[:2]
        ties = sorted(k for k in pool if costs[k] == best)
        match = hits[0] if hits else ties[0]
        values = list(map(score, ties))
        result = dict(match=match, ties="|".join(ties), cost=best/len(d),
                      margin=(second-best)/len(d), score=score(match), low=min(values), high=max(values))
        check(row, **{prefix+k: v for k, v in result.items()})


def archives(data, refs):
    records = list(rows(data / "matches.csv"))
    lookup = {(r["study"], f'{r["time"]}_{r["arm"]}_{r["index"]}'): r for r in records}
    require(len(records) == len(lookup) == 540, "duplicate or missing archives")
    for study in ("073", "074", "075", "079"):
        folder = ROOT / f"results/EXP-{study}"
        summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
        if study == "073":
            flags = {(str(r["n"]), r["seed"]): r["closed_flat"] for r in summary["networks"]}
        else:
            flags = {(arm, i): r["closed"] for arm, runs in summary["runs"].items()
                     for i, r in enumerate(runs)}
        with np.load(folder / ("runs.npz" if study == "075" else "graphs.npz")) as arrays:
            for name in arrays.files:
                if not name.startswith(("A_", "last_")):
                    continue
                row = lookup.pop((study, name))
                flag = flags[row["arm"], int(row["index"])]
                check(row, closed=str(int(bool(flag))) if row["time"] == "A" else "")
                a = arrays[name]
                require(np.array_equal(a, a.T) and np.isin(a, [0, 1]).all(), study, name)
                g = ig.Graph(len(a), list(zip(*np.nonzero(np.triu(a)))))
                measure(row, g, refs[len(a)])
        print(f"EXP-{study} verified", flush=True)
    require(not lookup, lookup.keys())


def solid(n):
    """FCC points modulo periods via the integer adjugate, with two sublattices."""
    periods = {64: np.diag([4, 4, 4]), 144: np.diag([4, 6, 6]),
               100: np.array([[4, -2, 1], [2, 4, 0], [0, 0, 5]])}[n]
    adj = np.rint(n*np.linalg.inv(periods)).astype(int)
    require(np.array_equal(adj @ periods, n*np.eye(3)), n)
    # From an FCC point to the second sublattice at (1/2,1/2,1/2)
    # in half-cell units, the four offsets differ by FCC generators.
    offsets = [(0, 0, 0), (0, -1, -1), (-1, 0, -1), (-1, -1, 0)]
    sites = [(0, 0, 0)]
    labels = {sites[0]: 0}
    edges = []
    for i, site in enumerate(sites):
        for step in offsets:
            neighbor = tuple((site + adj @ step) % n)
            if neighbor not in labels:
                labels[neighbor] = len(sites)
                sites.append(neighbor)
            edges.append((2*i, 2*labels[neighbor]+1))
    require(2*len(sites) == n, n)
    return ig.Graph(n, edges)


def controls(path, n, refs, all_controls):
    if not path.exists():
        path = path.with_suffix(".csv.gz")
    parents = {k: g for k, (g, _, _) in refs.items() if g.is_bipartite()}
    distances = {k: g.distances() for k, g in parents.items()}
    todo = set(product(parents, ("free", "parity", "local2", "local3"), (1, 2), range(24)))
    count = 0
    for row in rows(path):
        parent, kind, k, i = row["parent"], row["kind"], int(row["k"]), int(row["index"])
        check(row, n=n)
        todo.remove((parent, kind, k, i))
        original = parents[parent]
        g = original.copy()
        d = distances[parent]
        moves = json.loads(row["moves"])
        endpoints = [u for move in moves for u in move]
        require(len(moves) == k and len(set(endpoints)) == 4*k, row)
        require(all(type(u) is int and 0 <= u < n for u in endpoints), row)
        for a, b, c, e in moves:
            require(d[a][b] == d[c][e] == 1, row)
            lengths = (d[a][e], d[b][c])
            if kind.startswith("local"):
                require(lengths == (int(kind[-1]),)*2, row, lengths)
                if kind == "local2":
                    require(d[a][c] == d[b][e] == 1, row)
                else:
                    # Opposite end edges on a two-square strip share a middle edge.
                    x = set(original.neighbors(a)) & set(original.neighbors(c))
                    y = set(original.neighbors(b)) & set(original.neighbors(e))
                    require(any(d[u][v] == 1 for u in x for v in y), row)
            else:
                require(min(lengths) > 3, row, lengths)
            g.delete_edges([(a, b), (c, e)])
            g.add_edges([(a, e), (b, c)])
        require(g.is_simple() and g.is_connected() and g.degree() == [4]*n, row)
        if kind in ("parity", "local3"):
            require(g.is_bipartite(), row)
        if all_controls or i == 0:
            measure(row, g, refs)
            count += 1
    require(not todo, "missing controls", len(todo))
    print(f"N={n} verified control moves and {count} control measurements", flush=True)


def stress_checks(path, refs):
    parents = {key: (g, g.distances()) for bank in refs.values()
               for key, (g, _, _) in bank.items() if g.is_bipartite()}
    todo = set(product(parents, ("any", "odd", "two", "three"), range(24)))
    size = len(todo)
    for row in rows(path):
        key, kind = row["parent"], row["kind"]
        todo.remove((key, kind, int(row["rep"])))
        original, distances = parents[key]
        n = original.vcount()
        (a, b, c, e), = json.loads(row["moves"])
        require(len({a,b,c,e}) == 4 and min(a,b,c,e) >= 0 and max(a,b,c,e) < n, row)
        require(distances[a][b] == distances[c][e] == 1, row)
        lengths = distances[a][e], distances[b][c]
        require(min(lengths) >= 2, row)
        if kind in ("two", "three"):
            require(lengths == ({"two":2, "three":3}[kind],)*2, row)
        if kind == "odd":
            require(all(length % 2 for length in lengths), row)
        g = original.copy()
        g.delete_edges([(a,b),(c,e)])
        g.add_edges([(a,e),(c,b)])
        require(g.is_simple() and g.is_connected() and g.degree() == [4]*n, row)
        core = ig.Graph(n, list(bypasses(g)))
        after = pairs(core)
        check(row, n=n, d1=lengths[0], d2=lengths[1],
              saved=1-(pairs(g)/after).mean(), lost=np.isinf(after).mean(),
              removed=g.ecount()-core.ecount())
    require(not todo, "missing stress rows", len(todo))
    print(f"Verified {size} stress measurements", flush=True)


def main(data, all_controls=False):
    entries = list(rows(data / "catalog.csv"))
    table = {r["key"]: r for r in entries}
    require(len(table) == len(entries), "duplicate catalog entry")
    refs = {n: catalog(n, table) for n in (64, 100, 144)}
    require(len(table) == sum(map(len, refs.values())), "catalog length")
    archives(data, refs)
    fixtures = list(rows(data / "solids.csv"))
    require(sorted(int(r["n"]) for r in fixtures) == sorted(refs), "solid sizes")
    for row in fixtures:
        n = int(row["n"])
        measure(row, solid(n), refs[n])
    print("All three solids verified", flush=True)
    for n in refs:
        controls(data / f"controls{n}.csv", n, refs[n], all_controls)
    stress_checks(data / "stress.csv", refs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, nargs="?", default=ROOT / "research/geometry/matched/data")
    parser.add_argument("--all-controls", action="store_true",
                        help="Measure every control instead of the first replicate per group and parent")
    args = parser.parse_args()
    main(args.data, args.all_controls)
