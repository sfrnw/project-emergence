"""Shape of a random zero-action graph at large N from the exact weights."""
import json
from fractions import Fraction
from math import sqrt

import exact_shapes as e


def chain_weight(n):
    return {0: Fraction(5, 32)+Fraction(1, n), 4: Fraction(5, 32)+Fraction(1, n), 2: Fraction(1, 8), 6: Fraction(1, 16)}[n % 8]


def row(n):
    t, k, chain = e.tori(n), e.klein(n), chain_weight(n)
    torus, klein = Fraction(sum(t.values()), 8*n), sum((Fraction(1, x[4]) for x in k), Fraction(0))
    wide = Fraction(sum(c for s, c in t.items() if s >= sqrt(n)), 8*n)+sum((Fraction(1, x[4]) for x in k if x[3] >= sqrt(n)), Fraction(0))
    total = torus+klein+chain
    return dict(n=n, chain=float(chain/total), klein=float(klein/total), torus=float(torus/total), wide_surface=float(wide/total))


if __name__ == "__main__":
    rows = [row(n) for n in (100, 144, 196, 200, 256, 398, 400, 402, 576, 900, 1024, 1600, 2500, 10000)]
    block = [row(n) for n in range(1000, 1200, 2)]
    mean = {k: sum(r[k] for r in block)/len(block) for k in ("chain", "klein", "torus", "wide_surface")}
    print(json.dumps(dict(rows=rows, mean_1000_to_1198=mean), indent=1))
