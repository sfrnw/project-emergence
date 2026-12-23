"""Automated correctness and analytical-baseline tests for EXP-001."""

from __future__ import annotations

import math

import networkx as nx
import numpy as np
import pytest

from simulations.information_geometry.agent_network import (
    GRAPH_FAMILIES,
    diffusion_distance_matrix,
    generate_graph,
    shortest_path_matrix,
    shuffle_histories,
    simulate_glauber_ising,
)
from simulations.information_geometry.distances import (
    OBSERVER_METRICS,
    THEORETICALLY_METRIC,
    check_metric_axioms,
    chow_liu_f1,
    compute_all_observer_distances,
    evaluate_distance_vs_graph,
)


@pytest.mark.parametrize("family", GRAPH_FAMILIES)
def test_graph_generators_connected_and_sized(family: str) -> None:
    G = generate_graph(family, n=36, seed=42)
    assert G.number_of_nodes() == 36
    assert nx.is_connected(G)
    assert set(G.nodes()) == set(range(36))


def test_proven_metrics_satisfy_axioms_and_nonmetrics_can_violate() -> None:
    G = generate_graph("lattice_2d", n=16, seed=7)
    hist = simulate_glauber_ising(G, beta=0.35, n_burn=200, n_samples=1000, thin=2, seed=7)
    dists, _ = compute_all_observer_distances(hist)

    for name in OBSERVER_METRICS:
        audit = check_metric_axioms(dists[name])
        assert audit["min_value"] >= -1e-10
        assert audit["max_diag_error"] <= 1e-10
        assert audit["symmetry_error"] <= 1e-10
        if THEORETICALLY_METRIC[name]:
            assert audit["is_pseudometric"], f"{name} violated metric axioms: {audit}"

    # Explicit analytical counterexample where 1 - |rho| violates triangle inequality:
    # Construct 3 binary variables: X2 symmetric, X1 flips X2 w.p. 0.15, X3 flips X2 w.p. 0.15 independently
    # => rho(1,2) ~ 0.7, rho(2,3) ~ 0.7, rho(1,3) ~ 0.49 => 1 - 0.49 = 0.51 < 0.6 (ok here),
    # For stronger violation: use p_flip = 0.15 on independent bits? Wait: Markov chain 1-2-3 has rho13 = rho12*rho23 = 0.49;
    # Wait: 1 - r^2 vs 2*(1-r): for r=0.5, 1-r^2 = 0.75 vs 2*(1-0.5)=1.0.
    # For 1 - |rho| violation: let r12 = r23 = 0.6, r13 = 0.0 -> 1 - 0 = 1.0 > (1-0.6)+(1-0.6) = 0.8!
    # Realizable with X1 = A, X3 = B (indep Bernoulli 0.5), X2 = A w.p. 0.5 else B -> corr(X1,X2)=0.5? Wait:
    # For binary majority/mixture: let A, B indep uniform {0,1}; X2 = A if U<0.5 else B => E[X1 X2]-.25 = 0.5*0.25=0.125 => rho=0.5.
    # Better: continuous/3-bit check directly on D_naive matrix formula!
    D_naive_cex = np.array([[0.0, 0.4, 1.0], [0.4, 0.0, 0.4], [1.0, 0.4, 0.0]])
    cex_audit = check_metric_axioms(D_naive_cex)
    assert not cex_audit["is_pseudometric"]
    assert cex_audit["triangle_violations"] > 0


def test_exact_1d_chain_ising_analytical_correlation() -> None:
    """Validate Glauber sampler against exact 1D/tree Ising identity: rho(i,j) = tanh(beta)^d(i,j)."""
    n = 10
    G = nx.path_graph(n)
    beta = 0.45
    hist = simulate_glauber_ising(G, beta=beta, n_burn=500, n_samples=8000, thin=3, seed=123)
    _, meta = compute_all_observer_distances(hist)
    rho = meta["rho"]
    D_geo = shortest_path_matrix(G)

    expected_d1 = math.tanh(beta)
    expected_d2 = math.tanh(beta) ** 2
    emp_d1 = float(np.mean(rho[D_geo == 1]))
    emp_d2 = float(np.mean(rho[D_geo == 2]))

    assert abs(emp_d1 - expected_d1) < 0.035, f"d=1 mismatch: emp={emp_d1}, exact={expected_d1}"
    assert abs(emp_d2 - expected_d2) < 0.045, f"d=2 mismatch: emp={emp_d2}, exact={expected_d2}"

    # Chow-Liu MST should recover almost all edges of the path graph!
    f1 = chow_liu_f1(meta["MI"], G)
    assert f1 >= 0.95, f"Expected near-exact Chow-Liu recovery on path, got F1={f1}"


def test_shuffled_history_null_control_destroys_geometry() -> None:
    G = generate_graph("lattice_2d", n=16, seed=11)
    hist = simulate_glauber_ising(G, beta=0.35, n_burn=200, n_samples=1200, thin=2, seed=11)
    shuf = shuffle_histories(hist, seed=99)

    D_geo = shortest_path_matrix(G)
    D_diff = diffusion_distance_matrix(G, tau=4)

    dists_real, _ = compute_all_observer_distances(hist)
    dists_shuf, _ = compute_all_observer_distances(shuf)

    ev_real = evaluate_distance_vs_graph(dists_real["d_NVI"], D_geo, D_diff, G)
    ev_shuf = evaluate_distance_vs_graph(dists_shuf["d_NVI"], D_geo, D_diff, G)

    assert ev_real["spearman_geo"] > 0.70
    assert ev_real["edge_auroc"] > 0.90
    assert abs(ev_shuf["spearman_geo"]) < 0.25
    assert 0.35 <= ev_shuf["edge_auroc"] <= 0.65


def test_deterministic_reproducibility() -> None:
    G = generate_graph("tree", n=16, seed=5)
    h1 = simulate_glauber_ising(G, beta=0.3, n_burn=50, n_samples=200, thin=1, seed=1234)
    h2 = simulate_glauber_ising(G, beta=0.3, n_burn=50, n_samples=200, thin=1, seed=1234)
    assert np.array_equal(h1, h2)
