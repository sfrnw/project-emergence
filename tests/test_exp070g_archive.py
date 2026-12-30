"""Audit 1,300 fractions and ensure every chart series uses the recorded table."""
from fractions import Fraction
import json
from pathlib import Path
import sys
import pytest

from emergence.passage_panel import passage_panel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reports/verification"))
import check_070g


def test_reverse_survival_counts():
    table = json.loads(check_070g.DATA.read_text(encoding="utf-8"))
    result = check_070g.verify(table)
    assert result == dict(rows=130, values=1300, failures_a=[], failures_b=[])
    table["rows"][0]["cdf"][4] = "1/2"
    with pytest.raises(ValueError):
        check_070g.verify(table)


def test_presentation_table():
    table = json.loads(check_070g.DATA.read_text(encoding="utf-8"))
    chart = passage_panel(ROOT)
    for row in table["rows"]:
        key = ":".join(str(row[k]) for k in ("k","p","order","start"))
        assert chart[key] == [float(Fraction(v)) for v in row["cdf"]]
    for k in (7,8):
        assert chart[f"{k}:1:ALT:1"] == [0]*10
        assert chart[f"{k}:1:ALT:2"] == [1]*10
        assert chart[f"{k}:1:FIX:1"].index(1) == k-2
