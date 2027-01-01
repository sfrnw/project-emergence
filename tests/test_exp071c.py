"""Audit the power, count forecast, archive and physical controls."""
from pathlib import Path
import json
import runpy

import numpy as np
from scipy.stats import binom, norm

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"results/EXP-071c"
study = runpy.run_path(str(ROOT/"experiments/EXP-071c/run.py"))


def test_planning_scenarios():
    assert .02658 < binom.sf(17, 22, .60) < .02659
    for bias, lower in [(.002, .983568), (.005, .133843)]:
        q = 1-3*sum(norm.sf((.01+sign*bias)*512**.5/.09) for sign in (-1, 1))
        assert abs(binom.sf(17, 22, q)-lower) < .000001


def test_slot_expectation():
    for h in range(25):
        a = np.r_[np.ones(4*h), -np.ones(96-4*h)]
        b = -a
        for kp, km in [(0, 0), (46, 35), (96, 0), (0, 96), (70, 70)]:
            direct = a.sum()*kp/96+b.sum()*km/96
            assert np.isclose(direct, (h-12)*(kp-km)/12)


def test_archive():
    summary = json.loads((OUT/"summary.json").read_text())
    assert len(summary["rows"]) == 22
    assert summary["wins"] == sum(row["passed"] for row in summary["rows"].values())
    for key, row in summary["rows"].items():
        batch = json.loads((OUT/(key+".json")).read_text())
        assert study["score"](batch) == row
        for arm, quota in study["ARMS"].items():
            data = np.array(batch[arm])
            assert data.shape == (512, 5)
            h, m, kp, km, y = data.T
            assert (m != 0).all() and (quota is None or (h == quota).all())
            assert ((kp >= 0) & (kp <= 96) & (km >= 0) & (km <= 96)).all()
            assert ((kp+km-y) % 2 == 0).all()
        assert row["balanced"]["forecast"] == 0


def test_zero_rival_and_tolerance():
    batch = {"natural": [[9, 80, 40, 56, 4]], "balanced": [[12, 80, 50, 45, 0]],
             "enriched": [[16, 80, 60, 36, 8]]}
    assert study["score"](batch)["passed"]
    batch["balanced"][0][-1] = 2
    assert not study["score"](batch)["passed"]
    batch["balanced"][0][-1] = 0
    batch["natural"] = [[12, 80, 48, 48, 0]]
    assert not study["score"](batch)["passed"]
