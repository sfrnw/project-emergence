"""Small independent examples before the full enumeration."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments/EXP-070g"))
from run_exp070g import offers, passage


def test_half_sweeps():
    assert list(offers(5, "ALT", 1)) == [(1,3), (0,2)]
    assert list(offers(5, "ALT", 2)) == [(0,2), (1,3)]
    assert list(offers(5, "FIX", 2)) == [(1,3), (0,2)]
    assert list(offers(4, "FIX", 1)) == [(1,), (0,2)]


def test_two_hop_probability():
    # Must take both 2 to 1 and 1 to 0.
    assert passage(3, "ALT", Q(1,3), 2, 1) == [Q(1,9)]
    assert passage(3, "ALT", Q(1,3), 1, 1) == [Q(2,9)]


def test_absorption():
    assert passage(4, "ALT", Q(1,3), 0, 3) == [1,1,1]
    assert passage(2, "FIX", Q(1,2), 1, 3) == [Q(1,2), Q(3,4), Q(7,8)]
    assert passage(4, "ALT", Q(1), 2, 3) == [1,1,1]


def test_zero_acceptance():
    for s in (1,2,3):
        assert passage(4, "ALT", Q(0), s, 4) == [0]*4
