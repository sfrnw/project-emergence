"""Session 12 verification tests: EXP-008j seed disjointness, tie-excluding extraction, null intersection, and denominator preservation."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_exp008j_seed_schedule_disjoint_from_exp008i() -> None:
    m = _load("exp008j_mod", "experiments/EXP-008j/run_exp008j.py")
    count = m.validate_seeds()
    assert count == 3 * 6 * (122 + 2 + 100 + 25)


def test_exp008j_null_intersection_scales_with_p5() -> None:
    """Verify probability-matched 5-way ER snapshot intersection collapses near 0 for sparse graphs (p^5 * C(N,2))."""
    m = _load("exp008j_mod", "experiments/EXP-008j/run_exp008j.py")
    n = 64
    graphs = [nx.random_regular_graph(6, n, seed=100 + k) for k in range(5)]
    res = m.eval_null_intersections(graphs, n=n, seed=0)
    # p = 192 / 2016 = 0.0952 -> p^5 * 2016 = 0.0158 edges expected!
    assert res["null_er_cap_edges_mean"] < 0.5
    assert res["null_rewire_cap_edges_mean"] < 0.5


def test_exp008j_subset_prediction_preserves_full_denominator() -> None:
    """Verify empty edge subsets return exact 0.0 CE gain (zero silent vertex dropping) and NaN MI."""
    m = _load("exp008j_mod", "experiments/EXP-008j/run_exp008j.py")
    n = 16
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(4, 4, periodic=True))
    W = nx.to_numpy_array(G, dtype=np.float64) * (0.85 / 4.0)
    e120 = m.canonical_edges(G)
    res = m.eval_subset_prediction(W, set(), e120, e120, n=n, seed=0)
    assert res["n_nodes_with_pers_edge"] == 0.0
    assert res["ce_gain_pers"] == 0.0
    assert np.isnan(res["mi_pers"])
    assert res["n_nodes_with_trans_edge"] == float(n)
    assert res["ce_gain_trans"] > 0.0
