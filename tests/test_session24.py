"""EXP-008m. Endpoint ranking, conditional update, and archived paired decisions."""
import runpy
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

m = runpy.run_path(str(Path(__file__).resolve().parents[1] / "experiments/EXP-008m/run_exp008m.py"))


def test_endpoint_veto_and_priority_ties():
    # Star with seven leaves. Only the center can veto a proposal.
    p = np.zeros((8, 8), int)
    p[0, 1:] = np.arange(1, 8)
    p += p.T
    w = (p > 0).astype(float)
    a = m["select"](w, p, "L")
    assert a.sum() == 12 and not a[0, 1]
    w[0, 1] = w[1, 0] = 2.
    b = m["select"](w, p, "L")
    assert b[0, 1] and not b[0, 2]


def test_unspent_budget_and_cap():
    w, p = m["initialize"](0)
    mi = np.zeros_like(w)
    i, j = np.argwhere(p)[0]
    mi[i, j] = mi[j, i] = 1.
    x = m["update"](w, p, mi, np.zeros_like(w))
    inc = (x - .65*w)/.35
    assert inc[i, j] == pytest.approx(.2125)
    assert inc[i].sum() < .22 and inc.sum(1).max() <= .85+1e-12
    assert not inc[p == 0].any()
    np.testing.assert_array_equal(x, x.T)


def test_paired_decision_requires_all_seeds():
    df = pd.read_csv(m["OUT"] / "decisions.csv")
    assert m["summarize"](df)["joint_counts"] == dict(L=0, M=0, G=0)
    with pytest.raises(ValueError):
        m["summarize"](df.iloc[:-1])


def test_late_intersection_is_distinct_from_final_connectivity():
    import networkx as nx
    for s in range(6):
        with np.load(m["OUT"]/f"L_{s}.npz") as z:
            masks = z["selected"]
            assert nx.is_connected(nx.from_numpy_array(masks[-1]))
            assert np.logical_and.reduce(masks).sum()//2 < 57
            assert masks.sum(axis=2).max() <= 6
