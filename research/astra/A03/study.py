"""Frozen A03 point tests and paired block bootstrap."""
import csv
from io import StringIO

import numpy as np

from balanced import HERE, SIZES, cases, measure


def save(name, rows):
    buf = StringIO()
    out = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    target = HERE/name
    if target.exists():
        if target.read_text("ascii") != buf.getvalue():
            raise ValueError(f"Would replace {name}")
    else:
        target.write_text(buf.getvalue(), encoding="ascii", newline="\n")


def metrics(grid, weights):
    avg = np.sum(grid*weights[:, None], axis=-2)
    result = {}
    for j, tag in enumerate("DS"):
        vals = avg[..., 6*j:6*j+6]
        damage, prob = vals[..., :3], vals[..., 3:]
        if np.any(prob <= 0):
            raise ValueError("Unresolved branch probability")
        excess = (damage-1)/prob
        for arm, d, p, a in zip("IBU", *[np.moveaxis(x, -1, 0)
                                        for x in (damage, prob, excess)]):
            result[tag+arm+"_mean"] = d
            result[tag+arm+"_prob"] = p
            result[tag+arm+"_excess"] = a
        result[tag+"_IB"] = damage[..., 0]/damage[..., 1]
        result[tag+"_BU"] = damage[..., 1]/damage[..., 2]
        result[tag+"_M"] = excess[..., 0]-excess[..., 1]
    return result


def summarize(n, rows):
    groups = {}
    for r in rows:
        groups.setdefault(r["deck"], []).append(r)
    if not groups or any([r["rep"] for r in group] != list(range(48))
                         for group in groups.values()):
        raise ValueError("Missing or repeated replicate")
    weights = np.array([1/group[0]["aut"] for group in groups.values()])
    weights /= weights.sum()

    def vector(r):
        return [r[t+a+"_"+k]/divisor for t in "DS" for k, divisor in
                (("d", 1), ("hits", 4*n)) for a in "IBU"]

    grid = np.array([[vector(r) for r in g] for g in groups.values()])
    point = metrics(grid.mean(axis=1), weights)
    row = dict(n=n, classes=len(groups), attempts=sum(r["attempts"] for r in rows),
               maximum=max(r["attempts"] for r in rows),
               eligible=np.mean([r["eligible"] for r in rows]),
               min_distinct=min(len({r["B"] for r in g}) for g in groups.values()),
               same_BI=sum(r["B"] == r["I"] for r in rows),
               same_BU=sum(r["B"] == r["U"] for r in rows),
               equal_U=sum(r["short"] == n for r in rows),
               agreement=np.mean([r["B_match"] for r in rows]), **point)
    rng = np.random.default_rng([103, 2026, n])
    batches = []
    for _ in range(40):
        ids = rng.integers(48, size=(50, len(groups), 48))
        sample = grid[np.arange(len(groups))[None, :, None], ids].mean(axis=2)
        batches.append(metrics(sample, weights))
    rules = {"D_IB": (.8, np.less_equal)}
    if n in (64, 240, 480):
        rules["S_IB"] = (1, np.greater)
    if n in (240, 480):
        rules.update(D_M=(0, np.less), S_M=(0, np.greater))
    flags = []
    for name in point:
        lo, hi = np.percentile(np.concatenate([m[name] for m in batches]), [2.5, 97.5])
        row[name+"_lo"], row[name+"_hi"] = lo, hi
        if name in rules and lo <= rules[name][0] <= hi:
            flags.append(name)
    for name in ("D_IB", "S_IB", "D_M", "S_M"):
        row[name+"_gate"] = (rules[name][1](point[name], rules[name][0])
                             if name in rules else "outside")
    row["crossings"] = " ".join(flags)
    return row


if __name__ == "__main__":
    classes = cases()
    trials, totals = [], []
    for n in SIZES:
        data = [r for d, idx in classes if d.n == n for r in measure(d, idx)]
        trials.extend(data)
        totals.append(summarize(n, data))
        print("Verified", n, len(data), flush=True)
    save("replicates.csv", trials)
    save("summary.csv", totals)
