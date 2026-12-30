"""Exact connectivity by labelled pointing, integer convolution and partitions."""
from collections import Counter
import csv
from fractions import Fraction as F
import io
import json
from math import factorial, log
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent / "giant"))
from giant_check import A, partitions, weight

LARGE = (149, 150, 239, 240, 479, 480, 503, 504, 509)


def arithmetic(b):
    B = M = F()
    for j in range(1, len(b)):
        sigma = sum(F(1, d) for d in range(1, j+1) if j % d == 0)
        assert 0 <= b[j] <= F(5, 8)*sigma
        assert b[j] >= (sigma-F(72, j))/8
        if j >= 144:
            assert b[j] >= F(1, 16)
        B += b[j]
        M += b[j]**2
        assert abs(float(B)-A*j) <= 16*(1+log(j))
        assert M <= 2*j
    return dict(mean=float(B/j), second_moment=float(M/j), predicted_mean=A)


def labelled(b, fac):
    # Number of r-component states containing 2*l labels. Choose the block
    # containing label 1. Its spin and all internal labels are already counted.
    M = len(b)-1
    w = [v*fac[2*j] for j, v in enumerate(b)]
    assert all(v.denominator == 1 for v in w)
    w = list(map(int, w))
    rows = [[1]+[0]*M, w]
    mult = [[fac[2*l-1]//(fac[2*j-1]*fac[2*l-2*j])*w[j]
             for j in range(9, l+1)] for l in range(M+1)]
    for r in range(2, M//9+1):
        prev = rows[-1]
        cur = [0]*(M+1)
        for l in range(9*r, M+1):
            cur[l] = sum(mult[l][j-9]*prev[l-j] for j in range(9, l-9*(r-1)+1))
        rows.append(cur)
    return rows


def ordered(b, fac):
    # Integer encoding of ordinary convolution, storing 8**r * l! * f_r(l).
    # This scale uses half-sizes. It does not count graphs on l labels.
    M = len(b)-1
    h = [8*fac[j]*v for j, v in enumerate(b)]
    assert all(v.denominator == 1 for v in h)
    h = list(map(int, h))
    rows = [[1]+[0]*M, h]
    for r in range(2, M//9+1):
        prev = rows[-1]
        cur = [0]*(M+1)
        for j in range(9, M-9*(r-1)+1):
            choose = fac[j+9*(r-1)]//(fac[j]*fac[9*(r-1)])
            for t in range(9*(r-1), M-j+1):
                cur[t+j] += choose*h[j]*prev[t]
                choose = choose*(j+t+1)//(t+1)
        rows.append(cur)
    return rows


def partition_mass(m, b):
    hist = [F()]*(1+m//9)
    for parts in partitions(m):
        v = F(1)
        for j, k in Counter(parts).items():
            v *= b[j]**k/factorial(k)
        hist[len(parts)] += v
    return hist


def probability(hist, eps):
    # One common denominator across r, including when hist stores raw counts.
    p, q = eps.numerator, eps.denominator
    top = len(hist)-1
    total = sum(v*p**(r-1)*q**(top-r) for r, v in enumerate(hist) if r)
    return F(hist[1]*q**(top-1), total)


def trial(m, b, point, conv, fac, small=False):
    a = [row[m] for row in point[:m//9+1]]
    c = [F(row[m], 8**r*fac[m]*fac[r]) for r, row in enumerate(conv[:m//9+1])]
    if small:
        direct = partition_mass(m, b)
        assert direct == c
    entries = []
    previous = None
    for x in ((1, m) if small else (F(1, m), 1, 4, 16, m)):
        eps = F(x, m)
        prob = probability(a, eps)
        assert prob == probability(c, eps)
        if small:
            assert prob == probability(direct, eps)
        if m < 18:
            assert prob == 1
        elif previous is not None:
            assert 0 < prob < previous < 1
        previous = prob
        entries.append(dict(x=str(x), probability=float(prob), exact=str(prob)))
    return dict(m=m, vertices=2*m, b=str(b[m]), results=entries)


def run():
    data = subprocess.check_output(["git", "show",
        "63f1681:results/EXP-052/theorem18_egf_table.csv"], cwd=ROOT)
    rows = list(csv.DictReader(io.StringIO(data.decode("utf8"))))
    assert [int(r["n"]) for r in rows] == list(range(18, 121, 2))
    M = max(LARGE)
    fac = [factorial(i) for i in range(2*M+1)]
    b = [F()]+[weight(j) for j in range(1, M+1)]
    assert not any(b[:9]) and all(b[9:])
    stats = arithmetic(b)
    point = labelled(b, fac)
    conv = ordered(b, fac)
    compared = 0
    for m in range(9, M+1):
        for r in range(1, m//9+1):
            assert point[r][m]*8**r*fac[m]*fac[r] == conv[r][m]*fac[2*m], (m, r)
            compared += 1
        f2 = F(conv[2][m], 64*fac[m])
        assert F(max(0, m-287), 256) <= f2 <= 2*m
    small = []
    for row in rows:
        m = int(row["n"])//2
        assert F(row["a_n_frac"]) == b[m]
        item = trial(m, b, point, conv, fac, True)
        assert abs(float(row["p_eq_conn"])-item["results"][-1]["probability"]) < 1e-12
        assert abs(float(row["z_n"])-sum(r[m] for r in point)/fac[2*m]) < 1e-12
        small.append(item)
    return dict(arithmetic=stats, coefficients_checked=compared, small=small,
                large=[trial(m, b, point, conv, fac) for m in LARGE])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = run()
    path = HERE / "checks.json"
    if path.exists():
        assert json.loads(path.read_text(encoding="utf8")) == result
    else:
        with path.open("x", encoding="utf8") as out:
            json.dump(result, out, indent=2)
            out.write("\n")
    print(result["arithmetic"], result["coefficients_checked"])
    for row in result["large"]:
        print(row["m"], row["b"], *(v["probability"] for v in row["results"]))
