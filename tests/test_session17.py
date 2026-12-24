"""Unit tests for Session 17 (EXP-007h): C4 Margolus rule space, Critters equivalence,
bystander immunity on Session 11's 23 Conway Life placements, and shift-tolerant soliton detection."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulations.cellular_automata.reversible_ca import step_forward as ref_rev_step

_spec = importlib.util.spec_from_file_location("run_exp007h", ROOT / "experiments" / "EXP-007h" / "run_exp007h.py")
assert _spec is not None and _spec.loader is not None
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_c4_enumeration_exact_bijections_mass_and_equivariance():
    """Verify all 128 C4 rules are distinct bijections, exact mass-conserving, C4-equivariant,
    and match existing reversible_ca.py on margolus_gas and critters."""
    rules = mod.enumerate_all_c4_rules()
    assert len(rules) == 128
    lut_bytes = {r["lut"].tobytes() for r in rules}
    assert len(lut_bytes) == 128

    rng = np.random.default_rng(1701)
    g0 = (rng.random((16, 16)) < 0.35).astype(np.uint8)
    m0 = int(g0.sum())

    # Check exact mass conservation and C4 rot90 equivariance across a spread of C4 rules
    for idx in (0, 1, 17, 42, 65, 89, 106, 127):
        rule = rules[idx]
        t_orig = mod.evolve_rule(g0, rule, 8, start_step=0)
        t_rot = mod.evolve_rule(np.ascontiguousarray(np.rot90(g0, 1)), rule, 8, start_step=0)
        for t in range(9):
            assert int(t_orig[t].sum()) == m0
            assert np.array_equal(t_rot[t], np.rot90(t_orig[t], 1))

    # Exact bit-for-bit match against existing simulations/cellular_automata/reversible_ca.py
    by_id = {r["rule_id"]: r for r in rules + mod.build_benchmark_rules()}
    for rid, legacy_name in (("c4_2_1_2_2", "margolus_gas"), ("critters", "margolus_critters")):
        rule = by_id[rid]
        traj_new = mod.evolve_rule(g0, rule, 10, start_step=0)
        curr = g0.copy()
        for t in range(10):
            curr = ref_rev_step(curr, legacy_name, t)
            assert np.array_equal(traj_new[t + 1], curr)


def test_session11_23_bystanders_and_shift_tolerant_survival():
    """Verify Gate B0 clears all 23 Session 11 inert Life bystanders with 0 false contacts and
    that a phase- or space-shifted intact Life glider is recognized as elastic_shifted_or_deflected."""
    life_rule = [r for r in mod.build_benchmark_rules() if r["rule_id"] == "conway_life"][0]
    cal = mod.run_phase3_bystander_calibration(life_rule)
    assert cal["gate_b0_pass"] is True
    assert len(cal["bystander_coords"]) == 23
    assert cal["arm_summary"]["session11_bystander"]["true_contacts"] == 0
    assert cal["arm_summary"]["session11_bystander"]["exact_unperturbed"] == 23

    # Verify shift/deflection tolerance: a glider shifted by 1 column is NOT falsely called annihilated
    g0 = mod.life_canonical_glider(96, 96)
    ref = mod.evolve_rule(g0, life_rule, 48)
    shifted = mod.evolve_rule(np.roll(g0, 1, axis=1), life_rule, 48)
    zero_obs = np.zeros_like(ref)
    ref_tracks = mod.detect_composite_solitons(ref, life_rule, t_start=0, t_end=48, l_min=16)
    life_fam = [tr for tr in ref_tracks if tr["vacuum_verified"]][0]["family_id"]
    res = mod.measure_bystander_safe_collision(
        ref, zero_obs, shifted, life_rule,
        contact_t_max=31, late_t_start=32, late_t_end=48, l_min_late=12,
        target_family_id=life_fam,
    )
    assert res["true_contact"] == 1
    assert res["outcome_class"] == "elastic_shifted_or_deflected"
    assert res["same_family_survivor_count"] == 1


def test_exact_detector_zero_fp_white_noise_and_finds_life_glider():
    """Verify exact composite detector finds canonical Life glider cleanly and triggers 0/10 on white noise."""
    life_rule = [r for r in mod.build_benchmark_rules() if r["rule_id"] == "conway_life"][0]
    g0 = mod.life_canonical_glider(64, 64)
    traj = mod.evolve_rule(g0, life_rule, 80)
    tracks = mod.detect_composite_solitons(traj, life_rule, t_start=0, t_end=80, l_min=32)
    vac = [tr for tr in tracks if tr["vacuum_verified"]]
    assert len(vac) == 1
    assert vac[0]["period"] == 4
    assert (vac[0]["dr"], vac[0]["dc"]) == (1, 1)
    assert vac[0]["size"] == 5

    rng = np.random.default_rng(1702)
    for dens in (0.05, 0.15):
        for _ in range(5):
            wn = (rng.random((101, 64, 64)) < dens).astype(np.uint8)
            assert len(mod.detect_composite_solitons(wn, rule=None, t_start=20, t_end=100, l_min=32)) == 0


def test_critters_disconnected_phase_cannot_claim_a_verified_worldline():
    """At phase two only the middle pair is connected. It cannot move in vacuum."""
    rule = next(r for r in mod.build_benchmark_rules() if r["rule_id"] == "critters")
    initial = np.zeros((96, 96), dtype=np.uint8)
    initial[59:61, 47:51] = [[0, 1, 1, 0], [1, 0, 0, 1]]
    for angle in range(4):
        board = np.rot90(initial, angle)
        traj = mod.evolve_rule(board, rule, 98)
        fg = mod.to_foreground_traj(traj, rule)
        for phase in (0, 2):
            window = fg[phase:phase + 97]
            raw, verified = mod.census_tracks(window, rule)
            assert raw and len(verified) == 1
            assert verified[0]["size"] == 4
            assert verified[0]["period"] == 4
            late = mod.detect_composite_solitons(window, rule, t_start=56)
            assert len(late) == 1 and late[0]["vacuum_verified"]


def test_critters_noncontact_pair_recovered_in_both_relative_phases():
    rule = next(r for r in mod.build_benchmark_rules() if r["rule_id"] == "critters")
    initial = np.zeros((96, 96), dtype=np.uint8)
    initial[59:61, 47:51] = [[0, 1, 1, 0], [1, 0, 0, 1]]
    fg = mod.to_foreground_traj(mod.evolve_rule(initial, rule, 96), rule)
    template = mod.detect_composite_solitons(fg, rule, t_start=0)[0]
    rows = mod.run_two_body_scattering_for_rule(rule, template)
    controls = [r for r in rows if not r["true_contact"] and r["exact_superposition_late"]]
    assert {r["dl"] for r in controls} == {0, 1}
    assert all(r["same_family_survivor_count"] == 2 for r in controls)


def test_corrected_scattering_matches_independent_full_orbits():
    import pandas as pd

    folder = ROOT / "reports/verification/objects/corrected"
    key = ["rule_id", "angle_deg", "offset_b", "dl"]
    detected = pd.read_csv(folder / "phase3_scattering.csv").set_index(key)
    orbits = pd.read_csv(folder / "full_orbits.csv").set_index(key)
    assert detected.index.is_unique and orbits.index.is_unique
    assert set(detected.index) == set(orbits.index)
    assert orbits.true_contact.eq(orbits.deviation_ticks.gt(0)).all()
    for field, check in [("true_contact", "true_contact"),
                         ("exact_superposition_late", "exact_late_superposition"),
                         ("any_mobile_soliton_survived", "any_full_orbit"),
                         ("two_body_elastic_pair_survival", "exact_full_pair")]:
        pd.testing.assert_series_equal(detected[field].sort_index(), orbits[check].sort_index(),
                                       check_names=False)
    for rule in ("critters", "conway_life"):
        cases = orbits.loc[rule]
        assert set(cases.index.get_level_values("angle_deg")) == {90, 180}
        assert cases.true_contact.sum() >= 9
        assert cases.loc[cases.true_contact == 0, "exact_full_pair"].eq(1).all()
