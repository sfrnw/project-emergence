"""All closed square surfaces with corners: spheres with 8 corners and projective planes with 4.

Vertices have a ring of four squares, or three at a corner. Two vertices share at most two neighbors.
The search starts at a corner, completes one vertex at a time in order of index and tries every
admissible old vertex and one new vertex. A vertex with three links may be declared a corner.
"""
import collections
import sys
from pathlib import Path

import networkx as nx
import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"src"), str(ROOT/"experiments/EXP-015")]
from closure_search import fits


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
def alive(nb, deg, cap, com, v):
    """Each link of a complete vertex must end in exactly two squares."""
    if deg[v] < cap[v]:
        return True
    for i in range(cap[v]):
        now, may = 0, 0
        for j in range(cap[v]):
            if i == j:
                continue
            a, b = nb[v, i], nb[v, j]
            if com[a, b] == 2:
                now += 1
            elif deg[a] < cap[a] or deg[b] < cap[b]:
                may += 1
        if now > 2 or now+may < 2:
            return False
    return True


@njit
def around(nb, deg, cap, com, v):
    if not alive(nb, deg, cap, com, v):
        return False
    for k in range(deg[v]):
        if not alive(nb, deg, cap, com, nb[v, k]):
            return False
    return True


@njit("int64(int64[:,:],int64[:],int64[:],int64[:,:],int64[:],int64,int64,int64,int64,int64,int64[:],int8[:,:,:],int64[:],int64)")
def grow(nb, deg, cap, com, side, n, v, last, corners, limit, stats, found, sizes, gate):
    """stats: nodes, closed, stopped, branch counter, number of shares, own share. `gate` splits the work once."""
    stats[0] += 1
    while v < n and deg[v] == cap[v]:
        v += 1
        last = -1
    if gate and v >= 10:
        stats[3] += 1
        if stats[3] % stats[4] != stats[5]:
            return 0
        gate = 0
    if v == n:
        if stats[1] < len(found):
            found[stats[1], :n] = -1
            for u in range(n):
                for k in range(deg[u]):
                    found[stats[1], u, k] = nb[u, k]
            sizes[stats[1]] = n
        stats[1] += 1
        return 0
    if deg[v] == 3 and corners < 8:
        cap[v] = 3
        if around(nb, deg, cap, com, v):
            grow(nb, deg, cap, com, side, n, v, -1, corners+1, limit, stats, found, sizes, gate)
        cap[v] = 4
    for u in range(max(v+1, last+1), n+1):
        if u == n:
            if n == limit:
                stats[2] += 1
                continue
            side[n] = 1-side[v]
        elif side[u] == side[v] or deg[u] == cap[u] or not fits(nb, deg, com, u, v):
            continue
        change(nb, deg, com, u, v, 1)
        if around(nb, deg, cap, com, v) and around(nb, deg, cap, com, u):
            grow(nb, deg, cap, com, side, max(n, u+1), v, u, corners, limit, stats, found, sizes, gate)
        change(nb, deg, com, u, v, -1)
    return 0


def search(limit, room, share=0, shares=1):
    nb, deg, cap = np.full((limit+1, 4), -1), np.zeros(limit+1, np.int64), np.full(limit+1, 4)
    com, side = np.zeros((limit+1, limit+1), np.int64), np.zeros(limit+1, np.int64)
    cap[0] = 3
    for u, v in ((0, 1), (0, 2), (0, 3), (1, 4), (2, 4), (1, 5), (3, 5), (2, 6), (3, 6)):
        change(nb, deg, com, u, v, 1)
        side[v] = 1-side[u]
    stats, found, sizes = np.array([0, 0, 0, 0, shares, share]), np.empty((room, limit+1, 4), np.int8), np.zeros(room, np.int64)
    grow(nb, deg, cap, com, side, 7, 0, -1, 1, limit, stats, found, sizes, 1)
    if stats[1] > room:
        raise ValueError(f"Need room for {stats[1]}")
    return stats, found[:stats[1]], sizes[:stats[1]]


