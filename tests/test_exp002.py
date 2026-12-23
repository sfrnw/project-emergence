"""Automated correctness and analytical-control tests for EXP-002."""

from __future__ import annotations

import numpy as np
import pytest

from simulations.graph_rewriting.dimension import analyze_graph_dimensionality
from simulations.graph_rewriting.rewriting import RULE_NAMES, evolve_rewriting_graph, generate_control_graph


def test_positive_control_dimension_ordering() -> None:
    """1D ring < 2D torus < 3D torus on both spectral and volume-growth dimension."""
    g1, _ = generate_control_graph("ctrl_1d_ring")
    g2, _ = generate_control_graph("ctrl_2d_torus")
    g3, _ = generate_control_graph("ctrl_3d_torus")

    r1 = analyze_graph_dimensionality(g1, seed=0)
    r2 = analyze_graph_dimensionality(g2, seed=0)
    r3 = analyze_graph_dimensionality(g3, seed=0)

    assert 0.85 <= r1["d_S_est"] <= 1.15, f"1D ring d_S={r1['d_S_est']}"
    assert 1.75 <= r2["d_S_est"] <= 2.25, f"2D torus d_S={r2['d_S_est']}"
    # Finite 6x6x6 3D torus exhibits discrete-lattice UV overshoot (documented in EXP-002 calibration)
    assert 2.70 <= r3["d_S_est"] <= 3.70, f"3D torus d_S={r3['d_S_est']}"
    assert r1["d_S_est"] < r2["d_S_est"] < r3["d_S_est"]
    assert r1["d_V_est"] < r2["d_V_est"] < r3["d_V_est"]


def test_binary_tree_identified_as_exponential_or_non_euclidean() -> None:
    gt, _ = generate_control_graph("ctrl_binary_tree")
    rt = analyze_graph_dimensionality(gt, seed=0)
    # On a binary tree, volume grows exponentially so R^2_exp > R^2_pow
    assert rt["r2_exp"] > rt["r2_power"], f"Expected exp fit > power fit on tree: {rt['r2_exp']} vs {rt['r2_power']}"


@pytest.mark.parametrize("rule", RULE_NAMES)
def test_all_rewriting_rules_execute_cleanly_from_K3(rule: str) -> None:
    G, meta = evolve_rewriting_graph(rule, init_name="K3", target_n=60, max_steps=300, seed=42)
    assert G.number_of_nodes() >= 55
    assert not meta["halted_early"]
    res = analyze_graph_dimensionality(G, seed=42)
    assert not np.isnan(res["d_S_est"])
    assert not np.isnan(res["d_V_est"])


def test_triangle_rules_halt_honestly_on_triangle_free_C4() -> None:
    G, meta = evolve_rewriting_graph("R07_tri_barycentric", init_name="C4", target_n=60, max_steps=100, seed=0)
    assert meta["halted_early"]
    assert G.number_of_nodes() == 4


def test_fixed_box_covering_1d_ring() -> None:
    """Regression test for Role 6 box-covering bug: 1D ring must give d_B near 1.0, not 0.69."""
    g1, _ = generate_control_graph("ctrl_1d_ring")
    r1 = analyze_graph_dimensionality(g1, seed=0)
    assert 0.85 <= r1["d_B_est"] <= 1.15, f"Expected 1D ring d_B near 1.0, got {r1['d_B_est']}"

