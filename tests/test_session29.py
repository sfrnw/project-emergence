"""Intervention scope, certificate timing and non-vacuous decisions."""
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
m = runpy.run_path(str(ROOT / "experiments/EXP-008r/run_exp008r.py"))


def test_open_and_outside_do_not_pass():
    rows = [{"outcome": s} for s in ("1", "1", "outside", "unresolved", "0", "0")]
    panel = {"110": rows}
    assert m["decision"](panel, "110", 1) == "unresolved"
    rows[2]["outcome"] = "0"
    assert m["decision"](panel, "110", 1) == "refuted"


def test_full_factorial_and_both_controls():
    assert len(set(m["ARMS"])) == 8
    for arm in m["ARMS"]:
        rows = json.loads((m["OUT"] / f"arm_{arm}.json").read_text())
        assert len(rows) == 6
        assert [(x["outcome"], x["tick"]) for x in rows[4:]] == [("0",1),("0",3)]
        expected = ("1", 1) if "1" in arm[:2] else ("0", 3-int(arm[2]))
        assert all((x["outcome"], x["tick"]) == expected for x in rows[:4])


def test_certificate_boundaries_match_previous_intervention():
    q = ROOT / "results/EXP-008q"
    paths = json.loads((q / "paths.json").read_text())
    margins = json.loads((q / "summary.json").read_text())["exact_gaps"]
    for arm, prefix in [("000", "F"), ("111", "D")]:
        rows = json.loads((m["OUT"] / f"arm_{arm}.json").read_text())
        for case, row in enumerate(rows):
            assert row["path"] == paths[prefix + str(case)]
            assert row["exact_gaps"] == margins[prefix + str(case)]
