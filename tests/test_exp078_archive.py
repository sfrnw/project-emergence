"""The archive of EXP-078, the recorded film and the numbers on the notebook page."""
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"experiments/EXP-078")]
import run_exp078 as study

REPORT = json.loads((ROOT/"results/EXP-078/summary.json").read_text(encoding="utf-8"))


def test_gates_and_counts():
    assert all(REPORT[k] for k in ("H119a", "H119b", "H119c"))
    written = REPORT["written"]
    assert written["cross"] == dict(kept=0, back=49102, elsewhere=0, melt=0)
    assert sum(written["free"].values()) == 71781 and written["free"]["melt"] == 0
    assert REPORT["starts"] == 15776 and REPORT["shortest"] == 4 and REPORT["frozen_most"] == 3 and REPORT["twin_three"] == 0


def test_film_obeys_the_rule():
    film = json.loads((ROOT/"reports/verification/walkers_078.json").read_text(encoding="utf-8"))
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        A = z["A_"+film["name"]].astype(np.int64)
    assert np.argwhere(np.triu(A)).tolist() == film["edges"]
    _, written, _ = study.run(A, *study.begin(len(A), film["writer"]), 8*study.WRITE)
    assert np.argwhere(np.triu(written != A)).tolist() == film["marks"]
    for key, H in (("clean", A), ("marked", written)):
        before, now = study.begin(len(A), film["reader"])
        for k, f in enumerate(film[key]):
            if k:
                S, H, last = study.run(H, before, now, film["every"])
                before, now = S[last], S[last+1]
            assert np.flatnonzero(now).tolist() == f["now"] and np.flatnonzero(before).tolist() == f["before"]
            assert np.argwhere(np.triu((H == 1) & (A == 0))).tolist() == f["added"]
            assert np.argwhere(np.triu((H == 0) & (A == 1))).tolist() == f["cut"]
    place = [tuple(q) for q in film["flat"]]
    assert len(set(place)) == len(A)


def test_displayed_shares():
    page = (ROOT/"docs/notebook/100.html").read_text(encoding="utf-8")
    assert re.findall(r"<b>(\d+%)</b></div>", page) == ["100%", "0%", "100%", "53%", "0%", "0%"]
    assert "49,102" in page and "71,781" in page
