import json
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import study
sys.path.pop(0)


def rectangle(a, b):
    return nx.to_numpy_array(nx.grid_2d_graph(a, b, periodic=True), dtype=np.int64)


def test_same_size_rectangles_and_plane():
    narrow = rectangle(6, 24)
    wide = rectangle(12, 12)
    assert study.prefix(narrow, 5) == study.prefix(wide, 5)
    exact, _, diffs = study.signature(narrow)
    assert exact == (6, "thin") and diffs[5] == 2*144
    assert study.signature(wide)[0] == (None, "compact")
    assert study.exact_direct(wide, 12) == 144*(study.plane(12)+4)
    for t in (0, 1, 2, 4, 6, 11):
        assert study.exact_direct(wide, t) == 144*study.plane(t)


def test_4_by_6_warning():
    # A grid quotient with specified cell structure can have additional graph squares.
    grid = rectangle(4, 6)
    assert study.signature(grid)[0] == (4, "intermediate")
    squares_per_edge = (grid @ grid @ grid)[np.triu(grid, 1) == 1] - 7
    assert np.count_nonzero(squares_per_edge == 3) == 24
    assert np.count_nonzero(squares_per_edge == 2) == 24


def test_no_square_covering_negative_control():
    # The six unordered differences of 0,1,3,9 give every nonzero residue
    # modulo 13 once when both signs are included. No pair shares two neighbors.
    adj = np.zeros((26, 26), dtype=np.int64)
    for i in range(13):
        for offset in (0, 1, 3, 9):
            j = 13+(i+offset) % 13
            adj[i, j] = adj[j, i] = 1
    assert study.prefix(adj, 4)[-1]-26*study.plane(4) == -8*26
    with pytest.raises(ValueError, match="negative excess"):
        study.signature(adj)


def test_extreme_precision_and_overflow_guard():
    a = rectangle(20, 24)
    exact, floor, diffs = study.signature(a)
    assert exact == (20, "intermediate")
    assert floor == (None, "compact")
    assert diffs[-2:] == [960, 960*21*4]
    with pytest.raises(ValueError):
        study.prefix(a, 22)
    # 21-step row sum of products is bounded by 8^21 / 2 even on K5.
    k5 = np.ones((5, 5), dtype=np.int64)-np.eye(5, dtype=np.int64)
    assert study.prefix(k5, 21)[-1] == 8**21+4*3**21


def test_reference_and_archives():
    data = json.loads((HERE/"measurements.json").read_text(encoding="utf-8"))
    rows = data["rows"]
    assert len(rows) == 1048
    assert sum(r["bip"] for r in rows.values()) == 526
    assert study.archives(rows) == data["archives"]
    assert len({r["deck"] for r in data["archives"]}) == 3
    expected = {"torus-36-5-1": 432, "diagonal-6-6-0": 768, "torus-18-4-2": 1080}
    for r in data["archives"]:
        with np.load(study.ROOT/"results"/r["experiment"]/"final_graphs.npz") as archive:
            a = archive[r["key"]].astype(np.int64)
        assert study.prefix(a, 6)[-1]-36*study.plane(6) == expected[r["deck"]]
    assert all(r["shape"] == r["exact"] for r in rows.values())
    assert all(not g["onset_errors"] for g in data["groups"])


def test_independent_late_via_exact_adjacency():
    data = json.loads((HERE/"measurements.json").read_text(encoding="utf-8"))
    ref = {r["deck"]: r for r in study.reference("classes")}
    for name in data["exact_extrema"]:
        row = data["rows"][name]
        t = row["n"]//4
        adj = study.graph(ref[name])
        assert study.exact_direct(adj, t) == study.image_trace(ref[name], t) == row["trace"]
