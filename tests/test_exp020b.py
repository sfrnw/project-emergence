"""Unit tests for EXP-020b: exact 2L diagonal line momenta, non-Cartesian disk symmetry, and exact revivals."""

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


exp20 = _load_mod("exp020_t20b", "experiments/EXP-020/run_exp020.py")
exp20b = _load_mod("exp020b_t20b", "experiments/EXP-020b/run_exp020b.py")


def test_2l_diagonal_line_momentum_invariance_dichotomy() -> None:
    """Theorem 1 check: margolus_gas & free_shift_null conserve all 2L diagonal line momenta
    identically (max|dP| == 0), whereas critters, c4comp_1_1_0_3, and c4comp_1_0_0_3 break them.
    """
    rules = {r["rule_id"]: r for r in exp20.build_five_reversible_rules()}
    rng = np.random.default_rng(2026)
    g0, _, _ = exp20b.make_disk_and_eq(32, 9.0, rng, 0.80)

    for rid in ("margolus_gas", "free_shift_null"):
        g_end = exp20.evolve_lut_final(g0, rules[rid]["fwd_lut"], 40, 0, False)
        max_d, l1 = exp20b.line_momentum_l1_error(g0, g_end)
        assert max_d == 0 and l1 == 0.0, f"{rid} violated exact 2L line momentum conservation!"

    for rid in ("critters", "c4comp_1_1_0_3", "c4comp_1_0_0_3"):
        g_end = exp20.evolve_lut_final(g0, rules[rid]["fwd_lut"], 40, 0, False)
        max_d, l1 = exp20b.line_momentum_l1_error(g0, g_end)
        assert max_d > 0 and l1 > 0.0, f"{rid} unexpectedly conserved diagonal line momenta!"


def test_circular_disk_is_non_cartesian_and_centered() -> None:
    for L, R in [(64, 18.0), (96, 27.0)]:
        mask = exp20b.make_disk_mask(L, R)
        frac = float(mask.mean())
        assert 0.23 <= frac <= 0.27
        # Must NOT be a Cartesian product I x J (row sums vary!)
        row_sums = mask.sum(axis=1)
        nz_sums = set(int(x) for x in row_sums if x > 0)
        assert len(nz_sums) >= 8, "Disk mask should have many distinct row widths"
        # D4 symmetry of centered disk
        assert np.array_equal(mask, np.rot90(mask))
        assert np.array_equal(mask, np.fliplr(mask))


def test_free_shift_null_exact_period_L_revival_on_disk() -> None:
    rules = {r["rule_id"]: r for r in exp20.build_five_reversible_rules()}
    rng = np.random.default_rng(77)
    g0, _, _ = exp20b.make_disk_and_eq(32, 9.0, rng, 0.80)
    g_L = exp20.evolve_lut_final(g0, rules["free_shift_null"]["fwd_lut"], 32, 0, False)
    assert np.array_equal(g0, g_L), "free_shift_null must revive identically at t = L"
