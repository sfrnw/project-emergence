"""EXP-008q. One-step intervention and exact certificate regression."""
import json
from fractions import Fraction
from pathlib import Path
import runpy

import numpy as np

q = runpy.run_path(str(Path(__file__).resolve().parents[1] / "experiments/EXP-008q/run_exp008q.py"))


def test_identical_first_transition_and_sham():
    with np.load(q["ROOT"]/"results/EXP-008p/4.npz") as z:
        cell = q["Cell"](z["W"], z["priority"], z["drive"])
    assert q["pulse"](cell, 4) == q["advance"](cell.w, cell.nominal)
    for case in range(6):
        w = q["pulse"](cell, case)
        top = [cell.choose(i, w) for i in cell.nodes]
        assert (top != cell.top) == (case != 4)
        assert cell.graph(top) ^ cell.mutual == ({(14,47),(41,47)} if case < 4 else set())


def test_path_censoring_and_positive_certificates():
    data = q["OUT"]
    paths = json.loads((data/"paths.json").read_text())
    margins = json.loads((data/"summary.json").read_text())["exact_gaps"]
    assert len(paths) == len(margins) == 12
    for case in range(4):
        assert paths[f"D{case}"] == [0,1]
        assert paths[f"F{case}"] == [0,1,1,0]
    for key in paths:
        assert min(map(Fraction, margins[key])) > 0


def test_only_two_mutual_edges_differ():
    with np.load(q["OUT"]/"graphs.npz") as z:
        original, switched = z["selected"]
        assert set(zip(*np.triu(original ^ switched, 1).nonzero())) == {(14,47),(41,47)}
        assert original[14,47] and switched[41,47]
