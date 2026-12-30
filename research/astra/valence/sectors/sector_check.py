"""Exact labelled minimum-state counts by row recursion and rooted subtraction."""
from collections import Counter
from functools import cache
from itertools import product
from math import comb
from fractions import Fraction
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
SIZES = (8, 10, 12, 18)


def selections(items):
    # Pick a subset of labelled vertices, grouping by equal required degree.
    groups = sorted(Counter(items).items())
    for counts in product(*(range(k+1) for d, k in groups)):
        picked, rest, ways = [], [], 1
        for (d, k), c in zip(groups, counts):
            picked.extend([d]*c)
            rest.extend([d]*(k-c))
            ways *= comb(k, c)
        yield tuple(picked), tuple(rest), ways


@cache
def matrices(left, right):
    if not left:
        return int(not right)
    if not right or left[-1] > len(right) or right[-1] > len(left):
        return 0
    count = 0
    for use, rest, ways in selections(right):
        if len(use) == left[-1]:
            residual = tuple(sorted(rest+tuple(d-1 for d in use if d > 1)))
            count += ways*matrices(left[:-1], residual)
    return count


@cache
def connected(left, right):
    # Remove the unique component of the first row if it is proper.
    count = matrices(left, right)
    if not count:
        return 0
    for ls, lr, a in selections(left[1:]):
        if not lr:
            continue
        block = left[:1]+ls
        for rs, rr, b in selections(right):
            if sum(block) == sum(rs):
                count -= a*b*connected(block, rs)*matrices(lr, rr)
    assert count >= 0
    return count


def margins(N, m):
    p, q = (N+m)//2, (N-m)//2
    for a in range(min(p, 4*m)+1):
        b = 4*m-a
        if b <= q:
            left = (3,)*a+(4,)*(p-a)
            right = (4,)*(q-b)+(5,)*b
            assert sum(left) == sum(right)
            labels = comb(N, p)*comb(p, a)*comb(q, b)
            yield a, b, left, right, labels


def run():
    output = []
    for N in SIZES:
        n = N//2
        details = []
        D = Counter()
        for m in (0, 2):
            for a, b, left, right, labels in margins(N, m):
                total = matrices(left, right)
                good = connected(left, right)
                details.append(dict(M=m, a=a, b=b, assignments=labels,
                                    matrices=total, connected=good))
                D[m] += labels*good
        ratio = Fraction(D[2], D[0])
        assert ratio >= Fraction(n*comb(n, 4), 5)
        lower = Fraction(2*D[2], 2*D[0]+1)
        upper = Fraction(2*D[2]+1, 2*D[0])
        assert lower < ratio < upper
        assert (upper < 1 if N == 8 else lower > 1)
        output.append(dict(N=N, D0=D[0], D2=D[2], ratio=str(ratio),
                           beta_over_log2=1+N*(N+1)//2, scaled_lower=str(lower),
                           scaled_upper=str(upper), details=details))
    return output


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    rows = run()
    path = HERE/"checks.json"
    if path.exists():
        assert json.loads(path.read_text(encoding="utf8")) == rows
    else:
        with path.open("x", encoding="utf8") as out:
            json.dump(rows, out, indent=2)
            out.write("\n")
    for d in rows:
        print(d["N"], d["D0"], d["D2"], d["ratio"], float(Fraction(d["ratio"])))
