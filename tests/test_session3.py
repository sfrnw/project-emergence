"""Automated unit & analytical verification tests for Session 3 (EXP-001c, EXP-002c, EXP-007, EXP-008b)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_exp001c_precision_stitching_recovers_2d_lattice_cleanly() -> None:
    m1c = _load("experiments/EXP-001c/run_exp001c.py", "run_exp001c")
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=False))
    hist = m1c.simulate_wolff_ising(G, beta=0.35, n_burn=200, n_samples=1500, clusters_per_sample=3, seed=7)
    D_cmi, G_hat, _ = m1c.cmi_stitched_geodesic(hist, seed=7, ridge=0.05)
    D_geo = m1c.shortest_path_matrix(G)
    iu = np.triu_indices(36, k=1)
    sp = float(m1c.spearmanr(D_cmi[iu], D_geo[iu]).statistic)
    assert sp > 0.90, f"Expected precision-matrix geodesic stitching > 0.90 on 6x6 lattice, got {sp}"
    assert G_hat.number_of_edges() < 2.5 * G.number_of_edges()


def test_exp002c_confluent_rules_are_schedule_invariant_isomorphic() -> None:
    m2c = _load("experiments/EXP-002c/run_exp002c.py", "run_exp002c")
    for rule in ["C01_confluent_edge_bisect", "C02_confluent_quad_refine", "C03_confluent_tri_loop", "C04_confluent_diamond_sync"]:
        g_rand = m2c.evolve_confluent_rule(rule, generations=2, schedule="random_async", seed=1)
        g_old = m2c.evolve_confluent_rule(rule, generations=2, schedule="oldest_first", seed=1)
        g_new = m2c.evolve_confluent_rule(rule, generations=2, schedule="newest_first", seed=1)
        assert g_rand.number_of_nodes() == g_old.number_of_nodes() == g_new.number_of_nodes()
        assert g_rand.number_of_edges() == g_old.number_of_edges() == g_new.number_of_edges()
        assert sorted(d for _, d in g_rand.degree()) == sorted(d for _, d in g_old.degree()) == sorted(d for _, d in g_new.degree())


def test_exp007_glider_tracker_detects_conway_glider_mobility() -> None:
    m7 = _load("experiments/EXP-007/run_exp007.py", "run_exp007")
    g0 = np.zeros((32, 32), dtype=np.uint8)
    # Place canonical Conway glider
    for r, c in [(2, 3), (3, 4), (4, 2), (4, 3), (4, 4)]:
        g0[r, c] = 1
    rng = np.random.default_rng(0)
    traj = m7.evolve_ca_rule(g0, "conway_life", n_steps=100, rng=rng)
    res = m7.track_persistent_objects(traj, stride=2, max_jump=3.5)
    assert res["n_mobile_persistent"] >= 1.0, f"Expected tracker to detect canonical Conway glider: {res}"
    assert res["max_displacement_persistent"] > 10.0
