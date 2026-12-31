"""Independent first-passage counts from boundary identities, including the last trade."""
import json
from pathlib import Path
import re
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results/EXP-070j"


def trajectories():
    with (DATA/"summary.json").open() as f:
        summary = json.load(f)
    trace = {}
    for row in summary["runs"]:
        n, seed, arm = key = row["n"], row["seed"], row["arm"]
        assert key not in trace
        with np.load(DATA/f"{n}_{seed}_{arm}.npz") as z:
            orders = z["ids"]
            assert np.array_equal(orders[65], np.arange(len(orders[65])))
            # Link 0 is offered last in its neighborhood. A mid-round visit
            # cannot disappear before the next snapshot. Rebuild the last one.
            swaps = z["swaps"]
            slot = int(1+swaps[-1, 1]) if swaps[-1, 0] else 0
            targets = [*orders[66:, 0], orders[-1, slot]]
            first = next((66+i for i, v in enumerate(targets) if v == 5), None)
            assert first == row["first"][5] and row["visited"] == int(first is not None)
            trace[key] = first or 100
    assert len(trace) == 384
    return trace, summary


def test_paired_endpoint_and_chart():
    trace, report = trajectories()
    page, = [p for p in (ROOT/"docs/notebook").glob("[0-9][0-9][0-9].html")
             if "exp070j_technical.md" in p.read_text("utf-8")]
    plots = re.findall(r'<polyline[^>]* points="([^"]+)"', page.read_text("utf-8"))
    assert len(plots) == 4
    curves = []
    for n in (36, 48):
        hits = {}
        for arm in ("OLD", "NEW"):
            first = np.array([trace[n, j, arm] for j in range(1000,1096)])
            hits[arm] = first <= 75
            curve = np.array([(first <= i).sum() for i in range(65,76)])
            assert curve[-1] == report["sizes"][str(n)][arm]["visits"]
            curves.append(curve)
        delta = hits["NEW"].astype(int) - hits["OLD"].astype(int)
        for label, value in (("losses",-1),("ties",0),("wins",1)):
            assert (delta == value).sum() == report["sizes"][str(n)][label]
    top = max(4, int(np.ceil(np.max(curves)/4))*4)
    for plot, curve in zip(plots, curves):
        xy = np.array([point.split(",") for point in plot.split()], float)
        assert xy.shape == (21,2)
        np.testing.assert_array_equal(xy[::2,0], 34+38*np.arange(11))
        np.testing.assert_allclose(xy[::2,1], 152-116*curve/top, rtol=0, atol=.000501)
        np.testing.assert_array_equal(xy[1::2,1], xy[:-1:2,1])
