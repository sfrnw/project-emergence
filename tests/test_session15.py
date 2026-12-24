"""Session 15 verification tests: EXP-008k entropic-OT Ollivier-Ricci calibration (K5=+0.75, 2D torus=0.00, bridge<0) & permutation equivariance."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import networkx as nx
import numpy as np
import pytest
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_exp008k_seed_schedule_disjoint() -> None:
    m = _load("exp008k_mod", "experiments/EXP-008k/run_exp008k.py")
    assert m.validate_seeds() == 3 * 6 * 125


def test_exp008k_ollivier_ricci_exact_benchmarks_k5_torus_tree() -> None:
    """Verify entropic-OT Ollivier-Ricci matches exact analytical values: K5 = +0.75, 2D torus = 0.00, binary tree < -0.5."""
    m = _load("exp008k_mod", "experiments/EXP-008k/run_exp008k.py")

    # K5 complete graph: exact kappa = 1 - 1/4 = +0.75
    _, kap_k5 = m.ollivier_ricci_matrix(nx.complete_graph(5))
    assert abs(kap_k5 - 0.75) < 0.015, f"Expected K5 kappa ~ 0.75, got {kap_k5}"

    # 2D square torus (6x6): exact flat kappa = 0.00
    G_torus = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=True))
    _, kap_torus = m.ollivier_ricci_matrix(G_torus)
    assert abs(kap_torus - 0.0) < 0.015, f"Expected 2D torus kappa ~ 0.00, got {kap_torus}"

    # Internal bridge edge connecting two 3-regular stars (tree): strongly negative curvature
    G_tree = nx.balanced_tree(2, 3)
    K_tree, _ = m.ollivier_ricci_matrix(G_tree)
    # Edge (1, 3) has deg(1)=3, deg(3)=3, zero 3/4-cycles -> exact W1 = 2 - 1/3 = 5/3 -> kappa = -2/3 = -0.667!
    assert abs(K_tree[1, 3] - (-2.0 / 3.0)) < 0.02, f"Expected tree internal edge kappa ~ -0.667, got {K_tree[1, 3]}"


def test_exp008k_ollivier_ricci_strict_permutation_equivariance() -> None:
    """Verify P K(G) P^T == K(P G P^T) for arbitrary node relabelings."""
    m = _load("exp008k_mod", "experiments/EXP-008k/run_exp008k.py")
    G = nx.karate_club_graph()
    n = G.number_of_nodes()
    K1, _ = m.ollivier_ricci_matrix(G)
    rng = np.random.default_rng(42)
    perm = rng.permutation(n)
    # Rebuild in label order. relabel_nodes can preserve the original edge
    # orientation, masking bias from unconverged alternating row/column steps.
    A = nx.to_numpy_array(G, weight=None)
    G_perm = nx.from_numpy_array(A[np.ix_(perm, perm)])
    K2, _ = m.ollivier_ricci_matrix(G_perm)
    np.testing.assert_allclose(K1[np.ix_(perm, perm)], K2, atol=1e-10, rtol=0)


def test_archived_curvature_reversal_and_marginals():
    m = _load("exp008k_mod", "experiments/EXP-008k/run_exp008k.py")
    with np.load(ROOT / "results/EXP-008l/weights/ricci_quad_flat_asym_100_4.npz") as archive:
        weights = archive["ep120"]
    G, _ = m.extract_top_3n(weights)
    reversed_graph, _ = m.extract_top_3n(weights[::-1, ::-1])
    K, _ = m.ollivier_ricci_matrix(G)
    K_rev, _ = m.ollivier_ricci_matrix(reversed_graph)
    np.testing.assert_allclose(K, K_rev[::-1, ::-1], atol=1e-10, rtol=0)

    # The archived 120-step solver gave 0.399694 and 0.342789 on this edge.
    cost = np.array([[nx.shortest_path_length(G, i, j) for j in G[68]]
                     for i in G[52]], dtype=float)
    r, c = cost.shape
    plan = m._uniform_transport_plan(cost, 0.05, m.OT_MAX_ITER)
    np.testing.assert_allclose(plan.sum(axis=1), 1 / r, atol=m.OT_TOL, rtol=0)
    np.testing.assert_allclose(plan.sum(axis=0), 1 / c, atol=m.OT_TOL, rtol=0)
    np.testing.assert_allclose(plan, m._uniform_transport_plan(cost.T.copy(), 0.05, m.OT_MAX_ITER).T,
                               atol=1e-10, rtol=0)
    # Independent unregularized benchmark for this particular low-bias case.
    constraints = np.vstack((np.kron(np.eye(r), np.ones(c)), np.tile(np.eye(c), (1, r))))
    lp = linprog(cost.ravel(), A_eq=constraints, b_eq=np.r_[np.full(r, 1/r), np.full(c, 1/c)])
    assert lp.success
    assert abs(K[52, 68] - (1 - lp.fun)) < 1e-6
    with pytest.raises(RuntimeError, match="marginal tolerance"):
        m._uniform_transport_plan(cost, 0.05, 1)
