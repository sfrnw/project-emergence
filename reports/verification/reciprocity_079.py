"""Post hoc EXP-079 diagnostic. No growth inputs or registered gates."""
from emergence.compute import full_speed
full_speed()

import gzip
from itertools import combinations
import json
from pathlib import Path

import numpy as np
from scipy.stats import beta

DATA = Path(__file__).resolve().parents[2]/"results/EXP-079"


def flux(r, target, tail):
    k, m = r["outcomes"].get(target, 0), r["trials"]
    lo = beta.ppf(tail, k, m-k+1) if k else 0
    hi = beta.isf(tail, k+1, m-k) if k < m else 1
    return np.array([lo, k/m, hi])*r["mass"]/r["aut"]


def main():
    report = json.loads((DATA/"forecast.json").read_text())
    with gzip.open(DATA/"exits.json.gz") as f:
        rows = json.load(f)
    tail = .025/sum(len(d["p"])*(len(d["p"])-1) for d in report.values())
    for n, data in report.items():
        rec = data["records"]
        disjoint, counts = [], []
        for a, b in combinations(rec, 2):
            x = flux(a, b["key"], tail)
            y = flux(b, a["key"], tail)
            if x[0] > y[2] or y[0] > x[2]:
                disjoint.append((a["key"], b["key"]))
            counts.append((a["outcomes"].get(b["key"], 0)+b["outcomes"].get(a["key"], 0),
                           a["key"], b["key"]))
        passages = [(d["key"], hit, t) for d in rows if d["n"] == int(n)
                    for _, _, hit, t in d["rows"] if hit != d["key"]]
        conversions = [(key, hit, t) for key, hit, t in passages if hit != "D"]
        print(n, len(counts), "pairs,", len(disjoint), "disjoint:", disjoint)
        print("top pair counts", sorted(counts, reverse=True)[:6])
        print(len(conversions), "conversions, median duration", np.median([t for _, _, t in conversions]),
              "D median duration", np.median([t for _, h, t in passages if h == "D"]))
        print("delayed", [(k, h, t) for k, h, t in passages if t > 2000000])


if __name__ == "__main__":
    main()
