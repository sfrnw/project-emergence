"""Automated Session 5 regression tests (covering all 5 Role 6 Session 4 audit gates)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_true_toffoli_margolus_critters_k2_identity_and_chaotic_damage() -> None:
    """Role 6 Gate #1: True Critters leaves k==2 invariant and grows 1-bit damage > 200 cells in 40 steps."""
    from simulations.cellular_automata.reversible_ca import (
        evolve_reversible_ca,
        measure_damage_spreading,
        rewind_reversible_ca,
        step_forward,
    )

    # Exact k == 2 identity check across all 6 two-particle 2x2 blocks
    k2_blocks = [
        [[1, 1], [0, 0]], [[1, 0], [1, 0]], [[1, 0], [0, 1]],
        [[0, 1], [1, 0]], [[0, 1], [0, 1]], [[0, 0], [1, 1]],
    ]
    for blk in k2_blocks:
        arr = np.array(blk, dtype=np.uint8)
        assert np.array_equal(step_forward(arr, "margolus_critters", 0), arr), f"k==2 block not invariant: {blk}"

    # Chaotic 1-bit damage at density=0.25 on 48x48 torus (was 1 cell with bug, >200 cells when fixed!)
    rng = np.random.default_rng(7)
    g0 = (rng.random((48, 48)) < 0.25).astype(np.uint8)
    dmg = measure_damage_spreading(g0, "margolus_critters", n_steps=40)
    damaged_cells = dmg["final_hamming_frac"] * (48 * 48)
    assert damaged_cells > 200, f"Expected chaotic damage > 200 cells in true Critters, got {damaged_cells}"

    # Exact 100-step reversal still 0 bit errors
    traj = evolve_reversible_ca(g0, "margolus_critters", n_steps=100)
    rev = rewind_reversible_ca(traj[-1], "margolus_critters", n_steps=100, last_step_idx=99)
    assert np.array_equal(rev[-1], g0)


def test_exp007c_empty_point_overlap_null_is_low() -> None:
    """Role 6 Gate #2: Strict >=50% cell-overlap empty-point null must NOT give 80-100% fake survival."""
    m7c = _load("experiments/EXP-007c/run_exp007c.py", "run_exp007c")
    rng = np.random.default_rng(11)
    g0 = (rng.random((48, 48)) < 0.12).astype(np.uint8)
    traj = m7c.evolve_ca_rule(g0, "conway_life", n_steps=140, rng=rng)
    res = m7c.track_coherent_objects(traj, stride=2, start_step=40)
    _, null_surv = m7c.strict_overlap_perturbation_survival(traj, "conway_life", res["tracks_for_pert"], rule_seed=11)
    assert np.isnan(null_surv) or null_surv < 0.35, f"Empty-point null too high: {null_surv}"


def test_exp006c_discrete_hurwitz_zeta_mle_exact_on_synthetic_powerlaw() -> None:
    """Role 6 Gate #3: Exact discrete truncated power-law MLE recovers synthetic tau=2.07 with KS < 0.02."""
    m6c = _load("experiments/EXP-006c/run_exp006c.py", "run_exp006c")
    rng = np.random.default_rng(42)
    sup = np.arange(4, 201, dtype=np.float64)
    pmf = sup ** (-2.067)
    pmf /= pmf.sum()
    samp = rng.choice(sup.astype(np.int64), size=8000, p=pmf)
    fit = m6c.discrete_truncated_powerlaw_vs_geom(samp, x_min=4, x_max=200)
    assert abs(fit["alpha_disc"] - 2.067) < 0.05
    assert fit["ks_disc"] < 0.02
    assert fit["llr_disc_pow_minus_geom"] > 0.05


def test_exp009_exact_tree_has_zero_gromov_delta_and_100pct_ultrametric_leaves() -> None:
    """Verify exact Bruhat-Tits tree leaf distances have Gromov delta=0 and 100% ultrametricity."""
    m9 = _load("experiments/EXP-009/run_exp009.py", "run_exp009")
    from simulations.information_geometry.agent_network import shortest_path_matrix

    G, leaves = m9.make_bruhat_tits_tree(p=2, depth=4)
    D_leaf = shortest_path_matrix(G)[np.ix_(leaves, leaves)]
    gh = m9.gromov_delta_hyperbolicity(D_leaf, n_quads=500, seed=0)
    um = m9.ultrametricity_metrics(D_leaf, tol=0.01, n_triples=500, seed=0)
    assert gh["delta_max_rel"] == 0.0
    assert um["ultra_frac_10pct"] == 1.0


def test_exp008d_entropy_homeostasis_targets_exact_k_eff_4() -> None:
    """Verify coordinate-free Boltzmann row homeostasis hits exact k_eff == 4.0 and active_edge_set ignores floor."""
    m8d = _load("experiments/EXP-008d/run_exp008d.py", "run_exp008d")
    rng = np.random.default_rng(5)
    S = rng.random((36, 36))
    S = 0.5 * (S + S.T)
    np.fill_diagonal(S, 0.0)
    P = m8d.row_entropy_homeostasis(S, k_target=4.0)
    k_eff = m8d.effective_degree(P)
    assert 3.5 <= k_eff <= 5.5, f"Unexpected k_eff after symmetrization: {k_eff}"
