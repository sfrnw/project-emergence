"""Regression tests for fixed-budget extraction and paired decisions."""

import importlib.util
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pytest


@pytest.fixture(scope="module")
def analysis():
    directory = Path(__file__).resolve().parents[1] / "experiments/EXP-008i"
    sys.path.insert(0, str(directory))
    previous = sys.modules.pop("simulate", None)
    try:
        spec = importlib.util.spec_from_file_location("edge_budget", directory / "analyze.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        yield mod
    finally:
        sys.path.remove(str(directory))
        sys.modules.pop("simulate", None)
        if previous is not None:
            sys.modules["simulate"] = previous


def test_stream_separation(analysis):
    assert sys.modules["simulate"].validate_seeds() == 18 * 133


def test_crossing_group_excluded_and_exact_fit_included(analysis):
    n = 8
    u, v = np.triu_indices(n, 1)
    for count, expected in [(23, 23), (24, 24), (25, 0)]:
        w = np.zeros((n, n))
        w[u, v] = 1
        w[u[:count], v[:count]] = 2
        g, mass = analysis.extract(w + w.T)
        assert len(g.edges) == expected
        assert np.isclose(mass, 2 * expected / (len(u) + count))


def test_permutations_preserve_ranked_edges(analysis):
    rng = np.random.default_rng(42)
    a = rng.integers(1, 21, size=(24, 24))
    w = np.triu(a, 1) + np.triu(a, 1).T
    perm = rng.permutation(24)
    g, m = analysis.extract(w)
    gp, mp = analysis.extract(w[np.ix_(perm, perm)])
    assert np.array_equal(nx.to_numpy_array(g)[np.ix_(perm, perm)], nx.to_numpy_array(gp))
    assert m == mp


def test_null_preserves_each_degree(analysis):
    g = nx.barabasi_albert_graph(36, 3, seed=13)
    h = analysis.rewired(g, 14)
    assert dict(h.degree) == dict(g.degree)
    assert set(h.edges) != set(g.edges)
    assert nx.number_of_selfloops(h) == 0


def test_aligned_late_endpoints(analysis):
    x = dict(lcc=.98, row_error=.0085, mass=.90, jaccard=.50)
    assert analysis.score([x, x], .015)["strong"]
    assert not analysis.score([dict(x, lcc=.97), x], .015)["coverage"]
    assert not analysis.score([dict(x, mass=.89), x], .015)["strong"]
    assert not analysis.score([x, dict(x, jaccard=.49)], .015)["strong"]
    assert not analysis.score([x, x], .014)["strong"]
