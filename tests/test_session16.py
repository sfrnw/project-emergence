"""Session 16 verification tests: EXP-008l quadratic flat-curvature potential symmetry, unique flat optimum & seed disjointness."""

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


def test_exp008l_seed_schedule_disjoint() -> None:
    m = _load("exp008l_mod", "experiments/EXP-008l/run_exp008l.py")
    assert m.validate_seeds() == 3 * 6 * 125


def test_exp008l_quadratic_potential_peaks_uniquely_at_flat_zero() -> None:
    """Verify both quadratic flat potentials uniquely peak at kappa=0 and penalize BOTH +0.75 cliques and -0.75 shortcuts."""
    m = _load("exp008l_mod", "experiments/EXP-008l/run_exp008l.py")
    k_vec = np.array([-0.75, 0.0, +0.75])
    sym = m.curvature_modulation_factor(k_vec, "ricci_quad_flat_sym")
    asym = m.curvature_modulation_factor(k_vec, "ricci_quad_flat_asym")
    assert abs(sym[1] - 1.0) < 1e-12 and sym[0] < 0.30 and abs(sym[0] - sym[2]) < 1e-12
    assert abs(asym[1] - 1.0) < 1e-12 and asym[2] < asym[0] < 1.0


def test_exp008l_flat_edge_distribution_on_torus_vs_k5() -> None:
    """Verify 2D torus has flat_edge_frac == 1.0 and kap_std ~ 0, while K5 has flat_edge_frac == 0.0."""
    m = _load("exp008l_mod", "experiments/EXP-008l/run_exp008l.py")
    G_torus = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=True))
    st_t = m.edge_curvature_distribution(G_torus)
    assert st_t["flat_edge_frac_120"] == 1.0
    assert st_t["kap_std_120"] < 1e-3

    st_k5 = m.edge_curvature_distribution(nx.complete_graph(5))
    assert st_k5["flat_edge_frac_120"] == 0.0
    assert st_k5["pos_edge_frac_120"] == 1.0
