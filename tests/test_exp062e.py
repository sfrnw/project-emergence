"""Pre-data unit tests for EXP-062e (confirmatory fresh-seed run)."""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-062d"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-062e"))

import run_exp062d as mod_d
import run_exp062e as mod_e


def test_disjoint_seed_stream_from_062d() -> None:
    assert mod_e.SEED_STREAM != mod_d.SEED_STREAM
    Ad, _, _ = mod_d.make_paired_initial_state(36, 0, 2)
    Ae, _, _ = mod_e.make_paired_initial_state_062e(36, 0, 2)
    assert not np.array_equal(Ad, Ae)


def test_frozen_flat_sampling_upgrade_precision() -> None:
    assert mod_e.FROZEN_FLAT_EQ_SAMPLES == 120
    assert mod_e.FROZEN_FLAT_ROUNDS_PER_SNAP == 8
    # Quick single-seed N=48 frozen-flat run must stay close to d_unif = 168/47
    res = mod_e.run_frozen_062e({
        "arm": "frozen_flat_2p", "arm_id": 5, "n": 48, "seed_idx": 0,
        "n_part": 2, "B0": mod_d.B_PRIMARY, "t_mix": mod_d.T_MIX_PRIMARY,
    })
    assert abs(res["row"]["mean_d12"] - 168.0 / 47.0) < 0.40
    assert res["row"]["R_matter"] == 0.0 and res["row"]["Rbar_matter"] == 0.0
