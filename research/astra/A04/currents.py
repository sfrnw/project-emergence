"""Ancillary classification of archived A04 triples by exact charge bounds."""
import csv
import math
from collections import Counter

import numpy as np
from numba import njit

from forced import HERE, cases, intervene, ports, prepare, quotient, save


@njit(cache=False)
def axes(rev, pair):
    labels = np.zeros(len(pair), np.int64)
    count = 0
    for i in range(len(pair)):
        if labels[i]:
            continue
        count += 1
        j = i
        while not labels[j]:
            labels[j] = count
            labels[pair[j]] = -count
            j = rev[pair[j]]
        if j != i:
            raise ValueError("Invalid circuit")
    if count != 2 or not (np.all(labels[rev] == -labels) and np.all(labels[pair] == -labels)):
        raise ValueError("Inconsistent currents")
    return labels


@njit(cache=False)
def charges(x, labels):
    a = 0
    b = 0
    for j in range(len(x)):
        if abs(labels[j]) == 1:
            a += labels[j]*x[j]
        else:
            b += (labels[j]//2)*x[j]
    return a, b


def rebuild(row, p):
    n, idx, rep = [int(row[k]) for k in ("n", "idx", "rep")]
    states = np.random.default_rng([20261228, 104, n, idx, rep, 1])
    source = int(states.integers(n))
    mask = p.dist[source, p.owner] <= math.isqrt(n)//4
    x = np.zeros(4*n, dtype=np.int8)
    x[mask] = states.random(mask.sum()) < .75
    if source != int(row["source"]) or x.sum() != int(row["mass"]):
        raise ValueError("Seed mismatch")
    b = np.arange(4*n) ^ np.repeat(list(map(int, row["B"])), 4)
    maps = p.pair, b
    bg = prepare(x, states.permutation(x), p.rev, maps, math.ceil(2*math.sqrt(n)))
    return maps, bg


def classify():
    bins = Counter()
    ever = Counter()
    end = Counter()
    with (HERE/"replicates.csv").open() as f:
        rows = csv.DictReader(f)
        for deck, idx in cases():
            p = ports(quotient(deck))
            for rep in range(32):
                r = next(rows)
                if (r["deck"], int(r["rep"]), int(r["idx"])) != (deck.key, rep, idx):
                    raise ValueError("Ordering mismatch")
                maps, backgrounds = rebuild(r, p)
                basis = [axes(p.rev, m) for m in maps]
                for h, j in enumerate(map(int, r["probes"].split())):
                    for mode in "FX":
                        for name, bg in zip("IBS", backgrounds):
                            x, y = intervene(bg, p.pair, j, mode == "F")
                            gap = int(y.sum()-x.sum())
                            if (gap != (1 if mode == "F" else int(r[name+"_delta"].split()[h]))
                                    or (mode == "F" and int(x.sum()-bg.sum()) !=
                                        int(r[name+"_shift"].split()[h]))):
                                raise ValueError("Intervention mismatch")
                            for arm, labels in zip("IB", basis):
                                da, db = charges(y-x, labels)
                                norm = abs(da)+abs(db)
                                k = mode+name+arm
                                d = int(r[k].split()[h])
                                hit = int(r[k+"_ever"][h])
                                if (norm not in (1, 3) or d < max(norm, abs(gap)) or
                                        (hit and max(norm, abs(gap)) != 1) or
                                        (mode == "F" and norm != 1)):
                                    raise ValueError("Charge bound failed")
                                key = (deck.n, mode, name, arm, abs(gap), norm)
                                bins[key] += 1
                                ever[key] += hit
                                end[key] += int(d == 1)
        if next(rows, None) is not None or sum(bins.values()) != 3488*48:
            raise ValueError("Incomplete panel")
    return [dict(n=k[0], mode=k[1], prep=k[2], growth=k[3], gap=k[4], norm=k[5],
                 count=bins[k], ever=ever[k], end=end[k]) for k in sorted(bins)]


if __name__ == "__main__":
    save("currents.csv", classify())
