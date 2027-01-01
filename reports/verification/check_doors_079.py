"""Check EXP-079 first-change masses independently of the growth law.

Run with a pilot archive or a directory of individual pilot JSON files.
A01 supplies only the names. The EXP-077 verifier constructs the graphs
independently. Every changed graph gets a full energy evaluation, with
optimal transport solved by matching replicated units of probability.
"""
from collections import Counter
from functools import lru_cache
from itertools import permutations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"src"), str(ROOT/"research/astra/A01"), str(ROOT/"reports/verification")]
if __name__ == "__main__":
    from emergence.compute import full_speed
    full_speed()

import igraph as ig
from numba import njit
import numpy as np
from scipy.optimize import linear_sum_assignment


def require(ok, *msg):
    if not ok:
        raise ValueError(" ".join(map(str, msg)))


@lru_cache(None)
def cost_squared(code):
    """Decode degrees and all cross-distances between the two neighbor sets.

    Replicate the lazy unit measures in 2*d*e equal parts. Each center
    represents half the mass. Zero distance identifies shared neighbors.
    """
    d, e = (code >> 3) & 7, code & 7
    packed = code >> 6
    cross = np.array([(packed >> (2*i)) & 3 for i in reversed(range((d-1)*(e-1)))])
    cross = cross.reshape(d-1, e-1)
    # Row support u,v,N(u) except v. Column support v,u,N(v) except u.
    dist = np.ones((d+1, e+1), int)
    dist[0, 1] = dist[1, 0] = 0
    dist[2:, 0] = 1 + (cross.min(axis=1) > 0)
    dist[0, 2:] = 1 + (cross.min(axis=0) > 0)
    dist[2:, 2:] = cross
    costs = dist.repeat([d*e]+[e]*d, axis=0).repeat([d*e]+[d]*e, axis=1)
    minimum = int(costs[linear_sum_assignment(costs)].sum())
    return ((2*d*e-minimum)/(2*d*e))**2


@njit
def geometry(A, moves, common):
    """Number each transport problem once, sharing equal distance matrices."""
    n = len(A)
    neighbors = np.empty((n, 5), np.int32)
    degree = np.empty(n, np.int32)
    indices = np.zeros((len(moves), 2*n+1), np.int32)
    excess = np.zeros(len(moves), np.int32)
    ids = {0: 0}  # padding
    for i, (a, b, x, y) in enumerate(moves):
        B = A.copy()
        if x < 0:
            B[a, b] = B[b, a] = 1-A[a, b]
        else:
            B[a, b] = B[b, a] = B[x, y] = B[y, x] = 0
            B[a, x] = B[x, a] = B[b, y] = B[y, b] = 1
        counts = common.copy()
        # Only rows and columns at changed dots in the square can differ.
        for u in range(n):
            d = 0
            for v in range(n):
                if B[u, v]:
                    neighbors[u, d] = v
                    d += 1
            degree[u] = d
            if u == a or u == b or u == x or u == y:
                for v in range(n):
                    if v != u:
                        count = 0
                        for j in range(d):
                            count += B[neighbors[u, j], v]
                        counts[u, v] = counts[v, u] = count
        at = 0
        for u in range(n):
            for v in range(u):
                if counts[u, v] > 2:
                    excess[i] += (counts[u, v]-2)**2
            for j in range(degree[u]):
                v = neighbors[u, j]
                if v <= u:
                    continue
                code = 0
                for l in range(degree[u]):
                    p = neighbors[u, l]
                    if p == v:
                        continue
                    for r in range(degree[v]):
                        q = neighbors[v, r]
                        if q != u:
                            dist = 0 if p == q else 1 if B[p, q] else 2 if counts[p, q] else 3
                            code = (code << 2) + dist
                code = (code << 6) + 8*degree[u] + degree[v]
                if code not in ids:
                    ids[code] = len(ids)
                indices[i, at] = ids[code]
                at += 1
    return excess, indices, ids


def local_counts(A, swaps):
    """Count legal ordered local proposals directly, before acceptance."""
    def key(a, b, x, y):
        # Original unordered pair ab,xy plus whether the smaller
        # endpoints are joined in the new pairing ax,by.
        e, f = tuple(sorted((a, b))), tuple(sorted((x, y)))
        return min(e, f), max(e, f), (a < b) == (x < y)

    neighbors = [np.flatnonzero(row).tolist() for row in A]
    counts = Counter()
    for z, near in enumerate(neighbors):
        for a, b in permutations(near, 2):
            for c in neighbors[a]:
                if c == z or A[b, c]:
                    continue
                for d in neighbors[b]:
                    if d != z and c != d and not A[a, d]:
                        counts[key(a, c, d, b)] += 1
    result = np.array([counts.pop(key(*move), 0) for move in swaps.tolist()])
    require(not counts, "local proposals missing from global enumeration")
    return result


