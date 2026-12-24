"""Unit tests for Session 23 (EXP-007l: vacuum precursor guard & odd-parity tracking)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

sim7h = _load_mod("exp007h_t23", "experiments/EXP-007h/run_exp007h.py")
sim7i = _load_mod("exp007i_t23", "experiments/EXP-007i/run_exp007i.py")
sim7j = _load_mod("exp007j_t23", "experiments/EXP-007j/run_exp007j.py")
sim7k = _load_mod("exp007k_t23", "experiments/EXP-007k/run_exp007k.py")
sim7l = _load_mod("exp007l_t23", "experiments/EXP-007l/run_exp007l.py")

RULES_BY_ID = {r["rule_id"]: r for r in sim7j.build_five_rules()}


def test_precursor_guard_accepts_split_phase_critters_glider() -> None:
    """Critters glider whose t_start phase splits into disconnected [1, 1, 2]
    must STILL pass Classifier 1 with the exact vacuum precursor guard.
    """
    rule = RULES_BY_ID["critters"]
    m2 = np.frombuffer(bytes.fromhex("0001010001000001"), dtype=np.uint8).reshape(2, 4)
    g0 = np.zeros((64, 64), dtype=np.uint8)
    g0[31:33, 31:35] = m2
    fg = sim7i.to_foreground_traj(sim7k.evolve_fast(g0, rule, 80, start_step=0), rule, start_step=0)
    # Verify t=20 is connected (1 component) and t=22 is split [1, 1, 2] (3 components)!
    assert len(sim7h.extract_isolated_components(fg[20], 1, 16)) == 1
    assert len(sim7h.extract_isolated_components(fg[22], 1, 16)) == 3
    ok_20 = sim7l.evaluate_classifier1_guarded(fg, rule, "", 20, 60)[0]
    ok_22 = sim7l.evaluate_classifier1_guarded(fg, rule, "", 22, 62)[0]
    assert ok_20 == 1 and ok_22 == 1


def test_precursor_guard_rejects_newborn_glider_appearing_at_t_start_plus_2() -> None:
    """A Conway Life glider materialized only at t = t_start + 2 (absent at t_start)
    must be REJECTED by the vacuum precursor guard (0 false positives).
    """
    rule = RULES_BY_ID["conway_life"]
    glider = np.array([[0, 1, 0], [0, 0, 1], [1, 1, 1]], dtype=np.uint8)
    g0 = np.zeros((64, 64), dtype=np.uint8)
    g0[10:13, 10:13] = glider
    fg_real = sim7i.to_foreground_traj(sim7k.evolve_fast(g0, rule, 50, start_step=0), rule, start_step=0)

    # Synthetic trajectory where the board is empty at t=0,1 and the glider materializes at t=2
    fg_newborn = fg_real.copy()
    fg_newborn[0] = 0
    fg_newborn[1] = 0

    any_real, _, _ = sim7l.evaluate_classifier1_guarded(fg_real, rule, "", 0, 40)
    any_newborn, _, late_n = sim7l.evaluate_classifier1_guarded(fg_newborn, rule, "", 0, 40)
    assert any_real == 1
    assert any_newborn == 0
    assert late_n >= 1


def test_odd_t_start_parity_preserved_for_moore_rules() -> None:
    """Shifting a Conway Life trajectory by dt = 1 tick and shifting [t_start, t_end]
    by +1 must yield identical guarded Classifier 1 outcomes (exact shift invariance).
    """
    rule = RULES_BY_ID["conway_life"]
    glider = np.array([[0, 1, 0], [0, 0, 1], [1, 1, 1]], dtype=np.uint8)
    g0 = np.zeros((64, 64), dtype=np.uint8)
    g0[12:15, 12:15] = glider
    fg = sim7i.to_foreground_traj(sim7k.evolve_fast(g0, rule, 60, start_step=0), rule, start_step=0)

    # Odd window [15, 55] vs even window [16, 56]
    a_odd, _, _ = sim7l.evaluate_classifier1_guarded(fg, rule, "", 15, 55)
    a_even, _, _ = sim7l.evaluate_classifier1_guarded(fg, rule, "", 16, 56)
    assert a_odd == 1 and a_even == 1


def test_full_window_guard_detects_unsampled_halo_and_trailing_damage():
    rule = RULES_BY_ID["conway_life"]
    initial = np.zeros((64, 64), dtype=np.uint8)
    initial[10:13, 10:13] = [[0, 1, 0], [0, 0, 1], [1, 1, 1]]
    fg = sim7k.evolve_fast(initial, rule, 41, start_step=0)
    assert sim7l.evaluate_classifier1_guarded(fg, rule, "", 0, 41)[0]
    for t in (1, 39, 41):
        damaged = fg.copy()
        r, c = np.argwhere(fg[t])[0]
        damaged[t, r-1, c] = 1
        assert not sim7l.evaluate_classifier1_guarded(damaged, rule, "", 0, 41)[0]


def test_saved_placement_coverage_and_equivariance():
    import pandas as pd
    folder = ROOT / "results/EXP-007l"
    rows = pd.read_csv(folder / "phase2_assignments.csv")
    assert rows.arm.value_counts().to_dict() == {"sweep": 844, "off_path": 56}
    assert not rows.duplicated(["rule_id", "angle_deg", "dl", "offset_b", "arm"]).any()
    assert rows.tracker_pair_aligned.equals(rows.full_orbit_pair)
    assert rows.tracker_any_aligned.equals(rows.full_orbit_any)
    controls = rows[rows.arm == "off_path"]
    assert not controls.true_contact.any()
    assert controls[["exact_late_superposition", "full_orbit_pair"]].eq(1).all().all()
    active = rows[rows.true_contact == 1]
    expected = active.first_contact_tick + 40
    expected += (~active.rule_id.isin(["conway_life", "highlife"])) * (expected % 2)
    assert active.eval_t_start.equals(expected)
    assert (rows.eval_t_end - rows.eval_t_start).eq(40).all()
    keys = ["rule_id", "angle_deg", "symmetry_class_key"]
    by_class = active.groupby(keys)
    assert by_class.ngroups == 161
    assert by_class[["full_orbit_any", "full_orbit_pair", "channel",
                     "has_free_1cell_photons"]].nunique().eq(1).all().all()
    for suite in ("EXP-007k", "EXP-007l"):
        archive = pd.read_csv(folder.parent / suite / "phase2_unique_classes.csv")
        cols = ["full_orbit_any", "full_orbit_pair", "channel", "has_free_1cell_photons"]
        pd.testing.assert_frame_equal(by_class[cols].first(), archive.set_index(keys)[cols].sort_index())
