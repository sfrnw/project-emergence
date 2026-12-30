import json
from fractions import Fraction
from pathlib import Path
import math
import giant_check as check


def test_replay():
    assert check.run() == json.loads(Path(__file__).with_name("checks.json").read_text("utf8"))


def test_spin_and_symmetry_anchors():
    assert check.weight(9) == Fraction(11, 72)
    assert check.weight(10) == Fraction(1, 40)
    assert check.weight(11) == Fraction(1, 22)
    assert all(not check.weight(j) for j in range(1, 9))


def test_independent_largest_majority():
    # A strict majority component, if present, can be uniquely marked.
    result = json.loads(Path(__file__).with_name("checks.json").read_text("utf8"))
    w = [0]+[int(check.weight(j)*math.factorial(2*j)) for j in range(1, 481)]
    counts = check.pointed(w, 480, 480)
    for r in result["sizes"]:
        m = r["n"]//2
        marked = sum(math.comb(2*m, 2*j)*w[j]*counts[m-j] for j in range(m//2+1, m+1))
        assert Fraction(marked, counts[m]) == Fraction(r["majority_exact"])
