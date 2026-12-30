"""Regression checks for the approved conditional TIME result and its failed bound."""
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results/EXP-071"
sys.path.insert(0, str(ROOT / "reports/verification"))
import check_071
import parity_071
import diversity_071


def test_surface_census_and_replay():
    report = json.loads((DATA/"summary.json").read_text())
    assert len(report["census"]) == 84 and len(report["runs"]) == 40
    assert all(r["bipartite"] for r in report["runs"])
    assert all(report[h] and report["legacy"][h] for h in ("H111a", "H111b", "H111c"))
    for n, stats in report["sizes"].items():
        rows = [r for r in report["runs"] if r["n"] == int(n)]
        assert stats["surfaces"] == len(rows)
        assert stats["errors"] == sum(r["relabel"] + sum(r[law][k] for law in ("main", "free", "line")
                                     for k in ("number", "rewind", "cone", "classes")) for r in rows) == 0
        for law in ("main", "free", "line"):
            for key in ("peak", "one", "two"):
                assert abs(stats[f"{law}_{key}"] - np.mean([r[law][key] for r in rows])) < 1e-12
    check_071.main()


def test_individual_bound_fails_and_damage_adds():
    a = parity_071.verify()
    assert a["starts"] == 2560 and a["below_half"] == {36: 351, 48: 443, 64: 183}
    assert a["minimum"] == 19/62 and a["witness"] == (36, 0, 27, 19, 62)


def test_shapes_and_all_displayed_averages():
    groups = diversity_071.audit()
    assert [len(row["multiplicities"]) for row in groups.values()] == [5, 10, 3]
    assert [row["familiar_draws"] for row in groups.values()] == [12, 13, 4]
    page = (ROOT / "docs/notebook/083.html").read_text("utf-8")
    plots = re.findall(r'<polyline points="([^"]+)"', page)
    assert len(plots) == 6 and page.count('data-reveal="40 424 96"') == 3
    with np.load(DATA / "curves.npz") as z:
        for i, plot in enumerate(plots):
            n, rule = (36, 48, 64)[i//2], ("free", "main")[i%2]
            x, y = np.array([list(map(float, s.split(","))) for s in plot.split()]).T
            curves = [z[k] for k in z.files if k.startswith(f"{n}_") and k.endswith("_"+rule)]
            assert len(curves) == (12, 22, 6)[i//2]
            np.testing.assert_array_equal(x, 40 + 4*np.arange(97))
            np.testing.assert_allclose(y, 124 - 96*np.mean(curves, axis=0), rtol=0, atol=.000501)
