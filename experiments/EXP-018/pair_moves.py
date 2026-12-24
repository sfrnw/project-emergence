"""Edge-switch Monte Carlo with single and chained double switches.

A double move makes one switch, then a second one that shares a vertex with it, and accepts or rejects
both on the total change of energy. The first switch picks two vertices u, x of one side uniformly.
The second picks one of these two at random and a uniform partner. Reversing a double move makes the
two inverse switches in the opposite order with the same probabilities, so detailed balance holds.
"""
import sys
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-016"), str(ROOT/"src")]
import patch as p

t, f = p.t, p.t.f


@njit(cache=True)
def undo(nb, com, sq, u, v, x, y, level):
    f.unlink(nb, com, sq, u, y, level)
    f.unlink(nb, com, sq, x, v, level)
    f.link(nb, com, sq, u, v, level)
    f.link(nb, com, sq, x, y, level)


@njit(cache=True)
def attempt(nb, com, sq, u, v, x, y, level):
    """Replace uv, xy by uy, xv. Returns (done, energy change). Leaves the graph unchanged when not allowed."""
    if u == x or v == y or f.slot(nb, u, y) >= 0 or f.slot(nb, x, v) >= 0:
        return False, 0.
    e = f.unlink(nb, com, sq, u, v, level)+f.unlink(nb, com, sq, x, y, level)
    e1, m1 = f.link(nb, com, sq, u, y, level)
    if m1 <= 2:
        e2, m2 = f.link(nb, com, sq, x, v, level)
        if m2 <= 2:
            return True, e+e1+e2
        f.unlink(nb, com, sq, x, v, level)
    f.unlink(nb, com, sq, u, y, level)
    f.link(nb, com, sq, u, v, level)
    f.link(nb, com, sq, x, y, level)
    return False, 0.


@njit(cache=True)
def whole(nb, mark, queue, stamp):
    mark[0], queue[0], hi = stamp, 0, 1
    lo = 0
    while lo < hi:
        for k in range(nb.shape[1]):
            v = nb[queue[lo], k]
            if mark[v] != stamp:
                mark[v] = stamp
                queue[hi] = v
                hi += 1
        lo += 1
    return hi == len(nb)


@njit(cache=True)
def run(nb, beta, sweeps, seed, level, double, stop):
    """One sweep is n*d/2 moves. Returns (energy, sweeps used). Stops at energy zero if `stop`."""
    np.random.seed(seed)
    n, d = nb.shape
    half, moves = n//2, n*d//2
    com, sq = f.tables(nb)
    energy = 0.
    for u in range(half):
        for k in range(d):
            energy += level[sq[u, nb[u, k]]]
    mark, queue, stamp = np.zeros(n, np.int64), np.empty(n, np.int64), 0
    for s in range(sweeps):
        for _ in range(moves):
            u, x = np.random.randint(0, half), np.random.randint(0, half)
            v, y = nb[u, np.random.randint(0, d)], nb[x, np.random.randint(0, d)]
            ok, e = attempt(nb, com, sq, u, v, x, y, level)
            if not ok:
                continue
            two = np.random.random() < double
            if two:
                a = u if np.random.random() < .5 else x
                b = np.random.randint(0, half)
                c, g = nb[a, np.random.randint(0, d)], nb[b, np.random.randint(0, d)]
                ok, more = attempt(nb, com, sq, a, c, b, g, level)
                if not ok:
                    undo(nb, com, sq, u, v, x, y, level)
                    continue
                e += more
            keep = e <= 1e-12 or np.random.random() < np.exp(-beta*e)
            if keep:
                stamp += 1
                keep = whole(nb, mark, queue, stamp)
            if keep:
                energy += e
            else:
                if two:
                    undo(nb, com, sq, a, c, b, g, level)
                undo(nb, com, sq, u, v, x, y, level)
        if stop and energy < 1e-9:
            return energy, s+1
    return energy, sweeps
