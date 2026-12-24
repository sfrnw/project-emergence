"""How many circles does a random zero-action bipartite cubic graph contain? Exact count, exploratory.

With both sides of size n labelled, a connected graph with symmetry group of order S appears
2 (n!)^2 / S times. Each number of rungs m >= 5 has one bipartite ladder with S = 4m, and m = 4 is the
cube with S = 48. Smaller ladders break the short-cycle condition or the bipartition. Weights of
disjoint unions therefore follow from the exponential of the sum of 2 x^m / S(m).
"""
import csv
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

DATA = Path(__file__).resolve().parents[2]/"results/EXP-011/decisions.csv"


def components(n):
    one = [Fraction(0)]*4+[Fraction(2, 48)]+[Fraction(1, 2*m) for m in range(5, n+1)]
    level, rows = [Fraction(1)]+[Fraction(0)]*n, []
    for k in range(1, n//4+1):
        level = [sum((one[m]*level[s-m] for m in range(4, s+1)), Fraction(0))/k for s in range(n+1)]
        rows.append(level[n])
    total = sum(rows)
    return [float(r/total) for r in rows]


def run():
    seen = Counter(int(r["components"]) for r in csv.DictReader(DATA.open()) if r["arm"] == "B0")
    p = components(30)
    return dict(predicted_N60=p[:5], observed_N60={str(k): seen[k] for k in sorted(seen)}, runs=sum(seen.values()),
                single_circle={str(2*n): components(n)[0] for n in (20, 30, 60, 150, 300)})


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
