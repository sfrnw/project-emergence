"""Independent coefficient extraction, unrooted component splits and controls."""
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, factorial, prod
import json
from pathlib import Path
import sector_check as primary


def fixture():
    return json.loads(Path(__file__).with_name("checks.json").read_text("utf8"))


@cache
def grid(k, degree):
    # Sorted difference nodes. Recover permutations of equal-target variables.
    result = []
    for xs in combinations_with_replacement(range(degree+1), k):
        sign = (-1)**(degree*k-sum(xs))
        mult = factorial(k)//prod(factorial(f) for f in Counter(xs).values())
        result.append((xs, sign*mult*prod(comb(degree, x) for x in xs)))
    return result


@cache
def coefficient(r3, r4, c4, c5):
    # Extract the monomial of exact column degrees from e3(x)^r3 e4(x)^r4
    # by multivariate forward differences at zero. Total degree matches,
    # so every other monomial vanishes in at least one coordinate.
    if 3*r3+4*r4 != 4*c4+5*c5:
        return 0
    total = 0
    for (x, wx), (y, wy) in product(grid(c4, 4), grid(c5, 5)):
        e1 = e2 = e3 = e4 = 0
        for z in x+y:
            e4 += z*e3
            e3 += z*e2
            e2 += z*e1
            e1 += z
        total += wx*wy*e3**r3*e4**r4
    coeff, remainder = divmod(total, factorial(4)**c4*factorial(5)**c5)
    assert remainder == 0
    return coeff


def split_count(shape):
    # Each component needs >=4 positive and >=3 negative vertices.
    # Through N=18, every disconnected case therefore has exactly two.
    assert sum(shape) <= 18
    ordered = 0
    for part in product(*(range(v+1) for v in shape)):
        if not sum(part) or part == shape:
            continue
        rest = tuple(v-w for v, w in zip(shape, part))
        ways = prod(comb(v, w) for v, w in zip(shape, part))
        ordered += ways*coefficient(*part)*coefficient(*rest)
    assert ordered % 2 == 0
    return ordered//2


def test_independent_minimum_counts():
    rows = fixture()
    assert [r["N"] for r in rows] == [8, 10, 12, 18]
    removed = Counter()
    for r in rows:
        N = r["N"]
        totals = Counter()
        details = {(d["M"], d["a"], d["b"]): d for d in r["details"]}
        # Reconstruct shapes from equality of margins with no a+b=8 filter.
        for m in (0, 2):
            p, q = N//2+m//2, N//2-m//2
            for a, b in product(range(p+1), range(q+1)):
                shape = (a, p-a, q-b, b)
                if 4*p-a != 4*q+b:
                    continue
                count = coefficient(*shape)
                bad = split_count(shape)
                labels = factorial(N)//prod(factorial(t) for t in shape)
                ref = details.pop((m, a, b))
                assert (count, count-bad, labels) == (
                    ref["matrices"], ref["connected"], ref["assignments"])
                totals[m] += labels*(count-bad)
                removed[m] += bad
        assert not details
        assert (totals[0], totals[2]) == (r["D0"], r["D2"])
    assert removed[0] and removed[2]


def test_small_closed_counts():
    r8, r10 = fixture()[:2]
    assert (r8["D0"], r8["D2"]) == (70, 56)
    # Balanced: complement of a permutation. Imbalanced: each degree-3
    # row omits one edge and each column has one or two omissions.
    assert r10["D0"] == comb(10, 5)*factorial(5)
    assert r10["D2"] == comb(10, 6)*sum(
        comb(6, 8-b)*comb(4, b)*factorial(8-b)//2**(4-b) for b in (2, 3, 4))


def test_finite_certificates():
    assert fixture() == primary.run()
    for row in fixture():
        n = row["N"]
        B = 2**(n+comb(n, 2))
        q = Fraction(1, 2**row["beta_over_log2"])
        assert B*q == Fraction(1, 2)
        lo = Fraction(row["scaled_lower"])
        hi = Fraction(row["scaled_upper"])
        assert lo*(row["D0"]+B*q) == row["D2"]
        assert hi*row["D0"] == row["D2"]+B*q
        assert hi < 1 if n == 8 else lo > 1


def test_marked_inverse_at_ten():
    # Fix final signs, choose v among the six positive vertices.
    # All initial graphs at ten are complements of a perfect matching.
    plus, minus = set(range(6)), set(range(6, 10))
    seen = Counter()
    for v in plus:
        for missing in permutations(sorted(minus | {v})):
            edges = {(i, j) for i, gap in zip(sorted(plus-{v}), missing)
                     for j in minus if j != gap}
            for k in (3, 4):
                for targets in combinations(minus, k):
                    out = frozenset(edges | {(v, j) for j in targets})
                    degrees = Counter(i for edge in out for i in edge)
                    assert sum((degrees[i]-4)**2 for i in range(10)) == 8
                    seen[out] += 1
    assert max(seen.values()) <= 5
    assert sum(seen.values()) == 6*120*5
