"""Lower envelope in units of 1/1440 of H-72. No floating point."""
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path
import json


def incidences(m, n):
    # A row lists the neighbors in B of a vertex in A.
    options = [i for i in range(1 << n) if i.bit_count() <= 2]
    for rows in product(options, repeat=m):
        if any(rows[i] == rows[j] and rows[i].bit_count() == 2
               for i in range(m) for j in range(i)):
            continue
        links = [(i, j) for i in range(m) for j in range(n) if rows[i] >> j & 1]
        r = [mask.bit_count() for mask in rows]
        c = [sum(k == j for _, k in links) for j in range(n)]
        if max(c) <= 2:
            yield rows, links, r, c


def degrees(d, e):
    for a in product((4, 5), repeat=d-1):
        for b in product((3, 4), repeat=e-1):
            left = 4-(d == 3)-(e == 5)-a.count(5)-b.count(3)
            for x in range(left+1):
                yield a, b, x, left-x


def incident(d, k):
    return (120//d - 60 + min(30, k*(60//d)))**2


@lru_cache(None)
def spoke(d, a, k, shared):
    # d at p or q, a at its neighbor. k pentagons, shared square targets.
    unit, target = 60//d, 60//a
    f = min(unit, target)
    pent = min(unit, k*target-shared*f)
    high = min(d-2, a-1-(k-shared))
    return min((2*unit+2*target-120+2*t*f+pent)**2 for t in range(shared, high+1))


@lru_cache(None)
def middle(a, b, r, c):
    # p and q form the sole distance-two pair.
    u, w = 60//a, 60//b
    f = min(u, w)
    pent = min(u-(c-1)*f, w-(r-1)*f)
    high = min(a-1-(c == 1), b-1-(r == 1))
    return min((2*u+2*w-120+2*t*f+pent)**2 for t in range(r+c-2, high+1))


def exterior(a, b, r, c, x, y):
    three = 3*x+sum(2-k for d, k in zip(b, c) if d == 3)
    five = 5*y+sum(4-k for d, k in zip(a, r) if d == 5)
    shared = min(three, five, x*y+x*a.count(5)+y*b.count(3))
    return 100*three+36*five-72*shared


def solve(d, e):
    labels = list(degrees(d, e))
    counts = Counter()
    best = None
    for rows, links, r, c in incidences(d-1, e-1):
        common_a = [sum(c[j]-1 for i, j in links if i == k) for k in range(d-1)]
        common_b = [sum(r[i]-1 for i, j in links if j == k) for k in range(e-1)]
        at_v = incident(d, sum(k > 0 for k in r)) + incident(e, sum(k > 0 for k in c))
        for a, b, x, y in labels:
            arms = sum(spoke(d, *args) for args in zip(a, r, common_a))
            arms += sum(spoke(e, *args) for args in zip(b, c, common_b))
            cross = sum(middle(a[i], b[j], r[i], c[j]) for i, j in links)
            other = exterior(a, b, r, c, x, y)
            parts = [at_v, arms, cross, other]
            value = sum(parts)
            counts[value] += 1
            if best is None or value < best["cost"]:
                best = dict(cost=value, rows=list(rows), A=list(a), B=list(b),
                            outside=[x, y], parts=parts)
    return dict(cases=counts.total(), minimum=best, ties=counts[best["cost"]],
                below_target=sum(n for k, n in counts.items() if k < 360),
                histogram={str(k): v for k, v in sorted(counts.items())})


if __name__ == "__main__":
    result = {f"{d}-{e}": solve(d, e) for d in (3, 4) for e in (4, 5)}
    for k, row in result.items():
        print(k, {i: v for i, v in row.items() if i != "histogram"})
    out = Path(__file__).with_name("bounds.json")
    if out.exists():
        assert json.loads(out.read_text()) == result
    else:
        with out.open("x") as f:
            json.dump(result, f, indent=2)
            f.write("\n")
