"""Automated correctness, exact bijectivity, and conservation tests for EXP-003."""

from __future__ import annotations

import numpy as np
import pytest

from simulations.cellular_automata.reversible_ca import (
    boltzmann_coarse_entropy,
    evolve_reversible_ca,
    find_exact_recurrence,
    make_initial_state,
    measure_damage_spreading,
    rewind_reversible_ca,
    step_backward,
    step_forward,
)


@pytest.mark.parametrize("rule", ["margolus_gas", "margolus_critters"])
def test_exact_2x2_bijectivity_all_16_states(rule: str) -> None:
    """Verify forward o backward == identity across ALL 16 possible 2x2 block microstates."""
    seen_outputs = set()
    for code in range(16):
        block = np.array(
            [[(code >> 3) & 1, (code >> 2) & 1], [(code >> 1) & 1, code & 1]],
            dtype=np.uint8,
        )
        fwd = step_forward(block, rule, step_idx=0)
        seen_outputs.add(fwd.tobytes())
        bwd = step_backward(fwd, rule, prev_step_idx=0)
        assert np.array_equal(bwd, block), f"{rule} failed exact inversion on state {code}"
    assert len(seen_outputs) == 16, f"{rule} is not surjective on 2x2 blocks!"


@pytest.mark.parametrize("rule", ["margolus_gas", "margolus_critters"])
def test_bit_exact_reversibility_200_steps_and_conservation(rule: str) -> None:
    g0 = make_initial_state(32, "low_entropy_quadrant", seed=123)
    traj = evolve_reversible_ca(g0, rule, n_steps=200)
    rev = rewind_reversible_ca(traj[-1], rule, n_steps=200, last_step_idx=199)
    assert np.array_equal(rev[-1], g0), f"{rule} failed bit-exact 200-step reversal!"

    # Particle conservation checks
    n0 = int(g0.sum())
    if rule == "margolus_gas":
        for t in range(201):
            assert int(traj[t].sum()) == n0
    else:
        # Critters conserves particle count every 2 steps
        for t in range(0, 201, 2):
            assert int(traj[t].sum()) == n0


@pytest.mark.parametrize("rule", ["margolus_gas", "margolus_critters"])
def test_coarse_entropy_rises_from_low_entropy_drop_and_lightcone_holds(rule: str) -> None:
    g0 = make_initial_state(32, "low_entropy_quadrant", seed=7)
    traj = evolve_reversible_ca(g0, rule, n_steps=120)
    s0 = boltzmann_coarse_entropy(traj[0], block_size=4)
    s_end = boltzmann_coarse_entropy(traj[-1], block_size=4)
    if rule == "margolus_gas":
        assert s_end > s0 + 0.15, f"Expected strong coarse entropy growth on {rule}: s0={s0}, s_end={s_end}"
    else:
        # Critters exhibits coherent surface-tension-like slow evaporation at high density (0.80), so growth is positive but slower
        assert s_end > s0, f"Expected positive coarse entropy growth on {rule}: s0={s0}, s_end={s_end}"

    dmg = measure_damage_spreading(g0, rule, n_steps=40)
    assert not dmg["exceeds_lightcone_bound"], f"{rule} violated discrete light-cone bound!"


def test_tiny_lattice_exact_poincare_recurrence() -> None:
    rec = find_exact_recurrence(L=4, rule="margolus_gas", seed=0, max_steps=10000)
    assert rec["recurred"], "Expected exact Poincare recurrence on 4x4 margolus_gas"
    assert rec["period_steps"] > 0
