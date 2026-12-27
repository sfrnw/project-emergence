"""Intrinsic recognition of closed unit-square surfaces from unweighted graphs.

No archive metadata, vertex attributes or supplied faces are consulted.
Matrices are stored by columns. HNF (a,b,c) denotes (a,0), (b,c).
"""
from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import factorial, gcd, sqrt

import networkx as nx

X, Y = (1, 0), (0, 1)
I = X, Y
ZERO = (0, 0)
DIRECTIONS = (X, Y, (-1, 0), (0, -1))
D4 = tuple((d, e) for d in DIRECTIONS for e in DIRECTIONS
           if d[0] * e[0] + d[1] * e[1] == 0)


class NotSurface(ValueError):
    """The input fails a local or global surface requirement."""


def add(u, v):
    return u[0] + v[0], u[1] + v[1]


def sub(u, v):
    return u[0] - v[0], u[1] - v[1]


def apply(matrix, v):
    (a, b), (c, d) = matrix
    x, y = v
    return a*x + c*y, b*x + d*y


def bezout(a, b):
    """Return g,s,t with g >= 0 and s*a+t*b=g."""
    s, t, u, v = 1, 0, 0, 1
    while b:
        q = a // b
        a, b = b, a - q*b
        s, u = u, s - q*u
        t, v = v, t - q*v
    return (a, s, t) if a >= 0 else (-a, -s, -t)


