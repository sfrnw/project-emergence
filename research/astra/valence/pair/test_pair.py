from fractions import Fraction as F
import json
from pathlib import Path
import numpy as np
import pair_check as pc


def test_replay():
    got = pc.run()
    ref = json.loads(Path(__file__).with_name("checks.json").read_text("utf8"))
    assert [row["m"] for row in got["table"]] == [
        113, 120, 719, 720, 5039, 5040, 40289, 40320, 362867, 362880]
    for a, b in zip(got["table"], ref["table"]):
        for key in ("U", "fft_U", "unrestricted_U", "error_bound"):
            assert abs(a.pop(key)-b.pop(key)) < 1e-10
    assert got == ref


def test_square_truncation():
    # Direct d,e square with floor-rounded rational summands. No zeta
    # recurrence. For each of the three sums, the exterior triangle
    # bound uses 1+log(2048)+1 < 10. All integer work fits int64.
    D, unit = 2048, 10**13
    assert unit*25*D < 2**63 and 64*D**4 < 2**63
    e = np.arange(1, D+1, dtype=np.int64)
    ce = np.select([e < 3, e < 5], [1, 3], default=5).astype(np.int64)
    total = dict(prime=0, mean=0, factorial=0)
    for d in range(1, D+1):
        g = np.gcd(d, e)
        numerator = unit*int(ce[d-1])*ce
        denominator = 64*d*d*e*e
        term = numerator//denominator
        total["mean"] += int(term.sum())
        total["prime"] += int(term[g == 1].sum())
        total["factorial"] += int(((numerator*g)//denominator).sum())
    bounds = {k: (F(v, unit), F(v+D*D, unit)+F(2*25*10, 64*D))
              for k, v in total.items()}
    assert bounds["prime"][1] < bounds["mean"][0]
    assert bounds["mean"][1] < bounds["factorial"][0]
    _, star, estimates = pc.constants()
    assert star[0] < F(125, 128) < star[1]
    for name, (lo, hi) in estimates.items():
        assert bounds[name][0] <= lo <= hi <= bounds[name][1]
        a, b = map(F, pc.enclose([lo, hi]))
        assert a <= lo <= hi <= b and b-a < F(1, 10**7)


def test_symmetry_and_divisor_cutoff():
    w = pc.sieve(120)
    assert w[15] == 38  # d>=5, independent of the j/d>=3 check
    assert w[9] == 11 and np.all(w[:9] == 0)
    assert F(int(w[9])**2, 72**2*2) == pc.weight(9)**2/2
    assert all(pc.c8(i) == (1 if i < 3 else 3 if i < 5 else 5) for i in range(1, 121))


def test_constant_mass_and_empty_sizes():
    # b_j=1 on j>=9 gives exactly m-17 ordered pairs from m=18 onward.
    b = np.r_[np.zeros(9), np.ones(112)]
    values = np.fft.irfft(np.fft.rfft(b, 256)**2, 256)
    for m in range(1, 121):
        exact = max(0, m-17)
        assert np.dot(b[1:m], b[m-1:0:-1]) == exact
        assert abs(values[m]-exact) < 1e-10


def test_exclusions_and_uniform_bound():
    # Exhaustive short-vector enumeration on the small sample.
    w, sigma = pc.independent(120)
    for j in range(1, 121):
        count = sum(all((a*x+b*y)**2 > 4 or (c*y)**2 > 4
                        for y in range(-2, 3) for x in range(-4, 5) if x or y)
                    for a in range(1, j+1) if j%a == 0 for c in [j//a] for b in range(a))
        # If |a*x+b*y|<=2 and |y|<=2 then |x|<=4 for 0<=b<a.
        klein = sum((pc.c8(d)-1)*(j//d) for d in range(1, j+1)
                    if j%d == 0 and j//d >= 3)
        assert count+klein == w[j]
        assert 0 < sigma[j]-count <= 72
        ideal = sum(pc.c8(d)*(j//d) for d in range(1, j+1) if j%d == 0)
        assert 0 <= ideal-w[j] <= 84
