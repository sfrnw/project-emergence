"""Largest square piece of flat grid inside a graph of degree four.

A vertex is flat when each of its edges lies in exactly two squares and the squares form a ring around
it. From a flat vertex, a pair of perpendicular directions fixes a grid as long as only flat vertices
are met. The score is the largest L such that an L by L block of flat vertices embeds without
repeating a vertex. A tube of circumference c scores at most c, whatever its length.
"""
import sys
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"EXP-015"))
import tempering as t


@njit(cache=True)
def step(nb, opp, flat, v, d, side):
    """Move from flat v along slot d, carrying the perpendicular slot. Returns (w, d', side') or (-1, 0, 0)."""
    w, back, s = t.carry(nb, opp, v, side, d)
    if not flat[w] or s < 0:
        return -1, 0, 0
    return w, opp[w, back], s


@njit(cache=True)
def grid(nb, opp, flat, v, d, side, size, seen, stamp, base):
    """Does the size by size block with corner v exist without repeats?"""
    a, ad, aside = v, d, side
    for row in range(size):
        x, xd, xs = a, ad, aside
        for col in range(size):
            if seen[x] == stamp:
                return False
            seen[x] = stamp
            if col+1 < size:
                x, xd, xs = step(nb, opp, flat, x, xd, xs)
                if x < 0:
                    return False
        if row+1 < size:
            b, bside, bd = step(nb, opp, flat, a, aside, ad)
            if b < 0:
                return False
            a, ad, aside = b, bd, bside
    return True


@njit(cache=True)
def largest(nb, com, sq):
    n = len(nb)
    flat = np.ones(n, np.bool_)
    for v in range(n):
        for k in range(4):
            if sq[v, nb[v, k]] != 2:
                flat[v] = False
    opp, perp = np.zeros((n, 4), np.int64), np.zeros((n, 4), np.int64)
    for v in range(n):
        if flat[v]:
            for i in range(4):
                for j in range(4):
                    if i != j and com[nb[v, i], nb[v, j]] == 1:
                        opp[v, i] = j
                    elif i != j:
                        perp[v, i] = j
    best, seen, stamp = 0, np.zeros(n, np.int64), 0
    for v in range(n):
        if not flat[v]:
            continue
        for d in range(4):
            for side in (perp[v, d], opp[v, perp[v, d]]):
                while (best+1)**2 <= n:
                    stamp += 1
                    if not grid(nb, opp, flat, v, d, side, best+1, seen, stamp, best):
                        break
                    best += 1
    return best, flat.mean()


def score(nb):
    com, sq = t.f.tables(nb)
    best, share = largest(np.asarray(nb, np.int64), com, sq)
    return int(best), float(share)
