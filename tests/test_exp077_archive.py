"""The published EXP-077 shares match the archive, and the failure of counting stays on record."""
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"experiments/EXP-077"), str(ROOT/"reports/verification")]
import check_077
import run_exp077 as study

REPORT = json.loads((ROOT/"results/EXP-077/summary.json").read_text(encoding="utf-8"))


def test_shapes_and_statistics_from_the_links():
    with np.load(ROOT/"results/EXP-077/graphs.npz") as z:
        for n, closed in ((64, 240), (100, 193)):
            table = {}
            for key, (_, aut, _) in check_077.surfaces(n).items():
                table[key] = aut
            runs = [r for r in REPORT["runs"][str(n)] if r["closed"]]
            assert len(runs) == closed == REPORT["result"][str(n)]["sheets"]
            assert all(check_077.canon(z[f"A_{n}_{r['run']}"].astype(int))[0] in table for r in runs)
            again = study.compare(n, [r["shape"] for r in runs], np.random.default_rng(1))
            assert abs(again["distance"]-REPORT["result"][str(n)]["distance"]) < 1e-12 and again["passed"]
            assert again["p"] < 1e-3


def test_single_shapes_miss_the_prediction():
    for n, shape, seen in (("64", "diagonal-8-8-0", 107), ("100", "diagonal-10-10-0", 54), ("64", "torus-8-0-8", 0), ("100", "torus-10-0-10", 0)):
        assert REPORT["result"][n]["shapes"][shape][0] == seen
    for n, limit in (("64", .30), ("100", .23)):
        rows = np.array(list(REPORT["result"][n]["shapes"].values()))
        assert abs(rows[:, 0]-rows[:, 1]).sum()/2/rows[:, 0].sum() > limit


def test_displayed_numbers():
    page = (ROOT/"docs/notebook/097.html").read_text(encoding="utf-8")
    shown = re.findall(r"</span><b>([0-9.]+)</b></div>", page)
    want = [v for n in ("100", "64") for a, b in REPORT["result"][n]["loops"].values() for v in (f"{b:.0f}", str(a))]
    assert shown[:len(want)] == want and len(shown) == len(want)+8
