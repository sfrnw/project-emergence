"""Tables, explicit routes and independent recomputation. Rerunning compares with the archive."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
import json
import sys
import time
import networkx as nx
from grid_check import FIRST, HERE, SECOND, SIZES, Grid, canonical, pairs, routes, screen

PEAK = Q(13559, 180)


def table(rows, L):
    """Peak, neighbor distance to site 0 and to the positive neighbor, with multiplicity."""
    c = Counter((r["H"], canonical(r["positive"], r["negative"], L)) for r in rows
                if r["distance"] <= 2 or r["gap"] <= 3)
    far = {r["H"] for r in rows if r["distance"] > 2 and r["gap"] > 3}
    return [[str(h), list(q), n] for (h, q), n in sorted(c.items())], sorted(map(str, far))


def supported(grid, nodes, p):
    """Enumerate simple paths directly on the backward graph."""
    G = grid.back.copy()
    zero, t = grid.N-1, grid.flip(p)
    G.add_edges_from((zero, grid.flip(q)) for q in nodes if q != p)
    return any(len(path) in (3, 4) for path in nx.all_simple_paths(G, zero, t, cutoff=3))


def one_size(L):
    grid = Grid(L)
    below, least = screen(L)
    assert below == {(1, 0, 1): 72} and least == 76
    rows = pairs(grid)
    for r in rows:
        nodes = tuple(sorted((r["positive"], r["negative"])))
        assert grid.second_opinion(nodes) == grid.energy(nodes)
    near, far = table(rows, L)
    best = min(r["H"] for r in rows)
    result = dict(L=L, pairs=len(rows), minimum=str(best),
                  minimizers=sorted([list(r["positive"]), list(r["negative"])] for r in rows if r["H"] == best),
                  near=near, far=far)
    if L > 6:
        paths, missing = routes(grid, FIRST+SECOND, PEAK)
        assert missing == 0 and len(paths) == 56
        states = {x for p in paths for x in p}
        for s, nodes in states:
            assert grid.second_opinion(nodes) == grid.energy(nodes)
        moves = {(a, b) for p in paths for a, b in zip(p, p[1:])}
        for (s, a), (t, b) in moves:
            if s != t:
                assert a == b and grid.energy(a)[0][1] == grid.energy(a)[0][-1]
            else:
                (q,) = set(a) ^ set(b)
                assert supported(grid, a, q)
        assert all(max(map(grid.height, p)) == PEAK for p in paths)
        wedges = {max(grid.energy(n)[0][s] for s, n in p) for p in paths}
        result.update(paths=paths, states=len(states), moves=len(moves), wedge_peaks=sorted(wedges))
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    begin = time.perf_counter()
    with ProcessPoolExecutor(4) as pool:
        data = list(pool.map(one_size, SIZES))
    print(f"{time.perf_counter()-begin:.1f} s", file=sys.stderr)
    text = json.loads(json.dumps(data))
    out = HERE/"checks.json"
    if out.exists():
        assert json.loads(out.read_text(encoding="utf8")) == text
    else:
        out.write_text(json.dumps(data, separators=(",", ":"))+"\n", encoding="utf8")
    for d in data:
        print(d["L"], d["pairs"], d["minimum"], d["minimizers"], d["far"], d.get("states"), d.get("moves"), d.get("wedge_peaks"))
    print("tables equal from 8", all(d["near"] == data[1]["near"] and d["far"] == data[1]["far"] for d in data[1:]))
    print("paths equal from 8", all(d["paths"] == data[1]["paths"] for d in data[1:]))
    for row in data[1]["near"]:
        print(row)
