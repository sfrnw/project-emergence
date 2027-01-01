"""Prevent current indexes from silently dropping studies or reviewed proofs."""
import json
from os.path import normpath
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def test_paper_decisions_and_live_counts():
    text = read("reports/verification/paper_decisions.md")
    for p in (ROOT / "mathematics/proofs").glob("*.md"):
        assert f"mathematics/proofs/{p.name})" in text, p
    for target in re.findall(r"\]\(([^)]+)\)", text):
        # Without "..", because Windows limits the length of a path.
        assert Path(normpath(ROOT / "reports/verification" / target)).exists(), target
    lean = read("mathematics/lean/README.md")
    n, m = map(int, re.search(r"`(\d+)` Statements Across `(\d+)` Modules", lean).groups())
    assert len(set(re.findall(r"\]\(EmergenceProofs/([^)]*\.lean)\)", lean))) == m
    state = read("RESEARCH_STATE.md")
    assert f"{n} statements in {m} modules" in state
    counts = json.loads(read("assets/progress.json"))["stats"]
    assert f"{counts['proved_theorems']} certified theorems" in state
    assert f"{n} Lean statements" in state


def test_audited_issue_sources_and_latest_count():
    records = [r for p in (ROOT / "reports/notebook").glob("[0-9]*.json")
               for r in json.loads(p.read_bytes())]
    n = json.loads(read("assets/progress.json"))["stats"]["sessions"]
    assert sorted(r["n"] for r in records) == list(range(1, n + 1))
    audit = read("reports/verification/notebook_audit_2027-01-01.md")
    assert list(map(int, re.findall(r"^\| \[(\d+)\]\(", audit, re.M))) == list(range(1, 102))


def test_latest_figure_scope():
    assert "140 met our conditions" in read("docs/notebook/099.html")
    raw = json.loads(read("results/EXP-078/summary.json"))
    clear = raw["written"]["free"]
    assert sum(clear.values()) == 71781 and raw["free_right"] == 1
    assert clear["back"] == 5125
    entry = read("docs/notebook/100.html")
    assert f"{clear['back']:,} of those turned back" in entry and "two predicted ticks" in entry
    assert "before becoming any perfect sheet again" in read("docs/notebook/101.html")
