"""Calibration tests for early contact and late recovery."""
from pathlib import Path
import runpy

import numpy as np

life = runpy.run_path(str(Path(__file__).resolve().parents[1] / "experiments/EXP-007g/run_exp007g.py"))


def test_life_translation_and_wrap():
    board = life["glider"]()
    wrapped = np.roll(board, (-33, -33), axis=(0, 1))
    assert np.array_equal(life["trajectory"](wrapped, 4)[4], np.roll(wrapped, (1, 1), axis=(0, 1)))


def test_disjoint_windows():
    ref = life["trajectory"](life["glider"]())
    for tick, contact, recovery in [(31, 1, 1), (32, 0, 0), (48, 0, 0)]:
        trial = ref.copy()
        trial[tick] = 0
        row = life["measure"](ref, trial)
        assert row["contact"] == contact
        assert row["recovered"] == recovery


def test_nearby_change_without_damage():
    ref = life["trajectory"](life["glider"]())
    trial = ref.copy()
    y, x = np.where(ref[5])
    trial[5, y.min()-1, x.min()-1] = 1
    row = life["measure"](ref, trial)
    assert row["early_box_difference"] and not row["contact"] and row["recovered"]
