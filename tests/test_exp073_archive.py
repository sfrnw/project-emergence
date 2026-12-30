"""The published EXP-073 numbers match the archive, including the unfavorable distances."""
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"reports/verification"))
import check_073 as c
import distances_073


def archive():
    report = json.loads((ROOT/"results/EXP-073/summary.json").read_text(encoding="utf-8"))
    moments = np.load(ROOT/"results/EXP-073/moments.npz")["moments"]
    return report, [c.reduce(moments[36*k:36*(k+1)], n) for k, n in enumerate((64, 144, 64, 144))]


def test_estimates():
    report, each = archive()
    assert len(report["networks"]) == 72 and report["lost"] == 0
    assert c.same(c.table(each[0], each[1], 64, 144), report["estimate"]) and c.same(c.table(each[2], each[3], 64, 144), report["twin"])
    assert report["H114a"] and report["H114b"] and report["H114c"]
    assert np.allclose(np.array(report["estimate"])[:, 1], (.857, .844, .837), atol=6e-4)


def test_distances_lie_nearer_to_the_solid():
    saved = json.loads((ROOT/"reports/verification/distances_073.json").read_text(encoding="utf-8"))
    assert distances_073.slopes() == saved
    assert saved["grown"]-saved["solid"] < saved["flat"]-saved["grown"]


def test_film_ends_at_the_archived_network():
    run = json.loads((ROOT/"reports/verification/growth_073.json").read_text(encoding="utf-8"))
    A = np.load(ROOT/"results/EXP-073/graphs.npz")["A_144_0"]
    assert sorted(map(tuple, run["frames"][-1]["edges"])) == list(map(tuple, np.argwhere(np.triu(A)).tolist()))


def test_displayed_bars():
    report, _ = archive()
    page = (ROOT/"docs/notebook/085.html").read_text(encoding="utf-8")
    shown = [float(v) for v in re.findall(r'</span><b>([0-9.]+)</b></div>', page)]
    saved = json.loads((ROOT/"reports/verification/distances_073.json").read_text(encoding="utf-8"))
    solid = np.nanmax(np.array(report["rivals"], float)[..., 1], axis=(0, 1))
    want = [v for r in range(3) for v in (report["flat"][0][r][1], report["estimate"][r][1], solid[r], report["twin"][r][1])]
    assert np.allclose(shown, want+[saved[k] for k in ("flat", "grown", "solid", "shuffled")], atol=.00501)
