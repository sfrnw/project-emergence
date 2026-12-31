"""Independent mask sweep, support assignment and exterior accounting."""
from collections import Counter
from functools import cache
from itertools import combinations, permutations
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment


@cache
def transport(d, e, one, two):
    # Rows i, j, neighbors of i. Columns j, i, neighbors of j.
    dist = np.full((d+1, e+1), 3, dtype=int)
    dist[0, :] = 2
    dist[:, 0] = 2
    dist[:, 1] = 1
    dist[1, :] = 1
    dist[:2, :2] = [[1, 0], [0, 1]]
    for i, j in one:
        dist[2+i, 2+j] = 1
    for i, j in two:
        assert dist[2+i, 2+j] == 3
        dist[2+i, 2+j] = 2
    left = np.repeat(np.arange(d+1), [d*e]+[e]*d)
    right = np.repeat(np.arange(e+1), [d*e]+[d]*e)
    matrix = dist[np.ix_(left, right)]
    r, c = linear_sum_assignment(matrix)
    units, rem = divmod(int(matrix[r, c].sum())*120, len(left))
    assert not rem
    return (120-units)**2


@cache
def local(d, e, mode, flags):
    # Enumerate matchings explicitly, excluding unshared shortcuts.
    sources, targets = set(range(d-1)), set(range(e-1))
    fixed = []
    if mode == "tip":
        return transport(d, e, (), tuple((0, t) for t in range(flags)))
    if mode == "arm":
        # Index 0 on the left denotes v.
        sources.remove(0)
        targets -= set(range(len(flags)))
        two = tuple((0, t) for t in range(len(flags)))
        for t, shared in enumerate(flags):
            if shared:
                fixed.append((sources.pop(), t))
    else:
        # Index 0 denotes p and q, respectively.
        sources.remove(0)
        targets.remove(0)
        two = ((0, 0),)
        if flags[0]:
            fixed.append((0, targets.pop()))
        if flags[1]:
            fixed.append((sources.pop(), 0))
    return min(transport(d, e, tuple(fixed)+tuple(zip(xs, ys)), two)
               for size in range(len(sources)+1)
               for xs in combinations(sources, size)
               for ys in permutations(targets, size))


def evaluate(d, e, neighbors, defects, outer):
    A, B = range(d-1), range(d-1, d+e-2)
    deg = [4 if i not in defects else (5 if i in A else 3) for i in range(len(neighbors))]
    charges = []
    for z, group in ((d, A), (e, B)):
        charges.append(local(2, z, "tip", sum(bool(neighbors[i]) for i in group)))
    tip = sum(charges)
    arms = sum(local(d if i in A else e, deg[i], "arm",
                     tuple(sorted(len(neighbors[j]) > 1 for j in js)))
               for i, js in enumerate(neighbors))
    mid = sum(local(deg[i], deg[j], "middle", (len(neighbors[j]) > 1, len(neighbors[i]) > 1))
              for i in A for j in neighbors[i])
    # Take the most possible joint debits and replace two separate costs with one.
    ends = [(deg[i], deg[i]-len(neighbors[i])-1, False) for i in defects]
    ends.extend((k, k, True) for k in outer)
    potential = sum(a != b and (s or t) for (a, _, s), (b, _, t) in combinations(ends, 2))
    n3, n5 = [sum(count for k, count, _ in ends if k == a) for a in (3, 5)]
    both = min(n3, n5, potential)
    def off(d1, d2):
        return min(transport(d1, d2, tuple((i, i) for i in range(t)), ())
                   for t in range(min(d1, d2)))
    outside = (n3-both)*off(3, 4)+(n5-both)*off(4, 5)+both*off(3, 5)
    return tip, arms, mid, outside


def sweep(d, e):
    vertices = range(d+e-2)
    edges = [(i, j) for j in range(d-1, d+e-2) for i in range(d-1)]
    count = Counter()
    budget = 4-abs(d-4)-abs(e-4)
    for mask in range(2**len(edges)):
        adj = [set() for _ in vertices]
        for k, (i, j) in enumerate(edges):
            if mask & (1 << k):
                adj[i].add(j)
                adj[j].add(i)
        if any(len(s) > 2 for s in adj) or any(len(s & t) > 1 for s, t in combinations(adj, 2)):
            continue
        for inside in range(budget+1):
            for tagged in combinations(vertices, inside):
                for fives in range(budget-inside+1):
                    outside = [5]*fives+[3]*(budget-inside-fives)
                    count[sum(evaluate(d, e, adj, tagged, outside))] += 1
    return count


def check():
    root = Path(__file__).parent
    records = json.loads((root / "bounds.json").read_text())
    for name in ("3-4", "3-5", "4-4", "4-5"):
        d, e = map(int, name.split("-"))
        scores = sweep(d, e)
        saved = records[name]
        assert dict(scores) == {int(k): n for k, n in saved["histogram"].items()}
        assert (scores.total(), min(scores), scores[min(scores)]) == (
            saved["cases"], saved["minimum"]["cost"], saved["ties"])
        assert saved["below_target"] == sum(n for k, n in scores.items() if k < 360)
        print(name, scores.total(), min(scores), scores[min(scores)])
    # Recover the 64-site example directly from periodic coordinates and edge edits.
    graph = [{8*((x+dx)%8)+(y+dy)%8 for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]}
             for x in range(8) for y in range(8)]
    for i, j in [(0, 7), (0, 8), (0, 56), (18, 26), (0, 18)]:
        graph[i] ^= {j}
        graph[j] ^= {i}
    a, b = [sorted(graph[u]-{0}) for u in sorted(graph[0])]
    sites = a+b
    adj = [{sites.index(j) for j in graph[i] if j in sites} for i in sites]
    assert all(len(graph[i]) == 4 for i in sites+[1, 18])
    assert sorted(len(s) for s in graph if len(s) != 4) == [2, 3, 3, 3, 3]
    parts = evaluate(4, 4, adj, (), [3]*4)
    saved = json.loads((root.parent / "curvature/checked.json").read_text())["N64"]
    from fractions import Fraction
    actual = [0]*4
    for edge, k in saved["nonzero"].items():
        i, j = map(int, edge.split("-"))
        group = 0 if 0 in (i, j) else 1 if {1, 18} & {i, j} else 2 if i in sites and j in sites else 3
        actual[group] += (120*Fraction(k))**2
    assert all(x <= y for x, y in zip(parts, actual)) and sum(actual) == 14400*Fraction(saved["K"])
    print("Grid lower", parts, "actual", list(map(int, actual)))


if __name__ == "__main__":
    check()
