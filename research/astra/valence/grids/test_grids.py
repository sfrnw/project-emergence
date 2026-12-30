"""Controls for the larger tori, including one size outside the archived run."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import sys
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grid_check as g
import run_grids as r

DATA = {d["L"]: d for d in json.loads((HERE/"checks.json").read_text(encoding="utf8"))}


def test_side_six_reproduces_the_archived_screen():
    old = json.loads((HERE.parent/"star/checks.json").read_text(encoding="utf8"))
    grid = g.Grid(6)
    mine = {tuple(sorted(map(grid.index, (x["positive"], x["negative"])))): str(x["H"]) for x in g.pairs(grid)}
    assert mine == {tuple(c["neighbors"]): c["H"] for c in old["candidates"]}
    assert DATA[6]["minimum"] == "751/10"


def test_levels_are_the_actual_energies():
    grid = g.Grid(8)
    for nodes in [((0, 1),), ((0, 1), (0, 2)), ((0, 1), (1, 2)), ((0, 1), (1, 0), (3, 1)), ((1, 1), (2, 2), (3, 0), (4, 0))]:
        nodes = tuple(sorted(nodes))
        signs = [int(grid.signs[grid.index(p)]) for p in nodes]
        a = sum(p in g.FIRST for p in nodes)
        b, c = signs.count(1)-a, signs.count(-1)
        W, K, sc = grid.energy(nodes)
        assert max(W.values()) == g.wedge(a, b, c)
        assert (W, K, sc) == grid.second_opinion(nodes)
    assert min(g.wedge(*t) for t in product(range(5), range(9), range(9)) if sum(t) >= 3) == 120


def test_unseen_size_matches_the_all_sizes_statement():
    grid = g.Grid(14)
    near, far = r.table(g.pairs(grid), 14)
    assert json.loads(json.dumps(near)) == DATA[8]["near"] and far == DATA[8]["far"] == ["1551/20"]
    for path in DATA[8]["paths"]:
        assert max(grid.height((s, tuple(map(tuple, n)))) for s, n in path) == r.PEAK


def test_near_sites_fit_without_wrapping():
    # The proof uses distinct representatives with short separations from side 8 onward.
    near = {tuple(q) for _, q, _ in DATA[8]["near"]}
    assert all(0 <= x <= 3 and -2 <= y <= 4 for x, y in near)
    for L in (8, 10, 12):
        assert DATA[L]["near"] == DATA[8]["near"] and DATA[L]["paths"] == DATA[8]["paths"]
        assert sum(n for *_, n in DATA[L]["near"]) == 60
    sites = {tuple(p) for path in DATA[8]["paths"] for _, n in path for p in n}
    assert sites <= set(g.FIRST+g.SECOND)


def test_rejects_unsupported_moves_and_odd_sizes():
    grid = g.Grid(8)
    assert not grid.legal(((0, 1),), (4, 4)) and not r.supported(grid, ((0, 1),), (4, 4))
    assert grid.legal(((0, 1),), (1, 1)) and r.supported(grid, ((0, 1),), (1, 1))
    # A lone edge cannot be removed. Its only link would vanish.
    assert not grid.legal(((0, 1),), (0, 1))
    with pytest.raises(AssertionError):
        g.Grid(7)
    paths, missing = g.routes(grid, g.FIRST+g.SECOND, r.PEAK-Q(1, 1000))
    assert not paths and missing == 56


def test_distant_pairs_share_one_curvature_sum():
    rows = [r_ for r_ in g.pairs(g.Grid(8)) if r_["distance"] > 2 and r_["gap"] > 3]
    assert rows and {(x["K"], x["C"]) for x in rows} == {(Q(111, 200), 0)}
