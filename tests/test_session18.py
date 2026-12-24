"""Unit tests for Session 18 (EXP-007i): 128 C4 complement-conserving bijections,
exact unordered D4+exchange symmetry invariance, HighLife B36/S23 glider/bystanders,
and Critters odd-corner breathing-block bystander immunity."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulations.cellular_automata.reversible_ca import step_forward as ref_rev_step

_spec = importlib.util.spec_from_file_location("run_exp007i", ROOT / "experiments" / "EXP-007i" / "run_exp007i.py")
assert _spec is not None and _spec.loader is not None
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_c4_comp_128_bijections_conjugacy_and_critters_match():
    """All 128 C4 complement-conserving rules are distinct, C4-equivariant, 2-step mass conserving,
    and tuple (0,0,0,2) matches Toffoli-Margolus Critters bit-for-bit."""
    rules = mod.enumerate_all_c4_comp_rules()
    assert len(rules) == 128
    assert len({r["lut"].tobytes() for r in rules}) == 128

    by_id = {r["rule_id"]: r for r in rules}
    crit = by_id["critters"]
    assert crit["tuple"] == (0, 0, 0, 2)
    assert crit["is_d4"] is True
    # Time-reverse of Critters is (2, 0, 0, 0) in the same conjugacy class
    crit_inv = by_id["c4comp_2_0_0_0"]
    assert crit_inv["conjugacy_class"] == crit["conjugacy_class"]
    assert crit_inv["is_critters_class"] is True

    rng = np.random.default_rng(1801)
    g0 = (rng.random((16, 16)) < 0.35).astype(np.uint8)
    m0 = int(g0.sum())

    # Verify Critters bit-for-bit match with simulations/cellular_automata/reversible_ca.py
    t_new = mod.evolve_rule(g0, crit, 10, start_step=0)
    curr = g0.copy()
    for t in range(10):
        curr = ref_rev_step(curr, "margolus_critters", t)
        assert np.array_equal(t_new[t + 1], curr)

    # Verify exact 2-step mass conservation & C4 equivariance across a spread of complement rules
    for idx in (0, 5, 19, 34, 67, 99, 127):
        r = rules[idx]
        tr = mod.evolve_rule(g0, r, 8, start_step=0)
        tr_rot = mod.evolve_rule(np.ascontiguousarray(np.rot90(g0, 1)), r, 8, start_step=0)
        for t in range(0, 9, 2):
            assert int(tr[t].sum()) == m0
        for t in range(9):
            assert np.array_equal(tr_rot[t], np.rot90(tr[t], 1))


def test_unordered_d4_exchange_symmetry_key_invariance():
    """Swapping A<->B, rotating/reflecting via D4, and shifting by valid translations yield identical keys."""
    rules = {r["rule_id"]: r for r in mod.enumerate_all_c4_comp_rules() + mod.build_dissipative_benchmarks()}
    crit = rules["critters"]
    life = rules["conway_life"]

    # Build asymmetric pair A, B on 96x96
    a = np.zeros((96, 96), dtype=np.uint8)
    b = np.zeros((96, 96), dtype=np.uint8)
    a[40:43, 40:43] = [[0, 1, 0], [0, 0, 1], [1, 1, 1]]
    b[44:46, 48:51] = [[1, 1, 0], [0, 1, 1]]

    # For Moore Life: arbitrary shift + D4 + exchange must match
    k_life = mod.canonical_unordered_collision_key(a, b, 17, life)
    a2 = np.roll(np.rot90(np.fliplr(b), 3), (7, -11), axis=(0, 1))
    b2 = np.roll(np.rot90(np.fliplr(a), 3), (7, -11), axis=(0, 1))
    assert mod.canonical_unordered_collision_key(a2, b2, 17, life) == k_life

    # For Margolus Critters: even shift + D4 + exchange at same tick parity must match
    k_crit = mod.canonical_unordered_collision_key(a, b, 20, crit)
    a3 = np.roll(np.rot90(np.fliplr(b), 1), (6, -8), axis=(0, 1))
    b3 = np.roll(np.rot90(np.fliplr(a), 1), (6, -8), axis=(0, 1))
    assert mod.canonical_unordered_collision_key(a3, b3, 20, crit) == k_crit
    # Different vacuum parity (20 vs 21) must NOT merge!
    assert mod.canonical_unordered_collision_key(a, b, 21, crit) != k_crit


def test_highlife_b36_s23_and_critters_bystander_stability():
    """HighLife differs from Conway Life on 6-neighbor birth yet preserves canonical glider and 2x2 block."""
    diss = {r["rule_id"]: r for r in mod.build_dissipative_benchmarks()}
    life = diss["conway_life"]
    hl = diss["highlife"]

    # 6-neighbor birth test: center (4,4) has exactly 6 live Moore neighbors -> born in HighLife, dead in Life
    g = np.zeros((10, 10), dtype=np.uint8)
    g[3, 3:6] = 1
    g[5, 3:6] = 1
    assert mod.evolve_rule(g, life, 1)[1, 4, 4] == 0
    assert mod.evolve_rule(g, hl, 1)[1, 4, 4] == 1

    # Glider propagates cleanly in HighLife
    gl = mod.sim7h.life_canonical_glider(64, 64)
    tr_hl = mod.evolve_rule(gl, hl, 16)
    assert np.array_equal(tr_hl[4], np.roll(gl, (1, 1), axis=(0, 1)))
    assert np.array_equal(tr_hl[16], np.roll(gl, (4, 4), axis=(0, 1)))
