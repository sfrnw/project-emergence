"""Session 8 verification tests: EXP-008g equivariance & Astra scientific null checks, EXP-007f prospective taxonomy."""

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


def test_fiedler_and_reff_strict_permutation_equivariance() -> None:
    """Verify coordinate-free basis-independent permutation equivariance P F(W) P^T = F(P W P^T), including degenerate spectrum."""
    m8g = _load("exp008g_mod", "experiments/EXP-008g/run_exp008g.py")
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(4, 4, periodic=True))
    W = nx.to_numpy_array(G, dtype=np.float64) * 0.25

    rng = np.random.default_rng(123)
    perm = rng.permutation(16)
    W_perm = W[np.ix_(perm, perm)]

    F, lam2 = m8g.fiedler_gradient_matrix(W)
    F_perm, lam2_perm = m8g.fiedler_gradient_matrix(W_perm)
    assert abs(lam2 - lam2_perm) < 1e-10
    assert np.allclose(F[np.ix_(perm, perm)], F_perm, atol=1e-9)

    R, lam2_r = m8g.effective_resistance_matrix(W)
    R_perm, lam2_rp = m8g.effective_resistance_matrix(W_perm)
    assert abs(lam2_r - lam2_rp) < 1e-10
    assert np.allclose(R[np.ix_(perm, perm)], R_perm, atol=1e-9)


def test_isolated_exact_k5_vs_overlapping_k5_distinction() -> None:
    """Astra Week 1 regression test: isolated exact K5 components must NOT count overlapping/bridged cliques."""
    m8g = _load("exp008g_mod", "experiments/EXP-008g/run_exp008g.py")
    # Build 1 isolated K5 (nodes 0..4) + 2 K5 cliques sharing a vertex (nodes 5..9 and 9..13)
    G = nx.Graph()
    G.add_nodes_from(range(14))
    for u in range(5):
        for v in range(u + 1, 5):
            G.add_edge(u, v)
    for clique in (range(5, 10), range(9, 14)):
        for u in clique:
            for v in clique:
                if u < v:
                    G.add_edge(u, v)
    W = nx.to_numpy_array(G, dtype=np.float64) * 0.20
    snap = m8g.evaluate_graph_snapshot(W, capacity=0.80)
    assert snap["n_isolated_exact_k5"] == 1.0, "Only nodes 0..4 form an isolated exact K5 component!"
    assert snap["n_overlapping_k5_cliques"] == 3.0, "All three maximal K5 cliques should be counted separately."


def test_mst_stitching_forces_n_minus_1_edges_on_independent_null() -> None:
    """Astra Week 1 decisive null test: verify EXP-001d MST stitching forces N-1 edges on edgeless independent bits (proving it is NOT FWER-controlled)."""
    m1d = _load("exp001d_mod", "experiments/EXP-001d/run_exp001d.py")
    rng = np.random.default_rng(2026)
    n = 36
    indep_hist = (rng.random((1500, n)) < 0.5).astype(np.uint8)
    _, G_rec, _ = m1d.fwer_precision_stitch(indep_hist, seed=7)
    assert G_rec.number_of_edges() >= n - 1, "MST forces at least N-1 spurious edges on edgeless global null!"


def test_canonical_blinker_vs_frozen_block_classification() -> None:
    """Verify EXP-007f disjoint taxonomy classifies Conway blinker as active_oscillator and Conway block as frozen_static."""
    m7f = _load("exp007f_mod", "experiments/EXP-007f/run_exp007f.py")
    b_mask, s_mask = m7f.make_rule_spec("conway_life", np.random.default_rng(0))

    g0 = np.zeros((32, 32), dtype=np.uint8)
    g0[8, 8:11] = 1
    g0[22:24, 22:24] = 1
    g0[2, 19] = 1
    g0[3, 20] = 1
    g0[4, 18:21] = 1

    traj = m7f.evolve_with_spec(g0, "conway_life", n_steps=100, b_mask=b_mask, s_mask=s_mask, start_step=0)
    res = m7f.track_disjoint_dual_phase(traj, start_step=20)
    assert res["n_gliders"] == 1.0
    assert res["n_active_oscillators"] == 1.0
    assert res["n_frozen_static"] == 1.0
    assert res["n_active_coherent"] == 2.0


