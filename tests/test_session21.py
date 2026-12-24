"""Unit tests for Session 21 (EXP-007j): single-count Life glider claiming, strict minimal-period
enforcement (P_min=2 for chiral 1x3 bars), and programmatic 1-cell kinematic radiation-channel certification."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

_spec = importlib.util.spec_from_file_location("run_exp007j", ROOT / "experiments" / "EXP-007j" / "run_exp007j.py")
assert _spec is not None and _spec.loader is not None
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def test_single_count_life_glider_no_double_counting():
    """Restoring intermediate-frame claiming ensures a canonical Conway Life glider counts as exactly 1 track, not 2."""
    rules = {r["rule_id"]: r for r in mod.build_five_rules()}
    life = rules["conway_life"]
    g0 = mod.sim7h.life_canonical_glider(64, 64)
    traj = mod.sim7i.evolve_rule(g0, life, 100, start_step=0)
    raw, vac = mod.census_tracks_clean(traj, life, t_start=0, t_end=100, l_min=32)
    assert len(raw) == 1, f"Expected 1 raw track, got {len(raw)}"
    assert len(vac) == 1, f"Expected 1 verified track, got {len(vac)}"
    assert vac[0]["period"] == 4


def test_minimal_period_prevents_p2_bar_aliasing():
    """Chiral 1x3 bar in c4comp_1_1_0_3 and c4comp_1_0_0_3 is certified strictly at P_min=2 and rejected at P=4, 6, 8."""
    rules = {r["rule_id"]: r for r in mod.build_five_rules()}
    bar = np.ones((1, 3), dtype=np.uint8)
    for rid in ("c4comp_1_0_0_3", "c4comp_1_1_0_3"):
        r = rules[rid]
        # Find the exact block parity where the 1x3 bar propagates at P=2
        found_p2 = False
        for pr in (0, 1):
            for pc in (0, 1):
                for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                    ok2, _ = mod.verify_vacuum_soliton_min_period(bar, pr, pc, 0, 2, dr, dc, r)
                    if ok2:
                        found_p2 = True
                        # Higher period aliases MUST be rejected!
                        ok4, _ = mod.verify_vacuum_soliton_min_period(bar, pr, pc, 0, 4, 2 * dr, 2 * dc, r)
                        ok6, _ = mod.verify_vacuum_soliton_min_period(bar, pr, pc, 0, 6, 3 * dr, 3 * dc, r)
                        ok8, _ = mod.verify_vacuum_soliton_min_period(bar, pr, pc, 0, 8, 4 * dr, 4 * dc, r)
                        assert not ok4 and not ok6 and not ok8, f"Period alias was not rejected for {rid}"
        assert found_p2, f"P_min=2 1x3 bar not found for {rid}"


def test_1cell_ballistic_channel_certification():
    """Critters has CLOSED 1-cell ballistic channel; c4comp_1_0_0_3 and c4comp_1_1_0_3 have OPEN 1-cell channels."""
    rules = {r["rule_id"]: r for r in mod.build_five_rules()}
    c_crit = mod.certify_1cell_ballistic_channel(rules["critters"])
    c_1003 = mod.certify_1cell_ballistic_channel(rules["c4comp_1_0_0_3"])
    c_1103 = mod.certify_1cell_ballistic_channel(rules["c4comp_1_1_0_3"])
    assert c_crit["is_1cell_ballistic"] is False
    assert c_1003["is_1cell_ballistic"] is True
    assert c_1103["is_1cell_ballistic"] is True
