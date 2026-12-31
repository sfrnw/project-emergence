"""The published EXP-076 numbers, fates and film match the archive."""
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"experiments/EXP-076"), str(ROOT/"reports/verification")]
import lost_076
import run_exp076 as study

REPORT = json.loads((ROOT/"results/EXP-076/summary.json").read_text(encoding="utf-8"))
LOST = json.loads((ROOT/"reports/verification/lost_076.json").read_text(encoding="utf-8"))


def test_summary_follows_from_every_particle():
    again = study.judge(REPORT["networks"])
    assert all(again[k] == REPORT[k] or abs(again[k]-REPORT[k]) < 1e-12 for k in again)
    assert REPORT["always"] == REPORT["sheets"] == 39 and REPORT["open"] == 57 and all(REPORT[k] for k in ("H117a", "H117b", "H117c"))
    assert sum(len(r["life"]) for r in REPORT["networks"] if r["closed"]) == 15776


def test_fates_of_one_network_and_the_total():
    rows = [r for r in REPORT["networks"] if not r["closed"]]
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        part = lost_076.fates((z["A_"+rows[0]["name"]], rows[0]["life"]))
    assert part["thrown back"]+part["grows"]+part["small, other"] == sum(t < study.SHORT for t in rows[0]["life"])
    assert LOST["lost"] == REPORT["deaths"] == 24870 and LOST["thrown back"] == 12776


def test_film_obeys_the_rule():
    panels = json.loads((ROOT/"reports/verification/particles_076.json").read_text(encoding="utf-8"))
    for p in panels:
        A = np.zeros((144, 144), int)
        for u, v in p["edges"]:
            A[u, v] = A[v, u] = 1
        with np.load(ROOT/"results/EXP-075/runs.npz") as z:
            assert (A == z["A_"+p["name"]]).all()
        M = study.close(A)
        live = lambda dots: np.isin(np.arange(144), dots)
        for f, g in zip(p["frames"], p["frames"][1:]):
            before, now = study.tick(live(f["before"]), live(f["now"]), M)
            assert (before == live(g["before"])).all() and (now == live(g["now"])).all()


def test_displayed_shares():
    page = (ROOT/"docs/notebook/095.html").read_text(encoding="utf-8")
    assert re.findall(r"<b>(\d+%)</b></div>", page) == ["100%", "2%", "0%", "51%", "25%", "24%"]
