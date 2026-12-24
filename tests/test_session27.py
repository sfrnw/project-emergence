"""EXP-008p rational boundaries and intervention census."""
from fractions import Fraction
from pathlib import Path
import runpy

import numpy as np
import pandas as pd

m = runpy.run_path(str(Path(__file__).resolve().parents[1] / "experiments/EXP-008p/run_exp008p.py"))


def test_strict_separation_control():
    assert 1 <= m["controls"]() <= 40


def test_exact_gap_monotonicity():
    with np.load(m["OUT"]/"4.npz") as z:
        cell = m["Cell"](z["W"], z["priority"], z["drive"])
    gaps = [cell.certificate(r) for r in m["RADII"]]
    assert gaps == sorted(gaps, reverse=True)
    assert cell.certificate(Fraction(1, 10000)) > 0
    assert cell.intervene((14, 27), Fraction(101, 100)) == (1, 1)
    assert cell.intervene((41, 47), Fraction(99, 100)) == (1, 0)


def test_complete_signed_census():
    df = pd.read_csv(m["OUT"]/"perturbations.csv")
    assert len(df) == 3840
    assert df.groupby(["seed", "i", "j"]).sign.apply(set).eq({-1, 1}).all()
    assert df.groupby("seed").size().tolist() == [640]*6
    assert (df.mutual > 0).sum() == 4 and (df.directed > 0).sum() == 10
