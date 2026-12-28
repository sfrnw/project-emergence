"""Exact finite checks for the counting proof. No experimental outputs are read."""
from collections import Counter
from decimal import Decimal as D, localcontext
from itertools import combinations
from math import comb, factorial
from pathlib import Path
import json

SIZES = (36, 48) + tuple(2**b for b in (6, 10, 20, 50, 100, 500, 1000, 5000, 10000))


def paths(adj):
    """Count all ordered spanning paths by endpoint subset DP."""
    dp = {(1 << i, i): 1 for i in range(len(adj))}
    for _ in range(len(adj)-1):
        next_dp = Counter()
        for (mask, i), count in dp.items():
            free = adj[i] & ~mask
            while free:
                bit = free & -free
                next_dp[mask | bit, bit.bit_length()-1] += count
                free ^= bit
        dp = next_dp
    return sum(dp.values())


def census(n):
    edges = list(combinations(range(n), 2))
    M = len(edges)
    B = M - n + 1
    out = []
    for m in range(n-1, M+1):
        t = m-n+1
        counts = Counter()
        for selected in combinations(edges, m):
            adj = [0]*n
            for i, j in selected:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            seen = 1
            for _ in range(n-1):
                for i, row in enumerate(adj):
                    if seen >> i & 1:
                        seen |= row
            if seen != (1 << n)-1:
                continue
            counts["connected"] += 1
            cn = [(adj[i] & adj[j]).bit_count() for i, j in edges]
            congestion = sum(max(0, c-2)**2 for c in cn)
            copies = sum(comb(c, 3) for c in cn)
            assert congestion <= copies
            counts["square"] += int(max(cn) >= 2)
            degrees = [row.bit_count() for row in adj]
            h = paths(adj)
            mult = n
            for degree in degrees:
                mult *= degree
            assert h <= mult and mult*n**n <= n*(2*m)**n
            counts["paths"] += h
            counts["first"] += h*sum(degrees)
            counts["second"] += h*sum(x*x for x in degrees)
            counts["copies"] += h*copies
            counts["congestion"] += h*congestion
        total = factorial(n)*comb(B, t)
        assert counts["paths"] == total
        assert counts["first"] == 2*m*total
        # Exact second moment from one fixed path and unordered chord pairs.
        num = 0
        for b in [1, 1]+[2]*(n-2):
            u = n-1-b
            num += b*b*comb(B, t)
            if t:
                num += (2*b+1)*u*comb(B-1, t-1)
            if t >= 2:
                num += u*(u-1)*comb(B-2, t-2)
        assert counts["second"] == factorial(n)*num
        assert n*counts["second"] <= ((2*m)**2 + n*(2*t+2))*total
        if n >= 6:
            assert counts["copies"]*(B*(n-5))**6 <= (
                total*M*comb(n-2, 3)*(2*B+t*(n-5))**6)
        # r=ceil(n/13)=1 for these sizes. Also test impossible two-square tail.
        for r in (1, 2):
            possible = n >= 4*r and m >= 4*r
            cap = (factorial(n)//factorial(n-4*r)//8**r//factorial(r)
                   * comb(M-4*r, m-4*r)) if possible else 0
            assert (counts["square"] if r == 1 else 0) <= cap
        out.append(dict(n=n, m=m, **counts))
    return out


def bound(size, beta):
    """Natural log of the relaxed packing bound per vertex, before clipping."""
    with localcontext() as ctx:
        ctx.prec = 70
        n = D(size)
        M = n*(n-1)/2
        B = M-n+1
        t = n+1
        r = D((size+12)//13)
        q = 2*n-4*r
        U = M*(n-2)*(n-3)*(n-4)/6*(2/(n-5)+t/B)**6
        upper = 4*r*n.ln() - r*((8*r).ln()-1) + q*(1+(M/q).ln())
        lower = n*(n.ln()-1)+t*(B/t).ln()-n.ln()-n*D(4).ln()
        return (upper-lower+beta*(38*n + D("7.5")*(2*t+2)+U/2))/n


def alternate_bound(size, beta):
    """Independent normalized evaluation with 60-digit mpmath."""
    import mpmath as mp
    with mp.workdps(60):
        x = mp.mpf(1)/size
        r = ((size+12)//13)*x
        q = 2-4*r
        L = -mp.log(x)
        # Divide by n and cancel the two leading entropy terms algebraically.
        count = (-(r+x)*L + r*(1-mp.log(8*r))
                 + q*(1+mp.log((1-x)/(2*q))) + 1 + mp.log(4) + x*L
                 - (1+x)*mp.log((1-x)*(1-2*x)/(2*(1+x))))
        u = (mp.fprod(1-i*x for i in range(1, 5))*x*x/12
             * (2/(1-5*x)+2*(1+x)/((1-x)*(1-2*x)))**6)
        return D(str(count+beta*(53+30*x+u/2)))


def run():
    rows = [row for n in range(2, 7) for row in census(n)]
    bounds = []
    for n in SIZES:
        for beta in (0, 1, 25):
            a, b = bound(n, beta), alternate_bound(n, beta)
            assert abs(a-b) < D('1e-48')
            bounds.append(dict(n=str(n) if n < 64 else f"2^{n.bit_length()-1}",
                               beta=beta, log_upper_per_vertex=f"{a:.9f}"))
    return dict(census=rows, bounds=bounds)


if __name__ == "__main__":
    result = run()
    path = Path(__file__).with_name("checks.json")
    if path.exists():
        if result != json.loads(path.read_text(encoding="utf-8")):
            raise RuntimeError("Archived checks differ")
    else:
        with path.open("x", encoding="utf-8") as file:
            json.dump(result, file, indent=2)
            file.write("\n")
    print("Connected labelled graphs", sum(r["connected"] for r in result["census"]))
    for row in result["bounds"]:
        print(*row.values())
