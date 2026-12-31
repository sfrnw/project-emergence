"""Reproduce the two independent calculations and every displayed bar."""
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/astra/valence/shell"
TABLE = json.loads((BASE / "bounds.json").read_text())


def test_shell_formulas():
    solve = runpy.run_path(str(BASE / "bound.py"))["solve"]
    assert sum(row["cases"] for row in TABLE.values()) == 140485
    for d in (3, 4):
        for e in (4, 5):
            row = solve(d, e)
            assert row == TABLE[f"{d}-{e}"]
            assert row["below_target"] == 0


def test_shell_matching_assignments():
    runpy.run_path(str(BASE / "compare.py"))["check"]()


def test_shell_figure():
    page = (ROOT / "docs/notebook/088.html").read_text(encoding="utf-8")
    for pair, row in TABLE.items():
        low = min(map(int, row["histogram"]))
        label = " and ".join(pair.split("-"))
        line, = [s for s in page.splitlines() if f"<span>{label}</span>" in s]
        assert f"width:{low/8:.4f}%" in line and f"<b>{low}</b>" in line
    assert "72.3375" in page and "140,485" in page
