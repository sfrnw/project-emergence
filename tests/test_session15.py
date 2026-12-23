"""Session 15 verification tests: EXP-008k entropic-OT Ollivier-Ricci calibration (K5=+0.75, 2D torus=0.00, bridge<0) & permutation equivariance."""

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
    mapping = {int(old): int(new) for old, new in enumerate(perm)}
    # Build permuted graph where new index i corresponds to old index perm_inv[i]
    G_perm = nx.relabel_nodes(G, {int(old): int(new) for new, old in enumerate(perm)})
    K2, _ = m.ollivier_ricci_matrix(G_perm)
    assert np.allclose(K1[np.ix_(perm, perm)], K2, atol=1e-10)
