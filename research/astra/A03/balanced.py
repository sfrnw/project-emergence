"""A03 balanced and unrestricted splits of the same accepted Euler tour."""
import csv
import math
import sys
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
A02 = HERE.parent/"A02"
sys.path.insert(0, str(A02))
from followup import root
from run import SIZES, panel, parse, ports, quotient, tick


def cases():
    with (A02/"by_class.csv").open() as f:
        selected = {r["deck"] for r in csv.DictReader(f) if float(r["C"]) == 2}
    full = panel()
    result = []
    for n in SIZES:
        keys = sorted(r["deck"] for r in full if int(r["n"]) == n)
        result.extend((parse(k), i) for i, k in enumerate(keys) if k in selected)
    if len(result) != len(selected) or len(result) != 109:
        raise ValueError("Incomplete panel")
    return result


@njit(cache=False)
def merge(rev, pair, order, choices):
    parent = np.arange(len(pair))
    for j in range(len(pair)):
        for k in (rev[j], pair[j]):
            parent[root(parent, j)] = root(parent, k)
    for v in order:
        i = 4*v
        a = root(parent, i)
        b = root(parent, i+2 if pair[i] == i+1 else i+1)
        if a != b:
            parent[a] = b
            s = (pair[i]-i+choices[v]) % 3 + 1
            for j in range(4):
                pair[i+j] = i+(j ^ s)


@njit(cache=False)
def visits(rev, pair):
    n = len(rev)//4
    first = np.full(n, -1)
    gap = np.zeros(n, dtype=np.int64)
    k = 0
    for i in range(2*n):
        v = k//4
        if first[v] == -1:
            first[v] = i
        elif gap[v] == 0:
            gap[v] = i-first[v]
        else:
            raise ValueError("Third visit")
        k = rev[pair[k]]
        if k == 0 and i+1 != 2*n:
            raise ValueError("Short tour")
    if k or np.any(gap == 0):
        raise ValueError("Invalid Euler tour")
    return np.minimum(gap, 2*n-gap)


@njit(cache=False)
def lengths(rev, pair):
    seen = np.zeros(len(rev), dtype=np.bool_)
    result = []
    for i in range(len(pair)):
        if seen[i]:
            continue
        j = i
        size = 0
        while not seen[j]:
            seen[j] = True
            j = rev[pair[j]]
            size += 1
        if j != i:
            raise ValueError("Invalid permutation")
        result.append(size)
    result.sort()
    return result


def split(rev, pair, v, short):
    i = int(4*v)
    result = pair.copy()
    for s in (1, 2, 3):
        if i+s != pair[i]:
            result[i:i+4] = np.arange(i, i+4) ^ s
            if lengths(rev, result) == [short]*2 + [len(pair)//2-short]*2:
                return result
    raise ValueError("Tour did not split at specified lengths")


def draw(p, idx, rep):
    n = len(p.active)
    routes, states = (np.random.default_rng([20261228, 103, n, idx, rep, j])
                      for j in range(2))
    for attempt in range(1, 10001):
        pair = (np.arange(4*n).reshape(n, 4) ^ routes.integers(1, 4, (n, 1))).ravel()
        merge(p.rev, pair, routes.permutation(n), routes.integers(2, size=n))
        gaps = visits(p.rev, pair)
        eligible = np.flatnonzero(gaps == n)
        if len(eligible):
            break
    else:
        raise RuntimeError("Unresolved rejection sampler")
    b = int(routes.choice(eligible))
    u = int(routes.integers(n))
    balanced = split(p.rev, pair, b, n)
    other = split(p.rev, pair, u, int(gaps[u]))
    source = int(states.integers(n))
    mask = p.dist[source, p.owner] <= math.isqrt(n)//4
    disk = np.zeros(4*n, dtype=np.int8)
    disk[mask] = states.random(mask.sum()) < .75
    shuffled = states.permutation(disk)
    flips = states.choice(4*n, size=8, replace=False)
    meta = dict(attempts=attempt, eligible=len(eligible), b=b, u=u, short=int(gaps[u]),
                source=source, mass=int(disk.sum()), flips=" ".join(map(str, flips)))
    return (p.pair, balanced, other), (disk, shuffled), flips, meta


@njit(cache=False)
def susceptible(bits, i, pair):
    """The two cross ports agree and the mate has the opposite value."""
    j = pair[i]
    base = i//4*4
    total = bits[base]+bits[base+1]+bits[base+2]+bits[base+3]
    return total-bits[i]-bits[j] == 2*(1-bits[j])


@njit(cache=False)
def echo(x, rev, pair, T, flips, dist):
    size = len(x)
    mass = x.sum()
    f = x.copy()
    for _ in range(T):
        f = tick(f, rev, pair, False, True)
        if f.sum() != mass:
            raise ValueError("Forward mass changed")
    changed = np.empty((len(flips), size), dtype=np.int8)
    final = np.ones(len(flips), dtype=np.int64)
    for j, port in enumerate(flips):
        changed[j] = f
        changed[j, port] ^= 1
    counts = changed.sum(axis=1)
    first = np.zeros(size, dtype=np.int64)
    # Map current ports to midpoint origins assuming unbranched motion.
    origin = np.arange(size)
    for t in range(1, T+1):
        src = f[rev]
        for i in range(size):
            k = origin[rev[i]]
            if first[k] == 0 and susceptible(src, i, pair):
                first[k] = t
        origin = origin[rev[pair]]
        f = tick(f, rev, pair, True, True)
        if f.sum() != mass:
            raise ValueError("Inverse mass changed")
        for j, port in enumerate(flips):
            z = tick(changed[j], rev, pair, True, True)
            if z.sum() != counts[j]:
                raise ValueError("Perturbed mass changed")
            changed[j] = z
            d = 0
            for i in range(size):
                if z[i] != f[i]:
                    if dist[port//4, i//4] > t:
                        raise ValueError("Light cone violated")
                    d += 1
            if d % 2 != 1 or (not first[port] and d != 1) or (first[port] == t and d != 3):
                raise ValueError("Split prediction failed")
            final[j] = d
    if not np.array_equal(f, x):
        raise ValueError("Inverse failed")
    return first, final


def encode(pair):
    return "".join(str(int(v % 4)) for v in pair[::4])


def measure(deck, idx):
    n = deck.n
    p = ports(quotient(deck))
    if not p.active.all() or lengths(p.rev, p.pair) != [n]*4:
        raise ValueError("Intrinsic length failure")
    seen = set()
    for rep in range(48):
        maps, starts, flips, meta = draw(p, idx, rep)
        row = dict(n=n, deck=deck.key, idx=idx, aut=deck.aut, rep=rep, **meta)
        if starts[0].sum() != starts[1].sum():
            raise ValueError("Mass mismatch")
        for arm, pair in zip("IBU", maps):
            row[arm] = encode(pair)
            row[arm+"_match"] = np.mean(pair == p.pair)
            for tag, x in zip("DS", starts):
                key = tag+arm
                first, final = echo(x, p.rev, pair, math.ceil(2*math.sqrt(n)), flips, p.dist)
                row[key+"_d"] = final.mean()
                row[key+"_hits"] = np.count_nonzero(first)
                row[key+"_one"] = np.count_nonzero(first == 1)
                row[key+"_sample"] = " ".join(map(str, final))
                row[key+"_times"] = " ".join(map(str, first[flips]))
        seen.add(row["B"])
        yield row
    if len(seen) < 2:
        raise RuntimeError("Unresolved balanced support")
