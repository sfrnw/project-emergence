"""Regression checks for the side-eight reversal census and figure."""
from collections import Counter
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "research/astra/valence/oneadd"
CHECK = runpy.run_path(str(FOLDER / "check.py"))
SCAN = runpy.run_path(str(FOLDER / "scan.py"))


def rows():
    return [r for i in range(8) for r in json.loads((FOLDER/f"part{i}.json").read_text())]


def test_all_labelled_configurations():
    records = rows()
    assert len(records) == 37007
    expected = set(SCAN["candidates"]())
    assert len(expected) == 293864
    for *key, n, k, c in records:
        expanded = CHECK["images"](key)
        assert len(expanded) == n and expanded <= expected
        expected.difference_update(expanded)
    assert not expected


def test_shared_endpoints_and_prices():
    CHECK["controls"]()
    for shared, count, minimum in [(True,3048,108930), (False,290816,109280)]:
        group = [r for r in rows() if (r[3] == r[5]) == shared]
        hist = Counter()
        for *key, n, k, c in group:
            units = 103680+k+2880*c
            hist[units] += n
            if units == minimum:
                assert SCAN["prices"](key) == (k,c)
                assert CHECK["verify_cost"](key) == ([72,72],k,c)
        assert hist.total() == count and min(hist) == minimum and hist[minimum] == 8


def test_comparison_bars():
    page = (ROOT / "docs/notebook/096.html").read_text(encoding="utf-8")
    for gap in (0, 992, 1354, 1258, 1450):
        assert f"<b>{gap/1440:.3f}</b>" in page
