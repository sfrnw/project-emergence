"""Surfaces read off open networks, notebook 99."""
import json
from pathlib import Path
import runpy
import sys

import networkx as nx
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT/"research/astra/valence/handles"
sys.path.insert(0, str(FOLDER))
import read as surface


def grid(a, b):
    g = nx.grid_2d_graph(a, b, periodic=True)
    return nx.to_numpy_array(g, nodelist=sorted(g)).astype(int)


def test_perfect_sheet_and_smallest_flaw():
    A = grid(10, 10)
    r = surface.read(A)
    assert r["chi"] == 0 and r["faces"] == [] and r["kept"] == r["squares"] == 100
    # a = 10 and b = 1 both touch dot 0. Their links to 20 and 2 trade ends.
    A[10, 20] = A[20, 10] = A[1, 2] = A[2, 1] = 0
    A[10, 2] = A[2, 10] = A[1, 20] = A[20, 1] = 1
    r = surface.read(A)
    assert r["chi"] == -1 and sum(k-4 for k in r["faces"]) == 4
    with pytest.raises(surface.Unclear):
        surface.read(nx.to_numpy_array(nx.cycle_graph(8)).astype(int))


def test_archived_readings():
    kept = json.loads((FOLDER/"measured.json").read_text(encoding="utf-8"))
    check = runpy.run_path(str(FOLDER/"check.py"))
    assert kept["eligible"] == kept["readable"] == kept["steady"] == 140 and kept["twins"] == 0
    rows = {(r["study"], r["key"]): r for r in kept["networks"]}
    seen = 0
    for study, _, key, A in check["networks"]():
        if (study, key) in rows and len(A) == 64 and seen < 12:
            r, g = surface.read(A), nx.from_numpy_array(A.astype(int))
            check["is_surface"](g, [list(c) for c in r["cells"]]+r["walks"], r["chi"])
            assert -r["chi"] == rows[study, key]["h"][0] and check["most_squares"](g) == r["kept"]
            seen += 1
    assert seen == 12


def test_page_repeats_the_records():
    page = (ROOT/"docs/notebook/099.html").read_text(encoding="utf-8")
    pair = json.loads((FOLDER/"swapped.json").read_text(encoding="utf-8"))
    assert all(f"<b>{pair[k][s]:.1f}</b>" in page for k in ("faces", "bent") for s in ("grown", "swapped"))
    film = json.loads((FOLDER/"film.json").read_text(encoding="utf-8"))
    along = json.loads((FOLDER/"along.json").read_text(encoding="utf-8"))["22"]
    assert [f["h"] for f in film["frames"]] == [r[0] for _, r in along]
    for f in film["frames"]:
        A = np.zeros((100, 100), int)
        A[tuple(np.array(f["edges"]).T)] = 1
        assert (A+A.T == 1).sum() == 400 and -surface.read(A+A.T)["chi"] == f["h"]