def hnf(vectors):
    vectors = tuple(vectors)
    b = c = 0
    for x, y in vectors:
        c, s, t = bezout(c, y)
        b = s*b + t*x
    if not c:
        raise ValueError("Missing vertical period")
    a = gcd(*(x - b*(y//c) for x, y in vectors))
    if not a:
        raise ValueError("Missing horizontal period")
    return a, b % a, c


def orbit(lattice):
    a, b, c = lattice
    return {hnf((apply(m, (a, 0)), apply(m, (b, c)))) for m in D4}


def reduce_point(point, lattice):
    x, y = point
    a, b, c = lattice
    j, r = divmod(y, c)
    return (x - b*j) % a, r


def minima_squared(lattice):
    """Euclidean successive minima squared via integer Gauss reduction."""
    a, b, c = lattice
    u, v = (a, 0), (b, c)
    while True:
        m, n = sum(i*i for i in u), sum(i*i for i in v)
        if m > n:
            u, v = v, u
            continue
        dot = u[0]*v[0] + u[1]*v[1]
        if 2*abs(dot) <= m:
            return m, n
        k = (2*dot + m) // (2*m)
        v = sub(v, (k*u[0], k*u[1]))


def translation_systole(lattice):
    a, b, c = lattice
    best = a
    j = 1
    while j*c < best:
        r = (b*j) % a
        best = min(best, j*c + min(r, a-r))
        j += 1
    return best


def shape(n, length):
    if length*length >= n:
        return "compact"
    if 16*length*length <= 9*n:
        return "thin"
    return "intermediate"


@dataclass(frozen=True, order=True)
class Deck:
    """Canonical torus (a,b,c) or Klein (p,q,k) in the normal forms in REPORT."""
    kind: str
    params: tuple[int, int, int]

    @property
    def key(self):
        return self.kind + "-" + "-".join(map(str, self.params))

    @property
    def translations(self):
        p, q, _ = self.params
        if self.kind == "torus":
            return self.params
        if self.kind == "axial":
            return 2*p, 0, q
        if self.kind == "diagonal":
            return hnf(((p, p), (q, -q)))
        raise ValueError("Unknown deck type")

    @property
    def glide(self):
        p, _, k = self.params
        if self.kind == "torus":
            return None
        if self.kind == "axial":
            return (X, (0, -1)), (p, k)
        return (Y, X), (p, 0)

    @property
    def n(self):
        p, q, c = self.params
        return p * (c if self.kind == "torus" else q)

    @property
    def aut(self):
        p, q, _ = self.params
        if self.kind == "torus":
            return 8*self.n // len(orbit(self.params))
        return 4*p * (gcd(q, 2) if self.kind == "axial" else 1)

    @property
    def labelled(self):
        return factorial(self.n) // self.aut

    @property
    def mass(self):
        return Fraction(1, self.aut)

    @property
    def glide_minimum(self):
        p, _, k = self.params
        return p+k if self.kind == "axial" else p

    @property
    def systole(self):
        length = translation_systole(self.translations)
        return min(length, self.glide_minimum) if self.glide else length

    @property
    def bipartite(self):
        a, b, c = self.translations
        return not (a % 2 or (b+c) % 2 or
                    (self.glide and sum(self.glide[1]) % 2))

    @property
    def aspect(self):
        m, n = minima_squared(self.translations)
        return sqrt(n/m)

    @property
    def admissible(self):
        # Odd period three is legal. An additional length-four return is fatal.
        if self.systole <= 2:
            return False
        if self.kind == "axial":
            # A glide has displacements (p, k + j*q - 2*y) up to sign.
            # Odd q permits both parities, including length four when p=3.
            p, q, k = self.params
            if p <= 4 and (4 - p - k) % gcd(2, q) == 0:
                return False
        if self.kind == "diagonal" and self.glide_minimum == 4:
            return False
        return all(reduce_point((i, j), self.translations) != ZERO
                   for i in range(-4, 5) for j in {4-abs(i), abs(i)-4})


def _links(g):
    if g.is_directed() or g.is_multigraph() or not g or nx.number_of_selfloops(g):
        raise NotSurface("Expected a nonempty simple undirected graph")
    if any(d != 4 for _, d in g.degree()) or not nx.is_connected(g):
        raise NotSurface("Expected a connected 4-regular graph")
    adj = {u: set(g[u]) for u in g}
    opposite, corner = {}, {}
    for u, neighbors in adj.items():
        opposite[u], corner[u] = {}, {}
        # A link edge is present once for each possible fourth corner.
        for v, w in combinations(neighbors, 2):
            candidates = (adj[v] & adj[w]) - {u}
            if len(candidates) > 1:
                raise NotSurface("Multiple faces use the same corner")
            if candidates:
                z = candidates.pop()
                corner[u][v, w] = corner[u][w, v] = z
            else:
                if v in opposite[u] or w in opposite[u]:
                    raise NotSurface("Link has a vertex of degree below two")
                opposite[u][v], opposite[u][w] = w, v
        if len(opposite[u]) != 4:
            raise NotSurface("Link is not a four-cycle")
    return opposite, corner


def _develop(g, opposite, corner):
    """Choose one lifted vertex and frame per label, then close every edge."""
    root = next(iter(g))
    v = next(iter(g[root]))
    w = next(t for t in g[root] if (v, t) in corner[root])
    frame = {root: {v: X, w: Y, opposite[root][v]: (-1, 0),
                    opposite[root][w]: (0, -1)}}
    pos = {root: ZERO}
    queue = deque([root])
    generators = set()
    while queue:
        u = queue.popleft()
        for v, d in frame[u].items():
            arrival = add(pos[u], d)
            other = opposite[u][v]
            transported = {u: sub(ZERO, d), opposite[v][u]: d}
            for w, e in frame[u].items():
                if w != v and w != other:
                    transported[corner[u][v, w]] = e
            if v not in frame:
                frame[v], pos[v] = transported, arrival
                queue.append(v)
                continue
            # Find the affine map from the saved copy of v to this new lift.
            if pos[v] == arrival and frame[v] == transported:
                continue
            action = {e: transported[w] for w, e in frame[v].items()}
            matrix = action[X], action[Y]
            if matrix not in D4 or any(apply(matrix, e) != f for e, f in action.items()):
                raise NotSurface("Frame transport failed")
            generators.add((matrix, sub(arrival, apply(matrix, pos[v]))))
    return generators


def _normalize(generators, n):
    translations = [v for m, v in generators if m == I]
    reflections = {m for m, _ in generators if m != I}
    if not reflections:
        lattice = hnf(translations)
        deck = Deck("torus", min(orbit(lattice)))
    else:
        if len(reflections) != 1:
            raise NotSurface("Multiple nonidentity holonomies")
        f = reflections.pop()
        (a, b), (c, d) = f
        if a*d - b*c != -1:
            raise NotSurface("Rotation with a fixed point")
        glides = [v for m, v in generators if m == f]
        t = glides[0]
        # Kernel of the orientation character, using one odd coset representative.
        translations += [apply(f, v) for v in translations]
        translations += [sub(v, t) for v in glides] + [add(t, apply(f, t))]
        lattice = hnf(translations)
        if b == 0:
            along = 0 if a == 1 else 1
            p = gcd(*(v[along] for _, v in generators))
            q = n // p
            deck = Deck("axial", (p, q, t[1-along] % gcd(2, q)))
        else:
            p = gcd(*(x + b*y for _, (x, y) in generators))
            deck = Deck("diagonal", (p, n // p, 0))
    if deck.n != n or lattice not in orbit(deck.translations) or not deck.admissible:
        raise NotSurface("Deck index, lattice or short-period inconsistency")
    return deck


def classify(g: nx.Graph) -> Deck:
    """Return intrinsic data or raise NotSurface. Arbitrary hashable labels work."""
    opposite, corner = _links(g)
    deck = _normalize(_develop(g, opposite, corner), len(g))
    if deck.bipartite != nx.is_bipartite(g):
        raise RuntimeError("Deck and graph disagree on bipartiteness")
    return deck
