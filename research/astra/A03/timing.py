"""Descriptive decomposition in the 53df1ee archive. No new gate."""
import csv
import math
from collections import defaultdict

import numpy as np

from study import HERE, SIZES, save


def analyze(rows, n, start):
    groups = defaultdict(list)
    for r in rows:
        if int(r["n"]) == n:
            groups[r["deck"]].append(r)
    T = math.ceil(2*math.sqrt(n))
    sum_w = sum(1/int(g[0]["aut"]) for g in groups.values())
    support = np.zeros(2)
    total = np.zeros(2)
    matched = np.zeros(2)
    kept = 0.
    for group in groups.values():
        w = 1/(sum_w*int(group[0]["aut"])*48*8)
        counts, sums = [], []
        for arm in "IB":
            key = start+arm
            times, damage = [np.fromstring(" ".join(r[key+field] for r in group),
                                          dtype=int, sep=" ") for field in ("_times", "_sample")]
            if (times.size != 384 or damage.size != 384 or times.max() > T or
                    np.any(damage[times == 0] != 1)):
                raise ValueError("Invalid sampled events")
            counts.append(np.bincount(times, minlength=T+1)[1:])
            sums.append(np.bincount(times, weights=damage-1, minlength=T+1)[1:])
        c, s = np.array(counts), np.array(sums)
        overlap = c.min(axis=0)
        kept += w*overlap.sum()
        support += w*c.sum(axis=1)
        total += w*s.sum(axis=1)
        matched += w*((s/np.maximum(c, 1)) @ overlap)
    if kept <= 0:
        raise ValueError("No overlap")
    gap = total[0]-total[1]
    common = matched[0]-matched[1]
    return dict(n=n, start=start, coverage_I=kept/support[0], coverage_B=kept/support[1],
                common_mass=kept, matched_I=matched[0]/kept, matched_B=matched[1]/kept,
                total_gap=gap, overlap_gap=common, unmatched_gap=gap-common)


if __name__ == "__main__":
    with (HERE/"replicates.csv").open() as f:
        rows = list(csv.DictReader(f))
    save("timing.csv", [analyze(rows, n, tag) for n in SIZES for tag in "DS"])
