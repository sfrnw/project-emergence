"""Edge-switch Monte Carlo on d-regular graphs with an Ollivier curvature action.

Model of Trugenberger (2017) and Kelly, Trugenberger and Biancalana (2019, 2021). Implementation is
ours, written from the published definitions. No coordinates, lattice or target dimension enter.

Hard-core condition: two cycles of length at most five share at most one edge. We enforce the
equivalent local form that every path of two edges lies in at most one such cycle.
Under it, for edge e with t triangles, s squares and p pentagons,
kappa(e) = t/d - [1-(2+t+s)/d]_+ - [1-(2+t+s+p)/d]_+ and the action is minus the sum over edges.
"""
import networkx as nx
import numpy as np
from numba import njit


@njit(cache=True)
def linked(nb, a, b):
    for k in range(nb.shape[1]):
        if nb[a, k] == b:
            return True
    return False


@njit(cache=True)
def edge_energy(nb, u, v):
    d = nb.shape[1]
    t = s = p = 0
    for i in range(d):
        a = nb[u, i]
        if a == v:
            continue
        if linked(nb, a, v):
            t += 1
        for j in range(d):
            b = nb[v, j]
            if b == u or b == a:
                continue
            if linked(nb, a, b):
                s += 1
            for k in range(d):
                c = nb[a, k]
                if c != u and c != v and c != b and linked(nb, c, b):
                    p += 1
    return -t/d+max(0., 1-(2+t+s)/d)+max(0., 1-(2+t+s+p)/d)


@njit(cache=True)
def path_cycles(nb, a, b, c):
    """Cycles of length three to five through the path a-b-c."""
    d, n = nb.shape[1], 0
    if linked(nb, a, c):
        n += 1
    for i in range(d):
        x = nb[a, i]
        if x == b or x == c:
            continue
        if linked(nb, x, c):
            n += 1
        for j in range(d):
            y = nb[x, j]
            if y != a and y != b and y != c and linked(nb, y, c):
                n += 1
    return n


@njit(cache=True)
def center_ok(nb, b):
    d = nb.shape[1]
    for i in range(d):
        for j in range(i+1, d):
            if path_cycles(nb, nb[b, i], b, nb[b, j]) > 1:
                return False
    return True


@njit(cache=True)
def ball(nb, seeds, mark, out, stamp, radius):
    """Vertices within `radius` of the seeds. `out` keeps breadth-first order."""
    n = 0
    for s in seeds:
        if mark[s] != stamp:
            mark[s] = stamp
            out[n] = s
            n += 1
    lo = 0
    for _ in range(radius):
        hi = n
        for q in range(lo, hi):
            for k in range(nb.shape[1]):
                v = nb[out[q], k]
                if mark[v] != stamp:
                    mark[v] = stamp
                    out[n] = v
                    n += 1
        lo = hi
    return n


@njit(cache=True)
def local_energy(nb, members, count, mark, stamp):
    """Sum over edges with at least one end in the marked set, each counted once."""
    total = 0.
    for q in range(count):
        u = members[q]
        for k in range(nb.shape[1]):
            v = nb[u, k]
            if mark[v] != stamp or u < v:
                total += edge_energy(nb, u, v)
    return total


@njit(cache=True)
def replace(nb, u, old, new):
    for k in range(nb.shape[1]):
        if nb[u, k] == old:
            nb[u, k] = new
            return


@njit(cache=True)
def switch(nb, u, v, x, y):
    """Remove uv and xy, add ux and vy. Calling switch(nb, u, x, v, y) undoes it."""
    replace(nb, u, v, x)
    replace(nb, x, y, u)
    replace(nb, v, u, y)
    replace(nb, y, x, v)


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
def in_triangle(nb, a, b):
    for k in range(nb.shape[1]):
        if nb[a, k] != b and linked(nb, nb[a, k], b):
            return True
    return False


