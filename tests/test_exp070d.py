"""Pre-data checks of fixed-window occupancy and gain accounting."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments/EXP-070d"))
import run_exp070d as d
import numpy as np


def test_window_indices_and_two_hop_arrival():
    data = dict(M=np.full((75, 7), 2), F=np.zeros((75, 7)), swaps=np.zeros((75, 6), bool))
    data["M"][64, 0] = 0  # carried into the analysis from round 65
    data["M"][65, 2] = 0  # round 66 starts on the odd edges
    data["swaps"][65, :2] = True
    data["M"][74, 0] = 0
    a = d.window(data, "alt")
    assert a["pre"] == [0]*9+[1] and a["post"] == [1]+[0]*8+[1]
    assert a["local_losses"] == 2 and a["local_gains"] == a["swap_gains"] == 1
    assert a["count"] == 2 and a["last"] == "local"


def test_carried_and_interrupted_streaks():
    a = d.observe([1]*10, [1]*10, 1)
    assert a["last"] == "carried" and a["longest"] == a["suffix"] == 10
    b = d.observe([1]*10, [1]*10, 0)
    assert b["last"] == "local" and b["local_gains"] == 1
    c = d.observe([1]*7+[0]*3, [1]*6+[0, 0, 1, 1], 1)
    assert c["longest"] == 6 and c["suffix"] == 2 and c["count"] == 8
    assert c["swap_losses"] == 1 and c["swap_gains"] == 2
    assert c["local_losses"] == 1 and c["last"] == "swap"
    z = d.observe([0]*10, [0]*10, 0)
    assert z["longest"] == z["suffix"] == 0 and z["last"] == "none"


def test_paired_occupancy_signs():
    # A single pair can contribute at most one win, regardless of occupancy.
    for wins in (0, 4, 5, 6):
        rows = [dict(n=n, seed=j, arm=a, count=10*int(a=="alt" and 2*j+n//12-3 < wins))
                for n in (36, 48) for j in range(12) for a in ("alt", "off")]
        s = d.summarize(rows)
        p = s["sizes"]["pooled"]
        assert p["p"] == 2**-wins and p["ties"] == 24-wins
        assert p["difference"] == wins/24 and s["H106a"] == (wins >= 5)
    assert not d.summarize([dict(r, count=0) if r["n"] == 48 else
                            dict(r, count=10*int(r["arm"]=="alt")) for r in rows])["H106a"]
