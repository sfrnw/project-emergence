"""Fixed-age three-bit challenges on two balanced routing maps."""
import csv
import math
import sys
from io import StringIO
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"A03"))
from balanced import SIZES, cases, encode, lengths, merge, ports, quotient, split, tick, visits

REPS = 32


def draw(p, idx, rep):
    n = len(p.active)
    routes, states, probes = (np.random.default_rng([20261228, 104, n, idx, rep, j])
                              for j in range(3))
    ineligible = disjoint = 0
    for attempt in range(1, 10001):
        parent = (np.arange(4*n).reshape(n, 4) ^ routes.integers(1, 4, (n, 1))).ravel()
        merge(p.rev, parent, routes.permutation(n), routes.integers(2, size=n))
        eligible = np.flatnonzero(visits(p.rev, parent) == n)
        if not len(eligible):
            ineligible += 1
            continue
        v = int(routes.choice(eligible))
        b = split(p.rev, parent, v, n)
        same = np.flatnonzero(p.pair == b)
        if not len(same):
            disjoint += 1
            continue
        break
    else:
        raise RuntimeError("No matching support")
    if len(same) % 4 or attempt != ineligible+disjoint+1 or lengths(p.rev, b) != [n]*4:
        raise ValueError("Invalid balanced draw")
    source = int(states.integers(n))
    mask = p.dist[source, p.owner] <= math.isqrt(n)//4
    x = np.zeros(4*n, dtype=np.int8)
    x[mask] = states.random(mask.sum()) < .75
    js = probes.choice(same, size=4, replace=True)
    meta = dict(attempts=attempt, ineligible=ineligible, disjoint=disjoint, cut=v,
                agree=len(same)//4, source=source, mass=int(x.sum()), B=encode(b),
                probes=" ".join(map(str, js)))
    return (p.pair, b), x, states.permutation(x), js, meta


@njit(cache=False)
def evolve(x, rev, pair, H, inverse, scatter=True):
    mass = x.sum()
    y = x.copy()
    for _ in range(H):
        y = tick(y, rev, pair, inverse, scatter)
        if y.sum() != mass:
            raise ValueError("Mass drift")
    return y


def prepare(x, s, rev, maps, H):
    result = []
    for pair in maps:
        y = evolve(x, rev, pair, H, False)
        if not np.array_equal(evolve(y, rev, pair, H, True), x):
            raise ValueError("Failed preparation replay")
        result.append(y)
    if s.sum() != x.sum():
        raise ValueError("Shuffled mass drift")
    return (*result, s)


@njit(cache=False)
def intervene(bg, pair, j, forced):
    a = bg.copy()
    base = j//4*4
    if forced:
        for i in range(base, base+4):
            if i != j:
                a[i] = int(i == pair[j])
    b = a.copy()
    for i in range(base, base+4):
        if i != j:
            b[i] ^= 1
    return a, b


@njit(cache=False)
def growth(a, b, rev, pair, H, j, dist, forced, scatter=True):
    ma, mb = a.sum(), b.sum()
    if np.sum(a != b) != 3:
        raise ValueError("Initial distance")
    if forced:
        u = tick(a, rev, pair, False, True)
        v = tick(b, rev, pair, False, True)
        if (mb != ma+1 or np.sum(u != v) != 1 or u[rev[pair[j]]] == v[rev[pair[j]]]):
            raise ValueError("No common single-port predecessor")
    x, y = a.copy(), b.copy()
    ever = 0
    d = 3
    for t in range(1, H+1):
        x = tick(x, rev, pair, True, scatter)
        y = tick(y, rev, pair, True, scatter)
        if x.sum() != ma or y.sum() != mb:
            raise ValueError("Mass drift")
        d = 0
        for i in range(len(x)):
            if x[i] != y[i]:
                d += 1
                if dist[i//4] > t:
                    raise ValueError("Outside light cone")
        if d % 2 != 1 or d < abs(ma-mb) or (not scatter and d != 3):
            raise ValueError("Invalid damage")
        if d == 1:
            ever = 1
    if (not np.array_equal(evolve(x, rev, pair, H, False, scatter), a) or
            not np.array_equal(evolve(y, rev, pair, H, False, scatter), b)):
        raise ValueError("Pair not recovered")
    return d, ever


def measure(deck, idx):
    n = deck.n
    H = math.ceil(2*math.sqrt(n))
    p = ports(quotient(deck))
    if not p.active.all() or lengths(p.rev, p.pair) != [n]*4:
        raise ValueError("Unsupported graph")
    support = set()
    for rep in range(REPS):
        maps, x, s, js, meta = draw(p, idx, rep)
        backgrounds = prepare(x, s, p.rev, maps, H)
        row = dict(n=n, deck=deck.key, idx=idx, aut=deck.aut, rep=rep, **meta)
        support.add(meta["B"])
        for tag in "FX":
            for prep, bg in zip("IBS", backgrounds):
                samples = [intervene(bg, p.pair, j, tag == "F") for j in js]
                if tag == "F":
                    row[prep+"_shift"] = " ".join(str(int(a.sum()-x.sum())) for a, _ in samples)
                else:
                    row[prep+"_delta"] = " ".join(str(int(b.sum()-a.sum())) for a, b in samples)
                for arm, pair in zip("IB", maps):
                    vals = [growth(a, b, p.rev, pair, H, j, p.dist[j//4], tag == "F")
                            for j, (a, b) in zip(js, samples)]
                    key = tag+prep+arm
                    row[key] = " ".join(str(v[0]) for v in vals)
                    row[key+"_ever"] = "".join(str(v[1]) for v in vals)
        yield row
    if len(support) < 2:
        raise ValueError("Balanced null unresolved")


def save(name, rows):
    buf = StringIO()
    out = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    path = HERE/name
    if path.exists():
        if path.read_text("ascii") != buf.getvalue():
            raise ValueError("Would replace "+name)
    else:
        path.write_text(buf.getvalue(), encoding="ascii", newline="\n")


if __name__ == "__main__":
    data = []
    for d, idx in cases():
        data.extend(measure(d, idx))
        if len(data) % (REPS*10) == 0:
            print(len(data), d.n, flush=True)
    save("replicates.csv", data)
    print("Completed", len(data))
