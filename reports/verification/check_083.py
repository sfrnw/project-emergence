"""Replay the EXP-083 development features for EXP-073 and the periodic grids.

Run with src on PYTHONPATH and one BLAS thread. No experiment code is loaded.
"""
import csv
import math
from collections import Counter
from itertools import pairwise
from pathlib import Path
from statistics import fmean

from emergence.compute import full_speed

if __name__ == "__main__":
    full_speed()

import numpy as np
from scipy.linalg import eigh, svdvals


RESULTS = Path(__file__).resolve().parents[2] / "results"
GROWN = {("grown", n, i) for n in (64, 144) for i in range(36)}
GRIDS = {
    **{("square", s*s, 0): (s, s) for s in (8, 10, 12, 16)},
    **{("tube", n, 0): (4, n//4) for n in (64, 100, 144)},
    ("aspect", 64, 0): (4, 16),
    ("aspect", 144, 0): (6, 24),
}


def gaps(levels):
    """Keep the original middle half, then collapse ties for the sensitivity."""
    n = len(levels)
    middle = levels[n//4 : 3*n//4]
    sizes = [b-a if b-a > 1e-9 else 0.0 for a, b in pairwise(middle)]

    def ratio(seq):
        return fmean(min(a, b) / max(a, b) for a, b in pairwise(seq) if a or b)

    return dict(ties=sizes.count(0.0) / len(sizes), ratio=ratio(sizes),
                skipped=sum(a == b == 0 for a, b in pairwise(sizes)),
                distinct=ratio([x for x in sizes if x]))


def distance(adj):
    """Count ordered pairs by the first breadth-first layer that reaches them."""
    total = 0
    for source in range(len(adj)):
        seen = frontier = {source}
        depth = 0
        while frontier:
            depth += 1
            frontier = {v for u in frontier for v in adj[u]} - seen
            seen = seen | frontier
            total += depth * len(frontier)
        if len(seen) != len(adj):
            raise ValueError("disconnected source graph")
    return total / (len(adj) * (len(adj)-1))


def squares(adj):
    """Each simple cycle has a unique smallest vertex a and orientation b < d."""
    counts = Counter()
    for a, neighbors in enumerate(adj):
        for b in neighbors:
            if b <= a:
                continue
            for c in adj[b]:
                if c <= a:
                    continue
                for d in adj[c]:
                    if d > b and d in neighbors:
                        for u, v in pairwise((a, b, c, d, a)):
                            counts[min(u, v), max(u, v)] += 1
    return sum(k == 2 for k in counts.values()) / (sum(map(len, adj)) // 2)


def grown_features(a, n):
    if (a.shape != (n, n) or not np.array_equal(a, a.T)
            or a.diagonal().any() or not np.isin(a, [0, 1]).all()):
        raise ValueError("expected a simple undirected graph")
    adj = [set(np.flatnonzero(row).tolist()) for row in a]
    mean_distance = distance(adj)
    # B.T @ B is the combinatorial Laplacian. Connectivity guarantees one zero.
    u, v = np.nonzero(np.triu(a))
    incidence = np.zeros((len(u), n))
    incidence[np.arange(len(u)), u] = 1
    incidence[np.arange(len(u)), v] = -1
    modes = svdvals(incidence)[::-1] ** 2
    if len(modes) != n or modes[0] > 1e-12 or modes[1] <= 1e-12:
        raise ArithmeticError("expected exactly one null mode")
    levels = eigh(a.astype(float), eigvals_only=True, driver="ev")
    return dict(low8=fmean(modes[1:9]), distance=mean_distance,
                regular=int(all(len(x) == 4 for x in adj)), squares=squares(adj),
                **gaps(levels))


def grid_features(w, h):
    # Fourier modes on a product of two cycles. Each axis of length four
    # contributes an extra simple four-cycle through every edge along it.
    levels = sorted(2*math.cos(math.tau*i/w) + 2*math.cos(math.tau*j/h)
                    for i in range(w) for j in range(h))
    # From a fixed origin the sum of distances around C_k is floor(k^2/4).
    total = h*(w*w//4) + w*(h*h//4)
    return dict(low8=fmean(4-x for x in levels[-9:-1]), distance=total/(w*h-1),
                regular=1, squares=1-(int(w == 4)+int(h == 4))/2, **gaps(levels))


def main():
    rows = {}
    with (RESULTS / "EXP-083/features.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["group"] not in {"grown", "square", "tube", "aspect"}:
                continue
            key = row["group"], int(row["n"]), int(row["i"])
            if key in rows:
                raise ValueError(f"duplicate observation {key}")
            rows[key] = row
    expected = GROWN | set(GRIDS)
    if rows.keys() != expected:
        raise ValueError(f"unexpected or missing observations {rows.keys() ^ expected}")

    replay = {key: grid_features(*dims) for key, dims in GRIDS.items()}
    with np.load(RESULTS / "EXP-073/graphs.npz", allow_pickle=False) as archive:
        keys = [name for name in archive.files if name.startswith("A_")]
        if Counter(keys) != Counter(f"A_{n}_{i}" for _, n, i in GROWN):
            raise ValueError("unexpected EXP-073 graph inventory")
        for key in sorted(GROWN):
            _, n, i = key
            replay[key] = grown_features(archive[f"A_{n}_{i}"], n)

    errors = {}
    for key, values in replay.items():
        for field, value in values.items():
            observed = float(rows[key][field])
            error = abs(value-observed)
            tolerance = 1e-9 if field in {"ratio", "distinct"} else 1e-12
            if not error <= tolerance:
                raise AssertionError(f"{key} {field}: replay {value}, CSV {observed}")
            errors[field] = max(error, errors.get(field, 0.0))
    print(f"Verified {len(GROWN)} grown graphs and {len(GRIDS)} periodic grids")
    print("Maximum absolute errors", errors)
    for group in ("grown", "square", "tube", "aspect"):
        for field, sign in (("low8", -1), ("distance", 1)):
            def endpoints(data):
                return [fmean(float(data[k][field]) for k in sorted(expected)
                              if k[:2] == (group, n)) for n in (64, 144)]

            a, b = endpoints(replay)
            slope = sign * math.log(b/a) / math.log(144/64)
            x, y = endpoints(rows)
            recorded = sign * (math.log(y)-math.log(x)) / (math.log(144)-math.log(64))
            if not abs(slope-recorded) <= 1e-12:
                raise AssertionError((group, field, slope, recorded))
            print(group, field, "means at 64 and 144", a, b, "slope", slope)


if __name__ == "__main__":
    main()