@njit
def code(nb, start, first, second, out, name):
    """Label vertices by walking outward from a flag, keeping rings in cyclic order by shared squares."""
    n = len(nb)
    name[:] = -1
    order, into, turn = np.empty(n, np.int64), np.empty(n, np.int64), np.empty(n, np.int64)
    name[start], order[0], into[0], turn[0], m = 0, start, first, second, 1
    pos = 0
    for q in range(n):
        v, a, b = order[q], into[q], turn[q]
        # Walk around v starting with neighbor a, then b, then onward.
        prev, cur, count = -1, a, 0
        size = 3 if nb[v, 3] < 0 else 4
        nxt = b
        while count < size:
            if name[cur] < 0:
                name[cur] = m
                order[m] = cur
                # From cur, the way back is v and the next neighbor closes the square v, cur, x, nxt.
                into[m] = v
                x = -1
                for k in range(4):
                    y = nb[cur, k]
                    if y >= 0 and y != v:
                        for j in range(4):
                            if nb[nxt, j] == y:
                                x = y
                turn[m] = x
                m += 1
            out[pos] = name[cur]
            pos += 1
            count += 1
            prev, cur = cur, nxt
            # Next neighbor of v after cur, different from prev, sharing a square with cur.
            nxt = -1
            for k in range(4):
                y = nb[v, k]
                if y < 0 or y == cur or y == prev:
                    continue
                shared = 0
                for i in range(4):
                    for j in range(4):
                        if nb[y, i] >= 0 and nb[y, i] == nb[cur, j]:
                            shared += 1
                if shared == 2:
                    nxt = y
            if nxt < 0:
                nxt = a
        out[pos] = -1-size
        pos += 1
    return pos


@njit
def canonical(nb):
    """Smallest code over all corner flags, and how many flags give it, which is the symmetry order."""
    n = len(nb)
    best, trial, name = np.zeros(5*n, np.int64), np.zeros(5*n, np.int64), np.empty(n, np.int64)
    ties, size = 0, 0
    for v in range(n):
        if nb[v, 3] >= 0:
            continue
        for i in range(3):
            for j in range(3):
                if i == j:
                    continue
                m = code(nb, v, nb[v, i], nb[v, j], trial, name)
                sign = 0
                if ties:
                    for k in range(m):
                        if trial[k] != best[k]:
                            sign = -1 if trial[k] < best[k] else 1
                            break
                if ties == 0 or sign < 0:
                    best[:m], size, ties = trial[:m], m, 1
                elif sign == 0:
                    ties += 1
    return best[:size], ties


def part(job):
    """One share of the search, reduced to classes {canonical bytes: (table, symmetry order)}."""
    limit, share, shares, room, least = job
    stats, found, sizes = search(limit, room, share, shares)
    out = {}
    for table, n in zip(found, sizes):
        if n < least:
            continue
        nb = table[:n].astype(np.int64)
        key, order = canonical(nb)
        out.setdefault(key.astype(np.int8).tobytes(), (nb.astype(np.int8), order))
    return stats, out


def classes(limit, room=400000, shares=1, pool=None, least=0):
    """{N: [(neighbor table with -1 at corners, symmetry order, Euler characteristic)]}."""
    jobs = [(limit, k, shares, room, least) for k in range(shares)]
    seen, stats = {}, np.zeros(3, np.int64)
    for st, found in (pool.map(part, jobs) if pool else map(part, jobs)):
        seen.update(found)
        stats += st[:3]
    out = collections.defaultdict(list)
    for nb, order in seen.values():
        out[len(nb)].append((nb.astype(np.int64), order, int((nb[:, 3] < 0).sum())//4))
    return dict(sorted(out.items())), stats


if __name__ == "__main__":
    import time
    from emergence.compute import full_speed
    full_speed()
    from concurrent.futures import ProcessPoolExecutor
    start = time.time()
    with ProcessPoolExecutor(10, initializer=full_speed) as workers:
        table, stats = classes(int(sys.argv[1]), 3000000, 120, workers)
    print(stats.tolist(), round(time.time()-start, 1), "s")
    print("spheres by tiles", {n-2: sum(x[2] == 2 for x in v) for n, v in table.items() if any(x[2] == 2 for x in v)})
    print("projective planes by vertices", {n: sum(x[2] == 1 for x in v) for n, v in table.items() if any(x[2] == 1 for x in v)})
