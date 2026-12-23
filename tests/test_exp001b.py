"""Automated unit and analytical tests for EXP-001b (Wolff sampler, collider, geodesic stitching)."""

from __future__ import annotations

import math

import networkx as nx
import numpy as np

from simulations.information_geometry.agent_network import (
    effective_sample_size,
    generate_graph,
    shortest_path_matrix,
    simulate_collider_binary_network,
    simulate_wolff_ising,
)
from simulations.information_geometry.distances import (
    THEORETICALLY_METRIC,
    check_metric_axioms,
    compute_all_observer_distances,
)


def test_wolff_sampler_matches_exact_1d_ising_and_maintains_high_teff() -> None:
    G = nx.path_graph(12)
    beta = 0.55
    hist = simulate_wolff_ising(G, beta=beta, n_burn=300, n_samples=4000, clusters_per_sample=4, seed=42)
    _, meta = compute_all_observer_distances(hist)
    D_geo = shortest_path_matrix(G)
    rho = meta["rho"]
    assert abs(float(np.mean(rho[D_geo == 1])) - math.tanh(beta)) < 0.03
    assert abs(float(np.mean(rho[D_geo == 2])) - math.tanh(beta) ** 2) < 0.04
    ess = effective_sample_size(hist)
    assert ess["T_eff_mag"] > 800.0, f"Expected high Wolff T_eff, got {ess}"


def test_collider_network_breaks_naive_corr_triangle_inequality() -> None:
    hist = simulate_collider_binary_network(n_triples=8, n_samples=3000, noise_p=0.02, seed=7)
    dists, _ = compute_all_observer_distances(hist)
    # Proven metrics must STILL have 0 violations
    for name, is_m in THEORETICALLY_METRIC.items():
        if is_m:
            assert check_metric_axioms(dists[name])["is_pseudometric"], f"{name} failed on collider!"
    # Naive 1 - |rho| MUST violate triangle inequality once Griffiths' inequality is broken
    audit_naive = check_metric_axioms(dists["d_corr_naive"])
    assert not audit_naive["is_pseudometric"], "Expected 1-|rho| to violate triangle inequality on AND-collider!"
    assert audit_naive["triangle_violations"] > 0