@njit(cache=True)
def anneal(nb, betas, sweeps, seed, side, triangles=True, connected=False):
    """Metropolis edge switches. `side` holds a bipartition to preserve, or all zeros for none.

    `triangles=False` rejects switches that create one. `connected=True` rejects disconnection.

    One sweep is n*d/2 attempted switches. Returns energy and acceptance after each temperature.
    """
    np.random.seed(seed)
    n, d = nb.shape
    mark, other = np.zeros(n, np.int64), np.zeros(n, np.int64)
    members, fresh = np.empty(n, np.int64), np.empty(n, np.int64)
    seen, queue, tick = np.zeros(n, np.int64), np.empty(n, np.int64), 0
    seeds, stamp = np.empty(4, np.int64), 0
    keep, moves = side.max() > 0, sweeps*n*d//2
    trace = np.empty((len(betas), 2))
    for b in range(len(betas)):
        accepted = 0
        for _ in range(moves):
            u, x = np.random.randint(0, n), np.random.randint(0, n)
            v, y = nb[u, np.random.randint(0, d)], nb[x, np.random.randint(0, d)]
            if u == x or u == y or v == x or v == y or linked(nb, u, x) or linked(nb, v, y):
                continue
            if keep and side[u] == side[x]:
                continue
            seeds[0], seeds[1], seeds[2], seeds[3] = u, v, x, y
            stamp += 1
            # Any cycle of length at most five through a switched edge stays within distance two.
            count = ball(nb, seeds, mark, members, stamp, 2)
            switch(nb, u, v, x, y)
            size, ok = ball(nb, seeds, other, fresh, stamp, 2), True
            if not triangles and (in_triangle(nb, u, x) or in_triangle(nb, v, y)):
                ok = False
            for q in range(size if ok else 0):
                if not center_ok(nb, fresh[q]):
                    ok = False
                    break
            if ok and connected:
                tick += 1
                ok = reaches(nb, u, v, seen, queue, tick)
            if ok:
                for q in range(size):
                    if mark[fresh[q]] != stamp:
                        mark[fresh[q]] = stamp
                        members[count] = fresh[q]
                        count += 1
                after = local_energy(nb, members, count, mark, stamp)
            switch(nb, u, x, v, y)
            if not ok:
                continue
            delta = after-local_energy(nb, members, count, mark, stamp)
            if delta <= 1e-12 or np.random.random() < np.exp(-betas[b]*delta):
                switch(nb, u, v, x, y)
                accepted += 1
        trace[b, 0] = total_energy(nb)
        trace[b, 1] = accepted/moves
    return trace


@njit(cache=True)
def total_energy(nb):
    e = 0.
    for u in range(len(nb)):
        for k in range(nb.shape[1]):
            if u < nb[u, k]:
                e += edge_energy(nb, u, nb[u, k])
    return e


@njit(cache=True)
def valid(nb):
    for b in range(len(nb)):
        if not center_ok(nb, b):
            return False
    return True


def table(g):
    return np.array([sorted(g[v]) for v in range(len(g))])


def graph(nb):
    g = nx.Graph()
    g.add_nodes_from(range(len(nb)))
    g.add_edges_from((u, int(v)) for u, row in enumerate(nb) for v in row)
    return g


def tile():
    """K4 with three of its four vertices replaced by triangles. Ten vertices, action -1."""
    g = nx.empty_graph(10)
    g.add_edges_from([(0, 1), (0, 4), (0, 7)])
    for a in (1, 4, 7):
        g.add_edges_from([(a, a+1), (a+1, a+2), (a+2, a)])
    g.add_edges_from([(2, 6), (5, 9), (8, 3)])
    return g


def necklace(count):
    """Connected ring of tiles. One link between two triangles is cut in each and rejoined to the next."""
    if count < 3:
        raise ValueError("Three tiles or more")
    cut = tile()
    cut.remove_edge(2, 6)
    g = nx.disjoint_union_all([cut]*count)
    g.add_edges_from([(10*i+2, 10*((i+1) % count)+6) for i in range(count)])
    return g


def ladder(n, twisted):
    """Prism (untwisted) or Mobius ladder on 2n vertices."""
    return nx.circulant_graph(2*n, [1, n]) if twisted else nx.circular_ladder_graph(n)


def start(n, d, seed, bipartite, triangles=True, connected=False):
    """Random regular start that satisfies the hard-core condition, by repair switches."""
    rng = np.random.default_rng(seed)
    side = np.zeros(n, np.int64)
    if bipartite:
        side[n//2:] = 1
        while True:
            pairs = {(i, n//2+j) for k in range(d) for i, j in enumerate(rng.permutation(n//2))}
            if len(pairs) == n*d//2:
                break
        g = nx.Graph(pairs)
    else:
        g = nx.random_regular_graph(d, n, seed=int(rng.integers(2**32)))
    nb = table(g)
    if not repair(nb, int(rng.integers(2**32)), side):
        raise RuntimeError("No hard-core start found")
    g = graph(nb)
    if (connected and not nx.is_connected(g)) or (not triangles and any(nx.triangles(g).values())):
        return start(n, d, seed+10**6, bipartite, triangles, connected)
    return nb, side


@njit(cache=True)
def violations(nb):
    n = 0
    for b in range(len(nb)):
        for i in range(nb.shape[1]):
            for j in range(i+1, nb.shape[1]):
                n += max(0, path_cycles(nb, nb[b, i], b, nb[b, j])-1)
    return n


@njit(cache=True)
def repair(nb, seed, side):
    np.random.seed(seed)
    n, d = nb.shape
    bad = violations(nb)
    for _ in range(400000):
        if bad == 0:
            return True
        u, x = np.random.randint(0, n), np.random.randint(0, n)
        v, y = nb[u, np.random.randint(0, d)], nb[x, np.random.randint(0, d)]
        if u == x or u == y or v == x or v == y or linked(nb, u, x) or linked(nb, v, y):
            continue
        if side.max() > 0 and side[u] == side[x]:
            continue
        switch(nb, u, v, x, y)
        now = violations(nb)
        if now <= bad:
            bad = now
        else:
            switch(nb, u, x, v, y)
    return bad == 0
