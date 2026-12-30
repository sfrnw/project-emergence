"""The published EXP-072 numbers and curves match the archived moments."""
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"reports/verification"))
import check_072 as c


def archive():
    report = json.loads((ROOT/"results/EXP-072/summary.json").read_text(encoding="utf-8"))
    census = json.loads((ROOT/"results/EXP-071/summary.json").read_text(encoding="utf-8"))["census"]
    moments = np.load(ROOT/"results/EXP-072/moments.npz")["moments"]
    size = np.array([q["n"] for q in census])
    pairs = np.stack([moments[:84], moments[84:168]], 1)
    return report, size, {n: c.reduce(pairs[size == n], n) for n in (36, 48, 64)}


def test_estimates_and_gates():
    report, size, each = archive()
    assert [int((size == n).sum()) for n in (36, 48, 64)] == [12, 24, 48]
    est = c.table(*({n: v[i].mean(0) for n, v in each.items()} for i in (0, 1)), 36, 64)
    assert np.allclose(est, report["estimate"], atol=2e-6)
    t, y = est[..., 0], est[..., 1]
    assert (abs(t[0]-1) < .03).all() and (abs(y[0]-.875) < .08).all() and np.ptp(y[0]) < .08
    assert ((t[1] > .78) & (t[1] < .87)).all() and (t[0]-t[1] > .13).all()
    assert report["H113a"] and report["H113b"] and report["H113c"]


def test_twins_keep_degrees():
    a, b = np.load(ROOT/"results/EXP-071/graphs.npz"), np.load(ROOT/"results/EXP-072/twins.npz")
    assert len(b.files) == 84
    for name in b.files:
        assert (a[name].sum(1) == b[name].sum(1)).all() and (b[name] == b[name].T).all() and (a[name] != b[name]).any()


def test_displayed_curves():
    report, _, each = archive()
    page = (ROOT/"docs/notebook/084.html").read_text(encoding="utf-8")
    lines = re.findall(r'<polyline points="([^"]+)"', page)
    zeros = [float(v) for v in re.findall(r'data-zero="([^"]+)"', page)]
    assert len(lines) == len(zeros) == 6
    for i, (line, zero) in enumerate(zip(lines, zeros)):
        rule, kind = i//2, 1-i % 2
        x, y = np.array([list(map(float, p.split(","))) for p in line.split()]).T
        gap = each[64][0][:, kind, rule].mean(0)-each[36][0][:, kind, rule].mean(0)
        assert np.allclose(x, 40+960*(np.array(report["t"])-.68), atol=.006) and np.allclose(y, 92-520*gap, atol=6e-4)
        assert abs(zero-report["estimate"][kind][rule][0]) < 6e-5
