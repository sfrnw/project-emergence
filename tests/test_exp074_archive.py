"""The published EXP-074 counts match the archive, including the failed prediction."""
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"reports/verification"))
import check_071
import check_074

REPORT = json.loads((ROOT/"results/EXP-074/summary.json").read_text(encoding="utf-8"))


def test_surfaces_and_gates():
    with np.load(ROOT/"results/EXP-074/graphs.npz") as z:
        closed = {arm: [check_071.flat(z[f"A_{arm}_{j}"].astype(int)) for j in range(k)] for arm, (_, _, k) in check_074.SIZE.items()}
    assert {a: sum(v) for a, v in closed.items()} == dict(short=1, long=17, control=0, large_short=0, large_long=0)
    assert [sum(a and not b for a, b in zip(closed["long"], closed["short"])), sum(b and not a for a, b in zip(closed["long"], closed["short"]))] == [17, 1]
    assert (REPORT["H115a"], REPORT["H115b"], REPORT["H115c"]) == (True, True, False)
    assert sum(r["kind"] == "torus" for r in REPORT["runs"]["long"]) == 12
    assert sorted(r["bent"] for r in REPORT["runs"]["long"])[17:] == [10, 10, 10, 10, 12, 14, 14]


def test_film_is_the_first_matching_pair():
    panels = json.loads((ROOT/"reports/verification/growth_074.json").read_text(encoding="utf-8"))
    runs = REPORT["runs"]
    first = next(j for j in range(24) if runs["long"][j]["closed"] and not runs["short"][j]["closed"])
    assert [(p["arm"], p["start"]) for p in panels] == [("short", first), ("long", first)] and panels[0]["frames"][0]["edges"] == panels[1]["frames"][0]["edges"]
    with np.load(ROOT/"results/EXP-074/graphs.npz") as z:
        for p in panels:
            assert sorted(map(tuple, p["frames"][-1]["edges"])) == list(map(tuple, np.argwhere(np.triu(z[f"A_{p['arm']}_{first}"])).tolist()))


def test_displayed_counts():
    page = (ROOT/"docs/notebook/089.html").read_text(encoding="utf-8")
    assert re.findall(r"<b>(\d+/\d+)</b></div>", page) == ["1/24", "17/24", "0/24", "0/36", "0/36", "11/16", "12/16", "0/16"]
