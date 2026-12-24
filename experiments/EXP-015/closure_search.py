"""Exhaustive search for zero-action graphs that contain a fully squared vertex.

Class: simple bipartite graphs of degree four in which two vertices have at most two common neighbors
and every edge lies in at least two squares. Root v has all six pairs of its edges in squares, so its
first two shells are forced: four neighbors and six vertices, one per pair. The search completes one
vertex at a time in order of index, choosing among all admissible old vertices and one new vertex.
New vertices are interchangeable, so only the next free index is tried. If no branch reaches the size
limit, the list of closed graphs is complete.
"""
import sys

import numpy as np
from numba import njit


@njit
def fits(nb, deg, com, u, v):
    """Can edge uv be added without a third common neighbor?"""
    for k in range(deg[v]):
        if com[u, nb[v, k]] >= 2:
            return False
    for k in range(deg[u]):
        if com[v, nb[u, k]] >= 2:
            return False
    return True


@njit
def change(nb, deg, com, u, v, step):
    if step < 0:
        deg[u] -= 1
        deg[v] -= 1
    for k in range(deg[v]):
        com[u, nb[v, k]] += step
        com[nb[v, k], u] += step
    for k in range(deg[u]):
        com[v, nb[u, k]] += step
        com[nb[u, k], v] += step
    if step > 0:
        nb[u, deg[u]] = v
        nb[v, deg[v]] = u
        deg[u] += 1
        deg[v] += 1


@njit
def can_meet(nb, deg, com, a, b):
    """Could a and b, which share one neighbor now, get another one?"""
    if deg[a] < 4 and deg[b] < 4:
        return True
    if deg[a] == 4 and deg[b] == 4:
        return False
    if deg[a] < 4:
        a, b = b, a
    # a is complete, so one of its incomplete neighbors would have to join b.
    for k in range(4):
        w = nb[a, k]
        if deg[w] < 4 and fits(nb, deg, com, w, b):
            here = False
            for j in range(deg[b]):
                here |= nb[b, j] == w
            if not here:
                return True
    return False


@njit
def alive(nb, deg, com, v):
    """Can every edge at v still reach two squares? A pair may still gain its second common neighbor."""
    if deg[v] < 4:
        return True
    for i in range(4):
        good = 0
        for j in range(4):
            if i != j:
                a, b = nb[v, i], nb[v, j]
                good += com[a, b] == 2 or can_meet(nb, deg, com, a, b)
        if good < 2:
            return False
    return True


@njit("int64(int64[:,:],int64[:],int64[:,:],int64[:],int64,int64,int64,int64,int64[:],int64[:,:,:],int64[:])")
def grow(nb, deg, com, side, n, v, last, limit, stats, found, sizes):
    """stats: nodes, closed graphs, branches stopped at the limit, largest partial size."""
    stats[0] += 1
    stats[3] = max(stats[3], n)
    while v < n and deg[v] == 4:
        v += 1
        last = -1
    if v == n:
        if stats[1] < len(found):
            found[stats[1], :n] = nb[:n]
            sizes[stats[1]] = n
        stats[1] += 1
        return 0
    for u in range(max(v+1, last+1), n+1):
        if u == n:
            if n == limit:
                stats[2] += 1
                continue
            side[n] = 1-side[v]
        elif side[u] == side[v] or deg[u] == 4 or not fits(nb, deg, com, u, v):
            continue
        change(nb, deg, com, u, v, 1)
        ok = alive(nb, deg, com, v) and alive(nb, deg, com, u)
        for w in (v, u):
            for k in range(deg[w]):
                ok = ok and alive(nb, deg, com, nb[w, k])
        if ok:
            grow(nb, deg, com, side, max(n, u+1), v, u, limit, stats, found, sizes)
        change(nb, deg, com, u, v, -1)
    return 0


def search(limit, edges, n):
    nb, deg = np.full((limit+1, 4), -1), np.zeros(limit+1, np.int64)
    com, side = np.zeros((limit+1, limit+1), np.int64), np.zeros(limit+1, np.int64)
    for u, v in edges:
        change(nb, deg, com, u, v, 1)
        side[v] = 1-side[u]
    stats, sizes = np.zeros(4, np.int64), np.zeros(200000, np.int64)
    found = np.full((200000, limit+1, 4), -1) if limit < 45 else np.full((2000, limit+1, 4), -1)
    grow(nb, deg, com, side, n, 0, -1, limit, stats, found, sizes[:len(found)])
    k = min(stats[1], len(found))
    return stats, [found[i, :sizes[i]] for i in range(k)]


def full_vertex():
    """Vertex 0, neighbors 1 to 4, and one further vertex for each pair of neighbors."""
    pairs = [(a, b) for a in range(1, 5) for b in range(a+1, 5)]
    return [(0, a) for a in range(1, 5)]+[(a, 5+i) for i, p in enumerate(pairs) for a in p], 11


if __name__ == "__main__":
    edges, n = full_vertex()
    for limit in map(int, sys.argv[1:]):
        stats, graphs = search(limit, edges, n)
        print(limit, dict(nodes=int(stats[0]), closed=int(stats[1]), stopped=int(stats[2]), largest=int(stats[3])),
              np.unique([len(g) for g in graphs], return_counts=True), flush=True)
