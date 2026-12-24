"""EXP-008o. Robust ranking changes require both endpoints at both times."""
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

m = runpy.run_path(str(Path(__file__).resolve().parents[1] / "experiments/EXP-008o/run_exp008o.py"))


def test_tied_endpoint_veto():
    p = np.ones((8, 8), int)-np.eye(8, dtype=int)
    w = np.stack([p.astype(float)]*2)
    for x in w:
        x[0, 7] = x[7, 0] = .2
        x[1, 7] = x[7, 1] = .1
    w[1, 0, 1] = w[1, 1, 0] = .05
    a = np.stack([m["m"]["select"](x, p, "L") for x in w])
    assert m["late_stats"](w, a, p)[1][0]
    w[1, 0, 7] = w[1, 7, 0] = .05
    assert not m["late_stats"](w, a, p)[1][0]


def test_constant_target_and_first_step():
    with np.load(m["n"]["OUT"] / "long_0.npz") as z:
        target = m["constant_target"](z["priority"], z["MI"][8], z["K80"])
        np.testing.assert_allclose(.65*z["W"][0]+.35*target, z["W81"], atol=1e-12, rtol=0)


def test_refresh_was_active_before_late_window():
    for s in range(6):
        with np.load(m["OUT"]/f"D_{s}.npz") as d, np.load(m["OUT"]/f"F_{s}.npz") as f:
            assert not np.array_equal(d["selected"][-1], f["selected"][-1])
            assert (d["selected"][60:] == d["selected"][60]).all()
    assert m["summarize"](pd.read_csv(m["OUT"]/"decisions.csv"))["H050b_count"] == 0
