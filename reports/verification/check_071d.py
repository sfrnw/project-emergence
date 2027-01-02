"""EXP-071d. Directed-edge replay, pairwise scatter and combinatorial null moments."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
import json
from math import comb
from pathlib import Path

import numpy as np
from check_071 import check, distances, flat

DATA = Path(__file__).resolve().parents[2]/"results"
SOURCE = DATA/"EXP-071"
OUT = DATA/"EXP-071d"


def replay(A, j):
    N = A[::-1, ::-1]
    D = distances(N)
    edges = [tuple(e) for e in np.argwhere(N)]
    index = {e: k for k, e in enumerate(edges)}
    swap = [index[v, u] for u, v in edges]
    mate = []
    for u, v in edges:
        w, = [w for w in np.flatnonzero(N[u]) if w != v and (N[v] & N[w]).sum() == 1]
        mate.append(index[u, w])

    def meet(z):
        p, q, r, s = (z[i::4] for i in range(4))
        two = ~(p ^ q ^ r ^ s) & ((p ^ q) | (p ^ r) | (p ^ s))
        return z[mate] ^ np.repeat(two, 4, axis=0)

    def packed(bits):
        return np.packbits(bits.T.copy(), axis=1, bitorder="little").view("<u8")

    def unpacked(z):
        return np.unpackbits(z.copy().view("u1"), axis=1, bitorder="little").T.astype(int)

    rng = np.random.Generator(np.random.PCG64([71042027, 48, j]))
    centers = 47-rng.integers(0, 48, size=512)
    keys = rng.uniform(size=(512, 48))[:, ::-1]
    noise = rng.uniform(size=(512, 192))[:, ::-1]
    changes = np.zeros_like(noise, dtype=bool)
    for t, (a, b, c) in enumerate(rng.integers(0, 4, size=(512, 3))):
        u = centers[t]
        v = np.flatnonzero(N[u])[3-b]
        changes[t, 4*u+3-a] = changes[t, 4*v+3-c] = True
    plus = D[centers] % 2 == 0
    near = np.zeros_like(plus)
    for t, u in enumerate(centers):
        group = sorted(range(48), key=lambda v: (D[u, v], keys[t, v], -v))
        near[t, group[:24]] = True
    mask = np.repeat(near, 4, axis=1)
    z = packed(noise < np.where(mask, .95, .05))
    for _ in range(64):
        z = meet(z)[swap]
    z ^= packed(changes)
    turn = unpacked(z)
    for _ in range(64):
        z = meet(z[swap])
    y = unpacked(z)
    red = np.repeat(plus, 4, axis=1)
    check(np.array_equal((red*turn).sum(1), (red*y).sum(1)), "plus count")
    check(np.array_equal((~red*turn).sum(1), (~red*y).sum(1)), "minus count")
    return np.column_stack(((near & plus).sum(1), (red*turn).sum(1),
                            (~red*turn).sum(1), (mask*y).sum(1))).tolist()


@lru_cache(None)
def variance(pop, marked, k):
    weights = {x: comb(marked, x)*comb(pop-marked, k-x) for x in range(k+1)}
    total = sum(weights.values())
    check(total == comb(pop, k), "mass")
    return F(sum(x*x*w for x, w in weights.items()), total)-F(sum(x*w for x, w in weights.items()), total)**2


def verify():
    graphs = np.load(SOURCE/"graphs.npz")
    summary = json.loads((OUT/"summary.json").read_text())
    groups = defaultdict(list)
    for j in range(24):
        key = f"A_48_{j}"
        A = graphs[key].astype(bool)
        if flat(A):
            rows = replay(A, j)
            check(rows == json.loads((OUT/(key+".json")).read_text()), key)
            for h, k, l, x in rows:
                groups[j, h, k, l].append(x)
    df, by = defaultdict(int), defaultdict(F)
    rival = F()
    strata = []
    for (j, h, k, l), xs in sorted(groups.items()):
        n = len(xs)
        if n == 1:
            continue
        v = variance(96, 4*h, k)+variance(96, 96-4*h, l)
        scatter = F(sum((x-y)**2 for i, x in enumerate(xs) for y in xs[:i]), n)
        df[j] += n-1
        by[j] += scatter/v
        rival += scatter/variance(192, 96, k+l)
        strata.append((n, 4*h, k, l, float(v)))
    d = sum(df.values())
    t = sum(by.values())/d
    check(len(df) == len(summary["draws"]) == 22 and d == summary["df"], "coverage")
    for j in df:
        row = summary["draws"][str(j)]
        check(row["df"] == df[j] and abs(row["ratio"]-by[j]/df[j]) < 1e-12, "draw", j)
    check(abs(t-summary["ratio"]) < 1e-12 and abs(rival/d-summary["unrestricted"]) < 1e-12, "ratio")
    # Replay the specified RNG but use centered residuals rather than subtracting second moments.
    sizes, m, k, l, var = map(np.array, zip(*strata))
    g = np.repeat(np.arange(len(sizes)), sizes)
    rng = np.random.default_rng(71042028)
    refs = []
    for expected in summary["reference"]:
        x = rng.hypergeometric(m[g], 96-m[g], k[g])+rng.hypergeometric(96-m[g], m[g], l[g])
        mean = np.bincount(g, weights=x)/sizes
        actual = np.sum((x-mean[g])**2/var[g])/d
        check(abs(actual-expected) < 1e-12 and abs(actual-float(t)) > 1e-12, "reference")
        refs.append(actual)
    left = sum(x < float(t) for x in refs)
    p = min(1., (1+min(left, 1999-left))/1000)
    check(len(refs) == 1999 and p == summary["p"] and summary["reject"] == (p <= .05), "test")
    print("Verified", len(groups), "strata,", len(strata), "repeated,", d, "df,", float(t), "p", p, "below", left)


if __name__ == "__main__":
    verify()
