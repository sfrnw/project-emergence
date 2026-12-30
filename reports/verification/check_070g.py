"""Independent EXP-070g first-passage audit against frozen protocol 2e82f45.

Count weighted strings of future half-sweep outcomes that avoid slot zero.
This script has no imports from the experiment and uses no floating-point
operations on probabilities.
"""
from fractions import Fraction
import json
import math
from pathlib import Path


DATA = Path(__file__).resolve().parents[2] / "results/EXP-070g/summary.json"
SIZES = (7, 8)
GRID = ("0", "1/5", "1/2", "4/5", "1")
ORDERS = ("ALT", "FIX")


def check(ok, *where):
    if not ok:
        raise ValueError(where)


def backward(k, order, p, rounds):
    """Return all nonzero start CDFs at one horizon by reverse recursion."""
    # Each half sweep gives the label at most one offer. Integrating out
    # unrelated offers leaves one Bernoulli event, or an idle step with
    # the full denominator weight when the label has no partner.
    word = {"ALT": (1, 0, 0, 1), "FIX": (1, 0)}[order]
    a, b = p.numerator, p.denominator
    survival = [0] + [1] * (k - 1)
    for t in reversed(range(2 * rounds)):
        parity = word[t % len(word)]
        previous = [0] * k
        for i in range(1, k):
            partner = i + 1 if i % 2 == parity else i - 1
            if partner == k:
                partner = i
            previous[i] = (b - a) * survival[i] + a * survival[partner]
        survival = previous
    scale = b ** (2 * rounds)
    return [Fraction(scale - count, scale) for count in survival[1:]]


def unit_visits(k, order):
    """Track all actual labels through the deterministic permutations."""
    slots = list(range(k))
    seen = {0}
    for r in range(1, 11):
        first = 0 if order == "ALT" and r % 2 == 0 else 1
        for start in (first, 1 - first):
            for left in range(start, k - 1, 2):
                slots[left], slots[left+1] = slots[left+1], slots[left]
                seen.add(slots[0])
        yield [int(i in seen) for i in range(1, k)]


def unique_fields(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def verify(data):
    rows = data["rows"]
    check(type(rows) is list, "rows")
    check(type(data["seconds"]) in (int, float) and math.isfinite(data["seconds"])
          and data["seconds"] >= 0, "elapsed time")
    expected = {(k, p, order, s) for k in SIZES for p in GRID
                for order in ORDERS for s in range(1, k)}
    stored = {}
    for row in rows:
        key = (row["k"], row["p"], row["order"], row["start"])
        check(type(key[0]) is int and type(key[3]) is int and key in expected,
              "unknown or duplicate row", key)
        expected.remove(key)
        cdf = row["cdf"]
        check(type(cdf) is list and len(cdf) == 10, "horizon", key)
        check(all(type(x) is str and str(Fraction(x)) == x for x in cdf), "fractions", key)
        stored[key] = list(map(Fraction, cdf))
    check(not expected, "missing rows", sorted(expected))
    failed_a, failed_b = [], []
    for k in SIZES:
        for p in GRID:
            far = {}
            for order in ORDERS:
                unit = list(unit_visits(k, order)) if p == "1" else None
                for r in range(1, 11):
                    cdf = backward(k, order, Fraction(p), r)
                    if unit is not None:
                        check(cdf == unit[r-1], "deterministic permutation", k, order, r)
                    for s, value in enumerate(cdf, start=1):
                        check(stored[k, p, order, s][r-1] == value, k, p, order, s, r)
                far[order] = cdf[4]
                if p in GRID[1:-1] and sum(cdf[:3]) <= 3 * cdf[4]:
                    failed_a.append([k, p, order])
            if p in GRID[1:-1] and far["FIX"] <= far["ALT"]:
                failed_b.append([k, p])
    for suffix, failures in (("a", failed_a), ("b", failed_b)):
        check(data["H109"+suffix] is (not failures), "verdict", suffix)
        first = failures[0] if failures else None
        check(data["first_failure_"+suffix] == first, "first failure", suffix)
    return dict(rows=len(rows), values=10*len(rows), failures_a=failed_a, failures_b=failed_b)


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    print(json.dumps(verify(data), indent=2))


if __name__ == "__main__":
    main()
