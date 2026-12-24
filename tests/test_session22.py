"""Unit tests for Session 22 (EXP-007k): Numba Moore stepper bit-for-bit parity,
full checkerboard diagonal transverse sweep, and H=192 2c-wrap-free antipode clearance."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

_spec = importlib.util.spec_from_file_location("run_exp007k", ROOT / "experiments" / "EXP-007k" / "run_exp007k.py")
assert _spec is not None and _spec.loader is not None
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_numba_moore_stepper_matches_numpy_roll_bit_for_bit():
    """Fast Numba Conway Life & HighLife steppers agree bit-for-bit with pure-NumPy roll reference."""
    rules = {r["rule_id"]: r for r in mod.sim7j.build_five_rules()}
    rng = np.random.default_rng(2201)
    g0 = (rng.random((48, 48)) < 0.35).astype(np.uint8)
    for rid in ("conway_life", "highlife"):
        r = rules[rid]
        ref = mod.sim7i.evolve_rule(g0, r, 20, start_step=0)
        got = mod.evolve_fast(g0, r, 20, start_step=0)
        assert np.array_equal(ref, got), f"Numba Moore mismatch for {rid}"


def test_diagonal_checkerboard_shift_covers_both_parities():
    """Full checkerboard shift alternates even and odd (r + c) mod 2 across consecutive b."""
    parities = []
    seen = set()
    for b in range(-6, 7):
        sr, sc = mod.transverse_shift(b, is_diag=True, step=1, perp_r=1, perp_c=1)
        seen.add((sr, sc))
        parities.append((sr + sc) & 1)
    assert len(seen) == 13
    # Strictly alternating 0, 1, 0, 1, ...
    for i in range(len(parities) - 1):
        assert parities[i] != parities[i + 1]


def test_h192_prevents_2c_antipodal_reencounter_in_56_96():
    """Two counter-propagating speed-c 1x3 bars crossing at t=24 on 192x192 stay completely separated through t=96."""
    rules = {r["rule_id"]: r for r in mod.sim7j.build_five_rules()}
    r = rules["c4comp_1_0_0_3"]
    # Build two non-colliding counter-propagating 1x3 bars separated by 4 cells transversely
    bar = np.ones((1, 3), dtype=np.uint8)
    # Find valid parity moving South (+2, 0)/2
    found = False
    for pr in (0, 1):
        for pc in (0, 1):
            ok, _ = mod.sim7j.verify_vacuum_soliton_min_period(bar, pr, pc, 0, 2, 2, 0, r)
            if ok:
                a = np.zeros((192, 192), dtype=np.uint8)
                a[72 + pr, 96 + pc : 96 + pc + 3] = 1
                b = np.roll(np.rot90(a, 2), (0, 6), axis=(0, 1))
                fg_a = mod.sim7i.to_foreground_traj(mod.evolve_fast(a, r, 96), r)
                fg_b = mod.sim7i.to_foreground_traj(mod.evolve_fast(b, r, 96), r)
                fg_tr = mod.sim7i.to_foreground_traj(mod.evolve_fast(a | b, r, 96), r)
                # No antipodal merge anywhere in [56..96] -> exact 2 tracks found by aligned tracker!
                _, vac = mod.sim7j.census_tracks_clean(fg_tr, r, t_start=56, t_end=96, l_min=32)
                aligned = [tr for tr in vac if 56 <= tr["t0"] < 58 and tr["t0"] + tr["span_ticks"] >= 96]
                assert len(aligned) == 2
                found = True
                break
        if found:
            break
    assert found
