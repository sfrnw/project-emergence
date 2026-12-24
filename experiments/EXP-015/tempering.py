"""Parallel tempering for bipartite degree-four graphs, and the exact shape of closed flat surfaces.

Moves come from the audited engine of EXP-014. Replica exchange keeps every temperature in
equilibrium once the chains mix, unlike annealing.
"""
import sys
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"experiments/EXP-014"))
import fast_gas as f

LEVEL = f.curvature_level(4)


def energy(nb):
    sq = f.tables(nb)[1]
    return float(sum(LEVEL[sq[u, v]] for u in range(len(nb)//2) for v in nb[u]))


def temper(n, seed, betas, rounds, sweeps, connected=True, tag=840, record=None, starts=None):
    """Run one ladder. `record(round, k, nb, e)` sees every replica after its sweeps.

    Returns final states ordered by temperature, energies per round, exchange rates and, for each
    walker, the number of round trips between the ends of the ladder.
    """
    rng = np.random.default_rng([tag, n, seed])
    k = len(betas)
    state = [f.start(n, 4, int(rng.integers(2**31)), connected) for _ in range(k)] if starts is None else [s.copy() for s in starts]
    trace, tried, done = np.empty((rounds, k)), np.zeros(k-1), np.zeros(k-1)
    walker, goal, trips = np.arange(k), np.zeros(k, int), np.zeros(k, int)
    for r in range(rounds):
        for i in range(k):
            trace[r, i] = f.anneal(state[i], betas[i:i+1], sweeps, int(rng.integers(2**32)), LEVEL, connected)[0, 0]
            if record:
                record(r, i, state[i], trace[r, i])
        e = trace[r].copy()
        for i in range(r % 2, k-1, 2):
            tried[i] += 1
            if np.log(rng.random()) < (betas[i+1]-betas[i])*(e[i+1]-e[i]):
                state[i], state[i+1] = state[i+1], state[i]
                e[i], e[i+1] = e[i+1], e[i]
                walker[i], walker[i+1] = walker[i+1], walker[i]
                done[i] += 1
        low, high = walker[-1], walker[0]
        if goal[low] == 0:
            goal[low] = 1
        if goal[high] == 1:
            goal[high] = 0
            trips[high] += 1
    return state, trace, done/np.maximum(tried, 1), trips


@njit(cache=True)
def frames(nb, com):
    """For each directed edge slot (v, i): slot of the opposite edge and of one perpendicular edge."""
    n = len(nb)
    opp, perp = np.empty((n, 4), np.int64), np.empty((n, 4), np.int64)
    for v in range(n):
        for i in range(4):
            for j in range(4):
                if i != j and com[nb[v, i], nb[v, j]] == 1:
                    opp[v, i] = j
                elif i != j:
                    perp[v, i] = j
    return opp, perp


@njit(cache=True)
def carry(nb, opp, v, north, i):
    """Step along slot i of v. Returns the new vertex, the slot leading back and its north slot.

    `north` is a slot of v perpendicular to i. The square on both edges supplies the new north.
    """
    w, up = nb[v, i], nb[v, north]
    back = f.slot(nb, w, v)
    for j in range(4):
        if j != back and f.slot(nb, nb[w, j], up) >= 0 and j != opp[w, back]:
            return w, back, j
    return w, back, -1


@njit(cache=True)
def shape(nb, com):
    """Systole in steps and whether the surface is orientable. Only for graphs with two squares per edge.

    Unrolls the surface around every vertex ring by ring until the starting vertex returns.
    """
    n = len(nb)
    opp, perp = frames(nb, com)
    best = n
    for origin in range(n):
        size = 2*best+3
        mid = best+1
        spot = np.full((size, size, 3), -1, np.int64)
        e, up = 0, perp[origin, 0]
        spot[mid, mid] = (origin, e, up)
        ring = [(mid, mid)]
        found = False
        for r in range(1, best):
            new = [(0, 0)][:0]
            for x, y in ring:
                v, e, up = spot[x, y]
                for d in range(4):
                    dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[d]
                    if spot[x+dx, y+dy, 0] >= 0:
                        continue
                    if d == 0 or d == 2:
                        i = e if d == 0 else opp[v, e]
                        w, back, north = carry(nb, opp, v, up, i)
                        east = opp[w, back] if d == 0 else back
                    else:
                        i = up if d == 1 else opp[v, up]
                        w, back, east = carry(nb, opp, v, e, i)
                        north = opp[w, back] if d == 1 else back
                    spot[x+dx, y+dy] = (w, east, north)
                    new.append((x+dx, y+dy))
                    if w == origin:
                        found = True
            if found:
                best = r
                break
            ring = new
    # Carry a handedness over the whole surface. A clash means that some loop reverses it.
    hand = np.full((n, 2), -1, np.int64)
    hand[0] = (0, perp[0, 0])
    stack = [0]
    orientable = True
    while stack:
        v = stack.pop()
        e, up = hand[v]
        for d in range(4):
            if d == 0 or d == 2:
                w, back, north = carry(nb, opp, v, up, e if d == 0 else opp[v, e])
                east = opp[w, back] if d == 0 else back
            else:
                w, back, east = carry(nb, opp, v, e, up if d == 1 else opp[v, up])
                north = opp[w, back] if d == 1 else back
            if hand[w, 0] < 0:
                hand[w] = (east, north)
                stack.append(w)
            elif hand[w, 0] != east or hand[w, 1] != north:
                orientable = False
    return best, orientable


def surface(nb):
    """None unless every edge lies in exactly two squares. Otherwise (kind, systole)."""
    com, sq = f.tables(nb)
    if any(sq[u, v] != 2 for u in range(len(nb)) for v in nb[u]):
        return None
    systole, orientable = shape(nb, com)
    return ("torus" if orientable else "klein"), int(systole)
