"""Fast edge-switch Monte Carlo for bipartite d-regular graphs with a square reward capped per edge.

In a bipartite graph the independent short-cycle condition says that every path a-b-c lies in at most
one square, which is the same as: no two vertices have more than two common neighbors. We keep the
matrix of common neighbor counts and the number of squares s on every edge up to date locally.

Edge energy: scale * max(0, 1 - s/cap). With cap = d-2 and scale = 2(d-2)/d this is minus the Ollivier
curvature of the edge. No coordinates, distances or target sizes enter.
"""
import networkx as nx
import numpy as np
from numba import njit


@njit(cache=True)
def slot(nb, u, v):
    for k in range(nb.shape[1]):
        if nb[u, k] == v:
            return k
    return -1


@njit(cache=True)
def other_common(nb, a, c, skip):
    """The common neighbor of a and c besides `skip`."""
    for k in range(nb.shape[1]):
        w = nb[a, k]
        if w != skip and slot(nb, c, w) >= 0:
            return w
    return -1


@njit(cache=True)
def bump(sq, a, b, step, level):
    """Change the square count of an edge and return the change in energy."""
    old = sq[a, b]
    sq[a, b] = sq[b, a] = old+step
    return level[old+step]-level[old]


@njit(cache=True)
def unlink(nb, com, sq, u, v, level):
    """Remove edge uv from the counts. Slots are rewritten by the caller. Returns the energy change."""
    e = 0.
    for k in range(nb.shape[1]):
        w = nb[v, k]
        if w == u or w < 0:
            continue
        if com[u, w] == 2:
            z = other_common(nb, u, w, v)
            e += bump(sq, u, v, -1, level)+bump(sq, v, w, -1, level)+bump(sq, w, z, -1, level)+bump(sq, z, u, -1, level)
        com[u, w] -= 1
        com[w, u] -= 1
    for k in range(nb.shape[1]):
        w = nb[u, k]
        if w != v and w >= 0:
            com[v, w] -= 1
            com[w, v] -= 1
    e -= level[sq[u, v]]
    nb[u, slot(nb, u, v)] = -1
    nb[v, slot(nb, v, u)] = -1
    return e


@njit(cache=True)
def link(nb, com, sq, u, v, level):
    """Add edge uv in the free slots. Returns the energy change and the largest new common count."""
    nb[u, slot(nb, u, -1)] = v
    nb[v, slot(nb, v, -1)] = u
    sq[u, v] = sq[v, u] = 0
    e, most = level[0], 0
    for k in range(nb.shape[1]):
        w = nb[v, k]
        if w == u or w < 0:
            continue
        com[u, w] += 1
        com[w, u] += 1
        most = max(most, com[u, w])
        if com[u, w] == 2:
            z = other_common(nb, u, w, v)
            e += bump(sq, u, v, 1, level)+bump(sq, v, w, 1, level)+bump(sq, w, z, 1, level)+bump(sq, z, u, 1, level)
    for k in range(nb.shape[1]):
        w = nb[u, k]
        if w != v and w >= 0:
            com[v, w] += 1
            com[w, v] += 1
            most = max(most, com[v, w])
    return e, most


@njit(cache=True)
def reaches(nb, a, b, mark, queue, stamp):
    mark[a] = stamp
    queue[0] = a
    lo, hi = 0, 1
    while lo < hi:
        for k in range(nb.shape[1]):
            v = nb[queue[lo], k]
            if v == b:
                return True
            if mark[v] != stamp:
                mark[v] = stamp
                queue[hi] = v
                hi += 1
        lo += 1
    return False


@njit(cache=True)
def tables(nb):
    n, d = nb.shape
    com, sq = np.zeros((n, n), np.int8), np.zeros((n, n), np.int8)
    for v in range(n):
        for i in range(d):
            for j in range(d):
                if i != j:
                    com[nb[v, i], nb[v, j]] += 1
    for u in range(n):
        for i in range(d):
            v = nb[u, i]
            for j in range(d):
                w = nb[v, j]
                if w != u:
                    sq[u, v] += com[u, w]-1
    return com, sq


