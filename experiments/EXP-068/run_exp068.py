"""EXP-068: Frustration-Interpolating Strictly Local H-REMD — Breaking the
Magnetization-Defect Bottleneck Without Target-4, Tarjan/BFS, Global Moves, or Wolff.

Pre-registered in experiments/EXP-068/SPECIFICATION.md (commit b3fa27b).
Lean 4.37.1 kernel-verified companion theorem (31 total verified theorems):
  mathematics/proofs/universal_magnetization_gap_pt_theorem.md
  mathematics/lean/EmergenceProofs/MagnetizationEnergyGap.lean
Fresh disjoint seed stream: np.random.SeedSequence([68068, 139]).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-064"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix
from scipy.stats import binomtest

from emergence.layout3d import positions
import surface as a01_surface
from run_exp050 import (
    _compute_full_state,
    classify_flat_surface_strict,
    compute_reeb_1width,
    exact_local_spectral_dims,
)
from run_exp064 import _run_stage_unified_local_numba

OUT_DIR = ROOT / "results" / "EXP-068"
SEED_STREAM = (68068, 139)

J_ABS = 28.0
ALPHA_W = 4.0
GAMMA = 10.0
ETA = 2.0

HREMD_LAMS = (1.00, 0.35, 0.14, 0.065, 0.036, 0.024, 0.017, 0.012)
HREMD_T = 0.65
HREMD_ROUNDS = 65
HREMD_STEPS_PER_ROUND = 220
HREMD_SPIN_PICKS = 36
HREMD_P2 = 0.05
HREMD_P3 = 0.15

ARM_ORDER = {
    "hremd_wedge_local_2d": 0,
    "single_replica_wedge_local_ref": 1,
    "hremd_wedge_spinless_ctrl": 2,
}

ARM_SPECS: list[dict] = [
    {"arm": "hremd_wedge_local_2d", "n": 36, "seeds": list(range(10))},
    {"arm": "hremd_wedge_local_2d", "n": 48, "seeds": list(range(6))},
    {"arm": "single_replica_wedge_local_ref", "n": 36, "seeds": list(range(10))},
    {"arm": "single_replica_wedge_local_ref", "n": 48, "seeds": list(range(6))},
    {"arm": "hremd_wedge_spinless_ctrl", "n": 36, "seeds": list(range(6))},
    {"arm": "hremd_wedge_spinless_ctrl", "n": 48, "seeds": list(range(4))},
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


def frust_hremd_swap_log_accept(
    T_pt: float, J_abs: float, lam0: float, lam1: float, ef0: int, ef1: int
) -> float:
    """Exact Lean-4-verified frustration-H-REMD log-acceptance ratio.
    Matches Emergence.MagnetizationEnergyGap.frust_hremd_decomposition_and_swap:
      d_log = (1/T_pt) * 2 * J_abs * (lam0 - lam1) * (ef0 - ef1).
    """
    return (2.0 * J_abs / T_pt) * (lam0 - lam1) * float(ef0 - ef1)


def build_stage_b_schedule(n: int) -> list[tuple[str, float, int, int, float, float]]:
    """Pre-registered Stage B schedule shared identically by all 3 arms."""
    sched: list[tuple[str, float, int, int, float, float]] = [
        ("clean_1", 0.70, 6000, 6, 0.08, 0.25),
        ("clean_2", 0.55, 6000, 6, 0.04, 0.15),
    ]
    if n == 36:
        his = [0.64, 0.60, 0.56, 0.52, 0.48, 0.44, 0.40]
    elif n == 48:
        his = [0.66, 0.62, 0.58, 0.54, 0.50, 0.46, 0.42, 0.38]
    else:
        raise ValueError(f"Unsupported N={n}")
    for wi, hi in enumerate(his, start=1):
        sched.append((f"w{wi}_hi", float(hi), 10000, 4, 0.01, 0.06))
        for gi, tg in enumerate((0.46, 0.38, 0.30, 0.24), start=1):
            sched.append((f"w{wi}_g{gi}", float(tg), 16000, 4, 0.002, 0.025))
    sched.extend(
        [
            ("q_1", 0.12, 10000, 4, 0.001, 0.010),
            ("q_2", 0.04, 8000, 4, 0.001, 0.010),
        ]
    )
    return sched


def build_single_replica_phase0() -> list[tuple[str, float, int, int, float, float]]:
    """Exact EXP-064 Phase 0 schedule for single_replica_wedge_local_ref."""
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


def exact_min_bisection_optimal(A: np.ndarray, time_limit: float = 30.0) -> tuple[int, int, bool]:
    """Exact certified-optimal HiGHS MILP for minimum balanced bisection (|U| = N/2, x_0 = 0)."""
    n = int(A.shape[0])
    assert n % 2 == 0
    edges = [(i, j) for i in range(n) for j in range(i + 1, n) if A[i, j] > 0]
    m = len(edges)
    if m == 0:
        return 0, 0, True
    # Variables: x_0..x_{n-1} in {0,1} (with x_0 = 0 symmetry break), y_0..y_{m-1} in [0,1]
    n_vars = n + m
    c = np.zeros(n_vars, dtype=np.float64)
    c[n:] = 1.0
    integrality = np.zeros(n_vars, dtype=np.int8)
    integrality[:n] = 1
    lb = np.zeros(n_vars, dtype=np.float64)
    ub = np.ones(n_vars, dtype=np.float64)
    ub[0] = 0.0  # fix vertex 0 in side 0 without loss of generality

    rows, cols, vals = [], [], []
    lhs_list, rhs_list = [], []
    # Constraint 0: sum x_i == n/2
    for i in range(n):
        rows.append(0)
        cols.append(i)
        vals.append(1.0)
    lhs_list.append(float(n // 2))
    rhs_list.append(float(n // 2))
    r_idx = 1
    # For each edge e=(u,v): y_e - x_u + x_v >= 0 and y_e + x_u - x_v >= 0
    for e_idx, (u, v) in enumerate(edges):
        ye = n + e_idx
        rows.extend([r_idx, r_idx, r_idx])
        cols.extend([ye, u, v])
        vals.extend([1.0, -1.0, 1.0])
        lhs_list.append(0.0)
        rhs_list.append(np.inf)
        r_idx += 1

        rows.extend([r_idx, r_idx, r_idx])
        cols.extend([ye, u, v])
        vals.extend([1.0, 1.0, -1.0])
        lhs_list.append(0.0)
        rhs_list.append(np.inf)
        r_idx += 1

    M = csc_matrix((vals, (rows, cols)), shape=(r_idx, n_vars))
    cons = LinearConstraint(M, np.array(lhs_list), np.array(rhs_list))
    res = milp(
        c=c,
        integrality=integrality,
        bounds=Bounds(lb, ub),
        constraints=cons,
        options={"time_limit": float(time_limit), "mip_rel_gap": 0.0, "presolve": True},
    )
    if res.x is None:
        return -1, -1, False
    primal = int(round(float(res.fun)))
    opt = bool(res.status == 0)
    if opt:
        dual = primal
    else:
        dual = int(math.ceil(float(getattr(res, "mip_dual_bound", 0.0)) - 1e-6))
    return primal, dual, opt


def _snapshot_frame(
    A: np.ndarray,
    S: np.ndarray,
    kmat: np.ndarray,
    label: str,
    T_val: float,
    prev_pts: np.ndarray | None,
) -> tuple[dict, np.ndarray]:
    G = nx.from_numpy_array(A)
    raw_pts = positions(G, before=prev_pts)
    pts = raw_pts.copy()
    pts -= pts.mean(axis=0, keepdims=True)
    rmax = float(np.max(np.linalg.norm(pts, axis=1)))
    if rmax > 1e-9:
        pts /= rmax
    edges = []
    n = A.shape[0]
    sk2 = 0.0
    for u in range(n):
        for v in range(u + 1, n):
            if A[u, v] > 0:
                kv = float(kmat[u, v])
                edges.append([int(u), int(v), round(kv, 5)])
                sk2 += kv * kv
    m_e = max(1, len(edges))
    degs = A.sum(axis=1)
    frame = {
        "label": label,
        "T": round(float(T_val), 4),
        "pts": np.round(pts, 4).tolist(),
        "spins": S[0].astype(int).tolist(),
        "edges": edges,
        "rms_kappa": round(math.sqrt(sk2 / m_e), 5),
        "frac_d4": round(float(np.mean(degs == 4)), 4),
        "abs_mag": int(abs(int(S[0].sum()))),
        "bipartite": bool(nx.is_bipartite(G)),
        "connected": bool(nx.is_connected(G)),
    }
    return frame, raw_pts


def run_single(job: dict) -> tuple[dict, np.ndarray, np.ndarray, list[dict]]:
    arm = str(job["arm"])
    n = int(job["n"])
    seed_idx = int(job["seed"])
    record_movie = bool(job.get("record_movie", False))

    is_spinless = arm == "hremd_wedge_spinless_ctrl"
    use_hremd = arm in ("hremd_wedge_local_2d", "hremd_wedge_spinless_ctrl")
    J_target = 0.0 if is_spinless else -J_ABS
    mu_target = J_ABS if is_spinless else 0.0

    A0, S0 = make_paired_connected_er(n, seed_idx)
    rng = _run_rng(arm, n, seed_idx)

    t0 = time.perf_counter()
    tot_prop = 0
    tot_acc = 0
    movie_frames: list[dict] = []
    prev_pts: np.ndarray | None = None

    if record_movie:
        _, _, _, kmat0, _, _, _ = _compute_full_state(A0)
        fr0, prev_pts = _snapshot_frame(A0, S0, kmat0, "init", HREMD_T if use_hremd else 16.0, prev_pts)
        movie_frames.append(fr0)

    swap_rates: list[float] = []
    min_swap_rate = -1.0

    if use_hremd:
        R = len(HREMD_LAMS)
        reps = []
        for _ in range(R):
            Ar = A0.copy()
            Sr = S0.copy()
            A2r, adjr, degr, kmatr, sk2r, scr, _ = _compute_full_state(Ar)
            reps.append([Sr, Ar, A2r, adjr, degr, kmatr, float(sk2r), int(scr)])
        sw_acc = np.zeros(R - 1, dtype=np.int64)
        sw_tot = np.zeros(R - 1, dtype=np.int64)
        for rd in range(HREMD_ROUNDS):
            for r in range(R):
                lam = HREMD_LAMS[r]
                Jr = 0.0 if is_spinless else -lam * J_ABS
                mur = J_ABS if is_spinless else (1.0 - lam) * J_ABS
                Sr, Ar, A2r, adjr, degr, kmatr, sk2r, scr = reps[r]
                r_seed = np.uint64(rng.integers(1, 2**62, dtype=np.uint64))
                sk2r, scr, pr, ac, _ = _run_stage_unified_local_numba(
                    Sr, Ar, A2r, adjr, degr, kmatr, float(sk2r), int(scr),
                    Jr, mur, ALPHA_W, 0.0, GAMMA, ETA, HREMD_T,
                    HREMD_STEPS_PER_ROUND, HREMD_SPIN_PICKS, HREMD_P2, HREMD_P3, r_seed,
                )
                reps[r][6] = float(sk2r)
                reps[r][7] = int(scr)
                tot_prop += int(pr)
                tot_acc += int(ac)
            efs = [0 if is_spinless else _count_frustrated(rep[0], rep[3], rep[4]) for rep in reps]
            for r in range(rd % 2, R - 1, 2):
                d_log = (
                    0.0
                    if is_spinless
                    else frust_hremd_swap_log_accept(
                        HREMD_T, J_ABS, HREMD_LAMS[r], HREMD_LAMS[r + 1], efs[r], efs[r + 1]
                    )
                )
                sw_tot[r] += 1
                u_sw = float(rng.random())
                if d_log >= 0.0 or u_sw < math.exp(d_log):
                    reps[r], reps[r + 1] = reps[r + 1], reps[r]
                    efs[r], efs[r + 1] = efs[r + 1], efs[r]
                    sw_acc[r] += 1
            if record_movie and rd in (20, 42, HREMD_ROUNDS - 1):
                _, _, _, km_r, _, _, _ = _compute_full_state(reps[0][1])
                fr, prev_pts = _snapshot_frame(reps[0][1], reps[0][0], km_r, f"hremd_r{rd+1}", HREMD_T, prev_pts)
                movie_frames.append(fr)
        swap_rates = [round(float(sw_acc[i]) / max(1, int(sw_tot[i])), 4) for i in range(R - 1)]
        min_swap_rate = float(min(swap_rates))
        S, A, A2, adj, deg, kmat, sum_k2, sum_cong = reps[0]
    else:
        A = A0.copy()
        S = S0.copy()
        A2, adj, deg, kmat, sum_k2, sum_cong, _ = _compute_full_state(A)
        p0_sched = build_single_replica_phase0()
        for pi, (lbl, T_v, n_st, sp_v, p2_v, p3_v) in enumerate(p0_sched):
            r_seed = np.uint64(rng.integers(1, 2**62, dtype=np.uint64))
            sum_k2, sum_cong, pr, ac, _ = _run_stage_unified_local_numba(
                S, A, A2, adj, deg, kmat, float(sum_k2), int(sum_cong),
                J_target, mu_target, ALPHA_W, 0.0, GAMMA, ETA,
                float(T_v), int(n_st), int(sp_v), float(p2_v), float(p3_v), r_seed,
            )
            tot_prop += int(pr)
            tot_acc += int(ac)
            if record_movie and pi in (2, 4, len(p0_sched) - 1):
                _, _, _, km_r, _, _, _ = _compute_full_state(A)
                fr, prev_pts = _snapshot_frame(A, S, km_r, lbl, float(T_v), prev_pts)
                movie_frames.append(fr)

    stage_a_abs_mag = -1 if is_spinless else int(abs(int(S[0].sum())))
    stage_a_frust = -1 if is_spinless else int(_count_frustrated(S, adj, deg))

    # Stage B: Identical strictly local waves + quench on Replica 0 (exact J_target, mu_target)
    sb_sched = build_stage_b_schedule(n)
    L_b = len(sb_sched)
    sb_snaps = {L_b // 3, (2 * L_b) // 3, L_b - 1}
    for si, (lbl, T_v, n_st, sp_v, p2_v, p3_v) in enumerate(sb_sched):
        r_seed = np.uint64(rng.integers(1, 2**62, dtype=np.uint64))
        sum_k2, sum_cong, pr, ac, _ = _run_stage_unified_local_numba(
            S, A, A2, adj, deg, kmat, float(sum_k2), int(sum_cong),
            J_target, mu_target, ALPHA_W, 0.0, GAMMA, ETA,
            float(T_v), int(n_st), int(sp_v), float(p2_v), float(p3_v), r_seed,
        )
        tot_prop += int(pr)
        tot_acc += int(ac)
        if record_movie and si in sb_snaps:
            _, _, _, km_r, _, _, _ = _compute_full_state(A)
            fr, prev_pts = _snapshot_frame(A, S, km_r, lbl, float(T_v), prev_pts)
            movie_frames.append(fr)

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

    # Check Lean-4-verified Universal Non-Bipartite Magnetization Energy Gap bound:
    # H_{wedge+spin}(G, S) - N*f(4) >= 2*Delta*|M| + (2*|J| - Delta)*E_frust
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
    if is_conn and is_bip and frac_d4 == 1.0 and rms_k < 1e-9 and true_sc == 0:
        is_surf, _ = classify_flat_surface_strict(A)
        if is_surf:
            try:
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
            except Exception:
                perf_2d = False

    spec = exact_local_spectral_dims(A) if true_m > 0 else {"d_s_loc_15": 0.0}
    d_s_loc_15 = float(spec["d_s_loc_15"])
    reeb_w = int(compute_reeb_1width(G)) if is_conn else 0

    primal_ub, dual_lb, milp_opt = -1, -1, False
    if is_conn and n == 48 and arm == "hremd_wedge_local_2d":
        primal_ub, dual_lb, milp_opt = exact_min_bisection_optimal(A, time_limit=30.0)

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
        "min_swap_rate": min_swap_rate,
        "swap_rates_json": json.dumps(swap_rates),
        "proposals": tot_prop,
        "accepts": tot_acc,
        "runtime_s": runtime_s,
    }
    return row, A.astype(np.uint8), S.astype(np.int8), movie_frames


def evaluate_gates(df: pd.DataFrame) -> dict:
    hremd = df[df["arm"] == "hremd_wedge_local_2d"]
    sref = df[df["arm"] == "single_replica_wedge_local_ref"]
    ctrl = df[df["arm"] == "hremd_wedge_spinless_ctrl"]

    h36 = hremd[hremd["n"] == 36].sort_values("seed")
    h48 = hremd[hremd["n"] == 48].sort_values("seed")
    s36 = sref[sref["n"] == 36].sort_values("seed")
    s48 = sref[sref["n"] == 48].sort_values("seed")

    # Mean swap rate per adjacent pair across all 16 hremd_wedge_local_2d runs
    sr_mat = np.array([json.loads(x) for x in hremd["swap_rates_json"].tolist()], dtype=np.float64)
    mean_pair_swaps = [round(float(x), 4) for x in sr_mat.mean(axis=0)]
    all_pairs_gt_002 = bool(np.all(sr_mat.mean(axis=0) > 0.02))

    # H097a
    all_conn = bool((df["n_components"] == 1).all())
    all_gap_ok = bool(df["mag_gap_bound_ok"].all())
    g_a1 = all_conn and all_gap_ok

    pooled_m0 = int((hremd["abs_magnetization"] == 0).sum())
    pooled_bip = int((hremd["bipartite"] & (hremd["frustrated_edges"] == 0)).sum())
    g_a2 = (pooled_m0 >= 14) and (pooled_bip == 16) and all_pairs_gt_002

    n36_cryst = int(h36["non_thin_flat_2d"].sum())
    n36_m0_on_cryst = bool((h36[h36["non_thin_flat_2d"]]["abs_magnetization"] == 0).all()) if n36_cryst > 0 else True
    n36_d4 = float(h36["frac_d4"].mean())
    n48_cryst = int(h48["non_thin_flat_2d"].sum())
    n48_d4 = float(h48["frac_d4"].mean())
    n48_rms = float(h48["rms_kappa"].mean())
    n48_ds = float(h48["d_s_loc_15"].mean())
    n48_reeb = float(h48["reeb_1width"].mean())
    n48_milp_ok = int(((h48["bal_cut_opt"]) & (h48["bal_cut_dual_lb"] >= 10)).sum())
    g_a3 = (
        (n36_cryst >= 5)
        and n36_m0_on_cryst
        and (n36_d4 >= 0.94)
        and (n48_d4 >= 0.93)
        and (n48_rms <= 0.09)
        and (n48_ds >= 1.65)
        and (n48_reeb >= 5.50)
        and (n48_milp_ok == 6)
    )
    h97a_pass = g_a1 and g_a2 and g_a3

    # H097b (paired 16 runs: hremd vs single_replica_ref)
    h_p = pd.concat([h36, h48], ignore_index=True)
    s_p = pd.concat([s36, s48], ignore_index=True)
    m0_wins = int(((h_p["abs_magnetization"] == 0) & (s_p["abs_magnetization"] > 0)).sum())
    m0_losses = int(((h_p["abs_magnetization"] > 0) & (s_p["abs_magnetization"] == 0)).sum())
    m0_p = float(binomtest(m0_wins, m0_wins + m0_losses, 0.5, alternative="greater").pvalue) if (m0_wins + m0_losses) > 0 else 1.0

    d4_wins = int((h_p["frac_d4"] > s_p["frac_d4"] + 1e-12).sum())
    d4_losses = int((h_p["frac_d4"] + 1e-12 < s_p["frac_d4"]).sum())
    d4_p = float(binomtest(d4_wins, d4_wins + d4_losses, 0.5, alternative="greater").pvalue) if (d4_wins + d4_losses) > 0 else 1.0

    s36_d4 = float(s36["frac_d4"].mean())
    s48_d4 = float(s48["frac_d4"].mean())
    s36_cryst = int(s36["non_thin_flat_2d"].sum())
    s48_cryst = int(s48["non_thin_flat_2d"].sum())
    h_pool_cryst = n36_cryst + n48_cryst
    s_pool_cryst = s36_cryst + s48_cryst
    h97b_pass = (
        (m0_p < 0.05)
        and (d4_p < 0.05)
        and (n36_d4 > s36_d4)
        and (n48_d4 > s48_d4)
        and (n36_cryst > s36_cryst)
        and (h_pool_cryst > s_pool_cryst)
    )

    # H097c (paired 10 runs vs spinless ctrl: N=36 s=0..5, N=48 s=0..3)
    ctrl_cryst = int(ctrl["non_thin_flat_2d"].sum())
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
    bip_p = float(binomtest(bip_w, bip_w + bip_l, 0.5, alternative="greater").pvalue) if (bip_w + bip_l) > 0 else 1.0

    rms_w = int((h_c["rms_kappa"] + 1e-12 < c_c["rms_kappa"]).sum())
    rms_l = int((h_c["rms_kappa"] > c_c["rms_kappa"] + 1e-12).sum())
    rms_p = float(binomtest(rms_w, rms_w + rms_l, 0.5, alternative="greater").pvalue) if (rms_w + rms_l) > 0 else 1.0

    h97c_pass = (ctrl_cryst == 0) and (ctrl_bip == 0) and (bip_w == 10) and (bip_p < 0.002) and (rms_p < 0.05)

    return {
        "H097a": {
            "pass": bool(h97a_pass),
            "all_connected_42_42": all_conn,
            "all_mag_gap_bounds_ok_42_42": all_gap_ok,
            "pooled_m0_of_16": pooled_m0,
            "pooled_bip_frust0_of_16": pooled_bip,
            "mean_pair_swap_rates": mean_pair_swaps,
            "all_pairs_gt_002": all_pairs_gt_002,
            "n36_non_thin_crystals": n36_cryst,
            "n36_mean_frac_d4": n36_d4,
            "n48_non_thin_crystals": n48_cryst,
            "n48_mean_frac_d4": n48_d4,
            "n48_mean_rms_kappa": n48_rms,
            "n48_mean_d_s_loc_15": n48_ds,
            "n48_mean_reeb_1width": n48_reeb,
            "n48_milp_opt_ge_10": n48_milp_ok,
        },
        "H097b": {
            "pass": bool(h97b_pass),
            "hremd_m0_of_16": pooled_m0,
            "sref_m0_of_16": int((s_p["abs_magnetization"] == 0).sum()),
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
        },
        "H097c": {
            "pass": bool(h97c_pass),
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
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs: list[dict] = []
    for sp in ARM_SPECS:
        for s_idx in sp["seeds"]:
            jobs.append(
                {
                    "arm": sp["arm"],
                    "n": sp["n"],
                    "seed": s_idx,
                    "record_movie": (sp["n"] == 36 and s_idx == 0),
                }
            )

    t_start = time.perf_counter()
    max_workers = 4
    rows: list[dict] = []
    graphs_npz: dict[str, np.ndarray] = {}
    movies: dict[str, list[dict]] = {}

    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        futs = {ex.submit(run_single, j): j for j in jobs}
        done = 0
        for fut in as_completed(futs):
            row, A_u8, S_i8, mframes = fut.result()
            rows.append(row)
            key = f"{row['arm']}_N{row['n']}_s{row['seed']}"
            graphs_npz[f"A_{key}"] = A_u8
            graphs_npz[f"S_{key}"] = S_i8
            if mframes:
                movies[key] = mframes
            done += 1
            print(
                f"[{done:02d}/{len(jobs)}] {key:38s} conn={row['n_components']==1} "
                f"bip={row['bipartite']} M={row['abs_magnetization']} d4={row['frac_d4']:.3f} "
                f"rms={row['rms_kappa']:.4f} cryst={row['non_thin_flat_2d']}({row['a01_key']}) "
                f"dt={row['runtime_s']:.1f}s",
                flush=True,
            )

    wall_s = time.perf_counter() - t_start
    df = pd.DataFrame(rows)
    df["arm_ord"] = df["arm"].map(ARM_ORDER)
    df = df.sort_values(["arm_ord", "n", "seed"]).drop(columns=["arm_ord"]).reset_index(drop=True)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **graphs_npz)
    (OUT_DIR / "movie_trajectories.json").write_text(json.dumps(movies), encoding="utf-8")

    gates = evaluate_gates(df)
    summary = {
        "experiment": "EXP-068",
        "seed_stream": list(SEED_STREAM),
        "n_runs": len(df),
        "n_workers": max_workers,
        "wall_time_s": wall_s,
        "hremd_lams": list(HREMD_LAMS),
        "hremd_T": HREMD_T,
        "hremd_rounds": HREMD_ROUNDS,
        "gates": gates,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nEXP-068 COMPLETE in {wall_s:.1f}s ({len(df)} runs)", flush=True)
    print(json.dumps(gates, indent=2), flush=True)


if __name__ == "__main__":
    main()
