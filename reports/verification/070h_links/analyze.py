"""EXP-070i. Read immutable EXP-070h starts and emit the locked split as JSON."""
import json
from itertools import product
from math import comb, fsum
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

ARCHIVE = Path(__file__).resolve().parents[3] / "results/EXP-070h"
SCENARIOS = ((.90, .50), (.90, .65), (.90, .80), (.75, .80))


def tail(w, l):
    return sum(comb(w+l, i) for i in range(w, w+l+1)) / 2**(w+l)


def passed(a, b):
    (w, l), (v, m) = a, b
    return w > l and v > m and tail(w+v, l+m) <= .05


def power(d, q):
    masses = {(w, k-w): comb(12, k)*d**k*(1-d)**(12-k)*comb(k, w)*q**w*(1-q)**(k-w)
              for k in range(13) for w in range(k+1)}
    return fsum(x*y for (a, x), (b, y) in product(masses.items(), repeat=2) if passed(a, b))


def contrast(rows):
    if len(rows) != 16:
        raise ValueError("Expected 4 selection and 12 evaluation starts")
    dev, test = rows[:4].sum(axis=0), rows[4:].sum(axis=0)
    low, high = int(dev.argmin()), int(dev.argmax())
    delta = rows[4:, high] - rows[4:, low]
    w, l = int(sum(delta > 0)), int(sum(delta < 0))
    ci = list(binomtest(w, w+l).proportion_ci()) if w+l else None
    return dict(selection=dev.tolist(), evaluation=test.tolist(), low=low, high=high,
                flat=low == high, differences=delta.tolist(), wins=w, losses=l, ties=12-w-l,
                conditional_ci=ci, low_still_min=bool(test[low] == test.min()),
                high_still_max=bool(test[high] == test.max()))


def analyze():
    sizes = {}
    for n in (36, 48):
        rows = []
        for seed in range(48, 64):
            counts = []
            for arm in ("FIX", "ALT"):
                with np.load(ARCHIVE / f"{n}_{seed}_{arm}.npz") as z:
                    counts.append(z["swaps"][65:75].sum(axis=0, dtype=np.int64))
            rows.append(counts[0] + counts[1])
        sizes[str(n)] = dict(starts=rows_to_lists(rows), **contrast(np.stack(rows)))
    a, b = [(v["wins"], v["losses"]) for v in sizes.values()]
    w, l = a[0]+b[0], a[1]+b[1]
    return dict(sizes=sizes, wins=w, losses=l, ties=24-w-l, reference_tail=tail(w, l),
                passed=passed(a, b), power=[dict(d=d, q=q, value=power(d, q)) for d, q in SCENARIOS])


def rows_to_lists(rows):
    return {str(i): row.tolist() for i, row in enumerate(rows, 48)}


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, allow_nan=False))
