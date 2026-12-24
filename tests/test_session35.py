"""EXP-012 zero-action surfaces, decision boundaries and slopes. Written before primary data."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments/EXP-012"))
import run_exp012 as r

c = r.c


def test_flat_surfaces_and_cube_cost_nothing():
    for row in r.controls():
        assert row["action"] == pytest.approx(0) and row["exactly_two"] == 1
    cube = nx.convert_node_labels_to_integers(nx.hypercube_graph(4))
    assert set(r.edge_squares(cube)) == {3} and c.total_energy(c.table(cube)) == pytest.approx(0)
    assert not nx.is_isomorphic(r.klein(8, 8), nx.convert_node_labels_to_integers(nx.grid_2d_graph(8, 8, periodic=True)))


def test_damage_costs_action():
    g = nx.convert_node_labels_to_integers(nx.grid_2d_graph(8, 8, periodic=True))
    g.remove_edges_from([(0, 1), (27, 28)])
    g.add_edges_from([(0, 27), (1, 28)])
    m = r.measure(g)
    assert m["action"] > 1 and m["fewer"] > 0


def table(power, level=.6):
    rows = []
    for arm in "TR":
        for n in r.SIZES:
            for s in r.SEEDS:
                base = n**.25
                rows.append(dict(arm=arm, n=n, seed=s, distance=base if arm == "R" else base*r.FLOOR.get(n, 1.)*(n/36)**(power-.25),
                                 exactly_two=level, index=1. if arm == "R" else .6 if n == 196 else 1.))
    return pd.DataFrame(rows)


def test_decisions_and_missing_runs():
    d = r.decide(table(.45), 200)
    assert all(d[h]["passed"] for h in ("H059a", "H059b", "H059c", "H059d"))
    np.testing.assert_allclose(d["H059b"]["slopes"]["R"]["value"], .25)
    np.testing.assert_allclose(d["H059b"]["slopes"]["R"]["ci"], [.25, .25])
    bad = table(.45)
    bad.loc[(bad.arm == "T") & (bad.n == 100) & (bad.seed < 2002), ["distance", "exactly_two"]] = [1., .59]
    bad.loc[(bad.arm == "T") & (bad.n == 196), "index"] = .61
    d = r.decide(bad, 200)
    assert not d["H059a"]["passed"] and not d["H059c"]["passed"] and not d["H059d"]["passed"]
    assert not r.decide(table(.9), 200)["H059b"]["passed"]
    with pytest.raises(ValueError):
        r.decide(bad.iloc[1:], 10)
