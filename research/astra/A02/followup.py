"""Separate equal-current follow-up. No reuse of primary random streams."""
import csv
import math
from collections import defaultdict

import numpy as np
from numba import njit

from run import HERE, SIZES, circuits, parse, ports, quotient, save, trial


@njit(cache=False)
def root(parent, x):
    while x != parent[x]:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


@njit(cache=False)
def reroute(rev, original, order, choices, split):
    """Union the initial alternating incidence cycles, then split one."""
    pair = original.copy()
    parent = np.arange(len(pair))
    for i in range(len(pair)):
        for j in (pair[i], rev[i]):
            parent[root(parent, i)] = root(parent, j)
    for v in order:
        i = 4*v
        a = root(parent, i)
        b = root(parent, i+1 if pair[i] != i+1 else i+2)
        if a != b:
            parent[a] = b
            s = (pair[i]-i+choices[v]) % 3 + 1
            for j in range(4):
                pair[i+j] = i+(j ^ s)
    if circuits(rev[pair]) != 1:
        raise RuntimeError("Merge did not produce one circuit")
    i = split*4
    old = pair[i]-i
    for s in (1, 2, 3):
        if s != old:
            for j in range(4):
                pair[i+j] = i+(j ^ s)
            if circuits(rev[pair]) == 2:
                return pair
    raise RuntimeError("Euler circuit did not split")


def draw_follow(p, idx, rep):
    n = len(p.active)
    rng = np.random.default_rng([20261227, 1022, n, idx, rep])
    null = (np.arange(4*n).reshape(n, 4) ^ rng.integers(1, 4, (n, 1))).ravel()
    matched = reroute(p.rev, null, rng.permutation(n), rng.integers(2, size=n),
                      int(rng.integers(n)))
    source = int(rng.integers(n))
    mask = p.dist[source, p.owner] <= math.isqrt(n)//4
    x = np.zeros(4*n, dtype=np.int8)
    x[mask] = rng.random(mask.sum()) < .75
    return null, matched, source, x, rng.permutation(x), int(rng.integers(4*n))


def measure_follow(deck, idx):
    p = ports(quotient(deck))
    n = deck.n
    T = math.ceil(2*math.sqrt(n))
    if circuits(p.rev[p.pair]) != 2:
        raise RuntimeError("Outside follow-up stratum")
    for rep in range(48):
        null, matched, source, x, y, flip = draw_follow(p, idx, rep)
        row = dict(n=n, deck=deck.key, idx=idx, rep=rep, source=source,
                   particles=int(x.sum()), flip=flip, aut=deck.aut)
        for label, pair in [("intrinsic", p.pair), ("random", null), ("two", matched)]:
            row[label+"_C"] = circuits(p.rev[pair])
            row[label+"_same"] = np.mean(p.pair == pair)
            for tag, start in [("D", x), ("S", y)]:
                damage = trial(start, p.rev, pair, True, T, flip, p.dist[flip//4])[2]
                row[tag+"_"+label] = round(damage*4*n)
        if row["two_C"] != 2 or x.sum() != y.sum():
            raise RuntimeError("Unmatched control")
        yield row


def summary(n, data):
    groups = defaultdict(list)
    for r in data:
        groups[r["deck"]].append(r)
    if not groups or any(len(v) != 48 for v in groups.values()):
        raise RuntimeError("Incomplete follow-up")
    w = np.array([1/g[0]["aut"] for g in groups.values()])
    w /= w.sum()
    fields = ("D_intrinsic", "D_random", "D_two", "S_intrinsic", "S_random", "S_two",
              "random_C", "random_same", "two_same")
    grid = np.array([[[r[k] for k in fields] for r in rows] for rows in groups.values()])
    point = w @ grid.mean(axis=1)
    result = dict(n=n, classes=len(w), **dict(zip(fields, point)))
    rng = np.random.default_rng([1022, 2026, n])
    draws = []
    for _ in range(40):
        ids = rng.integers(48, size=(50, len(w), 48))
        means = grid[np.arange(len(w))[None, :, None], ids].mean(axis=2)
        draws.append(np.sum(means*w[:, None], axis=1))
    draws = np.concatenate(draws)
    for start, i in [("D", 0), ("S", 3)]:
        result[start+"_ratio"] = point[i]/point[i+2]
        lo, hi = np.percentile(draws[:, i]/draws[:, i+2], [2.5, 97.5])
        result[start+"_lo"], result[start+"_hi"] = lo, hi
        result[start+"_pass"] = point[i] <= .8*point[i+2]
    return result


def main():
    with (HERE/"by_class.csv").open() as f:
        classes = list(csv.DictReader(f))
    rows, totals = [], []
    for n in SIZES:
        group = sorted((r for r in classes if int(r["n"]) == n), key=lambda r: r["deck"])
        data = [row for idx, r in enumerate(group) if float(r["C"]) == 2
                for row in measure_follow(parse(r["deck"]), idx)]
        rows.extend(data)
        totals.append(summary(n, data))
        print(n, len(data), flush=True)
    save("followup_replicates.csv", rows)
    save("followup_totals.csv", totals)


if __name__ == "__main__":
    main()
