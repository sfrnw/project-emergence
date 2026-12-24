"""EXP-008v lemma, obstruction controls and decision boundaries. Written before primary data."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments/EXP-008v"))
import engine as g
import obstruction as o
import run_exp008v as v


def test_fast_correlations_match_enumeration_and_reference():
    w, p = g.complete_start(10, 1, 7)
    w *= 1.1
    i, j = np.triu_indices(10, 1)
    fast = g.correlations(w, g.x.neighbor_table(p), i, j, 50, 40000, 2, 5)
    slow, se = g.x.pair_correlations(w, i, j, g.x.neighbor_table(p), 50, 40000, 2, 5)
    np.testing.assert_allclose(fast, slow, atol=1e-12)
    np.testing.assert_allclose(g.dense_correlations(w, 50, 40000, 2, 5)[i, j], slow, atol=1e-12)
    assert (abs(fast-g.x.enumerate_correlations(w)[i, j])/se).max() < 5


def test_capacity_lemma_and_its_boundary():
    rng = np.random.default_rng(0)
    for slots in (3, 4, 8):
        for _ in range(200):
            d = np.triu(rng.exponential(size=(12, 12))**rng.integers(1, 30), 1)+1e-9
            d = np.triu(d, 1)+np.triu(d, 1).T
            share = d/d.sum(1, keepdims=True)
            at_cap = np.minimum(share, share.T) >= 1/slots
            assert at_cap.sum(1).max() <= slots-1
    # Exactly K candidates can all reach the cap, so the hypothesis of the lemma is needed.
    d = np.ones((5, 5))-np.eye(5)
    assert ((d/d.sum(1, keepdims=True)) >= 1/4).sum(1).max() == 4


def test_index_bounds_explicit_embeddings_and_separates_families():
    t = nx.convert_node_labels_to_integers(nx.cycle_graph(12))
    gap, dist = o.index(t)
    np.testing.assert_allclose([gap, dist], [1-np.cos(np.pi/6), 3.])
    # Coordinates of the cycle in the plane, scaled to be feasible for the square-root metric.
    z = np.exp(2j*np.pi*np.arange(12)/12)
    sq = abs(z[:, None]-z)**2
    d = np.asarray(nx.floyd_warshall_numpy(t))
    off = d > 0
    scale = (d[off]/sq[off]).min()
    assert d.mean()/(scale*sq).mean() >= gap*dist-1e-12
    tori = [o.summary(nx.grid_2d_graph(s, s, periodic=True))["index"] for s in (8, 16)]
    rnd = [np.mean([o.summary(nx.random_regular_graph(4, n, seed=s))["index"] for s in range(3)]) for n in (64, 256)]
    assert tori[1] < .6*tori[0] and rnd[1] > rnd[0]


def test_core_distances_are_ambient():
    c = nx.lollipop_graph(5, 6)
    c.add_edges_from([(0, 20), (20, 21), (21, 22), (22, 1)])
    k = o.core(c)
    full, inner = dict(nx.all_pairs_shortest_path_length(c)), dict(nx.all_pairs_shortest_path_length(k))
    assert len(k) == 8 and all(full[a][b] == inner[a][b] for a in k for b in k)


def table():
    rows = []
    for a, (n, slots, eta, seeds) in v.ARMS.items():
        for s in seeds:
            big = a not in "DE"
            rows.append(dict(arm=a, seed=s, C=.9 if big else .1, R=.9, degree=6., component=int(.9*n) if big else 16,
                             distance_ratio=1.05 if big else None, index=.85 if a == "C" else 1.))
    return pd.DataFrame(rows)


def test_decision_boundaries_and_missing_runs():
    df = table()
    d = v.decide(df)
    assert all(d[h]["passed"] for h in ("H057a", "H057b", "H057c", "H057d"))
    df.loc[(df.arm == "C") & (df.seed == 0), "R"] = .89
    df.loc[df.arm == "C", "index"] = .84
    df.loc[(df.arm == "E") & (df.seed < 2), "component"] = 18
    df.loc[(df.arm == "D") & (df.seed < 2), "component"] = 17
    d = v.decide(df)
    assert not any(d[h]["passed"] for h in ("H057a", "H057b", "H057c", "H057d"))
    with pytest.raises(ValueError):
        v.decide(df.iloc[1:])
