"""Equilibrium between perfect sheets and flawed networks, notebook 105."""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT/"research/astra/valence/limit"
sys.path[:0] = [str(FOLDER), str(ROOT/"research/astra/A01"), str(ROOT/"experiments/EXP-048")]
import census
import count
import weigh
from foam import State, torus


def test_exact_counts():
    for n, known in ((4, 1), (5, 120), (6, 67950), (7, 68938800), (8, 116963796250)):
        assert abs(np.exp(count.lnM(n))-known) < 1e-9*known
    for n in (36, 48, 64):
        assert count.mass(n) == sum(d.mass for d in census.candidates(n) if d.admissible and d.bipartite)


def test_sampler_keeps_its_books():
    import run_exp048 as law
    net, skip = State(torus(8, 8)), np.zeros(4000, np.int64)
    assert net.e == 0
    net.go(5., 20_000, .3, skip, 3)
    skip[:] = 0
    net.go(.6, 200_000, .2, skip, flawed=True)
    fresh, full = State(net.A), law._compute_full_state(net.A.astype(np.int8))
    assert skip[0] == 0 and fresh.e == net.e and (fresh.t == net.t).all() and (fresh.A2 == net.A2).all()
    assert abs(10*full[4]+2*full[5]-net.e/40) < 1e-9 and (net.A.sum(1) == 4).all()


def test_archived_switch():
    kept = json.loads((FOLDER/"judged.json").read_text(encoding="utf-8"))
    assert kept["L1"] and kept["L2"] and kept["L3"] and not kept["forecast"]["equilibrated"]
    values = [weigh.crossing(beta, weigh.curve(rows, beta, 64)) for _, rows, beta in weigh.load(64, "flawed")]
    assert len(values) == 4 and abs(np.mean(values)-kept["switch"]["64"][0]) < 1e-9
    fates = json.loads((FOLDER/"fates.json").read_text(encoding="utf-8"))
    assert len(fates["144 sheet"]) == 12 and all(r["dissolved"] and not r["closed_again"] for r in fates["144 sheet"])
    for p in sorted((FOLDER/"fates").glob("48_*.npz")):
        with np.load(p) as z:
            assert (z["bent"][500:] == 0).mean() > .8


def test_page_repeats_the_records():
    page = (ROOT/"docs/notebook/105.html").read_text(encoding="utf-8")
    kept = json.loads((FOLDER/"judged.json").read_text(encoding="utf-8"))
    assert all(f"<b>{t:.2f}</b>" in page for t, _ in kept["switch"].values()) and "400 dots</b>" not in page
