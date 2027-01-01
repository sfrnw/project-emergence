"""Read a closed surface off the links of a network in which every dot has four links.

A square is a cycle of four links. Keep as many squares as possible so that no link has more than two, no pair of
links at a dot lies on two of them and no three links at a dot close up. Each dot then gets its four links in a
circle. Missing corners are joined into larger faces. Vertices - links + faces is the Euler number chi.
"""
from collections import Counter
from itertools import combinations, product

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix


class Unclear(ValueError):
    """The rules above do not give a reading."""


def squares(A):
    """All four-cycles as (u, a, v, b) in cyclic order."""
    near = [set(map(int, np.flatnonzero(row))) for row in A]
    found = set()
    for u in range(len(A)):
        for v in range(u):
            for a, b in combinations(sorted(near[u] & near[v]), 2):
                found.add(min((v, a, u, b), (a, v, b, u)))
    return sorted(found), near


def pair(a, b):
    return (a, b) if a < b else (b, a)


def read(A, rng=None, limit=4096):
    """Returns faces, chi and measures of doubt. rng breaks ties between equally large sets of squares."""
    A = np.asarray(A).astype(bool)
    n = len(A)
    if (A.sum(1) != 4).any() or A.diagonal().any() or (A != A.T).any():
        raise Unclear("needs four links at every dot")
    cells, near = squares(A)
    corner, link = {}, {}
    for q, c in enumerate(cells):
        for i in range(4):
            corner.setdefault((c[i], *pair(c[i-1], c[(i+1) % 4])), []).append(q)
            link.setdefault(pair(c[i], c[(i+1) % 4]), []).append(q)
    rows = [(q, 2) for q in link.values() if len(q) > 2]+[(q, 1) for q in corner.values() if len(q) > 1]
    for v in range(n):
        for t in combinations(sorted(near[v]), 3):
            sides = [corner.get((v, *p)) for p in combinations(t, 2)]
            if all(sides):
                rows.append((sum(sides, []), 2))
    keep = np.ones(len(cells), bool)
    if rows:
        matrix = csr_matrix((np.ones(sum(len(q) for q, _ in rows)), ([i for i, (q, _) in enumerate(rows) for _ in q], [x for q, _ in rows for x in q])),
                            shape=(len(rows), len(cells)))
        gain = np.ones(len(cells))
        if rng is not None:
            gain += rng.random(len(cells))/(2*len(cells))
        answer = milp(-gain, constraints=LinearConstraint(matrix, -np.inf, [b for _, b in rows]), integrality=np.ones(len(cells)), bounds=Bounds(0, 1))
        if answer.status != 0:
            raise Unclear("no certified optimum")
        keep = answer.x > .5
    known = [set() for _ in range(n)]
    for (v, a, b), q in corner.items():
        if keep[q].any():
            known[v].add((a, b))
    options = []
    for v in range(n):
        w, x, y, z = sorted(near[v])
        rings = [{pair(o[i], o[(i+1) % 4]) for i in range(4)} for o in ((w, x, y, z), (w, x, z, y), (w, y, x, z))]
        options.append([r-known[v] for r in rings if known[v] <= r])
        if not options[-1]:
            raise Unclear("a dot without a circle of links")
    open_dots = [v for v in range(n) if len(options[v]) > 1]
    if np.prod([float(len(options[v])) for v in open_dots]) > limit:
        raise Unclear("too many readings")
    best = None
    for pick in product(*(options[v] for v in open_dots)):
        gaps = {v: options[v][0] for v in range(n)}
        gaps.update(zip(open_dots, pick))
        big = trace({v: g for v, g in gaps.items() if g})
        if best is None or len(big) > len(best):
            best = big
    kept = int(keep.sum())
    return dict(n=n, squares=len(cells), kept=kept, doubtful=len(open_dots), faces=sorted(map(len, best)), walks=best, chi=kept+len(best)-n,
                cells=[c for c, k in zip(cells, keep) if k])


def trace(gaps):
    """Join missing corners into closed walks. Two missing corners at one link belong to its two sides.

    A corner is entered by one link and left by the other. If the far dot misses two corners at the shared link,
    each of them continues one of the two missing corners at the near dot. Both pairings are tried and the one
    with more walks is kept, which can only raise chi."""
    sides = {}
    for v, g in gaps.items():
        for a, b in g:
            sides.setdefault((v, a), []).append((v, a, b))
            sides.setdefault((v, b), []).append((v, a, b))
    links = sorted({pair(v, a) for v, a in sides})
    free = []
    joint = {}
    for u, v in links:
        x, y = sides.get((u, v), []), sides.get((v, u), [])
        if len(x) != len(y):
            raise Unclear("a face that does not close")
        if len(x) == 1:
            joint[u, v] = [(x[0], y[0])]
        else:
            free.append((u, v, x, y))
    if len(free) > 14:
        free, rest = free[:14], free[14:]
        for u, v, x, y in rest:
            joint[u, v] = list(zip(x, y))
    best = None
    for flips in product((0, 1), repeat=len(free)):
        for (u, v, x, y), f in zip(free, flips):
            joint[u, v] = list(zip(x, y[::-1] if f else y))
        near = {}
        for (u, v), both in joint.items():
            for x, y in both:
                near.setdefault(x, {})[v] = y
                near.setdefault(y, {})[u] = x
        left, walks = set(near), []
        while left:
            first = min(left)
            walk, now, out = [], first, first[2]
            while True:
                left.discard(now)
                walk.append(now[0])
                following = near[now][out]
                came = now[0]
                now = following
                out = now[2] if now[1] == came else now[1]
                if now == first:
                    break
            walks.append(walk)
        if best is None or len(walks) > len(best):
            best = walks
    return best or []


def spread(A):
    """Mean number of steps between two dots."""
    A = np.asarray(A).astype(bool)
    n = len(A)
    seen, front, total, step = np.eye(n, dtype=bool), np.eye(n, dtype=bool), 0, 0
    while front.any():
        step += 1
        front = (front.astype(np.int32) @ A.astype(np.int32) > 0) & ~seen
        total += step*front.sum()
        seen |= front
    if not seen.all():
        raise ValueError("not connected")
    return total/n/(n-1)
