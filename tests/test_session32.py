"""EXP-008u estimator, change classification and decision boundaries. Written before primary data."""
from pathlib import Path
import runpy

import networkx as nx
import numpy as np
import pandas as pd
import pytest

u = runpy.run_path(str(Path(__file__).resolve().parents[1]/"experiments/EXP-008u/run_exp008u.py"))
x = u["x"]


def test_information_endpoints_and_small_correlation():
    np.testing.assert_allclose(x.information(np.array([0., .5])), [0, 1-(-.75*np.log2(.75)-.25*np.log2(.25))])
    np.testing.assert_allclose(x.information(np.array([1e-3])), 1e-6/(2*np.log(2)), rtol=1e-5)
    with pytest.raises(ValueError):
        x.information(np.array([1.]))


def test_conditional_estimator_uses_the_archived_sampler_stream():
    m = u["rule"]()
    w, p = m["initialize"](0)
    i, j = np.nonzero(np.triu(p, 1))
    c, _ = x.pair_correlations(w, i, j, x.neighbor_table(p), 50, 40, 2, 99)
    s = m["base"]["_weighted_glauber_numba"](w, 50, 40, 2, 99).astype(float)*2-1
    h = s @ w
    a, b = np.tanh(h[:, i]-w[i, j]*s[:, j]), np.tanh(h[:, j]-w[i, j]*s[:, i])
    t = np.tanh(w[i, j])
    np.testing.assert_allclose(c, ((t+a*b)/(1+t*a*b)).mean(0), atol=1e-13)


def test_disconnected_pair_is_exact_in_one_sample():
    w = np.array([[0, .3], [.3, 0]])
    c, se = x.pair_correlations(w, np.array([0]), np.array([1]), np.array([[1], [0]]), 1, 1, 1, 4)
    np.testing.assert_allclose(c, np.tanh(.3))
    assert se[0] < 1e-7


def fake(changed_weight):
    edges = np.array(list(nx.cycle_graph(64).edges)).T
    w = np.full((121, 64), .2)
    w[:, 0] = changed_weight
    a = np.ones((121, 64), bool)
    a[1::2, 0] = False
    return dict(edges=edges, W=w, selected=a)


def test_change_attribution_and_component():
    weak, strong = u["measure"](fake(.0099)), u["measure"](fake(.05))
    assert weak["changes"] == strong["changes"] == 40
    assert weak["faint_share"] == 1 and strong["faint_share"] == 0
    assert weak["component"] == 64 and weak["strong"] == 63
    rising = fake(.0099)
    rising["W"][100:, 0] = .02
    assert u["measure"](rising)["faint_changes"] == 19


def test_decision_boundary_and_missing_runs():
    row = dict(strong_retained=.9, selected_retained=.3, strong=40, component=16, selected_component=64,
               selected=160, changes=10, faint_changes=10, faint_share=.95, faint_selected=100)
    df = pd.DataFrame([dict(arm=a, seed=s, **row) for a in u["ARMS"] for s in u["SEEDS"]])
    df.loc[(df.arm == "E") & (df.seed == 6), "component"] = 17
    d = u["decide"](df)
    assert d["H056a"]["passed"] and d["H056b"]["passed"] and d["H056c"]["passed"]
    df.loc[(df.arm == "E") & (df.seed == 7), "component"] = 17
    df.loc[(df.arm == "L") & (df.seed < 8), "changes"] = 0
    d = u["decide"](df)
    assert d["H056a"]["passed"] and not d["H056b"]["passed"] and not d["H056c"]["passed"]
    with pytest.raises(ValueError):
        u["decide"](df.iloc[1:])
