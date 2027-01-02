"""Pre-data unit tests for EXP-062f and Theorem 29 (Connected Q4-Handle Obstruction).

Uses ONLY synthetic/disjoint seed stream [620669, 77] — NEVER evaluates any primary
EXP-062f evaluation seed from [62066, 409].
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-062d"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-062f"))
sys.path.insert(0, str(ROOT / "reports" / "verification"))

import run_exp062d as core
import run_exp062f as expf
import check_connected_q4_graphs as ccq


def test_01_seed_streams_strictly_disjoint() -> None:
    """Confirm evaluation stream [62066, 409] is disjoint from EXP-062d, EXP-062e, DEV, and unit tests."""
    assert expf.SEED_STREAM == (62066, 409)
    assert expf.SEED_STREAM != (62064, 317)
    assert expf.SEED_STREAM != (62065, 353)
    assert expf.SEED_STREAM != (620660, 101)
    assert expf.SEED_STREAM != (620669, 77)
    tasks = expf.build_tasks()
    assert len(tasks) == 126
    assert len({(t["arm"], t["n"], t["seed_idx"]) for t in tasks}) == 126


def test_02_literal_same_walker_round_trip_state_machine() -> None:
    """Verify literal per-walker state machine counts exact 0->K-1->0 and K-1->0->K-1 trips."""
    K = 4
    reps = [{"wid": i} for i in range(K)]
    w_state = [0] * K
    w_state[0] = 1
    w_state[K - 1] = -1
    w_trips = [0] * K

    # Walker 0 starts at slot 0 -> visits K-1 (half-trip, NOT a round-trip) -> returns to 0 (1 trip!)
    reps[0], reps[K - 1] = reps[K - 1], reps[0]  # wid=0 at K-1, wid=3 at 0
    expf.update_literal_round_trips(reps, w_state, w_trips)
    assert w_trips == [0, 0, 0, 0]
    assert w_state[0] == 2 and w_state[3] == -2

    # Staying at the same endpoint does NOT increment trips
    expf.update_literal_round_trips(reps, w_state, w_trips)
    assert w_trips == [0, 0, 0, 0]

    # Swap back: wid=0 returns to 0 (+1), wid=3 returns to K-1 (+1)
    reps[0], reps[K - 1] = reps[K - 1], reps[0]
    expf.update_literal_round_trips(reps, w_state, w_trips)
    assert w_trips == [1, 0, 0, 1]
    assert w_state[0] == 1 and w_state[3] == -1

    # Walker 1 visits 0 then K-1 then 0 -> 1 trip
    reps[0], reps[1] = reps[1], reps[0]  # wid=1 at 0
    expf.update_literal_round_trips(reps, w_state, w_trips)
    assert w_trips == [1, 0, 0, 1] and w_state[1] == 1
    reps[0], reps[K - 1] = reps[K - 1], reps[0]  # wid=1 at K-1
    expf.update_literal_round_trips(reps, w_state, w_trips)
    assert w_trips == [1, 0, 0, 1] and w_state[1] == 2
    reps[0], reps[K - 1] = reps[K - 1], reps[0]  # wid=1 back at 0 (+1) AND wid=3 back at K-1 (+1 -> 2)
    expf.update_literal_round_trips(reps, w_state, w_trips)
    assert w_trips == [1, 1, 0, 2]


def test_03_exact_ON_swap_cancellation_across_all_4_factorial_cells() -> None:
    """Confirm g-H-REMD swap log-weight equals beta0*(B_i - B_j)*(Phi_j - Phi_i) for all (alpha, t)."""
    rng = np.random.default_rng(np.random.SeedSequence([620669, 77, 1]))
    A1 = core.make_canonical_torus(36)
    A2 = A1.copy()
    # Perturb edges in A2 so graphs & curvatures differ completely
    A2[0, 1] = A2[1, 0] = 0
    A2[2, 8] = A2[8, 2] = 0
    A2[0, 8] = A2[8, 0] = 1
    A2[1, 2] = A2[2, 1] = 1
    S1 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, 36))
    S2 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, 36))
    phi1 = np.zeros(36, dtype=np.int8); phi1[[0, 5]] = 1
    phi2 = np.zeros(36, dtype=np.int8); phi2[[3, 11]] = 1

    B_i, B_j = 16.0, 12.8
    beta0 = 1.0 / core.T0
    for alpha_pos in (0.0, 3.0):
        for t_mix in (0.0, 0.5, 2.0 / 3.0):
            Hi_1, _, _, phi_1, _, _, _ = core.total_eh_stabilized_energy(A1, S1, phi1, core.J_SPIN, core.LAM4, core.GAMMA, alpha_pos, core.ETA, B_i, t_mix)
            Hj_2, _, _, phi_2, _, _, _ = core.total_eh_stabilized_energy(A2, S2, phi2, core.J_SPIN, core.LAM4, core.GAMMA, alpha_pos, core.ETA, B_j, t_mix)
            Hi_2, _, _, _, _, _, _ = core.total_eh_stabilized_energy(A2, S2, phi2, core.J_SPIN, core.LAM4, core.GAMMA, alpha_pos, core.ETA, B_i, t_mix)
            Hj_1, _, _, _, _, _, _ = core.total_eh_stabilized_energy(A1, S1, phi1, core.J_SPIN, core.LAM4, core.GAMMA, alpha_pos, core.ETA, B_j, t_mix)
            exact_neg_beta_dH = -beta0 * ((Hi_2 + Hj_1) - (Hi_1 + Hj_2))
            formula = beta0 * (B_i - B_j) * (phi_2 - phi_1)
            assert abs(exact_neg_beta_dH - formula) < 1e-11, (alpha_pos, t_mix, exact_neg_beta_dH, formula)


def test_04_connected_q4_handle_primal_dual_certificate() -> None:
    """Confirm exact zero-LP primal-dual Kantorovich certification for C_conn(36, 48, 64) and D*."""
    recs = ccq.verify_all(ROOT)
    assert set(recs.keys()) == {36, 48, 64}


def test_05_factorial_evaluator_synthetic_exactness() -> None:
    """Verify 2x2 factorial contrasts and LOSO robustness on exact synthetic data."""
    rows = []
    # Exact additive table: d12 = 3.0 - 1.5*I(t=2/3) - 0.3*I(a=3); skp = 4.0 + 1.5*I(t=2/3) - 2.5*I(a=3)
    arm_params = [
        ("cell_a0_t0",      1, 16.0, 0.0,     0.0, 3.0, 0.40, 0.50, 4.0),
        ("cell_a0_t23",     2, 16.0, 2.0/3.0, 0.0, 1.5, 0.85, 0.95, 5.5),
        ("cell_a3_t0",      3, 16.0, 0.0,     3.0, 2.7, 0.55, 0.60, 1.5),
        ("cell_a3_t23",     4, 16.0, 2.0/3.0, 3.0, 1.2, 0.95, 1.00, 2.3),
        ("null_B0_2p",      5,  0.0, 0.0,     3.0, 3.1, 0.12, 0.32, 0.2),
        ("frozen_flat_2p",  6, 16.0, 2.0/3.0, 3.0, None, None, 0.34, 0.0),
        ("interior_a3_t12", 7, 16.0, 0.5,     3.0, 1.4, 0.88, 0.96, 2.2),
    ]
    for arm, aid, B0, tm, ap, d12, p1, ple2, skp in arm_params:
        for n, n_s in ((36, 10), (48, 8)):
            for s in range(n_s):
                jitter = 0.01 * (s - 4)
                d_val = core.TORUS_BASELINES[n]["d_unif"] + jitter if d12 is None else d12 + jitter
                p1_val = core.TORUS_BASELINES[n]["p1_unif"] if p1 is None else p1
                rows.append({
                    "arm": arm, "arm_id": aid, "n": n, "seed_idx": s, "n_part": 2,
                    "B0": B0, "t_mix": tm, "alpha_pos": ap,
                    "n_comp": 1, "n_part_final": 2, "is_bipartite_final": 1, "frac_bipartite_snaps": 1.0,
                    "tri_final": 0, "d12_final": 1, "H_final": 0.0, "sk2_final": 1.0,
                    "skp_final": skp, "sum_phiRbar_final": 1.0, "cong_final": 0, "max_inc_err": 1e-13,
                    "frac_d4": 0.99, "deg_matter": 4.0, "bulk_rms_kappa": 0.10, "tri_ratio": 0.01,
                    "sum_kappa_pos": skp + jitter, "R_matter": 0.95, "Rbar_matter": 0.80, "R_bulk": -0.05,
                    "mean_d12": d_val, "mean_P1": p1_val, "mean_Ple2": ple2,
                    "d12_early": d_val, "d12_late": d_val + 0.02, "d12_drift": 0.02,
                    "P1_early": p1_val, "P1_late": p1_val, "P1_drift": 0.0,
                    "skp_early": skp, "skp_late": skp + 0.05, "skp_drift": 0.05,
                    "eq_graph_acc": 50, "total_graph_acc": 200, "total_matter_acc": 500,
                    "pt_swap_prop": 1000, "pt_swap_acc": 700, "pt_swap_rate": 0.70,
                    "min_gap_swap_rate": 0.50, "max_gap_swap_rate": 0.85,
                    "literal_round_trips": 5, "walkers_completing_trip": 4, "runtime_s": 1.0,
                })
    summary = expf.evaluate_exp062f(pd.DataFrame(rows))
    assert summary["gates"]["all_primary_pass"] is True
    assert abs(summary["factorial"]["mean_d12"]["ME_t"]["mean"] - (-1.5)) < 1e-9
    assert abs(summary["factorial"]["sum_kappa_pos"]["ME_alpha"]["mean"] - (-2.85)) < 1e-9


def test_06_ast_strict_locality_lock() -> None:
    """Ensure run_exp062f.py introduces no global connectivity guards or non-local shortcuts."""
    src = (ROOT / "experiments" / "EXP-062f" / "run_exp062f.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    # Strip module & function docstrings before scanning identifiers
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant):
                node.body[0].value = ast.Constant(value="")
    unparsed = ast.unparse(tree)
    for forbidden in ("tarjan", "bridges", "wolff", "articulation_points"):
        assert forbidden not in unparsed.lower(), f"Forbidden symbol {forbidden!r} in run_exp062f.py"


def test_07_frozen_flat_smoke_disjoint_seed() -> None:
    """Smoke-test run_frozen_flat_062f using synthetic seed_idx=999 (never an evaluation seed 0..9)."""
    res = expf.run_frozen_flat_062f({
        "arm": "frozen_flat_2p", "arm_id": 6, "n": 36, "seed_idx": 999,
        "B0": 16.0, "t_mix": 2.0 / 3.0, "alpha_pos": 3.0,
    })
    row = res["row"]
    assert row["n_comp"] == 1 and row["n_part_final"] == 2
    assert row["is_bipartite_final"] == 1 and row["sum_kappa_pos"] == 0.0
    assert row["literal_round_trips"] >= 1
    assert abs(row["mean_d12"] - core.TORUS_BASELINES[36]["d_unif"]) < 0.60

