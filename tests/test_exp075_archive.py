"""The published EXP-075 counts, curves and film match the archive."""
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"reports/verification"))
import check_071

REPORT = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))


def test_closed_sheets():
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        closed = {a: [check_071.flat(z[f"A_{a}_{r['start']}"].astype(int)) for r in q] for a, q in REPORT["runs"].items()}
        after = [z[f"after_{a}_{r['start']}"].mean() for a, q in REPORT["runs"].items() for r in q if r["closed"]]
    assert {a: sum(q) for a, q in closed.items()} == REPORT["closed"] == dict(moving=23, fixed=15, large=1)
    assert all(bool(r["closed"]) == f for a in closed for r, f in zip(REPORT["runs"][a], closed[a]))
    assert len(after) == 39 and sum(q <= .02 for q in after) == 38 and all(REPORT[k] for k in ("H116a", "H116b", "H116c", "H116d"))


def test_film_ends_at_the_archived_sheet():
    film = json.loads((ROOT/"reports/verification/growth_075.json").read_text(encoding="utf-8"))
    run = next(r for r in REPORT["runs"]["large"] if r["closed"])
    assert film["start"] == run["start"] and film["frames"][-1]["step"] == run["closed"] == 196_750_000 and all(film["frames"][-1]["edge_flat"])
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        assert sorted(map(tuple, film["frames"][-1]["edges"])) == list(map(tuple, np.argwhere(np.triu(z[f"A_large_{run['start']}"])).tolist()))
        assert film["frames"][-1]["spin0"] == z[f"S_large_{run['start']}"][0].tolist()


def test_displayed_curves():
    page = (ROOT/"docs/notebook/093.html").read_text(encoding="utf-8")
    lines = re.findall(r'<polyline points="([^"]+)"', page)
    assert len(lines) == 3
    for line, arm in zip(lines, ("moving", "fixed", "large")):
        x, y = np.array([list(map(float, p.split(","))) for p in line.split()]).T
        times = np.array(sorted(r["closed"]/1e6 for r in REPORT["runs"][arm] if r["closed"]))
        assert len(x) == 2*len(times)+2 and np.allclose((x[1:-1:2]-40)*200/384, times, atol=.003)
        assert np.allclose((150-y[2:-1:2])/120, np.arange(1, len(times)+1)/len(REPORT["runs"][arm]), atol=1e-5)
