"""A04 means, crossed contrasts and paired block intervals."""
import csv

import numpy as np

from forced import HERE, REPS, SIZES, cases, save


def estimates(v, w):
    avg = np.sum(v*w[:, None], axis=-2)
    result = {}
    for i, key in enumerate(("II", "IB", "BI", "BB", "SI", "SB")):
        for j, suffix in enumerate(("", "_ever", "_end")):
            result[key+suffix] = avg[..., 3*i+j]
    ii, ib, bi, bb, si, sb = [result[key] for key in ("II", "IB", "BI", "BB", "SI", "SB")]
    if np.any(bb <= 0) or np.any(sb <= 0):
        raise ValueError("Undefined ratio")
    result.update(D=ii/bb, S=si/sb, CI=ib-ii, CB=bi-bb, growth_I=ii-ib,
                  growth_B=bi-bb, growth=(ii-ib+bi-bb)/2, prep=(ii-bi+ib-bb)/2)
    return result


def vector(row, tag):
    v = []
    for arm in ("II", "IB", "BI", "BB", "SI", "SB"):
        key = tag+arm
        bits = list(map(int, row[key].split()))
        ever = list(map(int, row[key+"_ever"]))
        if len(bits) != 4 or len(ever) != 4 or any(d < 1 or d % 2 != 1 for d in bits):
            raise ValueError("Invalid probe data")
        v.extend((sum(bits)/4, sum(ever)/4, bits.count(1)/4))
    return v


def summarize(n, keys, rows, tag):
    groups = {d.key: [] for d in keys}
    for r in rows:
        groups[r["deck"]].append(r)
    if not groups or any([int(r["rep"]) for r in g] != list(range(REPS))
                         for g in groups.values()):
        raise ValueError("Incomplete panel")
    w = np.array([1/d.aut for d in keys])
    w /= w.sum()
    grid = np.array([[vector(r, tag) for r in g] for g in groups.values()])
    point = estimates(grid.mean(axis=1), w)
    rng = np.random.default_rng([104, 2026, n])
    batches = []
    for _ in range(40):
        ids = rng.integers(REPS, size=(50, len(w), REPS))
        means = grid[np.arange(len(w))[None, :, None], ids].mean(axis=2)
        batches.append(estimates(means, w))
    row = dict(n=n, tag=tag, classes=len(w), **point)
    for name in point:
        lo, hi = np.percentile(np.concatenate([m[name] for m in batches]), [2.5, 97.5])
        row[name+"_lo"], row[name+"_hi"] = lo, hi
    flags = []
    for name, threshold in (("D", .80), ("S", 1), ("CI", 0), ("CB", 0)):
        row[name+"_gate"] = "outside"
        if n in (240, 480) and tag == "F":
            row[name+"_gate"] = (point[name] <= threshold if name == "D"
                                 else point[name] > threshold)
            if row[name+"_lo"] <= threshold <= row[name+"_hi"]:
                flags.append(name)
    row["crossings"] = " ".join(flags)
    return row


if __name__ == "__main__":
    with (HERE/"replicates.csv").open() as f:
        rows = list(csv.DictReader(f))
    if len(rows) != REPS*109:
        raise ValueError("Unexpected count")
    panel = cases()
    save("summary.csv", [summarize(n, [d for d, i in panel if d.n == n],
                                   [r for r in rows if int(r["n"]) == n], tag)
                         for n in SIZES for tag in "FX"])
