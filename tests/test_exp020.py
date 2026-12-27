"""Unit tests for EXP-020 (H067a-c): bijective LUTs, parity, exact reversibility, light cones, and entropy invariance."""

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


exp020 = _load_mod("exp020_test_mod", "experiments/EXP-020/run_exp020.py")
sim7i = _load_mod("exp007i_ref_mod", "experiments/EXP-007i/run_exp007i.py")

from simulations.cellular_automata.reversible_ca import evolve_reversible_ca, boltzmann_coarse_entropy


def test_all_five_luts_are_exact_bijections_and_match_reference_implementations() -> None:
    rules = {r["rule_id"]: r for r in exp020.build_five_reversible_rules()}
    assert len(rules) == 5
    for rid, r in rules.items():
        fwd = r["fwd_lut"]
        inv = r["inv_lut"]
        assert len(set(int(x) for x in fwd)) == 16
        assert len(set(int(x) for x in inv)) == 16
        for x in range(16):
            assert int(inv[int(fwd[x])]) == x
            assert int(fwd[int(inv[x])]) == x

    # Exact bit-for-bit parity with EXP-007i LUT builder for c4comp rules
    assert np.array_equal(rules["c4comp_1_0_0_3"]["fwd_lut"], sim7i.build_c4_comp_lut(1, 0, 0, 3))
    assert np.array_equal(rules["c4comp_1_1_0_3"]["fwd_lut"], sim7i.build_c4_comp_lut(1, 1, 0, 3))
    assert np.array_equal(rules["critters"]["fwd_lut"], sim7i.build_c4_comp_lut(0, 0, 0, 2))

    # Exact bit-for-bit parity with reversible_ca.py for critters and margolus_gas
    rng = np.random.default_rng(12345)
    g0 = (rng.random((32, 32)) < 0.35).astype(np.uint8)
    for rid, legacy_name in [("critters", "margolus_critters"), ("margolus_gas", "margolus_gas")]:
        ref = evolve_reversible_ca(g0, legacy_name, 20)[-1]
        got = exp020.evolve_lut_final(g0, rules[rid]["fwd_lut"], 20, 0, False)
        assert np.array_equal(ref, got), f"Parity mismatch vs reversible_ca.py for {rid}"


def test_exact_forward_and_backward_roundtrip_all_rules() -> None:
    rng = np.random.default_rng(777)
    g0 = (rng.random((32, 32)) < 0.40).astype(np.uint8)
    for r in exp020.build_five_reversible_rules():
        g_fwd = exp020.evolve_lut_final(g0, r["fwd_lut"], 24, 0, False)
        g_rev = exp020.evolve_lut_final(g_fwd, r["inv_lut"], 24, 23, True)
        assert np.array_equal(g0, g_rev)

        g_bwd = exp020.evolve_lut_final(g0, r["inv_lut"], 24, -1, True)
        g_ret = exp020.evolve_lut_final(g_bwd, r["fwd_lut"], 24, -24, False)
        assert np.array_equal(g0, g_ret)


def test_free_shift_null_exact_zero_chaos_and_lightcone() -> None:
    rules = {r["rule_id"]: r for r in exp020.build_five_reversible_rules()}
    rng = np.random.default_rng(999)
    L = 64
    T = 24
    g0 = (rng.random((L, L)) < 0.50).astype(np.uint8)
    g0_p = g0.copy()
    g0_p[L // 2, L // 2] ^= np.uint8(1)
    dist_map, shell_counts = exp020.precompute_chebyshev_shells(L, L // 2, L // 2)
    rmax, mass, _ = exp020._decorrelator_profile_numba(g0, g0_p, rules["free_shift_null"]["fwd_lut"], T, dist_map, shell_counts)
    assert np.all(mass == 1), "free_shift_null must preserve damage mass == 1 identically"
    assert np.all(rmax <= np.arange(T + 1, dtype=np.int32)), "Light-cone bound violated"


def test_boltzmann_b4_matches_legacy_and_is_complement_invariant() -> None:
    rng = np.random.default_rng(42)
    g = (rng.random((32, 32)) < 0.30).astype(np.uint8)
    s_fast = exp020.boltzmann_coarse_entropy_b4(g)
    s_legacy = boltzmann_coarse_entropy(g, 4)
    s_flip = exp020.boltzmann_coarse_entropy_b4((1 - g).astype(np.uint8))
    assert abs(s_fast - s_legacy) < 1e-12
    assert abs(s_fast - s_flip) < 1e-12
