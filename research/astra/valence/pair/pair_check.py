"""Two-sheet convolution. Integer counts, outward rational bounds and direct replay."""
from fractions import Fraction as F
import csv
import io
import json
from math import factorial, isqrt, log
from pathlib import Path
import subprocess
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent/"giant"))
from giant_check import weight


def c8(d):
    return 1+2*(d >= 3)+2*(d >= 5)


def zeta_bounds(s, n=50000):
    unit = 10**19
    floor = sum(unit//(i**s) for i in range(1, n+1))
    return (F(floor, unit)+F(1, (s-1)*(n+1)**(s-1)),
            F(floor+n, unit)+F(1, (s-1)*n**(s-1)))


def constants():
    # Separate lower and upper endpoints. All B and C are positive.
    z2, z3, z4 = (zeta_bounds(s) for s in (2, 3, 4))
    a = F(5, 8)
    star = [a*a*z2[i]**2/z4[1-i] for i in (0, 1)]
    C = {}
    for g in (4, 3, 2, 1):
        gap = sum(F(5-c8(g*u), 8*u*u) for u in range(1, 4//g+1))
        B = [a*z-gap for z in z2]
        assert B[0] > 0
        # Exact exceptional h>=2 and remaining common tail.
        stop = 4//g
        prefix = sum(F(1, h**4) for h in range(1, stop+1))
        assert z4[0] > prefix
        C[g] = [B[i]**2-star[1-i]*(z4[1-i]-prefix)
                -sum(C[g*h][1-i]/h**4 for h in range(2, stop+1))
                for i in (0, 1)]
        assert C[g][0] > 0
    null = [b*b for b in B]
    high = [sum(C[g][i]/g**3 for g in C)
            +star[i]*(z3[i]-sum(F(1, g**3) for g in C)) for i in (0, 1)]
    assert C[1][1] < null[0] < null[1] < high[0]
    return C, star, dict(prime=C[1], mean=null, factorial=high)


def enclose(bounds):
    unit = 10**10
    lo = int(bounds[0]*unit)
    hi = -((-bounds[1]*unit)//1)
    assert 0 < hi-lo < 1000 and 0 < lo < hi < unit
    return [f"0.{v:010d}" for v in (lo, hi)]


def sieve(n):
    # Store 8*j*b_j. For lattice width a and height c=j/a, remove
    # widths 1,2. Heights 1 and 2 have extra forbidden shears.
    j = np.arange(n+1, dtype=np.int64)
    t = np.zeros_like(j)
    k = np.zeros_like(j)
    for a in range(3, n+1):
        t[a] += max(0, a-8+a%2)
        if 2*a <= n:
            t[2*a] += max(0, a-5)
        if 3*a <= n:
            t[3*a::a] += a
            k[3*a::a] += (2+2*(a >= 5))*j[3*a::a]//a
    return t+k


def independent(n):
    # Multiplicative sigma_1 via prime powers. For j>=16 the lattice
    # exclusions are 8 (odd), 16 (even). Compute the Klein terms by
    # removing forbidden divisors and the last two quotients separately.
    j = np.arange(n+1, dtype=np.int64)
    sigma = np.ones_like(j)
    for p in range(2, n+1):
        if sigma[p] != 1:
            continue
        q, prev = p, 1
        while q <= n:
            sigma[q::q] = (sigma[q::q]//prev)*(prev+q)
            prev += q
            q *= p
    counts = sigma.copy()
    counts[:16] = [0]+[int(8*i*weight(i)) for i in range(1, 16)]
    r = j[16:]
    counts[16:] -= 8+8*(r%2 == 0)
    for minimum in (3, 5):
        allowed = sigma[16:]-1-2*(r%2 == 0)
        for d in range(1, minimum):
            allowed -= (r//d)*(r%d == 0)
        counts[16:] += 2*allowed
    return counts, sigma


def small(w):
    rows = list(csv.DictReader(io.StringIO(subprocess.check_output(
        ["git", "show", "63f1681:results/EXP-052/theorem18_egf_table.csv"],
        cwd=ROOT).decode("utf8"))))
    assert [int(r["n"]) for r in rows] == list(range(18, 121, 2))
    b = [F()]+[weight(i) for i in range(1, 121)]
    assert all(b[int(r["n"])//2] == F(r["a_n_frac"]) for r in rows)
    assert all(F(int(w[j]), 8*j) == b[j] for j in range(1, 121))
    for m in range(1, 121):
        ordered = sum((F(int(w[j])*int(w[m-j]), 64*j*(m-j)) for j in range(1, m)), F())
        pairs = sum((b[j]*b[m-j]/(1+(2*j == m)) for j in range(1, m//2+1)), F())
        assert ordered == 2*pairs
        assert (pairs == 0) == (m < 18)
    return len(rows)


def prior_prime(m):
    return next(p for p in range(m-1, 1, -1) if all(p%d for d in range(2, isqrt(p)+1)))


def run():
    C, star, limits = constants()
    intervals = {name: enclose(v) for name, v in limits.items()}
    n = factorial(9)
    w = sieve(n)
    rows = small(w)
    alt, sigma = independent(n)
    assert np.array_equal(w, alt)
    b = w[1:]/(8*np.arange(1, n+1))
    # Unrestricted lattice count as a negative control for the short-vector filter.
    unrestricted = b.copy()
    unrestricted[15:] += (8+8*(np.arange(16, n+1)%2 == 0))/(8*np.arange(16, n+1))
    for j in range(1, 16):
        unrestricted[j-1] = (int(sigma[j])+sum((c8(d)-1)*(j//d) for d in range(1, j//3+1)
                                                if j%d == 0))/(8*j)
    assert np.all(unrestricted > b)
    # Independent convolution via zero-padded real FFT, index zero is b_0.
    size = 1 << (2*n).bit_length()
    fft = np.fft.irfft(np.fft.rfft(np.r_[0., alt[1:]/(8*np.arange(1, n+1))], size)**2, size)
    table = []
    for k in range(5, 10):
        for kind, m in (("prime", prior_prime(factorial(k))), ("factorial", factorial(k))):
            u = float(np.dot(b[:m-1], b[m-2::-1])/m)
            other = float(fft[m]/m)
            assert abs(u-other) < 1e-10
            control = float(np.dot(unrestricted[:m-1], unrestricted[m-2::-1])/m)
            assert control > u
            s = [sum(C.get(d, star)[i]/d**3 for d in range(1, m+1) if m%d == 0)
                 for i in (0, 1)]
            err = 16*(1+log(m))**2/m
            assert max(abs(u-float(v)) for v in s) <= err
            expected_side = (u < float(limits["mean"][0]) if kind == "prime"
                             else u > float(limits["mean"][1]))
            table.append(dict(k=k, kind=kind, m=m, U=u, fft_U=other, unrestricted_U=control,
                              S=enclose(s), error_bound=err, expected_side=expected_side))
    return dict(intervals=intervals, reference_rows=rows, weights_compared=n, table=table)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = run()
    path = HERE/"checks.json"
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf8"))
        for a, b in zip(result["table"], saved["table"]):
            for key in ("U", "fft_U", "unrestricted_U", "error_bound"):
                assert abs(a[key]-b[key]) < 1e-10
                b[key] = a[key]
        assert saved == result
    else:
        with path.open("x", encoding="utf8") as out:
            json.dump(result, out, indent=2)
            out.write("\n")
    print(result["intervals"])
    for r in result["table"]:
        print(r["m"], r["U"], r["S"], r["expected_side"], abs(r["U"]-r["fft_U"]))
