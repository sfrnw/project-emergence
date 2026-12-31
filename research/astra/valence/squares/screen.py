"""Prune the frozen first-neighborhood census by square incidence at each endpoint."""
from collections import Counter
from functools import cache
from itertools import combinations, product
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).parent
PREV = runpy.run_path(str(ROOT.parent/"shell/bound.py"))


def candidates():
    counts = json.loads((ROOT.parent/"shell/bounds.json").read_text())
    for name in counts:
        d, e = map(int, name.split("-"))
        below = Counter()
        for rows, links, r, c in PREV["incidences"](d-1, e-1):
            h = [sum(c[j]-1 for u, j in links if u == i) for i in range(d-1)]
            g = [sum(r[i]-1 for i, v in links if v == j) for j in range(e-1)]
            tip = PREV["incident"](d, sum(bool(i) for i in r))
            tip += PREV["incident"](e, sum(bool(j) for j in c))
            for a, b, x, y in PREV["degrees"](d, e):
                outer = PREV["exterior"](a, b, r, c, x, y)
                one = sum(PREV["spoke"](d, *z) for z in zip(a, r, h))
                one += sum(PREV["spoke"](e, *z) for z in zip(b, c, g))
                two = sum(PREV["middle"](a[i], b[j], r[i], c[j]) for i, j in links)
                score = tip+outer+one+two
                if score < 720:
                    below[score] += 1
                    yield score, rows, a, b, x, y, tip+outer
        assert below == {int(k): n for k, n in counts[name]["histogram"].items() if int(k) < 720}


@cache
def possible(n, known, fixed, minimum, maximum):
    # First 'known' incident links have fixed mutual adjacencies.
    # Other links go outside. Only the degree of each in the link graph matters.
    free = [(i, j) for i, j in combinations(range(n), 2) if j >= known]
    answer = set()
    for mask in range(1 << len(free)):
        degree = [0]*n
        for i, j in fixed:
            degree[i] += 1
            degree[j] += 1
        for k, (i, j) in enumerate(free):
            if mask >> k & 1:
                degree[i] += 1
                degree[j] += 1
        if all(minimum <= z <= maximum for z in degree[known:]):
            answer.add(tuple(degree[:known]))
    return answer


@cache
def root(count, forced):
    pairs = sorted(set(combinations(range(count), 2))-set(forced))
    return {tuple(sum(i in p for p in forced+extra) for i in range(count))
            for n in range(len(pairs)+1) for extra in combinations(pairs, n)}


def solutions(record):
    score, rows, a, b, x, y, base = record
    d, e = len(a)+1, len(b)+1
    adj = [tuple(j for j in range(e-1) if m >> j & 1) for m in rows]
    rev = [tuple(i for i, row in enumerate(adj) if j in row) for j in range(e-1)]
    vertices = []
    cost = {}
    for side, (s, ds, links, back) in enumerate(((d, a, adj, rev), (e, b, rev, adj))):
        forced = tuple(z for z in back if len(z) == 2)
        vertices.append(([(side, i) for i in range(s-1)], root(s-1, forced)))
        for i, (z, js) in enumerate(zip(ds, links)):
            fixed = [(0, k) for k, j in enumerate(js, 1) if len(back[j]) == 2]
            shared = len(fixed)
            fixed += list(combinations(range(1, len(js)+1), 2))
            # On the A side an outer neighbor can only be a three or four.
            # On the B side an outer neighbor can only be a four or five.
            ceiling = 3 if z == 5 or (side == 1 and z == 4) else 2
            choices = possible(z, 1+len(js), tuple(fixed), 2, ceiling)
            ids = [(side, i)] + [(2, i, j) if side == 0 else (2, j, i) for j in js]
            vertices.append((ids, choices))
            u, w = 60//s, 60//z
            f = min(u, w)
            offset = 2*u+2*w-120+min(u, len(js)*w-shared*f)
            cost[side, i] = {t: (offset+2*t*f)**2
                             for t in range(shared, min(s-2, z-1-len(js)+shared)+1)}
    for i, js in enumerate(adj):
        for j in js:
            u, w = 60//a[i], 60//b[j]
            f = min(u, w)
            r, c = len(js), len(rev[j])
            offset = 2*u+2*w-120+min(u-(c-1)*f, w-(r-1)*f)
            cost[2, i, j] = {t: (offset+2*t*f)**2
                             for t in range(r+c-2, min(a[i]-3+c, b[j]-3+r)+1)}
    assert score == base+sum(min(z.values()) for z in cost.values())
    options = [[(k, t, v-min(values.values())) for t, v in values.items()
                if score+v-min(values.values()) < 720] for k, values in cost.items()]
    for pick in product(*options):
        total = score+sum(extra for _, _, extra in pick)
        if total >= 720:
            continue
        selected = {k: t for k, t, _ in pick}
        if all(tuple(selected[k] for k in ids) in ok for ids, ok in vertices):
            yield total, selected


def run():
    tested, survivors = Counter(), Counter()
    examples = {}
    for row in candidates():
        score = row[0]
        tested[score] += 1
        valid = list(solutions(row))
        if valid:
            survivors[score] += 1
            examples.setdefault(score, (row, valid[0]))
    print("records", sum(tested.values()), dict(tested))
    print("surviving records", sum(survivors.values()), dict(survivors))
    for k in examples:
        print(k, examples[k])
    return tested, survivors


if __name__ == "__main__":
    run()