def masses(A):
    A = np.asarray(A, dtype=np.int8, order="C")
    n = len(A)
    edges = np.argwhere(np.triu(A))
    holes = np.argwhere(np.triu(1-A, 1))
    m, h = len(edges), len(holes)
    g = ig.Graph(n=n, edges=edges.tolist())
    # No move can disconnect this graph. After deleting a link there
    # are still nonbridges, and adding one creates no bridges.
    require(g.edge_connectivity() >= 3 and set(g.degree()) == {4}, "connectivity or degree")
    valid, colors = g.is_bipartite(return_types=True)
    require(valid and sum(colors)*2 == n, "signs")
    signs = 2*np.array(colors, dtype=int)-1
    common = A @ A
    require(np.triu(common, 1).max() <= 2, "initial congestion")

    # Each unordered pair of removed links offers two pairings. Reject
    # shared endpoints and repeated links before evaluating the energy.
    i, j = np.triu_indices(m, 1)
    left = np.vstack([edges[i], edges[i]])
    right = np.vstack([edges[j], edges[j, ::-1]])
    a, b = left.T
    x, y = right.T
    keep = (a != x) & (b != y) & (A[a, x] == 0) & (A[b, y] == 0)
    swaps = np.column_stack((left[keep], right[keep]))
    a, b, x, y = swaps.T
    # For ab,xy -> ax,by the chosen central dot must join a,y or b,x.
    # Both orders work. New links absent guarantees the center is distinct.
    counts = local_counts(A, swaps)
    require(np.array_equal(counts, 2*(common[a, y]+common[b, x])), "local multiplicity")
    local = counts * (.96/(n*4*3*3*3))
    moves = np.vstack((np.pad(np.vstack((holes, edges)), ((0, 0), (0, 2)), constant_values=-1), swaps))
    excess, indices, ids = geometry(A, moves, common)
    table = np.zeros(len(ids))
    for code, index in ids.items():
        if code:
            table[index] = cost_squared(code)
    energy = 10*table[indices].sum(axis=1)+2*excess
    energy[:h] += 15 + 3*signs[holes[:, 0]]*signs[holes[:, 1]]
    energy[h:h+m] += 15 + 3
    energy[h+m:] += 3*(signs[a]*signs[x]+signs[b]*signs[y]+2)
    result = {}
    for temp in (43, 50):
        prob = np.exp(-energy/(temp/100))
        # min(forward proposal, reverse proposal * Boltzmann ratio).
        result[temp] = {
            "add": float(.0025*np.minimum(1/h, prob[:h]/(m+1)).sum()),
            "delete": float(.0025*np.minimum(1/m, prob[h:h+m]/(h+1)).sum()),
            "global": float(.035/(m*(m-1))*prob[h+m:].sum()),
            "local": float(local @ prob[h+m:]),
        }
    return result


def main(source):
    from check_077 import surfaces
    from surface import classify
    import networkx as nx

    checks = {}
    for n, count in ((64, 17), (100, 25)):
        graphs = {classify(nx.from_numpy_array(A)).key: (aut, A) for _, aut, A in surfaces(n).values()}
        require(len(graphs) == count, "size", n)
        for index, (key, (aut, A)) in enumerate(sorted(graphs.items())):
            # Rebuild with unrelated numeric labels and ascending edge order.
            order = np.random.default_rng([79079, 688, n, index]).permutation(n)
            B = A[np.ix_(order, order)]
            deck = classify(nx.from_numpy_array(B))
            require(deck.key == key and deck.aut == aut, "identification", key)
            checks[n, index, key] = masses(B)
            print(n, index, key, flush=True)
    if source.is_dir():
        rows = [json.loads(p.read_text("utf8")) for p in source.glob("*.json")]
    else:
        rows = json.loads(source.read_text("utf8"))
    by_id = {(row["n"], row["index"], row["t"]): row for row in rows}
    require(len(by_id) == len(rows) == 84, "need all 84 shape-temperature pairs")
    worst = {k: 0. for k in ("add", "delete", "global", "local")}
    for (n, index, key), result in checks.items():
        for t, values in result.items():
            row = by_id[n, index, t]
            require(row["key"] == key, "wrong shape", key)
            for k, expected in values.items():
                got = row["mass"][k]
                require(expected > 0 and abs(got/expected-1) < 1e-9, n, key, t, k, got, expected)
                worst[k] = max(worst[k], abs(got/expected-1))
    print(json.dumps({"pairs": len(rows), "max_relative_error": worst}))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT/"results/EXP-079/pilot.json")

