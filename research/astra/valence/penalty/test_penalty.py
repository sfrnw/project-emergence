from fractions import Fraction as F
import json
from math import factorial
from pathlib import Path
import penalty_check as check


def test_large_independent_fixed_penalty():
    # Quick replay of the saved fractions via a scalar EGF recurrence.
    # Run penalty_check.py directly for full integer polynomial replay.
    import numpy as np
    data = json.loads(Path(__file__).with_name("checks.json").read_text("utf8"))
    assert [row["m"] for row in data["large"]] == list(check.LARGE)
    b = np.array([0.] + [float(check.weight(j)) for j in range(1, 510)])
    jb = b*np.arange(len(b))
    for row in data["large"]:
        m = row["m"]
        assert [F(t["x"]) for t in row["results"]] == [F(1, m), 1, 4, 16, m]
        for t in row["results"]:
            eps = float(F(t["x"])/m)
            z = np.ones(m+1)
            for l in range(1, m+1):
                z[l] = eps/l*np.dot(jb[1:l+1], z[l-1::-1])
            assert float(F(t["exact"])) == t["probability"]
            assert abs(eps*b[m]/z[m]/t["probability"]-1) < 1e-12


def test_connected_independent_residue_count():
    # For c=2 omit 0,+/-1,+/-2. For c=1 also exclude the central
    # three residues for even a or the central two for odd a via 2*b.
    for j in range(1, 510):
        tori = 0
        klein = F()
        for a in range(3, j+1):
            if j % a:
                continue
            c = j//a
            if c == 1:
                tori += max(0, a-8+a%2)
            elif c == 2:
                tori += max(0, a-5)
            else:
                tori += a
                klein += F(1+(a >= 5), 4*a)
        assert check.weight(j) == F(tori, 8*j)+klein


def test_spin_factor_and_repeated_blocks():
    b = [F()]+[check.weight(j) for j in range(1, 28)]
    assert b[9] == F(11, 72)
    assert b[10] == F(1, 40)
    assert check.partition_mass(18, b)[2] == b[9]**2/2
    assert check.partition_mass(27, b)[3] == b[9]**3/6
    half = [v/2 for v in b]
    full = check.partition_mass(27, b)
    bare = check.partition_mass(27, half)
    assert full == [2**r*v for r, v in enumerate(bare)]
    assert check.probability(full, F(1, 2)) == check.probability(bare, F(1))


def test_penalty_applied_at_final_size():
    # Direct formal exponential at fixed epsilon, independent of both
    # integer arrays. This also detects accidental rescaling in subproblems.
    rows = json.loads(Path(__file__).with_name("checks.json").read_text("utf8"))
    b = [F()]+[check.weight(j) for j in range(1, 61)]
    for row in rows["small"]:
        m = row["m"]
        for trial in row["results"]:
            eps = F(trial["x"])/m
            z = [F(1)]
            for l in range(1, m+1):
                z.append(eps/l*sum(j*b[j]*z[l-j] for j in range(1, l+1)))
            assert eps*b[m]/z[m] == F(trial["exact"])


def test_constant_mass_control():
    # For b_j = 1 on j>=9 the ordered sizes are weak compositions
    # of m-9*r, with a closed-form coefficient.
    from math import comb
    b = [F()]*9+[F(1)]*52
    fac = [factorial(j) for j in range(121)]
    p, c = check.labelled(b, fac), check.ordered(b, fac)
    for m in range(9, 61):
        for r in range(1, 1+m//9):
            count = comb(m-9*r+r-1, r-1)
            assert c[r][m] == count*fac[m]*8**r
            assert p[r][m]*fac[r] == count*fac[2*m]
