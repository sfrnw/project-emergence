"""Regression checks for the compatibility filter and positive controls."""
import json
from itertools import combinations
from pathlib import Path
import runpy

import networkx as nx


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/astra/valence/squares"
FIRST = runpy.run_path(str(BASE / "screen.py"))
SECOND = runpy.run_path(str(BASE / "verify.py"))


def test_candidate_sets_and_joint_counts():
    SECOND["check"]()
    saved = json.loads((BASE / "checked.json").read_text())
    assert (saved["total"], saved["first_filter"]) == (816, 168)
    assert [(row["units"], row["count"]) for row in saved["groups"]] == [
        (486, 6), (631, 144), (714, 18)]


def test_actual_grid_and_cube_links():
    # An 8 by 8 periodic grid has a four-cycle at each center.
    # A cube has a triangle. Exercise both solvers on every vertex.
    for graph in (nx.grid_2d_graph(8, 8, periodic=True), nx.cubical_graph()):
        for center in graph:
            ns = list(graph[center])
            n = len(ns)
            fixed = tuple((i, j) for i, j in combinations(range(n), 2)
                          if (set(graph[ns[i]]) & set(graph[ns[j]]))-{center})
            assert len(fixed) == n
            targets = (2,)*n
            assert targets in FIRST["root"](n, fixed)
            assert targets in FIRST["possible"](n, n, fixed, 2, 2)
            assert (2, 2) in FIRST["possible"](n, 2, tuple(p for p in fixed if p[1] < 2), 2, 2)
            assert SECOND["incidence"](n, fixed, (), ((2,),)*n)
            assert SECOND["incidence"](n, (), (), ((2,),)*n)
            assert not SECOND["incidence"](n, (), (), ((1,),)+((2,),)*(n-1))


def test_exterior_discounts_and_parity_chart():
    for d, e, optimum, gap in [(3, 4, 2, 300), (3, 5, 2, 960), (4, 4, 2, 900), (4, 5, 3, 288)]:
        costs = [SECOND["FLOW"](d, e, tuple((i, i) for i in range(t)), ()) for t in range(d)]
        assert costs.index(min(costs)) == optimum
        assert sorted(costs)[1]-min(costs) == gap
    page = (ROOT / "docs/notebook/090.html").read_text(encoding="utf-8")
    assert page.count("<b>2</b>") == 2 and page.count("<b>3</b>") == 3
    assert "13" in page and "72.5" in page
