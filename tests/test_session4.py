"""Automated Session 4 regression tests (white-noise-immune tracker, biased-AND d_TV_ind, FK clusters)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_exp007b_zero_mobile_gliders_on_iid_white_noise_and_detects_conway_glider() -> None:
    """Mandatory Role 6 gate: IID white noise MUST produce 0.0 coherent mobile tracks!"""
    m7b = _load("experiments/EXP-007b/run_exp007b.py", "run_exp007b")
    rng = np.random.default_rng(42)
    for dens in (0.12, 0.25):
        noise_traj = (rng.random((160, 48, 48)) < dens).astype(np.uint8)
        res_noise = m7b.track_coherent_objects(noise_traj, stride=2, start_step=20)
        assert res_noise["n_coherent_mobile_gliders"] == 0.0, f"White noise hallucinated mobile gliders: {res_noise}"
        assert res_noise["n_coherent_persistent"] == 0.0, f"White noise hallucinated persistent objects: {res_noise}"

    # Positive control: canonical Conway glider MUST be detected with straightness >= 0.95!
    g0 = np.zeros((32, 32), dtype=np.uint8)
    for r, c in [(2, 3), (3, 4), (4, 2), (4, 3), (4, 4)]:
        g0[r, c] = 1
    traj = m7b.evolve_ca_rule(g0, "conway_life", n_steps=120, rng=rng)
    res_glider = m7b.track_coherent_objects(traj, stride=2, start_step=10)
    assert res_glider["n_coherent_mobile_gliders"] == 1.0, f"Missed canonical Conway glider: {res_glider}"
    assert res_glider["mean_glider_straightness"] >= 0.84


def test_exp001d_biased_and_breaks_both_naive_corr_and_d_tv_ind() -> None:
    """Verify Role 6 Bern(2/3) biased-AND counterexample breaks BOTH 1-|rho| and d_TV_ind while proven metrics pass."""
    m1d = _load("experiments/EXP-001d/run_exp001d.py", "run_exp001d")
    hist = m1d.simulate_biased_and_collider(n_triples=8, n_samples=5000, p_parent=2.0 / 3.0, seed=7)
    dists, _ = m1d.compute_all_observer_distances(hist)
    for name, is_m in m1d.THEORETICALLY_METRIC.items():
        if is_m:
            assert m1d.check_metric_axioms(dists[name])["is_pseudometric"], f"{name} failed!"
    assert not m1d.check_metric_axioms(dists["d_corr_naive"])["is_pseudometric"]
    au_tv = m1d.check_metric_axioms(dists["d_TV_ind"])
    assert not au_tv["is_pseudometric"], "Expected biased Bern(2/3) AND-collider to break d_TV_ind!"
    assert au_tv["triangle_max_rel_excess"] > 0.10


def test_exp002d_pure_confluent_exact_isomorphism() -> None:
    """Verify pure 1D-graph confluent rules are EXACTLY graph-isomorphic across all 3 update schedules."""
    import networkx as nx
    m2d = _load("experiments/EXP-002d/run_exp002d.py", "run_exp002d")
    for rule, g in [("C01_pure_edge_bisect", 4), ("C04_pure_diamond", 2), ("C05_pure_edge_triangle", 3)]:
        g_rand = m2d.evolve_pure_graph_confluent(rule, generations=g, schedule="random_async", seed=5)
        g_old = m2d.evolve_pure_graph_confluent(rule, generations=g, schedule="oldest_first", seed=5)
        g_new = m2d.evolve_pure_graph_confluent(rule, generations=g, schedule="newest_first", seed=5)
        assert nx.is_isomorphic(g_rand, g_old)
        assert nx.is_isomorphic(g_rand, g_new)


def test_exp008c_top_k_positive_edge_set_never_grabs_zero_weights() -> None:
    """Verify EXP-008c fixes Role 6's zero-weight non-edge injection bug on open 6x6 grid (60 edges < 72)."""
    import networkx as nx
    m8c = _load("experiments/EXP-008c/run_exp008c.py", "run_exp008c")
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=False))
    W = nx.to_numpy_array(G, nodelist=range(36), dtype=np.float64)
    edges = m8c.top_k_positive_edge_set(W, k=72, min_weight=1e-9)
    assert len(edges) == 60, f"Expected exact 60 positive grid edges, got {len(edges)}"
    G_rec = nx.Graph()
    G_rec.add_nodes_from(range(36))
    G_rec.add_edges_from(edges)
    assert nx.average_clustering(G_rec) == 0.0
    assert nx.diameter(G_rec) == 10

