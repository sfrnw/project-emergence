"""EXP-008t nonmonotone events, impossible outcomes and sample SD. Written before primary data."""
from pathlib import Path
import runpy

import numpy as np
import pytest

m = runpy.run_path(str(Path(__file__).resolve().parents[1]/"experiments/EXP-008t/run_exp008t.py"))


def outcomes():
    whole = np.zeros((32, 2, 16), bool)
    whole[:, :, 0] = True
    return whole.copy(), whole


def test_events_keep_recoveries_and_censoring():
    x = np.ones(16, bool)
    assert m["events"](x) == dict(first_loss=None, returns=[])
    x[[2, 3, 7]] = False
    assert m["events"](x) == dict(first_loss=3e-6, returns=[3e-5, .003])
    x[-1] = False
    assert m["events"](x)["returns"] == [3e-5, .003]


def test_threshold_boundary_and_sample_sd():
    focal, whole = outcomes()
    at = m["GRID"].index(.01)
    focal[:8, 1, at] = True
    s = m["summarize"](focal, whole)
    assert s["long_primary"] == 8 and s["H055b_numerical"]
    np.testing.assert_allclose(s["difference_mean"], -.25)
    np.testing.assert_allclose(s["difference_sd"], np.sqrt(32*.25*.75/31))
    focal[8, 1, at] = True
    assert not m["summarize"](focal, whole)["H055b_numerical"]


def test_reject_impossible_or_missing_outcomes():
    focal, whole = outcomes()
    whole[3, 0, 5] = True
    with pytest.raises(ValueError):
        m["summarize"](focal, whole)
    focal, whole = outcomes()
    whole[0, 0, 0] = False
    with pytest.raises(ValueError):
        m["summarize"](focal, whole)
    with pytest.raises(ValueError):
        m["summarize"](focal[1:], whole[1:])