@njit(cache=True)
def anneal(nb, betas, sweeps, seed, level, connected):
    """Vertices 0..n/2-1 form one side. One sweep is n*d/2 attempted switches.

    Remove uv and xy with u, x on one side, add uy and xv.
    """
    np.random.seed(seed)
    n, d = nb.shape
    half, moves = n//2, sweeps*n*d//2
    com, sq = tables(nb)
    mark, queue, stamp = np.zeros(n, np.int64), np.empty(n, np.int64), 0
    trace = np.empty((len(betas), 2))
    for b in range(len(betas)):
        accepted = 0
        for _ in range(moves):
            u, x = np.random.randint(0, half), np.random.randint(0, half)
            v, y = nb[u, np.random.randint(0, d)], nb[x, np.random.randint(0, d)]
            if u == x or v == y or slot(nb, u, y) >= 0 or slot(nb, x, v) >= 0:
                continue
            e = unlink(nb, com, sq, u, v, level)+unlink(nb, com, sq, x, y, level)
            e1, m1 = link(nb, com, sq, u, y, level)
            ok = m1 <= 2
            if ok:
                e2, m2 = link(nb, com, sq, x, v, level)
                ok = m2 <= 2
                e += e1+e2
                if ok:
                    ok = e <= 1e-12 or np.random.random() < np.exp(-betas[b]*e)
                    if ok and connected:
                        stamp += 1
                        ok = reaches(nb, u, v, mark, queue, stamp)
                if ok:
                    accepted += 1
                    continue
                unlink(nb, com, sq, x, v, level)
            unlink(nb, com, sq, u, y, level)
            link(nb, com, sq, u, v, level)
            link(nb, com, sq, x, y, level)
        total = 0.
        for u in range(half):
            for k in range(d):
                total += level[sq[u, nb[u, k]]]
        trace[b, 0], trace[b, 1] = total, accepted/moves
    return trace


@njit(cache=True)
def relax(nb, seed, limit):
    """Random switches that never raise the number of excess common neighbors, until none remain."""
    np.random.seed(seed)
    n, d = nb.shape
    com, _ = tables(nb)
    excess = 0
    for a in range(n):
        for c in range(a):
            excess += max(0, com[a, c]-2)
    for _ in range(limit):
        if excess == 0:
            return True
        u, x = np.random.randint(0, n//2), np.random.randint(0, n//2)
        i, j = np.random.randint(0, d), np.random.randint(0, d)
        v, y = nb[u, i], nb[x, j]
        if u == x or v == y or slot(nb, u, y) >= 0 or slot(nb, x, v) >= 0:
            continue
        delta = swap_excess(nb, com, u, v, x, y)
        if delta > 0:
            swap_excess(nb, com, u, y, x, v)
        else:
            excess += delta
    return excess == 0


@njit(cache=True)
def shift(com, a, c, step):
    old = com[a, c]
    com[a, c] = com[c, a] = old+step
    return max(0, old+step-2)-max(0, old-2)


@njit(cache=True)
def swap_excess(nb, com, u, v, x, y):
    """Replace uv, xy by uy, xv. Keeps common counts and returns the change of the excess."""
    e = 0
    for a, b in ((u, v), (x, y)):
        for k in range(nb.shape[1]):
            if nb[b, k] != a and nb[b, k] >= 0:
                e += shift(com, a, nb[b, k], -1)
            if nb[a, k] != b and nb[a, k] >= 0:
                e += shift(com, b, nb[a, k], -1)
        nb[a, slot(nb, a, b)] = -1
        nb[b, slot(nb, b, a)] = -1
    for a, b in ((u, y), (x, v)):
        for k in range(nb.shape[1]):
            if nb[b, k] >= 0:
                e += shift(com, a, nb[b, k], 1)
            if nb[a, k] >= 0:
                e += shift(com, b, nb[a, k], 1)
        nb[a, slot(nb, a, -1)] = b
        nb[b, slot(nb, b, -1)] = a
    return e


def curvature_level(d):
    return 2*(d-2)/d*np.maximum(0., 1-np.arange(d+1)/(d-2))


def square_level(d):
    return 2*(d-2)/d*(1-np.arange(d+1)/(d-2))


def start(n, d, seed, connected=True):
    """Random bipartite d-regular graph without triples of common neighbors."""
    rng = np.random.default_rng(seed)
    while True:
        # Superpose random matchings, resampling a matching that repeats an edge.
        rows = np.empty((n//2, d), np.int64)
        for k in range(d):
            perm = rng.permutation(n//2)
            for _ in range(10000):
                clash = np.flatnonzero((rows[:, :k] == perm[:, None]).any(1))
                if not len(clash):
                    break
                i, j = rng.choice(clash), rng.integers(n//2)
                perm[i], perm[j] = perm[j], perm[i]
            rows[:, k] = perm
        g = nx.Graph((i, n//2+int(j)) for i, row in enumerate(rows) for j in row)
        nb = np.array([sorted(g[v]) for v in range(n)])
        if relax(nb, int(rng.integers(2**32)), 4000*n*d) and (not connected or nx.is_connected(graph(nb))):
            return nb


def graph(nb):
    g = nx.empty_graph(len(nb))
    g.add_edges_from((u, int(v)) for u, row in enumerate(nb) for v in row)
    return g


def balls(nb):
    """Mean number of vertices within each radius, and the matrix of distances."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import shortest_path
    n, d = nb.shape
    a = csr_matrix((np.ones(n*d), (np.repeat(np.arange(n), d), nb.ravel())), (n, n))
    dist = shortest_path(a, unweighted=True)
    return np.array([(dist <= r).sum(1).mean() for r in range(int(dist.max())+1)]), dist
