"""Search reversal states of level 72 with edges allowed to move anywhere (side eight)."""
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
import sys
import time
import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"grids"))
import grid_check as g

GRID = g.Grid(8)
SIGN = GRID.signs.copy()
SIGN[0] = 1
BOUND = Q(13559, 180)


def equality(A):
    """Equality case of the single-flip bound for site 0."""
    d = A.sum(0)
    near = np.flatnonzero(A[0])
    if d[0] != 2 or SIGN[near].sum() != 0:
        return False
    rest = np.arange(1, 64)
    plus, minus = rest[SIGN[rest] == 1], rest[SIGN[rest] == -1]
    if (A[np.ix_(plus, plus)].any() or A[np.ix_(minus, minus)].any()
            or not np.isin(d[plus], (3, 4)).all() or not np.isin(d[minus], (4, 5)).all()):
        return False
    return abs(d[rest]-4).sum() == 4 and nx.is_connected(nx.from_numpy_array(A))


def geometry(A):
    W, K, sc, _ = g.torus.evaluate(A, SIGN, 0)
    assert W[1]+32*28 == W[-1]+32*28 == 72
    return 10*K+2*sc


def toggled(A, pairs):
    B = A.copy()
    for a, b in pairs:
        B[a, b] = B[b, a] = 1-B[a, b]
    return B


def slides(A):
    for a, b in zip(*np.nonzero(A)):
        for c in range(1, 64):
            if c not in (a, b) and SIGN[c] == SIGN[b] and b != 0 and not A[a, c]:
                yield ((int(a), int(b)), (int(a), c))


def swaps(A):
    edges = [(int(a), int(b)) for a, b in zip(*np.nonzero(np.triu(A)))]
    seen = set()
    for i, e in enumerate(edges):
        for f in edges[:i]:
            # Both orientations matter for the two edges at site 0, where one end is fixed.
            for (a, b), (x, y) in product((e, e[::-1]), (f, f[::-1])):
                if len({a, b, x, y}) == 4 and SIGN[b] == SIGN[y] and 0 not in (b, y) and not A[a, y] and not A[x, b]:
                    key = frozenset(map(frozenset, ((a, b), (x, y), (a, y), (x, b))))
                    if key not in seen:
                        seen.add(key)
                        yield ((a, b), (x, y), (a, y), (x, b))


def score(args):
    A, moves = args
    out = []
    for m in moves:
        B = toggled(A, m)
        if equality(B):
            out.append((geometry(B), m))
    return out


def scan(pool, A, kinds):
    moves = [m for k in kinds for m in k(A)]
    chunks = [(A, moves[i::24]) for i in range(24)]
    return sorted(x for part in pool.map(score, chunks) for x in part)


if __name__ == "__main__":
    begin = time.perf_counter()
    classes = {}
    for row in g.pairs(GRID):
        if row["positive"] == (0, 1):
            classes.setdefault(row["H"], row["negative"])
    assert len(classes) == 10 and min(classes) == BOUND
    log = []
    with ProcessPoolExecutor(6) as pool:
        best = None
        for H, q in sorted(classes.items()):
            A = GRID.adjacency(((0, 1), q))
            assert equality(A) and 72+geometry(A) == H
            kinds = (slides, swaps) if H == BOUND else (slides,)
            found = scan(pool, A, kinds)
            low = found[0]
            log.append(dict(negative=q, H=str(H), checked=len(found), below=sum(v < BOUND-72 for v, _ in found),
                            lowest=str(72+low[0]), move=low[1]))
            print(q, float(H), len(found), float(72+low[0]), low[1], f"{time.perf_counter()-begin:.0f}s", flush=True)
            if best is None or low[0] < best[0]:
                best = low[0], toggled(A, low[1]), [low[1]], q
        steps = []
        value, A, moves, q = best
        while len(steps) < 6 and time.perf_counter()-begin < 270:
            found = scan(pool, A, (slides, swaps))
            print("descent", len(found), float(72+value), "->", float(72+found[0][0]), found[0][1], f"{time.perf_counter()-begin:.0f}s", flush=True)
            steps.append(dict(checked=len(found), lowest=str(72+found[0][0])))
            if found[0][0] >= value:
                break
            value, m = found[0]
            A = toggled(A, m)
            moves.append(m)
    out = dict(classes=log, start=q, moves=moves, descent=steps, H=str(72+value),
               edges=[(int(a), int(b)) for a, b in zip(*np.nonzero(np.triu(A)))])
    with (HERE/"search.json").open("x", encoding="utf8") as f:
        json.dump(out, f, separators=(",", ":"))
        f.write("\n")
