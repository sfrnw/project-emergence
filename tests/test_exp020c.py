"""Unit tests for EXP-020c: exact L non-trivial diagonal line momenta & odd-aligned rectangle invariance."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


exp20 = _load("exp020_t20c", "experiments/EXP-020/run_exp020.py")
exp20c = _load("exp020c_t20c", "experiments/EXP-020c/run_exp020c.py")


def test_exact_L_nontrivial_line_momenta_and_zero_vacuous_parity() -> None:
    rules = {r["rule_id"]: r for r in exp20.build_five_reversible_rules()}
    rng = np.random.default_rng(20203)
    g0 = (rng.random((32, 32)) < 0.35).astype(np.uint8)
    for rid in ("margolus_gas", "free_shift_null"):
        g_end = exp20.evolve_lut_final(g0, rules[rid]["fwd_lut"], 36, 0, False)
        max_d, l1_L, vac = exp20c.exact_nontrivial_line_momenta_error(g0, g_end)
        assert max_d == 0 and l1_L == 0.0 and vac == 0
    for rid in ("critters", "c4comp_1_1_0_3", "c4comp_1_0_0_3"):
        g_end = exp20.evolve_lut_final(g0, rules[rid]["fwd_lut"], 36, 0, False)
        max_d, l1_L, vac = exp20c.exact_nontrivial_line_momenta_error(g0, g_end)
        assert max_d > 0 and l1_L > 0.0 and vac == 0


def test_proposition2_odd_aligned_rectangle_exact_invariance() -> None:
    """Verify tightened Proposition 2 directly on an odd-aligned rectangle [7,21) x [9,25) across t=0..32."""
    rules = {r["rule_id"]: r for r in exp20.build_five_reversible_rules()}
    L = 32
    rng = np.random.default_rng(1337)
    g = np.zeros((L, L), dtype=np.uint8)
    g[7:21, 9:25] = (rng.random((14, 16)) < 0.70).astype(np.uint8)
    I_set = set(range(7, 21))
    J_set = set(range(9, 25))
    fwd = rules["margolus_gas"]["fwd_lut"]
    for t in range(33):
        pi_t = t & 1
        ys, xs = np.nonzero(g)
        for r, c in zip(ys.tolist(), xs.tolist()):
            sr = (r - pi_t) & 1
            sc = (c - pi_t) & 1
            vr = 1 if sr == 0 else -1
            vc = 1 if sc == 0 else -1
            assert ((r - vr * t) % L) in I_set and ((c - vc * t) % L) in J_set
        g = exp20._step_lut_numba(g, fwd, pi_t)
