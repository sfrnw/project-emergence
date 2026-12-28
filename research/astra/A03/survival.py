"""Exact integer checks of SURVIVAL_STATEMENT.md, no A02 kernel imports."""
from itertools import product
from math import comb

import numpy as np


def coefficients(L, k):
    poly = [comb(L-2*k, i) for i in range(L-2*k+1)]
    for _ in range(k):
        a = [0, 0]+poly+[0, 0]
        poly = [sum(a[i:i+3]) for i in range(len(a)-2)]
    return poly


def masks(L):
    for start in range(0, 1 << L, 16384):
        q = np.arange(start, min(start+16384, 1 << L), dtype=np.int64)
        yield ((q[:, None] >> np.arange(L)) & 1).astype(np.int8)


def collision(x, pair):
    """Use a local lookup generated from occupied sets, on four columns."""
    rule = []
    for state in product((0, 1), repeat=4):
        occupied = {i for i in range(4) if state[i]}
        moved = {pair[i] for i in occupied}
        if len(occupied) == 2 and moved == occupied:
            moved = set(range(4))-occupied
        rule.append([int(i in moved) for i in range(4)])
    return np.array(rule, dtype=np.int8)[x @ np.array([8, 4, 2, 1], dtype=np.int8)]


def complete_five():
    """Exhaust all 2^20 clean assignments and their damaged copies."""
    arcs = [(v, u) for v in range(5) for u in range(5) if u != v]
    rev = [arcs.index((u, v)) for v, u in arcs]
    counts = np.zeros(21, dtype=np.int64)
    for x in masks(20):
        ok = np.ones(len(x), bool)
        states = np.vstack((x, x))
        states[len(x):, 0] ^= 1
        for _ in range(2):
            states = collision(states[:, rev].reshape(-1, 4), (1, 0, 3, 2)).reshape(-1, 20)
            ok &= (states[:len(x)] != states[len(x):]).sum(axis=1) == 1
        counts += np.bincount(x[ok].sum(axis=1), minlength=21)
    return counts.tolist()


def three_sites(bend=False, aligned=False):
    """At the slice just after collision one, enumerate every dependency.

    Directions east, north, west, south. Site coordinates are used only to
    construct this explicit positive and negative test graph.
    """
    a, b = (0, 0), (1, 0)
    c = (1, 1) if bend else (2, 0)
    straight = (2, 3, 0, 1)
    turn = (3, 2, 1, 0)  # west to north, east to south

    def neighbor(site, i):
        dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][i]
        return ((site[0]+dx) % 6, (site[1]+dy) % 6)

    def inputs(site):
        return [(neighbor(site, i), (i+2) % 4) for i in range(4)]

    if aligned and not bend:
        raise ValueError("Aligned alternative requires bend")
    ends = (1, 0, 3, 2) if aligned else straight
    local = [(a, i) for i in range(4)]
    sources = [neighbor(c, i) for i in range(4)]
    ports = sorted(set(local + [port for v in sources for port in inputs(v)]))
    n = len(ports)
    counts = np.zeros(n+1, dtype=np.int64)
    for x in masks(n):
        def read(keys):
            return x[:, [ports.index(k) for k in keys]]
        clean = read(local)
        before = collision(clean, ends)
        before[:, ends[0]] ^= 1
        dirty = collision(before, ends)
        ok = (clean != dirty).sum(axis=1) == 1
        y = np.empty_like(clean)
        z = np.empty_like(dirty)
        for i, v in enumerate(sources):
            raw = read(inputs(v))
            pair = turn if (v == b and bend) or (v == (0, 1) and aligned) else straight
            out = collision(raw, pair)
            y[:, i] = out[:, (i+2) % 4]
            if v == b:
                raw[:, 2] = dirty[:, 0]
                changed = collision(raw, pair)
                ok &= (out != changed).sum(axis=1) == 1
                z[:, i] = changed[:, (i+2) % 4]
            else:
                z[:, i] = y[:, i]
        ok &= (collision(y, ends) != collision(z, ends)).sum(axis=1) == 1
        counts += np.bincount(x[ok].sum(axis=1), minlength=n+1)
    return counts.tolist()


def lift(counts, L):
    rest = L+1-len(counts)
    return [sum(c*comb(rest, m-i) for i, c in enumerate(counts) if 0 <= m-i <= rest)
            for m in range(L+1)]


if __name__ == "__main__":
    for name, counts, k in [("K5", complete_five(), 2), ("straight", three_sites(), 3),
                            ("bend", three_sites(True), 3), ("aligned", three_sites(True, True), 3)]:
        n = len(counts)-1
        print(name, n, counts)
        print("delta", [x-y for x, y in zip(counts, coefficients(n, k))])
