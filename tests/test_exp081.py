"""EXP-081. Small cases of the head-on collisions, the recorded film and the displayed numbers."""
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"experiments/EXP-081"), str(ROOT/"experiments/EXP-076")]
import collisions as study
import run_exp076 as old

REPORT = json.loads((ROOT/"results/EXP-081/summary.json").read_text(encoding="utf-8"))


def test_lines_of_every_length_run_straight():
    for length in range(2, 12):
        before, now = (study.board(q) for q in study.start(length, 1, 40, 20))
        alone = study.board({(0, j) for j in range(length)})
        x, y = np.roll(alone, -1, 0), alone
        for t in range(1, 9):
            x, y = study.tick(x, y)
            assert (y == np.roll(alone, t, 0)).all()


def test_both_ends_decide():
    for odd in (0, 1):
        for a in range(3, 9):
            for b in range(3, 9):
                for off in range(1-b, a):
                    states = study.plane(a, b, off, study.FREE[odd])
                    assert bool(study.rewinds(states)) == study.ends_good(a, b, off, odd)


def test_archive():
    assert sum(REPORT["good"].values()) == 515 and all("silent" in k for k in REPORT["good"])
    assert sum(REPORT["bad"].values()) == 2585 and all("larger" in k for k in REPORT["bad"])
    assert len(REPORT["sheets"]) == 39 and all(s["placements"] == s["rewound"] > 0 for s in REPORT["sheets"])
    assert sum(s["placements"] for s in REPORT["sheets"]) == 172544


def test_film_obeys_the_rule():
    film = json.loads((ROOT/"reports/verification/crash_081.json").read_text(encoding="utf-8"))
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        A = z["A_"+film["name"]].astype(int)
    assert np.argwhere(np.triu(A)).tolist() == film["edges"]
    M, live = old.close(A), lambda dots: np.isin(np.arange(144), dots)
    for p in film["panels"]:
        for f, g in zip(p["frames"], p["frames"][1:]):
            before, now = old.tick(live(f["before"]), live(f["now"]), M)
            assert (before == live(g["before"])).all() and (now == live(g["now"])).all()
    good, bad = film["panels"]
    assert good["good"] and not bad["good"]
    assert good["frames"][7]["now"] == good["frames"][0]["before"] and good["frames"][6]["now"] == good["frames"][0]["now"]


def test_displayed_shares():
    page = (ROOT/"docs/notebook/103.html").read_text(encoding="utf-8")
    assert re.findall(r"<b>(\d+%)</b></div>", page) == ["100%", "0%", "100%"] and "172,544" in page
