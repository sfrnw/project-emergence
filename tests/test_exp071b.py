"""Protocol controls and locked archive checks for EXP-071b."""
from pathlib import Path
import json
import runpy

import numpy as np
from scipy.stats import binom

ROOT = Path(__file__).resolve().parents[1]
impl = runpy.run_path(str(ROOT/"experiments/EXP-071b/run.py"))
DATA = ROOT/"results/EXP-071b"


def test_rewind_power():
    assert binom.sf(28, 40, .6) > .05 > binom.sf(29, 40, .6)
    assert .8392 < binom.sf(29, 40, .8) < .8393


def test_rewind_local_rule():
    bits = (np.arange(16)[:, None] >> np.arange(4)) & 1
    for free in (True, False):
        for i, t in enumerate(impl["tables"](free), 1):
            assert np.array_equal(t.sum(1), bits.sum(1))
            assert np.array_equal(t[t @ (1 << np.arange(4))], bits)
            expected = bits[:, np.arange(4) ^ i].copy()
            if not free:
                expected[bits.sum(1) == 2] ^= 1
            assert np.array_equal(t, expected)


def test_rewind_archive():
    summary = json.loads((DATA/"summary.json").read_text())
    assert len(summary["rows"]) == 40
    assert summary["wins"] == 39
    for key, row in summary["rows"].items():
        raw = json.loads((DATA/(key+".json")).read_text())
        assert impl["score"](raw, int(key.split("_")[1])) == row
        assert row["pass"] == (key != "A_36_2")
        for law, trials in raw.items():
            x, a, b, c, ab, ac, error = np.array(trials).T
            assert len(x) == 64 and np.array_equal(ab+x, a+b)
            if law == "free":
                assert not error.any() and np.array_equal(ac+x, a+c)


def test_rewind_miss():
    raw = json.loads((DATA/"A_36_2.json").read_text())
    with np.load(ROOT/"results/EXP-071/graphs.npz") as g:
        assert impl["run"](g["A_36_2"].astype(int), 2) == raw
