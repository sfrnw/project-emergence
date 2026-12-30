"""Exact controls for the motion and the gates, written before any fresh surface was grown."""
from itertools import product
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments/EXP-071"))
import run_exp071 as e


def torus(a, b):
    return nx.to_numpy_array(nx.convert_node_labels_to_integers(nx.grid_2d_graph(a, b, periodic=True)), dtype=int)


def test_meeting_rules():
    for rule in e.RULES:
        table = e.meeting(rule)
        assert all(bin(s).count("1") == bin(t).count("1") for s, t in enumerate(table))
    main, line, free = map(e.meeting, ("main", "line", "free"))
    assert main[0b0011] == line[0b0011] == 0b1100 and free[0b0011] == 0b0011
    assert main[0b0101] == 0b0101 and line[0b0101] == free[0b0101] == 0b1010
    assert [main[s] for s in (0, 1, 7, 15)] == [free[s] for s in (0, 1, 7, 15)]


def test_straight_partners_and_a_single_particle():
    A = torus(6, 8)
    move = e.Motion(A)
    x = np.zeros((1, 4*48), int)
    x[0, 0] = 1
    seen = []
    for t in range(24):
        seen.append(int(np.flatnonzero(x[0])[0]))
        x = move.tick(x, e.meeting("main"))
    # A lone particle circles a straight closed route of length six or eight.
    period = seen[1:].index(seen[0])+1
    assert period in (6, 8) and len(set(seen[:period])) == period


def test_exact_inverse_cone_and_classes():
    row, curves = e.study(torus(6, 8), np.random.default_rng(4))
    for rule in e.RULES:
        assert all(row[rule][k] == 0 for k in ("rewind", "number", "cone", "classes"))
    assert row["relabel"] == 0 and row["free"]["changed_one"] == pytest.approx(1/192)
    assert row["free"]["peak"] > .8 and len(curves["main"]) == e.TICKS+1


def test_a_corrupt_law_is_noticed():
    move = e.Motion(torus(6, 6))
    x = (np.random.default_rng(1).random((4, 144)) < .5).astype(int)
    y = move.tick(x, e.meeting("main"))
    assert (move.back(y, e.meeting("main")) == x).all()
    assert (move.back(y, e.meeting("line")) != x).any()


def test_graphs_without_unique_partners_are_refused():
    with pytest.raises(ValueError, match="straight partner"):
        e.Motion(torus(4, 9))
    with pytest.raises(ValueError, match="degree"):
        e.Motion(nx.to_numpy_array(nx.cycle_graph(8)))


def test_gates_need_every_size():
    good = dict(main=dict(peak=.2, drift=.1, one=.5, two=.0, rewind=0, number=0, cone=0, classes=0),
                line=dict(peak=.3, drift=.1, one=.7, two=.5, rewind=0, number=0, cone=0, classes=0),
                free=dict(peak=.9, drift=.9, one=.99, two=.98, rewind=0, number=0, cone=0, classes=0),
                inverse=dict(peak=.21, drift=.1), relabel=0)
    rows = [dict(n=n, seed=j, **good) for n in e.SIZES for j in range(10)]
    assert all(e.summarize(rows)[h] for h in ("H111a", "H111b", "H111c"))
    assert e.summarize(rows[:24])["H111c"] is None
    for path, value, gate in ((("main", "one"), .9, "H111c"), (("free", "peak"), .5, "H111b"), (("main", "cone"), 1, "H111a")):
        bad = [dict(r) for r in rows]
        for r in bad:
            if r["n"] == 64:
                r[path[0]] = dict(r[path[0]], **{path[1]: value})
        report = e.summarize(bad)
        assert report[gate] is False and sum(report[h] is False for h in ("H111a", "H111b", "H111c")) == 1
