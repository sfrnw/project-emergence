"""EXP-081. Head-on collisions of straight lines under the rule of EXP-076, on the plane and on the sheets of EXP-075.

Usage: python collisions.py          writes results/EXP-081/summary.json
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-076"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
import run_exp076 as old

OUT = ROOT/"results/EXP-081"
GOOD = {0: {-2, -1, 1, 2}, 1: {-1, 0, 1}}   # good offsets of an end for an even and an odd number of free rows
TICKS = 8       # from the last state in which the lines do not feel each other until they are apart again
LONG = 24       # longest line in the finite check; every window of a longer pair occurs among these
FREE = {1: 3, 0: 4}   # free rows between the two present lines at the start


def tick(before, now):
    c = sum(np.roll(now, (i, j), (0, 1)).astype(np.int8) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)
    return now, (~now & old.BORN[c]) ^ before


def start(a, b, off, free, shape=None):
    """Line a moves down with its left end in column 0, line b moves up with its left end in column off. Returns dots before and now."""
    now = {(0, j) for j in range(a)} | {(free+1, off+j) for j in range(b)}
    before = {(-1, j) for j in range(a)} | {(free+2, off+j) for j in range(b)}
    return before, now


def board(dots, rows=(-16, 24), cols=(-20, 50)):
    s = np.zeros((rows[1]-rows[0], cols[1]-cols[0]), bool)
    for i, j in dots:
        s[i-rows[0], j-cols[0]] = True
    return s


def plane(a, b, off, free, ticks=TICKS):
    before, now = (board(q) for q in start(a, b, off, free))
    states = [before, now]
    for _ in range(ticks):
        before, now = tick(before, now)
        states.append(now)
    return states


def rewinds(states):
    """The first place where the run turns into its own past: ('silent', t) or ('repeat', t), else None."""
    for t in range(1, len(states)-1):
        if (states[t+1] == states[t-1]).all():
            return "silent", t-1
        if (states[t+1] == states[t]).all():
            return "repeat", t-1
    return None


def ends_good(a, b, off, odd):
    if a == b == 3 and odd:
        return off in {-2, -1, 1, 2}   # the only pair in which the two ends feel each other
    return off in GOOD[odd] and off+b-a in GOOD[odd]


def census():
    """All pairs of lengths 3 to LONG with both ends good, and all overlapping pairs up to 12 with a bad end."""
    kinds, bad = Counter(), Counter()
    for odd in (1, 0):
        for a in range(3, LONG+1):
            for off in range(-2, 3):
                for b in range(max(3, a-4), min(LONG, a+4)+1):
                    if ends_good(a, b, off, odd):
                        kinds[odd, str(rewinds(plane(a, b, off, FREE[odd])))] += 1
        for a in range(3, 13):
            for b in range(3, 13):
                for off in range(1-b, a):
                    if not ends_good(a, b, off, odd):
                        states = plane(a, b, off, FREE[odd], 14)
                        bad[odd, "rewinds" if rewinds(states) else "larger than both lines" if states[-1].sum() > a+b else "other"] += 1
    return {f"{k}": v for k, v in kinds.items()}, {f"{k}": v for k, v in bad.items()}


def sheet(job):
    """Every placement of lengths 3 and 4 on one closed sheet, with both ends good and with enough room."""
    name, A = job
    A = A.astype(int)
    M, shared, n, guide = old.close(A), A @ A, len(A), old.compass(A)
    plans = []
    for odd in (1, 0):
        for a in (3, 4):
            for b in (3, 4):
                for off in range(-2, 3):
                    if ends_good(a, b, off, odd):
                        states = plane(a, b, off, FREE[odd])
                        used = np.any(states, 0)
                        room = np.any([np.roll(used, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)
                        spots = lambda s: [(int(i)-16, int(j)-20) for i, j in np.argwhere(s)]
                        plans.append((spots(states[0]), spots(states[1]), spots(room)))
    done = right = 0
    for v in range(n):
        for p in np.flatnonzero(A[v]):
            for q in np.flatnonzero(A[v]):
                if p == q or shared[p, q] != 2:
                    continue
                P = old.unroll(guide, v, int(p), int(q), span=10)
                for before, now, room in plans:
                    if len({P[s] for s in room}) < len(room):
                        continue
                    x, y = np.zeros(n, bool), np.zeros(n, bool)
                    x[[P[s] for s in before]] = y[[P[s] for s in now]] = True
                    b, c = x.copy(), y.copy()
                    done += 1
                    # A rewound run shows its first two states again in reversed order.
                    for _ in range(TICKS):
                        b, c = old.tick(b, c, M)
                        if (b == y).all() and (c == x).all():
                            right += 1
                            break
    return dict(name=name, dots=n, placements=done, rewound=right)


def main():
    good, bad = census()
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        jobs = [(f"{arm}_{r['start']}", z[f"A_{arm}_{r['start']}"]) for arm in runs for r in runs[arm] if r["closed"]]
    with ProcessPoolExecutor(6) as pool:
        sheets = list(pool.map(sheet, jobs))
    OUT.mkdir(exist_ok=True)
    (OUT/"summary.json").write_text(json.dumps(dict(good=good, bad=bad, sheets=sheets), indent=1)+"\n", encoding="utf-8")
    print(good, bad, len(sheets), sum(s["placements"] for s in sheets), sum(s["rewound"] for s in sheets), sum(s["placements"] > 0 for s in sheets))


if __name__ == "__main__":
    main()
