"""Cold reversal peaks at one site of the periodic L by L checkerboard, L even."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import combinations, product
from pathlib import Path
import json
import sys
import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"torus"))
import torus_check as torus
import verify as other

SIZES = (6, 8, 10, 12)
FIRST = ((0, 1), (0, -1), (1, 0), (-1, 0))
SECOND = ((0, 2), (0, -2), (2, 0), (-2, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))
TARGET = (-1, tuple(sorted(FIRST)))


def wedge(a, b, c):
    """Larger wedge and spin energy at the two ends of a reversal of site 0."""
    d = a+b+c
    return 2*((d-4)**2 + (4-a)+b+c) + 56*max(a+b, c)


class Grid:
    def __init__(self, L):
        assert L >= 6 and L % 2 == 0
        self.L, self.N = L, L*L
        x, y = np.divmod(np.arange(self.N), L)
        gap = lambda v: np.minimum(abs(v[:, None]-v), L-abs(v[:, None]-v))
        self.dist = gap(x)+gap(y)
        self.core = (self.dist == 1).astype(np.int32)
        self.core[0] = self.core[:, 0] = 0
        self.signs = np.where((x+y) % 2, 1, -1)
        # The second implementation numbers the sites backwards.
        g = nx.grid_2d_graph(L, L, periodic=True)
        self.back = nx.Graph()
        self.back.add_nodes_from(range(self.N))
        self.back.add_edges_from((self.flip(u), self.flip(v)) for u, v in g.edges if (0, 0) not in (u, v))
        self.energy = lru_cache(None)(self._energy)

    def index(self, p):
        return (p[0] % self.L)*self.L + p[1] % self.L

    def flip(self, p):
        return self.N-1-self.index(p)

    def coord(self, i):
        """Representative with entries in (-L/2, L/2]."""
        return tuple(int(v if v <= self.L//2 else v-self.L) for v in divmod(int(i), self.L))

    def adjacency(self, nodes):
        ids = [self.index(p) for p in nodes]
        assert len(ids) == len(set(ids)) > 0 and 0 not in ids
        A = self.core.copy()
        A[0, ids] = A[ids, 0] = 1
        return A

    def _energy(self, nodes):
        A = self.adjacency(nodes)
        W, K, sc, _ = torus.evaluate(A, self.signs, 0)
        # torus.evaluate carries the constant for 36 sites.
        W = {s: v+32*(self.N-36) for s, v in W.items()}
        return W, K, sc

    def second_opinion(self, nodes):
        """Network flow curvature and direct degree and sign counts on the backward graph."""
        G = self.back.copy()
        zero = self.N-1
        G.add_edges_from((zero, self.flip(p)) for p in nodes)
        assert nx.is_connected(G)
        dist = {v: nx.single_source_shortest_path_length(G, v, cutoff=3) for v in G}
        K = sum((other.ricci(G, dist, u, v)**2 for u, v in G.edges), Q())
        common = Counter(tuple(sorted(p)) for v in G for p in combinations(G[v], 2))
        sc = sum(max(0, c-2)**2 for c in common.values())
        sign = {self.N-1-i: int(self.signs[i]) for i in range(self.N)}
        W = {}
        for s in (-1, 1):
            sign[zero] = s
            W[s] = 2*sum((d-4)**2 for _, d in G.degree)+56*sum(sign[u] == sign[v] for u, v in G.edges)
        return W, K, sc

    def height(self, state):
        W, K, sc = self.energy(state[1])
        return W[state[0]]+10*K+2*sc

    def legal(self, nodes, p):
        """Is the edge 0-p joined by another simple path of two or three edges?"""
        A = self.adjacency(nodes)
        i = self.index(p)
        A[0, i] = A[i, 0] = 0
        row = A[0] @ A
        return bool(row[i] or (row*(np.arange(self.N) != 0)) @ A[i])


def screen(L):
    """Neighbor counts whose reversal level is below 76, and the next level."""
    sizes = (4, L*L//2-4, L*L//2-1)
    assert sum(sizes) == L*L-1
    below, least = {}, None
    # Three or more neighbors cost at least 112, so small counts suffice below 76.
    for a, b, c in product(range(5), range(4), range(4)):
        if a+b+c == 0:
            continue
        level = wedge(a, b, c)
        if level < 76:
            below[a, b, c] = level
        elif least is None or level < least:
            least = level
    assert all(wedge(a, b, c) >= 112 for a, b, c in product(range(5), range(8), range(8))
               if a+b+c >= 3)
    return below, least


def pairs(grid):
    rows = []
    for p in FIRST:
        for i in range(1, grid.N):
            if grid.signs[i] == -1:
                q = grid.coord(i)
                nodes = tuple(sorted((p, q)))
                W, K, sc = grid.energy(nodes)
                assert max(W.values()) == wedge(1, 0, 1) == 72 and W[1] == W[-1]
                rows.append(dict(positive=p, negative=q, K=K, C=sc, H=72+10*K+2*sc,
                                 distance=int(grid.dist[0, i]), gap=int(grid.dist[grid.index(p), i])))
    assert len(rows) == 4*(grid.N//2-1)
    return rows


def canonical(p, q, L):
    """Move p to (0,1) by a lattice symmetry, reflect so that x >= 0 and reduce modulo L."""
    wrap = lambda v: tuple((c+L//2-1) % L-L//2+1 for c in v)
    images = []
    for swap in (False, True):
        for a, b in product((-1, 1), repeat=2):
            f = lambda v: (a*v[1], b*v[0]) if swap else (a*v[0], b*v[1])
            if f(p) == (0, 1):
                images.append(wrap(f(q)))
    assert len(images) == 2
    return max(images)


def routes(grid, domain, bound):
    """Best-first minimax from the target. Only states below the bound are expanded."""
    done = {TARGET: grid.height(TARGET)}
    heap, parent = [(done[TARGET], TARGET)], {TARGET: None}
    goals = {(1, tuple(sorted(t))) for t in combinations(SECOND, 3)}
    assert len(goals) == 56
    left = set(goals)
    while heap and left:
        level, x = heappop(heap)
        if level != done[x]:
            continue
        left.discard(x)
        s, nodes = x
        steps = [(-s, nodes)]
        for p in domain:
            new = tuple(sorted(set(nodes) ^ {p}))
            if new and len(new) <= 5 and grid.legal(nodes, p):
                steps.append((s, new))
        for y in steps:
            alt = max(level, grid.height(y))
            if alt <= bound and (y not in done or alt < done[y]):
                done[y], parent[y] = alt, x
                heappush(heap, (alt, y))
    paths = []
    for g in sorted(goals-left):
        path = [g]
        while parent[path[-1]] is not None:
            path.append(parent[path[-1]])
        paths.append(path)
    return paths, len(left)
