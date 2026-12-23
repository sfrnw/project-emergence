"""Automated Session 7 regression tests (Birkhoff equivariance, exact 2D torus squares_per_edge, exact tree BP, explicit B/S replay)."""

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


def test_exp008f_birkhoff_box_is_permutation_equivariant_and_torus_has_exact_2_squares_per_edge() -> None:
    """Role 6 Gate: verify 100% coordinate-free permutation equivariance of box-Birkhoff and exact squares_per_edge == 2.0 on 2D torus."""
    m8f = _load("experiments/EXP-008f/run_exp008f.py", "run_exp008f")
    G_torus = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=True))
    assert abs(m8f.squares_per_edge(G_torus) - 2.0) < 1e-12

    rng = np.random.default_rng(17)
    A = rng.random((20, 20))
    A = 0.5 * (A + A.T)
    np.fill_diagonal(A, 0.0)
    perm = rng.permutation(20)
    W1 = m8f.birkhoff_box_project(A, capacity=0.85, max_edge_frac=0.25)
    W2 = m8f.birkhoff_box_project(A[np.ix_(perm, perm)], capacity=0.85, max_edge_frac=0.25)
    assert np.allclose(W1[np.ix_(perm, perm)], W2, atol=1e-9), "Box-Birkhoff violated permutation equivariance!"


def test_exp009c_exact_tree_bp_separates_p2_and_p3_at_matched_beta_078() -> None:
    """Verify exact tree BP exhibits true Kesten-Stigum separation at beta=0.78 (below p=2 KS=0.881, above p=3 KS=0.659)."""
    m9c = _load("experiments/EXP-009c/run_exp009c.py", "run_exp009c")
    r_p2 = m9c.exact_tree_bp_root_reconstruction(p=2, depth=5, beta=0.78, n_samples=1500, seed=0)
    r_p3 = m9c.exact_tree_bp_root_reconstruction(p=3, depth=5, beta=0.78, n_samples=1500, seed=0)
    assert r_p3["bp_root_mi_bits"] > r_p2["bp_root_mi_bits"] + 0.20
    assert r_p3["collective_over_pairwise_ratio"] > 10.0


def test_exp007e_explicit_bs_replay_is_100pct_deterministic() -> None:
    """Role 6 Gate: explicit (b_mask, s_mask) replay MUST reproduce identical trajectories with zero RNG drift."""
    m7e = _load("experiments/EXP-007e/run_exp007e.py", "run_exp007e")
    rng = np.random.default_rng(42)
    b, s = m7e.make_rule_spec("random_bs_null", rng)
    g0 = (rng.random((24, 24)) < 0.15).astype(np.uint8)
    t_full = m7e.evolve_with_spec(g0, "random_bs_null", 30, b, s)
    t_replay = m7e.evolve_with_spec(t_full[10], "random_bs_null", 20, b, s)
    assert np.array_equal(t_full[30], t_replay[20]), "Explicit B/S replay diverged!"
