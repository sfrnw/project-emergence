"""Automated correctness tests for EXP-005 (exact Ollivier-Ricci on known graphs, Forman-Ricci, TE)."""

from __future__ import annotations

import networkx as nx
import numpy as np

from simulations.information_geometry.curvature import (
    compute_edge_curvatures_and_resistance,
    compute_edge_transfer_entropy,
    partial_correlation,
)


def test_exact_ollivier_ricci_analytical_baselines() -> None:
    """Verify exact Ollivier-Ricci (alpha=0.5) on known analytical graphs:
    - Complete graph K_n: kappa = (n - 2) / (2 * (n - 1))? Wait:
      For K_4 (d=3), alpha=0.5: m_u gives 0.5 to u, 1/6 to v, 1/6 to w1, 1/6 to w2.
      m_v gives 0.5 to v, 1/6 to u, 1/6 to w1, 1/6 to w2.
      Mass on w1, w2 matches exactly; transport 0.5 - 1/6 = 1/3 across distance 1 => W_1 = 1/3 => kappa = 2/3!
    - 1D Cycle C_10 (d=2): alpha=0.5: m_u = {u:0.5, v:0.25, u-:0.25}, m_v = {v:0.5, u:0.25, v+:0.25}.
      Transport 0.25 from u- to u (dist 1) -> wait: optimal transport moves 0.25 from u- to v+ (dist 3) OR
      0.25 u- -> u (1), 0.25 u -> v (1), 0.25 v -> v+ (1) => total W_1 = 0.75? Wait: 0.25*3 = 0.75, plus 0.25 from u to v (1) => W_1 = 1.0 => kappa = 0.0!
      Flat 1D cycle MUST have exact kappa = 0.0!
    - 2D Torus (flat): kappa = 0.0!
    - Tree interior edge (deg=3,3): negative curvature!
    """
    K4 = nx.complete_graph(4)
    c_k4 = compute_edge_curvatures_and_resistance(K4, alpha=0.5)
    assert abs(c_k4[(0, 1)]["ollivier_ricci"] - (2.0 / 3.0)) < 1e-6

    C10 = nx.cycle_graph(10)
    c_c10 = compute_edge_curvatures_and_resistance(C10, alpha=0.5)
    assert abs(c_c10[(0, 1)]["ollivier_ricci"] - 0.0) < 1e-6

    T2 = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=True))
    c_t2 = compute_edge_curvatures_and_resistance(T2, alpha=0.5)
    for vals in c_t2.values():
        assert abs(vals["ollivier_ricci"] - 0.0) < 1e-6

    tree = nx.balanced_tree(2, 3)
    c_tree = compute_edge_curvatures_and_resistance(tree, alpha=0.5)
    # Interior edge (1, 3) has deg(1)=3, deg(3)=3 -> strictly negative Ollivier-Ricci
    assert c_tree[(1, 3)]["ollivier_ricci"] < -0.15


def test_transfer_entropy_detects_causal_copy_and_vanishes_on_independent() -> None:
    rng = np.random.default_rng(0)
    T = 3000
    x = rng.integers(0, 2, size=T, dtype=np.uint8)
    y = np.zeros(T, dtype=np.uint8)
    y[1:] = x[:-1]  # exact 1-step lag copy x -> y
    z = rng.integers(0, 2, size=T, dtype=np.uint8)  # independent
    hist = np.column_stack([x, y, z])
    te = compute_edge_transfer_entropy(hist, [(0, 1), (0, 2)])
    assert te[(0, 1)] > 0.90
    assert te[(0, 2)] < 0.02


def test_partial_correlation_removes_confounder() -> None:
    rng = np.random.default_rng(42)
    z = rng.normal(size=500)
    x = 2.0 * z + rng.normal(scale=0.3, size=500)
    y = -3.0 * z + rng.normal(scale=0.3, size=500)
    assert abs(np.corrcoef(x, y)[0, 1]) > 0.90
    assert abs(partial_correlation(x, y, z[:, None])) < 0.15
