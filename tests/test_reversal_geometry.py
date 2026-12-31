"""Regression checks for the auxiliary reversal bound and its curvature map."""
from fractions import Fraction
import json
from pathlib import Path
import re
import runpy

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/astra/valence/curvature"
DATA = json.loads((BASE / "checked.json").read_text())
CHECK = runpy.run_path(str(BASE / "verify.py"))


def test_small_equality_graphs():
    for n in (4, 5):
        assert CHECK["census"](n) == DATA[f"N{2*n}"]


def test_flat_incident_pair():
    w = CHECK["witness"]()
    assert w == DATA["N64"]
    assert w["C"] == 0 and w["incident"] == ["0", "0"]
    assert sum(Fraction(x)**2 for x in w["nonzero"].values()) == Fraction(19, 32)


def test_curvature_map():
    page = (ROOT / "docs/notebook/087.html").read_text(encoding="utf-8")
    drawn = re.findall(r'data-edge="([0-9-]+)" data-curvature="([0-9/-]+)"', page)
    assert len(drawn) == len(dict(drawn)) == 21
    assert dict(drawn) == {**DATA["N64"]["nonzero"], "0-1": "0", "0-18": "0"}
    for edge, k in drawn:
        i, j = map(int, edge.split("-"))
        def coord(a):
            return 25 + 40*((a+2) % 8)
        start, end = [(coord(a%8), coord(a//8)) for a in (i, j)]
        line = next(s for s in page.splitlines() if f'data-edge="{edge}"' in s)
        assert f'M{start[0]} {start[1]}' in line and f' {end[0]} {end[1]}"' in line
        ink = "#143B78" if k == "0" else "#A92A1C"
        assert f'stroke="{ink}"' in line