def test_disjoint_track_lists_never_duplicate() -> None:
    """Ensure prospective glider_tracks and active_osc_tracks returned by track_disjoint_dual_phase are strictly disjoint."""
    m7f = _load("exp007f_mod", "experiments/EXP-007f/run_exp007f.py")
    b_mask, s_mask = m7f.make_rule_spec("conway_life", np.random.default_rng(0))
    rng = np.random.default_rng(7)
    g0 = (rng.random((48, 48)) < 0.15).astype(np.uint8)
    traj = m7f.evolve_with_spec(g0, "conway_life", n_steps=140, b_mask=b_mask, s_mask=s_mask, start_step=0)
    res = m7f.track_disjoint_dual_phase(traj, start_step=40)
    gl_ids = {(t["start_frame"], round(t["sample_y"], 3), round(t["sample_x"], 3)) for t in res["glider_tracks"]}
    osc_ids = {(t["start_frame"], round(t["sample_y"], 3), round(t["sample_x"], 3)) for t in res["active_osc_tracks"]}
    assert len(gl_ids & osc_ids) == 0


def test_spectral_priors_on_disconnected_and_empty_graphs():
    m = _load("spectral", "experiments/EXP-008g/run_exp008g.py")
    for g in (nx.empty_graph(10), nx.disjoint_union(nx.complete_graph(5), nx.complete_graph(5))):
        w = nx.to_numpy_array(g)
        perm = np.random.default_rng(42).permutation(10)
        for fn in (m.fiedler_gradient_matrix, m.effective_resistance_matrix):
            assert np.allclose(fn(w)[0][np.ix_(perm, perm)], fn(w[np.ix_(perm, perm)])[0], atol=1e-8)


def test_registered_census_requires_28_elapsed_steps():
    m = _load("objects", "experiments/EXP-007f/run_exp007f.py")
    traj = np.zeros((29, 16, 16), dtype=np.uint8)
    traj[:, 3:5, 3:5] = 1
    assert m.track_disjoint_dual_phase(traj[:25], 0)["n_frozen_static"] == 1
    assert m.track_disjoint_dual_phase(traj[:25], 0, registered=True)["n_frozen_static"] == 0
    assert m.track_disjoint_dual_phase(traj, 0, registered=True)["n_frozen_static"] == 1


def test_combinatorial_gap_and_isolated_components():
    m = _load("spectral", "experiments/EXP-008g/run_exp008g.py")
    graph = nx.grid_2d_graph(6, 6, periodic=True)
    stats = m.evaluate_graph_snapshot(nx.to_numpy_array(graph) * .85 / 4)
    assert np.isclose(stats["weighted_spectral_gap"], .85 / 4)
    assert np.isclose(stats["normalized_gap"], .25)
    assert stats["n_isolated_exact_k5"] == 0


def test_primary_gates_do_not_use_stress_test():
    from emergence.session8_gates import spectral_gates
    import pandas as pd
    import pytest
    trials = pd.read_csv(ROOT / "results/EXP-008g/exp008g_trials.csv")
    primary = trials[trials.N != 144]
    gates = spectral_gates(primary)
    assert gates == spectral_gates(trials)
    assert np.isclose(gates["diameter_slopes"]["fixed_2d_torus_ref"], 0.5)
    assert not gates["passes"]
    with pytest.raises(ValueError):
        spectral_gates(primary.iloc[1:])


def test_registered_replay_retains_noise_counterexample():
    from emergence.session8_gates import evaluate
    replay = evaluate()["H032"]["replay28"]
    assert replay["noise_candidates"] == 1
    assert replay["random_bs_pass"] and not replay["contrasts_pass"]
