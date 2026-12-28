"""Exact labelled component weights, pointed recurrences and partition checks."""
from collections import Counter
import csv
from fractions import Fraction as F
import io
import json
from math import comb, exp, factorial, log, pi, sqrt
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
A = 5*pi*pi/48 - sum(1/p**2 for r in (4, 2) for p in range(1, r+1))/4


def weight(j):
    total = F()
    for a in range(1, j+1):
        if j % a:
            continue
        c = j//a
        if a >= 3:
            # At vertical coordinate zero, the minimum displacement is a.
            for b in range(a):
                if all(2 < (b*y) % a < a-2 for y in range(1, 2//c+1)):
                    total += F(1, 8*j)
        if c >= 3:
            total += F(int(a >= 5)+int(a >= 3), 4*a)
    return total


def pointed(w, limit, cap):
    # Pick the component of the smallest label, then recurse on the rest.
    counts = [1]
    for m in range(1, limit+1):
        counts.append(sum(comb(2*m-1, 2*j-1)*w[j]*counts[m-j]
                          for j in range(9, min(m, cap)+1)))
    return counts


def partitions(m, minimum=9):
    if not m:
        yield ()
    if m >= minimum:
        yield (m,)
    for j in range(minimum, m//2+1):
        for rest in partitions(m-j, j):
            yield (j,)+rest


def direct(m, b):
    hist = Counter()
    for parts in partitions(m):
        v = F(1)
        for j, r in Counter(parts).items():
            v *= b[j]**r/factorial(r)
        hist[max(parts)] += v
    return hist


def run():
    data = subprocess.check_output(["git", "show",
        "63f1681:results/EXP-052/theorem18_egf_table.csv"], cwd=ROOT)
    rows = list(csv.DictReader(io.StringIO(data.decode("utf8"))))
    assert [int(r["n"]) for r in rows] == list(range(18, 121, 2))
    b = [F()]+[weight(j) for j in range(1, 481)]
    w = [v*factorial(2*j) for j, v in enumerate(b)]
    assert all(v.denominator == 1 for v in w)
    w = list(map(int, w))
    all_counts = pointed(w, 480, 480)
    by_cap = [pointed(w, 60, h) for h in range(61)]
    for row in rows:
        n = int(row["n"])
        m = n//2
        assert F(row["a_n_frac"]) == b[m], n
        assert abs(float(row["z_n"])-all_counts[m]/factorial(n)) < 1e-10
        assert abs(float(row["p_eq_conn"])-w[m]/all_counts[m]) < 1e-10
        hist = direct(m, b)
        cumulative = F(0)
        for h in range(m+1):
            cumulative += hist[h]
            assert cumulative*factorial(n) == by_cap[h][m]
    out = []
    for n in (48, 64, 96, 120, 240, 480, 960):
        m = n//2
        t = sqrt(A/m)
        x = log(A/t)/t
        assert abs(round(x)-x) > 1e-8
        h = int(x)
        half = pointed(w, m, m//2)[m]
        zero = pointed(w, m, h)[m]
        count = all_counts[m]
        out.append(dict(n=n, cap_vertices=2*h, connected=w[m]/count,
                        majority=1-half/count, cdf_zero=zero/count,
                        majority_exact=str(F(count-half, count)), cdf_exact=str(F(zero, count))))
    return dict(A=A, limit=exp(-1), table_rows=len(rows), sizes=out)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = run()
    path = HERE/"checks.json"
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != result:
            raise RuntimeError("Archived checks differ")
    else:
        with path.open("x", encoding="utf-8") as f:
            json.dump(result, f, indent=1)
            f.write("\n")
    print(result["A"], result["limit"])
    for row in result["sizes"]:
        print(row["n"], row["cap_vertices"], row["connected"], row["majority"], row["cdf_zero"])
