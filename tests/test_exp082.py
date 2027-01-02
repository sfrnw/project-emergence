"""Pre-data unit tests for EXP-082 (Unselected Multi-Size SCALE N=64, 100, 144, 256).

Uses ONLY synthetic/disjoint seed stream [820829, 77] — NEVER evaluates any primary
EXP-082 evaluation seed from [82082, 431].
"""
from __future__ import annotations

import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "experiments" / "EXP-082"), str(ROOT / "experiments" / "EXP-073"), str(ROOT / "experiments" / "EXP-048"), str(ROOT / "src")]

import run_exp082 as exp82
import run_exp048 as law
import run_exp073 as r73


def test_01_seed_stream_disjoint_and_plan_exact() -> None:
    assert exp82.SEED_STREAM == (82082, 431)
    assert exp82.SEED_STREAM != (820820, 101)
    assert exp82.SEED_STREAM != (820829, 77)
    assert exp82.SIZES == (64, 100, 144, 256)
    assert sum(exp82.COUNTS.values()) == 60
    assert abs(sum(f for _, f in exp82.RAMP_FRACS) - 1.0) < 1e-12


def test_02_shortcut_torus_builder_preserves_4reg_connected_and_hits_target() -> None:
    rng = np.random.default_rng(np.random.SeedSequence([820829, 77, 1]))
    target = 0.20
    A = exp82.make_shortcut_torus(64, target, rng)
    G = nx.from_numpy_array(A)
    assert G.number_of_nodes() == 64
    assert nx.is_connected(G)
    assert all(d == 4 for _, d in G.degree())
    m = exp82._graph_metrics(A)
    assert abs(m["bent_frac"] - target) < 0.08, m["bent_frac"]
    # Zero target returns exact flat torus
    A0 = exp82.make_shortcut_torus(64, 0.0, rng)
    assert exp82._graph_metrics(A0)["flat_frac"] == 1.0


def test_03_shuffled_twin_preserves_exact_degree_sequence_and_connectivity() -> None:
    rng = np.random.default_rng(np.random.SeedSequence([820829, 77, 2]))
    A = law.make_initial_connected_er(64, rng)
    T = exp82.make_shuffled_twin(A, rng)
    assert np.array_equal(np.sum(A, axis=1), np.sum(T, axis=1))
    assert nx.is_connected(nx.from_numpy_array(T))
    assert not np.array_equal(A, T)


def test_04_canonical_lattice_distance_slopes_match_theory() -> None:
    ft_means = {n: exp82._graph_metrics(r73.torus(*sp))["mean_dist"] for n, sp in exp82.TORUS_SHAPES.items()}
    ft_slope = exp82.ols_distance_slope(ft_means, exp82.SIZES)
    assert 0.485 < ft_slope < 0.505, ft_slope

    d3_means = {n: exp82._graph_metrics(r73.diamond(*sp))["mean_dist"] for n, sp in exp82.DIAMOND_3D_SHAPES.items()}
    d3_slope = exp82.ols_distance_slope(d3_means, (64, 144, 256))
    assert 0.34 < d3_slope < 0.36, d3_slope


def test_05_bootstrap_distance_slope_and_paired_delta_exact() -> None:
    # Exact power law d = 0.5 * N^0.50 vs d = 0.8 * N^0.33
    long_by = {n: np.full(12, 0.5 * (n ** 0.50)) for n in exp82.SIZES}
    short_by = {n: np.full(12, 0.8 * (n ** 0.33)) for n in exp82.SIZES}
    res_l = exp82.bootstrap_distance_slopes(long_by, 123, n_boot=500)
    assert abs(res_l["ols"]["point"] - 0.50) < 1e-10
    assert abs(res_l["s_144_256"]["point"] - 0.50) < 1e-10
    delta = exp82.bootstrap_paired_slope_delta(long_by, short_by, 124, n_boot=500)
    assert abs(delta["point"] - 0.17) < 1e-10
    assert delta["ci95"][0] > 0.16
