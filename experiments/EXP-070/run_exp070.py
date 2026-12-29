"""EXP-070: Curvature-Canceling lambda-Scale H-REMD — Asymmetric Magnetization Pumping
& Emergent 2D Flat Space Across N = 36, 48, 64 Without Target-4, Tarjan/BFS, Global
Moves, or Wolff Clusters.

Pre-registered in experiments/EXP-070/SPECIFICATION.md (commit de42805).
Lean 4.37.1 kernel-verified companion theorem (Proposed Theorem #27, 51 total verified proofs):
  mathematics/proofs/lambda_scale_hremd_pumping_theorem.md
  mathematics/lean/EmergenceProofs/LambdaScaleHremdPumping.lean
Fresh disjoint seed stream: np.random.SeedSequence([70070, 149]).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
import os
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(tempfile.gettempdir()) / "nb_cache"))

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-064"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-068"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import binomtest

import surface as a01_surface
from run_exp050 import (
    _compute_full_state,
    classify_flat_surface_strict,
    compute_reeb_1width,
    exact_local_spectral_dims,
)
from run_exp064 import _run_stage_unified_local_numba
from run_exp068 import exact_min_bisection_optimal

OUT_DIR = ROOT / "results" / "EXP-070"
SEED_STREAM = (70070, 149)

J_ABS = 28.0
ALPHA_W = 4.0
GAMMA = 10.0
ETA = 2.0

HREMD_T0_MAIN = 0.65
HREMD_T0_COOL = 0.55

HREMD_CONFIGS: dict[int, dict] = {
    36: {
        "lams": (1.00, 0.65, 0.42, 0.27, 0.175, 0.115, 0.072),
        "rounds_main": 65,
        "steps_main": 95,
        "rounds_deep": 10,
        "steps_deep": 220,
        "spin_picks": 48,
    },
    48: {
        "lams": (1.00, 0.70, 0.48, 0.33, 0.22, 0.148, 0.098, 0.066),
        "rounds_main": 65,
        "steps_main": 100,
        "rounds_deep": 10,
        "steps_deep": 300,
        "spin_picks": 64,
    },
    64: {
        "lams": (1.00, 0.73, 0.53, 0.38, 0.27, 0.190, 0.135, 0.096, 0.068),
        "rounds_main": 70,
        "steps_main": 100,
        "rounds_deep": 10,
        "steps_deep": 320,
        "spin_picks": 80,
    },
}

ARM_ORDER = {
    "lambda_hremd_local_2d": 0,
    "single_replica_local_ref": 1,
    "lambda_hremd_spinless_ctrl": 2,
}

ARM_SPECS: list[dict] = [
    {"arm": "lambda_hremd_local_2d", "n": 36, "seeds": list(range(10))},
    {"arm": "lambda_hremd_local_2d", "n": 48, "seeds": list(range(6))},
    {"arm": "lambda_hremd_local_2d", "n": 64, "seeds": list(range(4))},
    {"arm": "single_replica_local_ref", "n": 36, "seeds": list(range(10))},
    {"arm": "single_replica_local_ref", "n": 48, "seeds": list(range(6))},
    {"arm": "lambda_hremd_spinless_ctrl", "n": 36, "seeds": list(range(6))},
    {"arm": "lambda_hremd_spinless_ctrl", "n": 48, "seeds": list(range(4))},
]


def make_paired_connected_er(n: int, seed_idx: int) -> tuple[np.ndarray, np.ndarray]:
    """Deterministic paired connected ER(n, 4.5/(n-1)) + random S_0 shared across arms."""
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 1, int(n), int(seed_idx)])
    rng = np.random.default_rng(ss)
    p = 4.5 / float(n - 1)
    while True:
        G = nx.erdos_renyi_graph(n, p, seed=int(rng.integers(1, 2**31 - 1)))
        if nx.is_connected(G):
            A = nx.to_numpy_array(G, dtype=np.int8)
            S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n))
            return A, S


def _run_rng(arm: str, n: int, seed_idx: int) -> np.random.Generator:
    ss = np.random.SeedSequence(
        [SEED_STREAM[0], SEED_STREAM[1], 2, ARM_ORDER[arm], int(n), int(seed_idx)]
    )
    return np.random.default_rng(ss)


def eval_H_ws(
    A: np.ndarray,
    S: np.ndarray,
    deg: np.ndarray,
    j_abs: float = J_ABS,
    alpha_w: float = ALPHA_W,
    is_spinless: bool = False,
) -> float:
    """Exact 1-hop wedge+spin energy H_ws(G, S) = |J| sum_{uv in E} S_u S_v + alpha sum_v C(d_v, 2).
    For the matched spinless control: H_ws^{spinless}(G) = -|J||E| + alpha sum_v C(d_v, 2).
    """
    d64 = deg.astype(np.int64)
    e_w = 0.5 * alpha_w * float(np.sum(d64 * (d64 - 1)))
    if is_spinless:
        m_e = int(d64.sum()) // 2
        return -j_abs * float(m_e) + e_w
    s0 = S[0].astype(np.float64)
    e_sp = 0.5 * j_abs * float(s0 @ (A.astype(np.float64) @ s0))
    return e_sp + e_w


def lambda_hremd_swap_log_accept(
    T_cur: float, lam0: float, lam1: float, hws0: float, hws1: float
) -> float:
    """Exact Lean-4-verified Curvature-Canceling lambda-Scale H-REMD log-acceptance ratio.
    Matches Emergence.LambdaScaleHremdPumping.lambda_scale_hremd_curvature_cancellation:
      d_log = (1 / T_cur) * (lam0 - lam1) * (H_ws(X0) - H_ws(X1)).
    Both gamma_0 * H_curv and eta_0 * H_cong cancel identically.
    """
    return (1.0 / T_cur) * (lam0 - lam1) * (hws0 - hws1)


def _count_frustrated(S: np.ndarray, adj: np.ndarray, deg: np.ndarray) -> int:
    n = S.shape[1]
    s0 = S[0]
    ef = 0
    for i in range(n):
        si = int(s0[i])
        for k in range(int(deg[i])):
            j = int(adj[i, k])
            if i < j and si == int(s0[j]):
                ef += 1
    return ef


def build_stage_b_schedule(n: int) -> list[tuple[str, float, int, int, float, float]]:
    """Pre-registered Stage B schedule shared identically across arms."""
    sched: list[tuple[str, float, int, int, float, float]] = [
        ("clean_1", 0.70, 6000, 6, 0.08, 0.25),
        ("clean_2", 0.55, 6000, 6, 0.04, 0.15),
    ]
    if n == 36:
        his = np.linspace(0.64, 0.40, 6)
    elif n in (48, 64):
        his = np.linspace(0.66, 0.38, 7)
    else:
        raise ValueError(f"Unsupported N={n}")
    for wi, hi in enumerate(his, start=1):
        sched.append((f"w{wi}_hi", float(hi), 7000, 4, 0.008, 0.050))
        for gi, (tg, p2v, p3v) in enumerate(
            (
                (0.44, 0.002, 0.025),
                (0.36, 0.001, 0.020),
                (0.28, 0.001, 0.015),
                (0.22, 0.001, 0.010),
            ),
            start=1,
        ):
            sched.append((f"w{wi}_g{gi}", float(tg), 12000, 4, p2v, p3v))
    sched.extend(
        [
            ("q_1", 0.12, 8000, 4, 0.001, 0.010),
            ("q_2", 0.04, 8000, 4, 0.001, 0.010),
        ]
    )
    return sched


def build_single_replica_phase0() -> list[tuple[str, float, int, int, float, float]]:
    """Exact EXP-064/EXP-068 Phase 0 schedule for single_replica_local_ref."""
    return [
        ("p0_1", 16.0, 6000, 4, 0.25, 0.35),
        ("p0_2", 10.0, 8000, 4, 0.25, 0.35),
        ("p0_3", 6.0, 10000, 4, 0.25, 0.35),
        ("p0_4", 3.5, 12000, 4, 0.20, 0.40),
        ("p0_5", 2.0, 14000, 4, 0.15, 0.40),
        ("p0_6", 1.1, 14000, 4, 0.10, 0.35),
        ("p0_7", 0.70, 12000, 4, 0.05, 0.25),
    ]


def total_energy(
    A: np.ndarray, S: np.ndarray, J: float, mu: float, alpha_w: float, gamma: float, eta: float
) -> tuple[float, float, int, float]:
    """Exact Hamiltonian evaluation H = -J sum S_u S_v - mu|E| + alpha sum C(d_v,2) + gamma sum k^2 + eta sc."""
    _, _, deg, _, sk2, sc, _ = _compute_full_state(A)
    m_e = int(deg.sum()) // 2
    if J != 0.0:
        s0 = S[0].astype(np.float64)
        e_sp = -0.5 * J * float(s0 @ (A.astype(np.float64) @ s0))
    else:
        e_sp = 0.0
    e_mu = -mu * float(m_e)
    e_w = 0.5 * alpha_w * float(np.sum(deg.astype(np.int64) * (deg.astype(np.int64) - 1)))
    e_tot = e_sp + e_mu + e_w + gamma * float(sk2) + eta * float(sc)
    return float(e_tot), float(sk2), int(sc), float(e_sp + e_mu + e_w)


def run_single(job: dict) -> tuple[dict, np.ndarray, np.ndarray]:
    arm = str(job["arm"])
    n = int(job["n"])
    seed_idx = int(job["seed"])

    is_spinless = arm == "lambda_hremd_spinless_ctrl"
    use_hremd = arm in ("lambda_hremd_local_2d", "lambda_hremd_spinless_ctrl")
    J_target = 0.0 if is_spinless else -J_ABS
    mu_target = J_ABS if is_spinless else 0.0

    A0, S0 = make_paired_connected_er(n, seed_idx)
    rng = _run_rng(arm, n, seed_idx)

    t0 = time.perf_counter()
    tot_prop = 0
    tot_acc = 0
    swap_rates: list[float] = []
    min_swap_rate = -1.0
    round_trips = 0
    warm_mean_deg = -1.0
    warm_max_deg = -1

    if use_hremd:
        cfg = HREMD_CONFIGS[n]
        lams = cfg["lams"]
        K = len(lams)
        rds_main = int(cfg["rounds_main"])
        spr_main = int(cfg["steps_main"])
        rds_deep = int(cfg["rounds_deep"])
        spr_deep = int(cfg["steps_deep"])
        sp_a = int(cfg["spin_picks"])

        reps = []
        walker_id = list(range(K))
        walker_dir = [0] * K
        walker_dir[0] = 1

        for _ in range(K):
            Ar = A0.copy()
            Sr = S0.copy()
            A2r, adjr, degr, kmatr, sk2r, scr, _ = _compute_full_state(Ar)
            reps.append([Sr, Ar, A2r, adjr, degr, kmatr, float(sk2r), int(scr)])

        sw_acc = np.zeros(K - 1, dtype=np.int64)
        sw_tot = np.zeros(K - 1, dtype=np.int64)

        for rd in range(rds_main + rds_deep):
            is_main = rd < rds_main
            spr = spr_main if is_main else spr_deep
            p2v, p3v = (0.20, 0.35) if is_main else (0.14, 0.26)
            T_cur = HREMD_T0_MAIN if rd < rds_main + rds_deep // 2 else HREMD_T0_COOL

            for k in range(K):
                lam = lams[k]
                Jr = 0.0 if is_spinless else -lam * J_ABS
                mur = lam * J_ABS if is_spinless else 0.0
                alpha_r = lam * ALPHA_W
                Sr, Ar, A2r, adjr, degr, kmatr, sk2r, scr = reps[k]
                r_seed = np.uint64(rng.integers(1, 2**62, dtype=np.uint64))
                sk2r, scr, pr, ac, _ = _run_stage_unified_local_numba(
                    Sr, Ar, A2r, adjr, degr, kmatr, float(sk2r), int(scr),
                    Jr, mur, alpha_r, 0.0, GAMMA, ETA, T_cur,
                    spr, sp_a, p2v, p3v, r_seed,
                )
                reps[k][6] = float(sk2r)
                reps[k][7] = int(scr)
                tot_prop += int(pr)
                tot_acc += int(ac)

            hws = [eval_H_ws(rep[1], rep[0], rep[4], J_ABS, ALPHA_W, is_spinless) for rep in reps]
            parities = (0, 1) if (rd % 2 == 0) else (1, 0)
            for par in parities:
                for k in range(par, K - 1, 2):
                    d_log = lambda_hremd_swap_log_accept(
                        T_cur, lams[k], lams[k + 1], hws[k], hws[k + 1]
                    )
                    if is_main:
                        sw_tot[k] += 1
                    u_sw = float(rng.random())
                    if d_log >= 0.0 or u_sw < math.exp(d_log):
                        reps[k], reps[k + 1] = reps[k + 1], reps[k]
                        hws[k], hws[k + 1] = hws[k + 1], hws[k]
                        walker_id[k], walker_id[k + 1] = walker_id[k + 1], walker_id[k]
                        if is_main:
                            sw_acc[k] += 1
                for pos in (0, K - 1):
                    wid = walker_id[pos]
                    if pos == K - 1 and walker_dir[wid] == 1:
                        walker_dir[wid] = -1
                    elif pos == 0 and walker_dir[wid] == -1:
                        walker_dir[wid] = 1
                        round_trips += 1
                    elif pos == 0 and walker_dir[wid] == 0:
                        walker_dir[wid] = 1

        assert np.all(sw_tot == rds_main)
        swap_rates = (sw_acc / sw_tot).tolist()
        min_swap_rate = float(min(swap_rates))
        warm_deg = reps[K - 1][4]
        warm_mean_deg = float(np.mean(warm_deg))
        warm_max_deg = int(np.max(warm_deg))
        S, A, A2, adj, deg, kmat, sum_k2, sum_cong = reps[0]
    else:
        A = A0.copy()
        S = S0.copy()
        A2, adj, deg, kmat, sum_k2, sum_cong, _ = _compute_full_state(A)
        for _, T_v, n_st, sp_v, p2_v, p3_v in build_single_replica_phase0():
            r_seed = np.uint64(rng.integers(1, 2**62, dtype=np.uint64))
            sum_k2, sum_cong, pr, ac, _ = _run_stage_unified_local_numba(
                S, A, A2, adj, deg, kmat, float(sum_k2), int(sum_cong),
                J_target, mu_target, ALPHA_W, 0.0, GAMMA, ETA,
                float(T_v), int(n_st), int(sp_v), float(p2_v), float(p3_v), r_seed,
            )
            tot_prop += int(pr)
            tot_acc += int(ac)

    stage_a_abs_mag = -1 if is_spinless else int(abs(int(S[0].sum())))
    stage_a_frust = -1 if is_spinless else int(_count_frustrated(S, adj, deg))

    # Stage B: Identical strictly local waves + quench on Replica 0 (exact J_target, mu_target)
    for _, T_v, n_st, sp_v, p2_v, p3_v in build_stage_b_schedule(n):
        r_seed = np.uint64(rng.integers(1, 2**62, dtype=np.uint64))
        sum_k2, sum_cong, pr, ac, _ = _run_stage_unified_local_numba(
            S, A, A2, adj, deg, kmat, float(sum_k2), int(sum_cong),
            J_target, mu_target, ALPHA_W, 0.0, GAMMA, ETA,
            float(T_v), int(n_st), int(sp_v), float(p2_v), float(p3_v), r_seed,
        )
        tot_prop += int(pr)
        tot_acc += int(ac)

    runtime_s = time.perf_counter() - t0

    # Independent exact evaluation from scratch on terminal (A, S)
    G = nx.from_numpy_array(A)
    n_comp = int(nx.number_connected_components(G))
    is_conn = n_comp == 1
    is_bip = bool(nx.is_bipartite(G))
    _, _, degs, kmat_true, true_sk2, true_sc, _ = _compute_full_state(A)
    final_E, _, _, h_ws = total_energy(A, S, J_target, mu_target, ALPHA_W, GAMMA, ETA)
    true_m = int(degs.sum()) // 2
    iu, iv = np.triu_indices(n, k=1)
    edge_k = kmat_true[iu, iv][A[iu, iv] > 0]
    rms_k = math.sqrt(float(true_sk2) / true_m) if true_m > 0 else 0.0
    frac_flat = float(np.mean(np.abs(edge_k) < 1e-9)) if len(edge_k) > 0 else 0.0
    frac_d4 = float(np.mean(degs == 4))
    mean_deg = float(np.mean(degs))
    sum_abs_d4 = int(np.sum(np.abs(degs - 4)))
    frust = -1 if is_spinless else int(np.sum((S[0][:, None] * S[0][None, :] > 0) & (A > 0)) // 2)
    abs_mag = -1 if is_spinless else int(abs(int(S[0].sum())))

    # Check Lean-4-verified Universal Non-Bipartite Magnetization Energy Gap bound
    f4 = ALPHA_W * 6.0 - 0.5 * J_ABS * 4.0  # -32.0
    delta_gap = min(J_ABS - 6.0 * ALPHA_W, 8.0 * ALPHA_W - J_ABS)  # 4.0
    mag_gap_lhs = float(h_ws - float(n) * f4)
    if is_spinless:
        mag_gap_rhs = 0.0
    else:
        mag_gap_rhs = float(2.0 * delta_gap * abs_mag + (2.0 * J_ABS - delta_gap) * frust)
    mag_gap_bound_ok = bool(mag_gap_lhs + 1e-9 >= mag_gap_rhs)

    perf_2d = False
    non_thin_2d = False
    a01_key = ""
    a01_shape = ""
    a01_systole = 0
    if is_conn and frac_d4 == 1.0 and rms_k < 1e-9 and true_sc == 0:
        is_surf, _ = classify_flat_surface_strict(A)
        if is_surf:
            deck = a01_surface.classify(G)
            a01_key = str(deck.key)
            a01_systole = int(deck.systole)
            if a01_systole * a01_systole >= n:
                a01_shape = "compact"
            elif 16 * a01_systole * a01_systole <= 9 * n:
                a01_shape = "thin"
            else:
                a01_shape = "intermediate"
            perf_2d = True
            non_thin_2d = a01_systole >= 6

    spec = exact_local_spectral_dims(A) if true_m > 0 else {"d_s_loc_15": 0.0}
    d_s_loc_15 = float(spec["d_s_loc_15"])
    reeb_w = int(compute_reeb_1width(G)) if is_conn else 0

    primal_ub, dual_lb, milp_opt = -1, -1, False
    if is_conn and n == 48 and arm == "lambda_hremd_local_2d":
        primal_ub, dual_lb, milp_opt = exact_min_bisection_optimal(A, time_limit=120.0)

    row = {
        "arm": arm,
        "n": n,
        "seed": seed_idx,
        "J": J_target,
        "mu": mu_target,
        "alpha_w": ALPHA_W,
        "lam4": 0.0,
        "gamma": GAMMA,
        "eta": ETA,
        "n_components": n_comp,
        "bipartite": is_bip,
        "stage_a_abs_mag": stage_a_abs_mag,
        "stage_a_frust": stage_a_frust,
        "frustrated_edges": frust,
        "abs_magnetization": abs_mag,
        "sum_abs_deg4_defect": sum_abs_d4,
        "mag_gap_lhs": mag_gap_lhs,
        "mag_gap_rhs": mag_gap_rhs,
        "mag_gap_bound_ok": mag_gap_bound_ok,
        "m_edges": true_m,
        "mean_deg": mean_deg,
        "frac_d4": frac_d4,
        "sum_k2": float(true_sk2),
        "rms_kappa": rms_k,
        "frac_flat": frac_flat,
        "sum_cong": int(true_sc),
        "final_energy": final_E,
        "perfect_flat_2d": perf_2d,
        "non_thin_flat_2d": non_thin_2d,
        "a01_key": a01_key,
        "a01_shape": a01_shape,
        "a01_systole": a01_systole,
        "d_s_loc_15": d_s_loc_15,
        "reeb_1width": reeb_w,
        "bal_cut_primal_ub": primal_ub,
        "bal_cut_dual_lb": dual_lb,
        "bal_cut_opt": milp_opt,
        "round_trips": round_trips,
        "warm_mean_deg": warm_mean_deg,
        "warm_max_deg": warm_max_deg,
        "min_swap_rate": min_swap_rate,
        "swap_rates_json": json.dumps(swap_rates),
        "proposals": tot_prop,
        "accepts": tot_acc,
        "runtime_s": runtime_s,
    }
    return row, A.astype(np.uint8), S.astype(np.int8)


def evaluate_gates(df: pd.DataFrame) -> dict:
    expected = {(a["arm"], a["n"], s) for a in ARM_SPECS for s in a["seeds"]}
    if len(df) != 46 or set(zip(df.arm, df.n, df.seed)) != expected:
        raise ValueError("Missing, duplicated or unregistered arm/size/seed")
    hremd = df[df["arm"] == "lambda_hremd_local_2d"]
    sref = df[df["arm"] == "single_replica_local_ref"]
    ctrl = df[df["arm"] == "lambda_hremd_spinless_ctrl"]

    h36 = hremd[hremd["n"] == 36].sort_values("seed")
    h48 = hremd[hremd["n"] == 48].sort_values("seed")
    h64 = hremd[hremd["n"] == 64].sort_values("seed")
    s36 = sref[sref["n"] == 36].sort_values("seed")
    s48 = sref[sref["n"] == 48].sort_values("seed")
    h_core = pd.concat([h36, h48], ignore_index=True)
    s_core = pd.concat([s36, s48], ignore_index=True)

    sr36 = np.array([json.loads(x) for x in h36["swap_rates_json"].tolist()], dtype=np.float64)
    sr48 = np.array([json.loads(x) for x in h48["swap_rates_json"].tolist()], dtype=np.float64)
    sr64 = np.array([json.loads(x) for x in h64["swap_rates_json"].tolist()], dtype=np.float64)
    mean_sw36 = [round(float(x), 4) for x in sr36.mean(axis=0)]
    mean_sw48 = [round(float(x), 4) for x in sr48.mean(axis=0)]
    mean_sw64 = [round(float(x), 4) for x in sr64.mean(axis=0)]
    # Compare integer event counts, including exact equality at the threshold.
    all_core_pairs_ge_010 = all(
        bool(np.all(10 * np.rint(sr * 65).astype(int).sum(axis=0) >= 65 * len(sr)))
        for sr in (sr36, sr48)
    )

    # H099a
    all_conn = bool((df["n_components"] == 1).all())
    all_gap_ok = bool(df["mag_gap_bound_ok"].all())
    g_a1 = all_conn and all_gap_ok and bool((df["lam4"] == 0).all())

    n36_m0 = int((h36["abs_magnetization"] == 0).sum())
    n48_m0 = int((h48["abs_magnetization"] == 0).sum())
    core_m0 = n36_m0 + n48_m0
    core_bip = int((h_core["bipartite"] & (h_core["frustrated_edges"] == 0)).sum())
    g_a2 = (core_m0 >= 13) and (n36_m0 >= 9) and (core_bip == 16) and all_core_pairs_ge_010

    n36_cryst = int(h36["non_thin_flat_2d"].sum())
    n36_m0_on_cryst = (
        bool((h36[h36["non_thin_flat_2d"]]["abs_magnetization"] == 0).all())
        if n36_cryst > 0
        else True
    )
    n36_d4 = float(h36["frac_d4"].mean())
    n36_rms = float(h36["rms_kappa"].mean())

    n48_cryst = int(h48["non_thin_flat_2d"].sum())
    n48_d4 = float(h48["frac_d4"].mean())
    n48_rms = float(h48["rms_kappa"].mean())
    n48_ds = float(h48["d_s_loc_15"].mean())
    n48_reeb = float(h48["reeb_1width"].mean())
    n48_milp_opt = int(h48["bal_cut_opt"].sum())
    n48_mean_cut = float(h48["bal_cut_dual_lb"].mean())
    h48_bal = h48[h48["abs_magnetization"] == 0]
    n48_bal_cuts_ge_10 = bool((h48_bal["bal_cut_dual_lb"] >= 10).all()) if len(h48_bal) > 0 else False

    n64_conn_bip = int(((h64["n_components"] == 1) & h64["bipartite"] & (h64["frustrated_edges"] == 0)).sum())
    n64_m0 = int((h64["abs_magnetization"] == 0).sum())
    n64_cryst = int(h64["non_thin_flat_2d"].sum())
    n64_d4 = float(h64["frac_d4"].mean())
    n64_rms = float(h64["rms_kappa"].mean())
    n64_ds = float(h64["d_s_loc_15"].mean())
    n64_reeb = float(h64["reeb_1width"].mean())

    g_a3 = (
        (n36_cryst >= 5)
        and n36_m0_on_cryst
        and (n36_d4 >= 0.95)
        and (n36_rms <= 0.05)
        and (n48_d4 >= 0.92)
        and (n48_rms <= 0.095)
        and (n48_ds >= 1.65)
        and (n48_reeb >= 5.50)
        and (n48_milp_opt == 6)
        and (n48_mean_cut >= 10.5)
        and n48_bal_cuts_ge_10
        and (n64_conn_bip == 4)
        and (n64_m0 >= 2)
        and (n64_d4 >= 0.90)
        and (n64_ds >= 1.70)
        and (n64_reeb >= 6.00)
    )
    h99a_pass = g_a1 and g_a2 and g_a3

    # H099b (paired 16 runs: lambda_hremd_local_2d vs single_replica_local_ref)
    m0_wins = int(((h_core["abs_magnetization"] == 0) & (s_core["abs_magnetization"] > 0)).sum())
    m0_losses = int(((h_core["abs_magnetization"] > 0) & (s_core["abs_magnetization"] == 0)).sum())
    m0_p = (
        float(binomtest(m0_wins, m0_wins + m0_losses, 0.5, alternative="greater").pvalue)
        if (m0_wins + m0_losses) > 0
        else 1.0
    )

    d4_wins = int((h_core["frac_d4"] > s_core["frac_d4"] + 1e-12).sum())
    d4_losses = int((h_core["frac_d4"] + 1e-12 < s_core["frac_d4"]).sum())
    d4_p = (
        float(binomtest(d4_wins, d4_wins + d4_losses, 0.5, alternative="greater").pvalue)
        if (d4_wins + d4_losses) > 0
        else 1.0
    )

    s36_d4 = float(s36["frac_d4"].mean())
    s48_d4 = float(s48["frac_d4"].mean())
    s36_cryst = int(s36["non_thin_flat_2d"].sum())
    s48_cryst = int(s48["non_thin_flat_2d"].sum())
    h_pool_cryst = n36_cryst + n48_cryst
    s_pool_cryst = s36_cryst + s48_cryst
    h_pool_rms = float(h_core["rms_kappa"].mean())
    s_pool_rms = float(s_core["rms_kappa"].mean())

    h99b_pass = (
        (m0_p < 0.05)
        and (d4_p < 0.05)
        and (n36_d4 > s36_d4)
        and (n48_d4 > s48_d4)
        and (h_pool_cryst > s_pool_cryst)
        and (h_pool_rms < s_pool_rms)
    )

    # H099c (paired 10 runs vs spinless ctrl: N=36 s=0..5, N=48 s=0..3)
    ctrl_cryst = int(ctrl["perfect_flat_2d"].sum())
    ctrl_bip = int(ctrl["bipartite"].sum())
    h_c = pd.concat(
        [h36[h36["seed"].isin(range(6))], h48[h48["seed"].isin(range(4))]], ignore_index=True
    )
    c_c = pd.concat(
        [
            ctrl[ctrl["n"] == 36].sort_values("seed"),
            ctrl[ctrl["n"] == 48].sort_values("seed"),
        ],
        ignore_index=True,
    )
    bip_w = int((h_c["bipartite"] & (~c_c["bipartite"])).sum())
    bip_l = int(((~h_c["bipartite"]) & c_c["bipartite"]).sum())
    bip_p = (
        float(binomtest(bip_w, bip_w + bip_l, 0.5, alternative="greater").pvalue)
        if (bip_w + bip_l) > 0
        else 1.0
    )

    rms_w = int((h_c["rms_kappa"] + 1e-12 < c_c["rms_kappa"]).sum())
    rms_l = int((h_c["rms_kappa"] > c_c["rms_kappa"] + 1e-12).sum())
    rms_p = (
        float(binomtest(rms_w, rms_w + rms_l, 0.5, alternative="greater").pvalue)
        if (rms_w + rms_l) > 0
        else 1.0
    )

    h99c_pass = (
        (ctrl_cryst == 0)
        and (ctrl_bip == 0)
        and (bip_w == 10)
        and (bip_p < 0.002)
        and (rms_p < 0.05)
    )

    return {
        "H099a": {
            "pass": bool(h99a_pass),
            "all_connected_46_46": all_conn,
            "all_mag_gap_bounds_ok_46_46": all_gap_ok,
            "n36_m0_of_10": n36_m0,
            "n48_m0_of_6": n48_m0,
            "core_m0_of_16": core_m0,
            "core_bip_frust0_of_16": core_bip,
            "mean_swap_rates_n36": mean_sw36,
            "mean_swap_rates_n48": mean_sw48,
            "mean_swap_rates_n64": mean_sw64,
            "all_core_pairs_ge_010": all_core_pairs_ge_010,
            "n36_non_thin_crystals": n36_cryst,
            "n36_mean_frac_d4": n36_d4,
            "n36_mean_rms_kappa": n36_rms,
            "n48_non_thin_crystals": n48_cryst,
            "n48_mean_frac_d4": n48_d4,
            "n48_mean_rms_kappa": n48_rms,
            "n48_mean_d_s_loc_15": n48_ds,
            "n48_mean_reeb_1width": n48_reeb,
            "n48_milp_opt_of_6": n48_milp_opt,
            "n48_mean_bal_cut": n48_mean_cut,
            "n48_bal_cuts_ge_10": n48_bal_cuts_ge_10,
            "n64_conn_bip_of_4": n64_conn_bip,
            "n64_m0_of_4": n64_m0,
            "n64_non_thin_crystals": n64_cryst,
            "n64_mean_frac_d4": n64_d4,
            "n64_mean_rms_kappa": n64_rms,
            "n64_mean_d_s_loc_15": n64_ds,
            "n64_mean_reeb_1width": n64_reeb,
        },
        "H099b": {
            "pass": bool(h99b_pass),
            "hremd_m0_of_16": core_m0,
            "sref_m0_of_16": int((s_core["abs_magnetization"] == 0).sum()),
            "m0_wins": m0_wins,
            "m0_losses": m0_losses,
            "m0_sign_p": m0_p,
            "d4_wins": d4_wins,
            "d4_losses": d4_losses,
            "d4_sign_p": d4_p,
            "hremd_n36_d4": n36_d4,
            "sref_n36_d4": s36_d4,
            "hremd_n48_d4": n48_d4,
            "sref_n48_d4": s48_d4,
            "hremd_n36_cryst": n36_cryst,
            "sref_n36_cryst": s36_cryst,
            "hremd_pooled_cryst": h_pool_cryst,
            "sref_pooled_cryst": s_pool_cryst,
            "hremd_pooled_rms": h_pool_rms,
            "sref_pooled_rms": s_pool_rms,
        },
        "H099c": {
            "pass": bool(h99c_pass),
            "ctrl_crystals_of_10": ctrl_cryst,
            "ctrl_bipartite_of_10": ctrl_bip,
            "paired10_bip_wins": bip_w,
            "paired10_bip_p": bip_p,
            "paired10_rms_wins": rms_w,
            "paired10_rms_losses": rms_l,
            "paired10_rms_p": rms_p,
            "hremd_paired10_mean_rms": float(h_c["rms_kappa"].mean()),
            "ctrl_paired10_mean_rms": float(c_c["rms_kappa"].mean()),
        },
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=False)
    jobs: list[dict] = []
    for sp in ARM_SPECS:
        for s_idx in sp["seeds"]:
            jobs.append({"arm": sp["arm"], "n": sp["n"], "seed": s_idx})

    t_start = time.perf_counter()
    max_workers = 4
    rows: list[dict] = []
    graphs_npz: dict[str, np.ndarray] = {}

    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        futs = {ex.submit(run_single, j): j for j in jobs}
        done = 0
        for fut in as_completed(futs):
            row, A_u8, S_i8 = fut.result()
            rows.append(row)
            key = f"{row['arm']}_N{row['n']}_s{row['seed']}"
            graphs_npz[f"A_{key}"] = A_u8
            graphs_npz[f"S_{key}"] = S_i8
            done += 1
            print(
                f"[{done:02d}/{len(jobs)}] {key:38s} conn={row['n_components']==1} "
                f"bip={row['bipartite']} M={row['abs_magnetization']} d4={row['frac_d4']:.3f} "
                f"rms={row['rms_kappa']:.4f} cryst={row['non_thin_flat_2d']}({row['a01_key']}) "
                f"RT={row['round_trips']} dt={row['runtime_s']:.1f}s",
                flush=True,
            )

    wall_s = time.perf_counter() - t_start
    df = pd.DataFrame(rows)
    df["arm_ord"] = df["arm"].map(ARM_ORDER)
    df = df.sort_values(["arm_ord", "n", "seed"]).drop(columns=["arm_ord"]).reset_index(drop=True)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **graphs_npz)

    gates = evaluate_gates(df)
    summary = {
        "experiment": "EXP-070",
        "seed_stream": list(SEED_STREAM),
        "n_runs": len(df),
        "n_workers": max_workers,
        "wall_time_s": wall_s,
        "hremd_T0_main": HREMD_T0_MAIN,
        "hremd_T0_cool": HREMD_T0_COOL,
        "hremd_configs": {str(k): {**v, "lams": list(v["lams"])} for k, v in HREMD_CONFIGS.items()},
        "gates": gates,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nEXP-070 COMPLETE in {wall_s:.1f}s ({len(df)} runs)", flush=True)
    print(json.dumps(gates, indent=2), flush=True)


if __name__ == "__main__":
    main()
