"""Cold torus minimax in exact energy units. The site is row-major vertex zero."""
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import combinations
from math import lcm
import json
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
N = 36
LABELS = np.arange(N)
R, C = divmod(LABELS, 6)
DR = abs(R[:, None]-R)
DC = abs(C[:, None]-C)
GRID = np.minimum(DR, 6-DR)+np.minimum(DC, 6-DC)
CORE = (GRID == 1).astype(np.int32)
CORE[:, 0] = CORE[0, :] = 0
NEAR = [int(i) for i in LABELS if GRID[0, i] in (1, 2)]
SECOND = [i for i in NEAR if GRID[0, i] == 2]
BASE = np.where((R+C) % 2, 1, -1)
MASKS = range(1, 1 << len(NEAR))


def mask_of(nodes):
    return sum(1 << NEAR.index(i) for i in nodes)


def neighbors(mask):
    return [v for j, v in enumerate(NEAR) if mask & (1 << j)]


TARGET = mask_of(set(NEAR)-set(SECOND)), -1
PRIMARY = mask_of((7, 11, 31)), 1
STARTS = [(mask_of(triple), 1) for triple in combinations(SECOND, 3)]


def adjacency(mask):
    A = CORE.copy()
    ids = neighbors(mask)
    A[0, ids] = A[ids, 0] = 1
    return A


@lru_cache(maxsize=60000)
def curvature(block):
    # First row/column are the endpoints. Expand rational marginals to unit copies.
    du, dv = len(block)-1, len(block[0])-1
    m = lcm(du, dv)
    a = np.repeat(np.arange(du+1), [m]+[m//du]*du)
    b = np.repeat(np.arange(dv+1), [m]+[m//dv]*dv)
    cost = np.asarray(block, dtype=np.int64)[a[:, None], b]
    x, y = linear_sum_assignment(cost)
    assert len(x) == len(set(y)) == len(y) == 2*m
    # Matched costs are integers. Verify dual feasibility via differences
    # on the small row support. For a matched i,j impose u_k-u_i <= c_kj-c_ij.
    c = np.asarray(block, dtype=np.int64)
    lhs, rhs = a[x], b[y]
    D = np.full((du+1, du+1), 1000, dtype=np.int64)
    np.minimum.at(D, lhs, (c[:, rhs]-c[lhs, rhs]).T)
    u = np.zeros(du+1, dtype=np.int64)
    for _ in range(du):
        u = np.minimum(u, (u[:, None]+D).min(axis=0))
    v = (c-u[:, None]).min(axis=0)
    assert np.all(u[:, None]+v <= c)
    assert np.all(u[lhs]+v[rhs] == c[lhs, rhs])
    return 1-Q(int(cost[x, y].sum()), 2*m)


def evaluate(A, signs, site):
    A2 = A@A
    # On opposite lazy supports every distance is at most three via the edge.
    D = np.where(A, 1, np.where(A2, 2, 3))
    np.fill_diagonal(D, 0)
    sc = int(np.triu(np.maximum(A2-2, 0)**2, 1).sum())
    wedges = int(np.triu(A2, 1).sum())
    supports = [(i, *map(int, np.flatnonzero(row))) for i, row in enumerate(A)]
    ks = {}
    for i, j in zip(*np.nonzero(np.triu(A, 1))):
        x, y = supports[i], supports[j]
        block = tuple(tuple(row) for row in D[np.ix_(x, y)].tolist())
        ks[int(i), int(j)] = curvature(block)
    W = {}
    for spin in (-1, 1):
        s = signs.copy()
        s[site] = spin
        W[spin] = 32*N+4*wedges+14*int(s @ A @ s)
    K = sum((k*k for k in ks.values()), Q())
    return W, K, sc, ks


def state_data():
    values, links, parts = {"W": {}, "H": {}}, {}, {}
    for m in MASKS:
        A = adjacency(m)
        w, k, sc, _ = evaluate(A, BASE, 0)
        parts[m] = k, sc
        A2 = A@A
        A3 = A2@A
        for sign in (-1, 1):
            node = (m, sign)
            values["W"][node] = w[sign]
            values["H"][node] = w[sign]+10*k+2*sc
            links[node] = [(m, -sign)]
            # Exclude non-simple walks 0-i-0-j and 0-j-i-j, counting 0-j-0-j once.
            for bit, j in enumerate(NEAR):
                via3 = A3[0, j]-A[0, j]*(A2[0, 0]+A2[j, j]-1)
                assert via3 >= 0
                if A2[0, j] or via3:
                    links[node].append((m ^ (1 << bit), sign))
    assert all(x in links[y] for x in links for y in links[x])
    assert values["H"][TARGET] == values["W"][TARGET] == 0
    assert all(values["W"][s] == 16 for s in STARTS)
    return values, links, parts


def minimax(weights, links):
    best = {TARGET: weights[TARGET]}
    heap = [(best[TARGET], TARGET)]
    parent = {}
    while heap:
        value, x = heappop(heap)
        if value != best[x]:
            continue
        for y in links[x]:
            alt = max(value, weights[y])
            if y not in best or alt < best[y]:
                parent[y], best[y] = x, alt
                heappush(heap, (alt, y))
    return best, parent


def path_row(x, values, parts):
    m, sign = x
    k, sc = parts[m]
    return dict(neighbors=neighbors(m), sign=sign, W=values["W"][x],
                K=str(k), congestion=sc, H=str(values["H"][x]))


def report(values, links, parts):
    result = dict(domain=len(links), transitions=sum(map(len, links.values()))//2,
                  primary=neighbors(PRIMARY[0]), routes={}, starts=[])
    costs = {}
    for key in ("W", "H"):
        costs[key], prev = minimax(values[key], links)
        if not all(s in costs[key] for s in STARTS):
            raise ValueError([s for s in STARTS if s not in costs[key]])
        x = PRIMARY
        route = [path_row(x, values, parts)]
        while x != TARGET:
            x = prev[x]
            route.append(path_row(x, values, parts))
        result["routes"][key] = route
    for s in STARTS:
        row = dict(neighbors=neighbors(s[0]))
        for key in ("W", "H"):
            level, start = costs[key][s], values[key][s]
            row[key] = dict(start=str(start), peak=str(level), rise=str(level-start))
        result["starts"].append(row)
    return result


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = report(*state_data())
    out = HERE/"checks.json"
    if out.exists():
        assert json.loads(out.read_text(encoding="utf8")) == result
    else:
        with out.open("x", encoding="utf8") as file:
            json.dump(result, file, indent=2)
            file.write("\n")
    print(result["domain"], result["transitions"], curvature.cache_info())
    print(next(s for s in result["starts"] if s["neighbors"] == result["primary"]))
    print({k: [r[k] for r in path] for k, path in result["routes"].items()})


if __name__ == "__main__":
    main()
