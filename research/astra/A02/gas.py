"""Reversible one-bit arrivals, with no supplied routes or global orientation."""
from dataclasses import dataclass
from math import log2

import networkx as nx
import numpy as np
from numba import njit
from scipy.sparse.csgraph import shortest_path

# At degree four the three perfect matchings are i -> i XOR s (s=1,2,3).
PAIR = np.array([[i ^ s for i in range(4)] for s in (1, 2, 3)])
LOCAL = np.array([0., 2., log2(6), 2., 0.])


@dataclass
class Ports:
    arc: list
    owner: np.ndarray
    rev: np.ndarray
    pair: np.ndarray
    active: np.ndarray
    dist: np.ndarray


def ports(g):
    """Use numeric order for storage only. Reflect on ties and other degrees."""
    if (g.is_directed() or g.is_multigraph() or nx.number_of_selfloops(g)
            or set(g) != set(range(len(g))) or not g.number_of_edges()):
        raise ValueError("Expected simple graph on 0..n-1 with at least one edge")
    adj = [set(g[v]) for v in range(len(g))]
    arc = [(u, v) for v in range(len(g)) for u in sorted(adj[v])]
    idx = {a: i for i, a in enumerate(arc)}
    rev = np.array([idx[v, u] for u, v in arc])
    owner = np.array([v for u, v in arc])
    pair = np.arange(len(arc))
    active = np.zeros(len(g), bool)
    for v, neighbors in enumerate(adj):
        if len(neighbors) != 4:
            continue
        a = sorted(neighbors)
        costs = [sum(len(adj[a[i]] & adj[a[j]]) - 1
                     for i, j in enumerate(row) if i < j) for row in PAIR]
        if costs.count(min(costs)) == 1:
            active[v] = True
            order = PAIR[costs.index(min(costs))]
            for i, j in enumerate(order):
                pair[idx[a[i], v]] = idx[a[j], v]
    mat = nx.to_numpy_array(g, nodelist=range(len(g)), weight=None)
    d = shortest_path(mat, directed=False, unweighted=True)
    return Ports(arc, owner, rev, pair, active, d)


def route_stats(p, pair, t):
    """All singletons, including reflected and irregular sites."""
    hop = p.rev[pair]
    if not np.array_equal(np.sort(hop), np.arange(len(hop))):
        raise ValueError("Routes must be bijective")
    walk = np.arange(len(hop))
    for k in range(1, t+1):
        walk = hop[walk]
        disp = p.dist[p.owner, p.owner[walk]]
        if not np.all(disp <= k):
            raise RuntimeError("Pulse outran its cone")
    return float(disp.mean()/t)


@njit(cache=False)
def circuits(hop):
    seen = np.zeros(len(hop), np.bool_)
    count = 0
    for i in range(len(hop)):
        if not seen[i]:
            count += 1
            j = i
            while not seen[j]:
                seen[j] = True
                j = hop[j]
    if count % 2:
        raise ValueError("Expected pairs of reversed cycles")
    return count // 2


@njit(cache=False)
def tick(x, rev, pair, backward, scatter):
    """Regular graph kernel. Scatter only on matched opposite occupied ports."""
    src = x[rev] if backward else x
    dst = src[pair]
    if scatter:
        for i in range(0, len(src), 4):
            if pair[i] == i:
                continue
            if (src[i]+src[i+1]+src[i+2]+src[i+3] == 2 and
                    src[i] == src[pair[i]]):
                for j in range(i, i+4):
                    dst[j] = 1 - src[j]
    if backward:
        return dst
    return dst[rev]


@njit(cache=False)
def entropy(x):
    hist = np.zeros(5, np.int64)
    for i in range(0, len(x), 4):
        hist[x[i]+x[i+1]+x[i+2]+x[i+3]] += 1
    return (2*(hist[1]+hist[3]) + LOCAL[2]*hist[2])/len(x)


@njit(cache=False)
def trial(x, rev, pair, scatter, T, flip, distances):
    """Run both directions, check every tick and compare a damaged rewind."""
    f, b = x.copy(), x.copy()
    particles = x.sum()
    for _ in range(T):
        f = tick(f, rev, pair, False, scatter)
        b = tick(b, rev, pair, True, scatter)
        if f.sum() != particles or b.sum() != particles:
            raise RuntimeError("Particle count changed")
    df, db = entropy(f)-entropy(x), entropy(b)-entropy(x)
    damaged = f.copy()
    damaged[flip] ^= 1
    pert_count = damaged.sum()
    for k in range(1, T+1):
        f = tick(f, rev, pair, True, scatter)
        b = tick(b, rev, pair, False, scatter)
        damaged = tick(damaged, rev, pair, True, scatter)
        if damaged.sum() != pert_count or f.sum() != particles or b.sum() != particles:
            raise RuntimeError("Rewind mass changed")
        for i in range(len(x)):
            if damaged[i] != f[i] and distances[i//4] > k:
                raise RuntimeError("Damage outran its cone")
    if not np.array_equal(f, x) or not np.array_equal(b, x):
        raise RuntimeError("Round trip failed")
    damage = np.sum(damaged != x)
    if not scatter and damage != 1:
        raise RuntimeError("Free echo was not a single bit")
    return df, db, damage/len(x)


def draw(p, index, replicate):
    n = len(p.active)
    if not np.all(p.active) or len(p.arc) != 4*n:
        raise ValueError("The matched gas requires a fully paired 4-regular graph")
    rng = np.random.default_rng(np.random.SeedSequence([20261227, 102, n, index, replicate]))
    null = (np.arange(4*n).reshape(n, 4) ^ rng.integers(1, 4, (n, 1))).ravel()
    source = int(rng.integers(n))
    radius = int(np.sqrt(n)/4)
    disk = p.dist[source, p.owner] <= radius
    x = np.zeros(4*n, dtype=np.int8)
    x[disk] = rng.random(disk.sum()) < .75
    flip = int(rng.integers(4*n))
    return null, source, x, flip
