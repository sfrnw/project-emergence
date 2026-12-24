"""EXP-011 curvature, constraints, ground states and decision boundaries. Written before primary data."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments/EXP-011"))
import curvature_gas as c
import run_exp011 as r


def test_predicted_actions_and_curvature_by_transport():
    for g, want in ((c.tile(), -1), (c.necklace(3), -2), (c.ladder(5, True), 0), (c.ladder(6, False), 0),
                    (r.tile_network(6, 1), 0)):
        nb = c.table(g)
        assert set(dict(g.degree()).values()) == {3} and c.valid(nb)
        np.testing.assert_allclose(c.total_energy(nb), want, atol=1e-12)
        exact = -sum(r.exact_curvature(g, u, v) for u, v in g.edges)
        np.testing.assert_allclose(exact, want, atol=1e-9)
    assert nx.is_connected(c.necklace(3)) and nx.is_connected(r.tile_network(6, 1))


def test_forbidden_cycles_are_detected():
    assert not c.valid(c.table(nx.complete_graph(4)))
    assert not c.valid(c.table(nx.convert_node_labels_to_integers(nx.petersen_graph())))
    assert not c.valid(c.table(nx.circular_ladder_graph(3)))
    assert c.valid(c.table(nx.heawood_graph()))


def test_ladder_parity_and_equal_symmetry():
    for n in range(5, 9):
        assert nx.is_bipartite(c.ladder(n, False)) == (n % 2 == 0)
        assert nx.is_bipartite(c.ladder(n, True)) == (n % 2 == 1)
        for twisted in (False, True):
            g = c.ladder(n, twisted)
            assert sum(1 for _ in nx.isomorphism.GraphMatcher(g, g).isomorphisms_iter()) == 4*n


@pytest.mark.parametrize("arm", list(r.ARMS))
def test_moves_keep_every_constraint(arm):
    bip, tri, conn = r.ARMS[arm]
    nb, side = c.start(24, 3, 5, bip, tri, conn)
    for beta in (.1, 3.):
        trace = c.anneal(nb, np.array([beta]), 30, 9, side, tri, conn)
        g = c.graph(nb)
        assert trace[0, 1] > 0 and c.valid(nb) and set(dict(g.degree()).values()) == {3}
        assert not conn or nx.is_connected(g)
        assert tri or not any(nx.triangles(g).values())
        assert not bip or all(side[u] != side[v] for u, v in g.edges)
        assert c.total_energy(nb) >= -24/10-1e-9


def table():
    rows = []
    for arm, n in r.PRIMARY:
        for i in range(20):
            row = dict(arm=arm, n=n, seed=1000+i, action=0., components=1, ladders_only=arm in ("G", "B", "B0"), types="")
            if arm in ("U", "Uc"):
                row["action"] = ({"U": -6., "Uc": -4.}[arm] if i < 10 else -1.) if i < 18 else 0.
            if arm == "B":
                row["types"] = "1xP20" if n == 40 else "1xM21"
            if arm == "G":
                row["types"] = f"1x{'P' if i < 4 else 'M'}{n//2}"
            if arm == "B0":
                row["components"] = 2 if i < 5 else 1
            rows.append(row)
    return pd.DataFrame(rows)


def test_decision_boundaries():
    df = table()
    assert all(v["passed"] for v in r.decide(df).values())
    df.loc[(df.arm == "U") & (df.seed == 1000), "action"] = -6.1
    df.loc[(df.arm == "B") & (df.n == 42) & (df.seed == 1000), "types"] = "1xP21"
    df.loc[(df.arm == "G") & (df.n == 40) & (df.seed == 1000), "types"] = "1xM20"
    df.loc[(df.arm == "B0") & (df.seed == 1000), "components"] = 1
    assert not any(v["passed"] for v in r.decide(df).values())
    with pytest.raises(ValueError):
        r.decide(df.iloc[1:])
