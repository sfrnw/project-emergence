"""Regression cases for the independent review of Moving Links and Fixed Cells."""
from pathlib import Path
import runpy

check = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                           "reports/verification/paper15_check.py"))


def test_free_contacts_and_reversal():
    for k, builders in ((6, 1), (7, 3), (24, 12)):
        steps = k + 3*(builders-1) + 1
        horizontal = k*builders + 3*builders*(builders-1)//2
        for hand in (-1, 0, 1):
            assert check["ride"](k, builders, hand) == (steps, horizontal)
    check["signed_stress"](1000)


def test_local_rings_and_slip_endpoints():
    assert check["ring_counterexample"]() == 48
    check["endpoint_count"]()
    assert list(check["slip"]()) == [0,2,3,3,3,3,3,2,0,2]
