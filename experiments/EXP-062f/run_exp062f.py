"""EXP-062f: 2x2 Crossed Factorial Separation of Positive-Curvature Stiffness (alpha_+)
and Neighbor Averaging (t), Connected Q4-Handle Stabilization, Literal Same-Walker
Round-Trip Logging, and Coarsening/Seed-Dependence Audit (H104a, H104b, H104c).

Author: Aleksandr Safronov, in collaboration with AI.
Pre-registered in experiments/EXP-062f/SPECIFICATION.md (commit 617a05c).
Fresh unseen evaluation seed stream: np.random.SeedSequence([62066, 409]).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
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
os.environ["NUMBA_CACHE_DIR"] = str(Path(tempfile.gettempdir()) / "nb_exp062d")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-062d"))

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import binomtest, wilcoxon

import run_exp062d as core

OUT_DIR = ROOT / "results" / "EXP-062f"
SEED_STREAM = (62066, 409)

# Smooth 16-replica coupling ladder refined in the low-B transition region
FRAC_16: tuple[float, ...] = (
    1.000, 0.935, 0.870, 0.805, 0.740, 0.675, 0.605, 0.535,
    0.460, 0.385, 0.310, 0.240, 0.175, 0.115, 0.055, 0.000,
)

REMD_BURN_ROUNDS = 1600
REMD_BURN_STEPS_PER_ROUND = 20
N_EQ_SAMPLES = 40
REMD_SAMPLE_ROUNDS_PER_SNAP = 10
REMD_SAMPLE_STEPS_PER_ROUND = 20

FROZEN_FLAT_EQ_SAMPLES = 120
FROZEN_FLAT_ROUNDS_PER_SNAP = 8


def make_B_ladder_16(B0: float) -> np.ndarray:
    return np.array([float(B0) * f for f in FRAC_16], dtype=np.float64)


def make_paired_initial_state_062f(n: int, seed_idx: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 100, n, seed_idx])
    rng = np.random.default_rng(ss)
    p = 4.5 / (n - 1)
    while True:
        R = rng.random((n, n))
        A = np.triu((R < p).astype(np.int8), k=1)
        A = (A + A.T).astype(np.int8)
        if nx.is_connected(nx.from_numpy_array(A)):
            break
    S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n)).astype(np.int8)
    phi = np.zeros(n, dtype=np.int8)
    phi[rng.choice(n, size=2, replace=False)] = 1
    return A, S, phi


def derive_slot_seed_u64_062f(arm_id: int, n: int, seed_idx: int, slot: int) -> np.uint64:
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 9200 + arm_id, n, seed_idx, slot])
    return np.uint64(int(ss.generate_state(1, dtype=np.uint64)[0]))


def derive_swap_rng_062f(arm_id: int, n: int, seed_idx: int) -> np.random.Generator:
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 9200 + arm_id, n, seed_idx, 99])
    return np.random.default_rng(ss)


def update_literal_round_trips(reps: list[dict], w_state: list[int], w_trips: list[int]) -> None:
    """Literal per-walker state machine counting complete 0->K-1->0 and K-1->0->K-1 trips."""
    K = len(reps)
    for slot, flag in ((0, 1), (K - 1, -1)):
        wid = int(reps[slot]["wid"])
        st = w_state[wid]
        if flag == 1:  # walker is currently at slot 0 (target B = B0)
            if st == 0:
                w_state[wid] = 1
            elif st == 2:
                w_trips[wid] += 1
                w_state[wid] = 1
            elif st == -1:
                w_state[wid] = -2
        else:  # walker is currently at slot K-1 (uncoupled B = 0)
            if st == 0:
                w_state[wid] = -1
            elif st == -2:
                w_trips[wid] += 1
                w_state[wid] = -1
            elif st == 1:
                w_state[wid] = 2


def run_ghremd_round_062f(
    reps: list[dict],
    ridx: int,
    n_steps: int,
    B_ladder: np.ndarray,
    t_mix: float,
    T0: float,
    p2: float,
    p3: float,
    J: float,
    lam4: float,
    gamma: float,
    alpha_pos: float,
    eta: float,
    spin_picks: int,
    matter_picks: int,
    rng_sw: np.random.Generator,
    w_state: list[int],
    w_trips: list[int],
    gap_prop: np.ndarray,
    gap_acc: np.ndarray,
    do_graph: int = 1,
) -> tuple[int, int, int, int]:
    K = len(reps)
    ga0 = 0
    ma_tot = 0
    for r in range(K):
        rep = reps[r]
        sk2, skp, sphi, sc, _, g_acc, m_acc, rs_new = core._run_stage_eh_stabilized_numba(
            rep["S"], rep["phi"], rep["A"], rep["A2"], rep["adj"], rep["deg"], rep["kmat"],
            rep["sk2"], rep["skp"], rep["sum_phiRbar"], rep["sc"],
            J, lam4, gamma, alpha_pos, eta,
            float(B_ladder[r]), t_mix, T0, n_steps, spin_picks, matter_picks, do_graph, p2, p3,
            np.uint64(rep["rs"]),
        )
        rep["sk2"] = float(sk2)
        rep["skp"] = float(skp)
        rep["sum_phiRbar"] = float(sphi)
        rep["sc"] = int(sc)
        rep["rs"] = np.uint64(rs_new)
        if r == 0:
            ga0 += int(g_acc)
        ma_tot += int(m_acc)

    beta0 = 1.0 / float(T0)
    sp = 0
    sa = 0
    parity = ridx & 1
    for i in range(parity, K - 1, 2):
        j = i + 1
        sp += 1
        gap_prop[i] += 1
        arg = beta0 * (float(B_ladder[i]) - float(B_ladder[j])) * (
            reps[j]["sum_phiRbar"] - reps[i]["sum_phiRbar"]
        )
        if arg >= 0.0 or rng_sw.random() < math.exp(arg):
            reps[i], reps[j] = reps[j], reps[i]
            sa += 1
            gap_acc[i] += 1

    update_literal_round_trips(reps, w_state, w_trips)
    return ga0, ma_tot, sp, sa


def run_dynamic_062f(task: dict) -> dict:
    arm = str(task["arm"])
    arm_id = int(task["arm_id"])
    n = int(task["n"])
    seed_idx = int(task["seed_idx"])
    B0 = float(task["B0"])
    t_mix = float(task["t_mix"])
    alpha_pos = float(task["alpha_pos"])
    B_ladder = make_B_ladder_16(B0)
    K = len(B_ladder)

    t0 = time.perf_counter()
    A, S, phi = make_paired_initial_state_062f(n, seed_idx)
    A2, adj, deg, kmat, sk2, skp, sc, _ = core._compute_full_state_stabilized(A)
    sum_phiRbar = core._eval_phi_Rbar_exact(phi, adj, deg, kmat, t_mix)
    rs_pre = derive_slot_seed_u64_062f(arm_id, n, seed_idx, 0)

    total_graph_acc = 0
    total_matter_acc = 0
    for _, T, n_steps, p2, p3 in core.PRE_SCHEDULE:
        sk2, skp, sum_phiRbar, sc, _, g_acc, m_acc, rs_pre = core._run_stage_eh_stabilized_numba(
            S, phi, A, A2, adj, deg, kmat, sk2, skp, sum_phiRbar, sc,
            core.J_SPIN, core.LAM4, core.GAMMA, alpha_pos, core.ETA,
            0.0, t_mix, T, n_steps, core.SPIN_PICKS, core.MATTER_PICKS, 1, p2, p3,
            np.uint64(rs_pre),
        )
        rs_pre = np.uint64(rs_pre)
        total_graph_acc += int(g_acc)
        total_matter_acc += int(m_acc)

    reps: list[dict] = []
    for r in range(K):
        reps.append({
            "A": A.copy(), "S": S.copy(), "phi": phi.copy(),
            "A2": A2.copy(), "adj": adj.copy(), "deg": deg.copy(), "kmat": kmat.copy(),
            "sk2": float(sk2), "skp": float(skp), "sum_phiRbar": float(sum_phiRbar), "sc": int(sc),
            "rs": derive_slot_seed_u64_062f(arm_id, n, seed_idx, r + 1),
            "wid": r,
        })
    rng_sw = derive_swap_rng_062f(arm_id, n, seed_idx)
    w_state = [0] * K
    w_state[0] = 1
    w_state[K - 1] = -1
    w_trips = [0] * K
    gap_prop = np.zeros(K - 1, dtype=np.int64)
    gap_acc = np.zeros(K - 1, dtype=np.int64)
    pt_swap_prop = 0
    pt_swap_acc = 0

    for ridx in range(REMD_BURN_ROUNDS):
        ga0, ma_t, sp, sa = run_ghremd_round_062f(
            reps, ridx, REMD_BURN_STEPS_PER_ROUND, B_ladder, t_mix, core.T0,
            core.P2_REMD, core.P3_REMD, core.J_SPIN, core.LAM4, core.GAMMA,
            alpha_pos, core.ETA, core.SPIN_PICKS, core.MATTER_PICKS,
            rng_sw, w_state, w_trips, gap_prop, gap_acc,
        )
        total_graph_acc += ga0
        total_matter_acc += ma_t
        pt_swap_prop += sp
        pt_swap_acc += sa

    eq_graph_acc = 0
    snaps: list[dict] = []
    max_inc_err = 0.0
    for sidx in range(N_EQ_SAMPLES):
        for kidx in range(REMD_SAMPLE_ROUNDS_PER_SNAP):
            ga0, ma_t, sp, sa = run_ghremd_round_062f(
                reps, REMD_BURN_ROUNDS + sidx * REMD_SAMPLE_ROUNDS_PER_SNAP + kidx,
                REMD_SAMPLE_STEPS_PER_ROUND, B_ladder, t_mix, core.T0,
                core.P2_REMD, core.P3_REMD, core.J_SPIN, core.LAM4, core.GAMMA,
                alpha_pos, core.ETA, core.SPIN_PICKS, core.MATTER_PICKS,
                rng_sw, w_state, w_trips, gap_prop, gap_acc,
            )
            eq_graph_acc += ga0
            total_graph_acc += ga0
            total_matter_acc += ma_t
            pt_swap_prop += sp
            pt_swap_acc += sa
        rep0 = reps[0]
        snap = core._snapshot_metrics(rep0["A"], rep0["S"], rep0["phi"], rep0["kmat"], t_mix)
        snap["is_bip"] = int(nx.is_bipartite(nx.from_numpy_array(rep0["A"])))
        snaps.append(snap)
        # Check exact vs incremental Hamiltonian on EVERY snapshot (40/40)
        H_ex, _, _, _, _, _, _ = core.total_eh_stabilized_energy(
            rep0["A"], rep0["S"], rep0["phi"],
            core.J_SPIN, core.LAM4, core.GAMMA, alpha_pos, core.ETA, B0, t_mix,
        )
        H_inc = core.replica_H(
            rep0["A"], rep0["S"], rep0["deg"],
            rep0["sk2"], rep0["skp"], rep0["sum_phiRbar"], rep0["sc"],
            core.J_SPIN, core.LAM4, core.GAMMA, alpha_pos, core.ETA, B0,
        )
        max_inc_err = max(max_inc_err, abs(H_ex - H_inc))

    rep0 = reps[0]
    Af, Sf, phif = rep0["A"], rep0["S"], rep0["phi"]
    H_final, sk2_f, skp_f, sphi_f, sc_f, R_vec_f, Rbar_vec_f = core.total_eh_stabilized_energy(
        Af, Sf, phif, core.J_SPIN, core.LAM4, core.GAMMA, alpha_pos, core.ETA, B0, t_mix
    )
    Gf = nx.from_numpy_array(Af)
    n_comp = nx.number_connected_components(Gf)
    tri_final = int(sum(nx.triangles(Gf).values()) // 3)
    occ_f = np.where(phif == 1)[0]
    d12_final = (
        int(nx.shortest_path_length(Gf, int(occ_f[0]), int(occ_f[1])))
        if (len(occ_f) == 2 and n_comp == 1)
        else -1
    )

    half = N_EQ_SAMPLES // 2
    early = snaps[:half]
    late = snaps[half:]
    d12_early = float(np.mean([s["d12"] for s in early]))
    d12_late = float(np.mean([s["d12"] for s in late]))
    P1_early = float(np.mean([s["p1"] for s in early]))
    P1_late = float(np.mean([s["p1"] for s in late]))
    skp_early = float(np.mean([s["sum_kp"] for s in early]))
    skp_late = float(np.mean([s["sum_kp"] for s in late]))
    gap_rates = gap_acc / np.maximum(1, gap_prop)

    row = {
        "arm": arm, "arm_id": arm_id, "n": n, "seed_idx": seed_idx, "n_part": 2,
        "B0": B0, "t_mix": t_mix, "alpha_pos": alpha_pos,
        "n_comp": int(n_comp), "n_part_final": int(np.sum(phif)),
        "is_bipartite_final": int(nx.is_bipartite(Gf)),
        "frac_bipartite_snaps": float(np.mean([s["is_bip"] for s in snaps])),
        "tri_final": tri_final,
        "d12_final": d12_final, "H_final": float(H_final), "sk2_final": float(sk2_f),
        "skp_final": float(skp_f), "sum_phiRbar_final": float(sphi_f), "cong_final": int(sc_f),
        "max_inc_err": float(max_inc_err),
        "frac_d4": float(np.mean([s["frac_d4"] for s in snaps])),
        "deg_matter": float(np.mean([s["deg_matter"] for s in snaps])),
        "bulk_rms_kappa": float(np.mean([s["bulk_rms_kappa"] for s in snaps])),
        "tri_ratio": float(np.mean([s["tri_ratio"] for s in snaps])),
        "sum_kappa_pos": float(np.mean([s["sum_kp"] for s in snaps])),
        "R_matter": float(np.mean([s["R_matter"] for s in snaps])),
        "Rbar_matter": float(np.mean([s["Rbar_matter"] for s in snaps])),
        "R_bulk": float(np.mean([s["R_bulk"] for s in snaps])),
        "mean_d12": float(np.mean([s["d12"] for s in snaps])),
        "mean_P1": float(np.mean([s["p1"] for s in snaps])),
        "mean_Ple2": float(np.mean([s["ple2"] for s in snaps])),
        "d12_early": d12_early, "d12_late": d12_late, "d12_drift": d12_late - d12_early,
        "P1_early": P1_early, "P1_late": P1_late, "P1_drift": P1_late - P1_early,
        "skp_early": skp_early, "skp_late": skp_late, "skp_drift": skp_late - skp_early,
        "eq_graph_acc": int(eq_graph_acc), "total_graph_acc": int(total_graph_acc),
        "total_matter_acc": int(total_matter_acc),
        "pt_swap_prop": int(pt_swap_prop), "pt_swap_acc": int(pt_swap_acc),
        "pt_swap_rate": float(pt_swap_acc) / float(max(1, pt_swap_prop)),
        "min_gap_swap_rate": float(np.min(gap_rates)),
        "max_gap_swap_rate": float(np.max(gap_rates)),
        "literal_round_trips": int(sum(w_trips)),
        "walkers_completing_trip": int(sum(1 for x in w_trips if x > 0)),
        "runtime_s": float(time.perf_counter() - t0),
    }
    return {"row": row, "key": f"{arm}_N{n}_s{seed_idx}", "A": Af, "S": Sf, "phi": phif, "R": R_vec_f, "Rbar": Rbar_vec_f}


def run_frozen_flat_062f(task: dict) -> dict:
    arm = str(task["arm"])
    arm_id = int(task["arm_id"])
    n = int(task["n"])
    seed_idx = int(task["seed_idx"])
    B0 = float(task["B0"])
    t_mix = float(task["t_mix"])
    alpha_pos = float(task["alpha_pos"])
    B_ladder = make_B_ladder_16(B0)
    K = len(B_ladder)
    t0 = time.perf_counter()

    A = core.make_canonical_torus(n)
    _, S, phi0 = make_paired_initial_state_062f(n, seed_idx)
    S = S.copy()
    phi = phi0.copy()
    G = nx.from_numpy_array(A)
    dist_all = dict(nx.all_pairs_shortest_path_length(G))

    A2, adj0, deg0, kmat0, sk2_0, skp_0, sc_0, _ = core._compute_full_state_stabilized(A)
    sum_phiRbar0 = core._eval_phi_Rbar_exact(phi, adj0, deg0, kmat0, t_mix)

    reps: list[dict] = []
    for r in range(K):
        reps.append({
            "A": A, "S": S, "phi": phi.copy(),
            "A2": A2, "adj": adj0, "deg": deg0, "kmat": kmat0,
            "sk2": float(sk2_0), "skp": float(skp_0), "sum_phiRbar": float(sum_phiRbar0), "sc": int(sc_0),
            "rs": derive_slot_seed_u64_062f(arm_id, n, seed_idx, r + 1),
            "wid": r,
        })
    rng_sw = derive_swap_rng_062f(arm_id, n, seed_idx)
    w_state = [0] * K
    w_state[0] = 1
    w_state[K - 1] = -1
    w_trips = [0] * K
    gap_prop = np.zeros(K - 1, dtype=np.int64)
    gap_acc = np.zeros(K - 1, dtype=np.int64)
    total_matter_acc = 0
    pt_swap_prop = 0
    pt_swap_acc = 0

    for ridx in range(core.FROZEN_REMD_BURN_ROUNDS):
        _, ma_t, sp, sa = run_ghremd_round_062f(
            reps, ridx, core.FROZEN_REMD_STEPS_PER_ROUND, B_ladder, t_mix, core.T0,
            0.0, 0.0, 0.0, core.LAM4, core.GAMMA, alpha_pos, core.ETA,
            0, core.MATTER_PICKS, rng_sw, w_state, w_trips, gap_prop, gap_acc, do_graph=0,
        )
        total_matter_acc += ma_t
        pt_swap_prop += sp
        pt_swap_acc += sa

    d12_list: list[float] = []
    p1_list: list[float] = []
    ple2_list: list[float] = []
    for sidx in range(FROZEN_FLAT_EQ_SAMPLES):
        for kidx in range(FROZEN_FLAT_ROUNDS_PER_SNAP):
            _, ma_t, sp, sa = run_ghremd_round_062f(
                reps, core.FROZEN_REMD_BURN_ROUNDS + sidx * FROZEN_FLAT_ROUNDS_PER_SNAP + kidx,
                core.FROZEN_REMD_STEPS_PER_ROUND, B_ladder, t_mix, core.T0,
                0.0, 0.0, 0.0, core.LAM4, core.GAMMA, alpha_pos, core.ETA,
                0, core.MATTER_PICKS, rng_sw, w_state, w_trips, gap_prop, gap_acc, do_graph=0,
            )
            total_matter_acc += ma_t
            pt_swap_prop += sp
            pt_swap_acc += sa
        occ = np.where(reps[0]["phi"] == 1)[0]
        d = int(dist_all[int(occ[0])][int(occ[1])])
        d12_list.append(float(d))
        p1_list.append(1.0 if d == 1 else 0.0)
        ple2_list.append(1.0 if d <= 2 else 0.0)

    phif = reps[0]["phi"]
    occ_f = np.where(phif == 1)[0]
    d12_final = int(dist_all[int(occ_f[0])][int(occ_f[1])])
    H_final, sk2_f, skp_f, sphi_f, sc_f, R_vec_f, Rbar_vec_f = core.total_eh_stabilized_energy(
        A, S, phif, core.J_SPIN, core.LAM4, core.GAMMA, alpha_pos, core.ETA, B0, t_mix
    )
    half = FROZEN_FLAT_EQ_SAMPLES // 2
    gap_rates = gap_acc / np.maximum(1, gap_prop)
    row = {
        "arm": arm, "arm_id": arm_id, "n": n, "seed_idx": seed_idx, "n_part": 2,
        "B0": B0, "t_mix": t_mix, "alpha_pos": alpha_pos,
        "n_comp": 1, "n_part_final": int(np.sum(phif)),
        "is_bipartite_final": 1, "frac_bipartite_snaps": 1.0,
        "tri_final": 0, "d12_final": d12_final,
        "H_final": float(H_final), "sk2_final": float(sk2_f),
        "skp_final": float(skp_f), "sum_phiRbar_final": float(sphi_f), "cong_final": int(sc_f),
        "max_inc_err": 0.0,
        "frac_d4": 1.0, "deg_matter": 4.0, "bulk_rms_kappa": 0.0, "tri_ratio": 0.0,
        "sum_kappa_pos": 0.0, "R_matter": 0.0, "Rbar_matter": 0.0, "R_bulk": 0.0,
        "mean_d12": float(np.mean(d12_list)),
        "mean_P1": float(np.mean(p1_list)),
        "mean_Ple2": float(np.mean(ple2_list)),
        "d12_early": float(np.mean(d12_list[:half])),
        "d12_late": float(np.mean(d12_list[half:])),
        "d12_drift": float(np.mean(d12_list[half:]) - np.mean(d12_list[:half])),
        "P1_early": float(np.mean(p1_list[:half])),
        "P1_late": float(np.mean(p1_list[half:])),
        "P1_drift": float(np.mean(p1_list[half:]) - np.mean(p1_list[:half])),
        "skp_early": 0.0, "skp_late": 0.0, "skp_drift": 0.0,
        "eq_graph_acc": 0, "total_graph_acc": 0, "total_matter_acc": int(total_matter_acc),
        "pt_swap_prop": int(pt_swap_prop), "pt_swap_acc": int(pt_swap_acc),
        "pt_swap_rate": float(pt_swap_acc) / float(max(1, pt_swap_prop)),
        "min_gap_swap_rate": float(np.min(gap_rates)),
        "max_gap_swap_rate": float(np.max(gap_rates)),
        "literal_round_trips": int(sum(w_trips)),
        "walkers_completing_trip": int(sum(1 for x in w_trips if x > 0)),
        "runtime_s": float(time.perf_counter() - t0),
    }
    return {"row": row, "key": f"{arm}_N{n}_s{seed_idx}", "A": A, "S": S, "phi": phif, "R": R_vec_f, "Rbar": Rbar_vec_f}


def _dispatch_task(task: dict) -> dict:
    ckpt_dir = task.get("_ckpt_dir")
    key = f"{task['arm']}_N{int(task['n'])}_s{int(task['seed_idx'])}"
    if ckpt_dir:
        cpath = Path(ckpt_dir) / f"{key}.json"
        npath = Path(ckpt_dir) / f"{key}.npz"
        if cpath.exists() and npath.exists():
            row = json.loads(cpath.read_text(encoding="utf-8"))
            with np.load(npath) as d:
                return {"row": row, "key": key, "A": d["A"], "S": d["S"], "phi": d["phi"], "R": d["R"], "Rbar": d["Rbar"]}
    res = run_frozen_flat_062f(task) if task["arm"] == "frozen_flat_2p" else run_dynamic_062f(task)
    if ckpt_dir:
        Path(ckpt_dir).mkdir(parents=True, exist_ok=True)
        cpath = Path(ckpt_dir) / f"{key}.json"
        npath = Path(ckpt_dir) / f"{key}.npz"
        np.savez_compressed(npath, A=res["A"], S=res["S"], phi=res["phi"], R=res["R"], Rbar=res["Rbar"])
        cpath.write_text(json.dumps(res["row"], sort_keys=True), encoding="utf-8")
    return res


def _paired_stats(a: np.ndarray, b: np.ndarray, direction: str) -> dict:
    """Compare paired vectors a vs b. direction='lt' tests a < b; 'gt' tests a > b."""
    diff = a - b
    wins = int(np.sum(diff < 0.0)) if direction == "lt" else int(np.sum(diff > 0.0))
    ties = int(np.sum(diff == 0.0))
    n = int(len(diff))
    sign_p = float(binomtest(wins, n - ties, 0.5, alternative="two-sided").pvalue) if (n - ties) > 0 else 1.0
    nz = diff[diff != 0.0]
    w_p = float(wilcoxon(nz, alternative="two-sided", method="exact").pvalue) if len(nz) > 0 else 1.0
    return {
        "n": n, "wins": wins, "ties": ties,
        "mean_diff": float(np.mean(diff)), "median_diff": float(np.median(diff)),
        "sign_p": sign_p, "wilcoxon_p": w_p,
    }


def _one_sample_stats(v: np.ndarray, direction: str) -> dict:
    wins = int(np.sum(v < 0.0)) if direction == "lt" else int(np.sum(v > 0.0))
    ties = int(np.sum(v == 0.0))
    n = int(len(v))
    sign_p = float(binomtest(wins, n - ties, 0.5, alternative="two-sided").pvalue) if (n - ties) > 0 else 1.0
    nz = v[v != 0.0]
    w_p = float(wilcoxon(nz, alternative="two-sided", method="exact").pvalue) if len(nz) > 0 else 1.0
    # 18-fold Leave-One-Seed-Out worst-case Wilcoxon p
    loso_p = []
    loso_means = []
    for i in range(n):
        sub = np.delete(v, i)
        loso_means.append(float(np.mean(sub)))
        sub_nz = sub[sub != 0.0]
        p_i = float(wilcoxon(sub_nz, alternative="two-sided", method="exact").pvalue) if len(sub_nz) > 0 else 1.0
        loso_p.append(p_i)
    return {
        "n": n, "wins": wins, "ties": ties,
        "mean": float(np.mean(v)), "median": float(np.median(v)), "sd": float(np.std(v, ddof=1)),
        "sign_p": sign_p, "wilcoxon_p": w_p,
        "loso_max_wilcoxon_p": float(max(loso_p)),
        "loso_min_mean": float(min(loso_means)),
        "loso_max_mean": float(max(loso_means)),
    }


def _bootstrap_ci(vals: np.ndarray, seed: int, n_boot: int = 10000) -> list[float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return [float(lo), float(hi)]


def evaluate_exp062f(df: pd.DataFrame) -> dict:
    # Align all arms on identical (n, seed_idx) pair order (18 paired seeds)
    pairs = [(36, s) for s in range(10)] + [(48, s) for s in range(8)]

    def vec(arm: str, col: str) -> np.ndarray:
        sub = df[df["arm"] == arm].set_index(["n", "seed_idx"])
        return np.array([float(sub.loc[p, col]) for p in pairs], dtype=np.float64)

    def arm_size_mean(arm: str, n: int, col: str) -> float:
        return float(df[(df["arm"] == arm) & (df["n"] == n)][col].mean())

    # 2x2 factorial contrasts
    factorial = {}
    for col in ("mean_d12", "mean_P1", "mean_Ple2", "sum_kappa_pos"):
        v00 = vec("cell_a0_t0", col)
        v01 = vec("cell_a0_t23", col)
        v10 = vec("cell_a3_t0", col)
        v11 = vec("cell_a3_t23", col)
        me_t = 0.5 * ((v01 - v00) + (v11 - v10))
        me_a = 0.5 * ((v10 - v00) + (v11 - v01))
        inter = (v11 - v10) - (v01 - v00)
        dir_t = "lt" if col == "mean_d12" else "gt"
        dir_a = "lt" if col in ("mean_d12", "sum_kappa_pos") else "gt"
        factorial[col] = {
            "ME_t": _one_sample_stats(me_t, dir_t),
            "ME_alpha": _one_sample_stats(me_a, dir_a),
            "INT_alpha_t": {
                "mean": float(np.mean(inter)),
                "median": float(np.median(inter)),
                "sd": float(np.std(inter, ddof=1)),
            },
            "simple_t_at_a3": _paired_stats(v11, v10, dir_t),
            "simple_t_at_a0": _paired_stats(v01, v00, dir_t),
            "simple_a_at_t23": _paired_stats(v11, v01, dir_a),
            "simple_a_at_t0": _paired_stats(v10, v00, dir_a),
        }

    # --- H104a ---
    me_t_d12 = factorial["mean_d12"]["ME_t"]
    me_t_p1 = factorial["mean_P1"]["ME_t"]
    st_a3 = factorial["mean_d12"]["simple_t_at_a3"]
    st_a0 = factorial["mean_d12"]["simple_t_at_a0"]
    p1_gain_a3_36 = arm_size_mean("cell_a3_t23", 36, "mean_P1") - arm_size_mean("cell_a3_t0", 36, "mean_P1")
    p1_gain_a3_48 = arm_size_mean("cell_a3_t23", 48, "mean_P1") - arm_size_mean("cell_a3_t0", 48, "mean_P1")
    s1_avg = (
        me_t_d12["wins"] >= 15 and me_t_d12["sign_p"] < 0.01 and me_t_d12["wilcoxon_p"] < 0.002
        and me_t_p1["wins"] >= 15 and me_t_p1["sign_p"] < 0.01 and me_t_p1["wilcoxon_p"] < 0.002
        and st_a3["wins"] >= 15 and st_a3["sign_p"] < 0.01 and st_a3["wilcoxon_p"] < 0.002
        and p1_gain_a3_36 >= 0.20 and p1_gain_a3_48 >= 0.20
        and st_a0["wins"] >= 15 and st_a0["sign_p"] < 0.01 and st_a0["wilcoxon_p"] < 0.002
    )

    me_a_skp = factorial["sum_kappa_pos"]["ME_alpha"]
    sa_t23 = factorial["sum_kappa_pos"]["simple_a_at_t23"]
    sa_t0 = factorial["sum_kappa_pos"]["simple_a_at_t0"]
    skp_drop_t23_36 = arm_size_mean("cell_a0_t23", 36, "sum_kappa_pos") - arm_size_mean("cell_a3_t23", 36, "sum_kappa_pos")
    skp_drop_t23_48 = arm_size_mean("cell_a0_t23", 48, "sum_kappa_pos") - arm_size_mean("cell_a3_t23", 48, "sum_kappa_pos")
    s2_alpha = (
        me_a_skp["wins"] >= 16 and me_a_skp["sign_p"] < 0.002 and me_a_skp["wilcoxon_p"] < 0.001
        and sa_t23["wins"] >= 16 and sa_t23["sign_p"] < 0.002 and sa_t23["wilcoxon_p"] < 0.001
        and skp_drop_t23_36 >= 1.50 and skp_drop_t23_48 >= 1.50
        and sa_t0["wins"] >= 15 and sa_t0["sign_p"] < 0.01 and sa_t0["wilcoxon_p"] < 0.002
    )

    cell_pass_both = {}
    for arm in ("cell_a0_t0", "cell_a0_t23", "cell_a3_t0", "cell_a3_t23"):
        tight_bind = (
            arm_size_mean(arm, 36, "mean_d12") <= 1.60
            and arm_size_mean(arm, 48, "mean_d12") <= 1.80
            and arm_size_mean(arm, 36, "mean_P1") >= 0.80
            and arm_size_mean(arm, 48, "mean_P1") >= 0.80
        )
        low_skp = (
            arm_size_mean(arm, 36, "sum_kappa_pos") <= 3.50
            and arm_size_mean(arm, 48, "sum_kappa_pos") <= 3.50
        )
        cell_pass_both[arm] = {"tight_bind": tight_bind, "low_skp": low_skp, "both": tight_bind and low_skp}
    s3_synergy = (
        cell_pass_both["cell_a3_t23"]["both"]
        and not cell_pass_both["cell_a0_t0"]["both"]
        and not cell_pass_both["cell_a0_t23"]["both"]
        and not cell_pass_both["cell_a3_t0"]["both"]
    )
    h104a_pass = bool(s1_avg and s2_alpha and s3_synergy)

    # --- H104b ---
    vs_null_d12 = _paired_stats(vec("cell_a3_t23", "mean_d12"), vec("null_B0_2p", "mean_d12"), "lt")
    vs_null_p1 = _paired_stats(vec("cell_a3_t23", "mean_P1"), vec("null_B0_2p", "mean_P1"), "gt")
    vs_null_ple2 = _paired_stats(vec("cell_a3_t23", "mean_Ple2"), vec("null_B0_2p", "mean_Ple2"), "gt")
    vs_ff_d12 = _paired_stats(vec("cell_a3_t23", "mean_d12"), vec("frozen_flat_2p", "mean_d12"), "lt")
    vs_ff_p1 = _paired_stats(vec("cell_a3_t23", "mean_P1"), vec("frozen_flat_2p", "mean_P1"), "gt")
    vs_ff_ple2 = _paired_stats(vec("cell_a3_t23", "mean_Ple2"), vec("frozen_flat_2p", "mean_Ple2"), "gt")

    ci_a3_t23 = _bootstrap_ci(vec("cell_a3_t23", "mean_d12"), 620661)
    ci_null = _bootstrap_ci(vec("null_B0_2p", "mean_d12"), 620662)
    ci_ff = _bootstrap_ci(vec("frozen_flat_2p", "mean_d12"), 620663)
    s1_nulls = (
        all(st["wins"] >= 16 and st["sign_p"] < 0.002 and st["wilcoxon_p"] < 0.001
            for st in (vs_null_d12, vs_null_p1, vs_null_ple2, vs_ff_d12, vs_ff_p1, vs_ff_ple2))
        and ci_a3_t23[1] < ci_null[0]
        and ci_a3_t23[1] < ci_ff[0]
    )

    s2_ff = True
    ff_check = {}
    for n in (36, 48):
        d_m = arm_size_mean("frozen_flat_2p", n, "mean_d12")
        p1_m = arm_size_mean("frozen_flat_2p", n, "mean_P1")
        d_err = abs(d_m - core.TORUS_BASELINES[n]["d_unif"])
        p1_err = abs(p1_m - core.TORUS_BASELINES[n]["p1_unif"])
        ff_check[str(n)] = {"mean_d12": d_m, "d_err": d_err, "mean_P1": p1_m, "p1_err": p1_err}
        if d_err > 0.25 or p1_err > 0.05:
            s2_ff = False

    s3_geom = True
    for n in (36, 48):
        fd4 = arm_size_mean("cell_a3_t23", n, "frac_d4")
        dm = arm_size_mean("cell_a3_t23", n, "deg_matter")
        brms = arm_size_mean("cell_a3_t23", n, "bulk_rms_kappa")
        tr = arm_size_mean("cell_a3_t23", n, "tri_ratio")
        rm = arm_size_mean("cell_a3_t23", n, "R_matter")
        rb = arm_size_mean("cell_a3_t23", n, "R_bulk")
        if not (fd4 >= 0.90 and 3.70 <= dm <= 4.30 and brms <= 0.18 and tr < 0.05 and rm >= 0.50 and (rm - rb) >= 0.55):
            s3_geom = False
    h104b_pass = bool(s1_nulls and s2_ff and s3_geom)

    # --- H104c ---
    dyn = df[df["arm"] != "frozen_flat_2p"]
    s1_int = bool(
        len(dyn) == 108
        and (dyn["n_comp"] == 1).all()
        and (dyn["n_part_final"] == 2).all()
        and (dyn["max_inc_err"] < 1e-10).all()
    )
    trips_36 = arm_size_mean("cell_a3_t23", 36, "literal_round_trips")
    trips_48 = arm_size_mean("cell_a3_t23", 48, "literal_round_trips")
    s2_trips = bool(
        (dyn["eq_graph_acc"] > 0).all()
        and (dyn["total_matter_acc"] > 0).all()
        and (dyn["pt_swap_acc"] > 0).all()
        and trips_36 >= 1.0
        and trips_48 >= 1.0
    )
    drift_d12_36 = abs(arm_size_mean("cell_a3_t23", 36, "d12_drift"))
    drift_d12_48 = abs(arm_size_mean("cell_a3_t23", 48, "d12_drift"))
    drift_skp_36 = abs(arm_size_mean("cell_a3_t23", 36, "skp_drift"))
    drift_skp_48 = abs(arm_size_mean("cell_a3_t23", 48, "skp_drift"))
    s3_coarse = bool(
        drift_d12_36 <= 0.30 and drift_d12_48 <= 0.30
        and drift_skp_36 <= 0.40 and drift_skp_48 <= 0.40
    )
    s4_loso = bool(
        me_t_d12["loso_max_wilcoxon_p"] < 0.005
        and me_a_skp["loso_max_wilcoxon_p"] < 0.005
    )
    h104c_pass = bool(s1_int and s2_trips and s3_coarse and s4_loso)

    # Secondary exploratory interior arm (B=16, alpha=3, t=1/2)
    interior_vs_null = _paired_stats(vec("interior_a3_t12", "mean_d12"), vec("null_B0_2p", "mean_d12"), "lt")
    interior_vs_a3_t0 = _paired_stats(vec("interior_a3_t12", "mean_d12"), vec("cell_a3_t0", "mean_d12"), "lt")

    arm_summary = {}
    for arm in ("cell_a0_t0", "cell_a0_t23", "cell_a3_t0", "cell_a3_t23", "null_B0_2p", "frozen_flat_2p", "interior_a3_t12"):
        arm_summary[arm] = {}
        for n in (36, 48):
            sub = df[(df["arm"] == arm) & (df["n"] == n)]
            arm_summary[arm][str(n)] = {
                "mean_d12": float(sub["mean_d12"].mean()),
                "mean_P1": float(sub["mean_P1"].mean()),
                "mean_Ple2": float(sub["mean_Ple2"].mean()),
                "sum_kappa_pos": float(sub["sum_kappa_pos"].mean()),
                "R_matter": float(sub["R_matter"].mean()),
                "R_bulk": float(sub["R_bulk"].mean()),
                "frac_d4": float(sub["frac_d4"].mean()),
                "deg_matter": float(sub["deg_matter"].mean()),
                "bulk_rms_kappa": float(sub["bulk_rms_kappa"].mean()),
                "tri_ratio": float(sub["tri_ratio"].mean()),
                "frac_bipartite_snaps": float(sub["frac_bipartite_snaps"].mean()),
                "is_bipartite_final_frac": float(sub["is_bipartite_final"].mean()),
                "d12_drift": float(sub["d12_drift"].mean()),
                "skp_drift": float(sub["skp_drift"].mean()),
                "literal_round_trips": float(sub["literal_round_trips"].mean()),
                "walkers_completing_trip": float(sub["walkers_completing_trip"].mean()),
                "min_gap_swap_rate": float(sub["min_gap_swap_rate"].mean()),
                "pt_swap_rate": float(sub["pt_swap_rate"].mean()),
                "max_inc_err": float(sub["max_inc_err"].max()),
            }

    return {
        "experiment": "EXP-062f",
        "seed_stream": list(SEED_STREAM),
        "n_trajectories": int(len(df)),
        "arm_summary": arm_summary,
        "factorial": factorial,
        "cell_pass_both": cell_pass_both,
        "vs_null": {"d12": vs_null_d12, "P1": vs_null_p1, "Ple2": vs_null_ple2},
        "vs_frozen_flat": {"d12": vs_ff_d12, "P1": vs_ff_p1, "Ple2": vs_ff_ple2},
        "bootstrap_ci_d12": {"cell_a3_t23": ci_a3_t23, "null_B0_2p": ci_null, "frozen_flat_2p": ci_ff},
        "frozen_flat_baseline_check": ff_check,
        "interior_exploratory": {
            "vs_null_d12": interior_vs_null,
            "vs_a3_t0_d12": interior_vs_a3_t0,
        },
        "gates": {
            "H104a": {
                "pass": h104a_pass,
                "s1_averaging_drives_binding": bool(s1_avg),
                "s2_alpha_suppresses_q4_bloat": bool(s2_alpha),
                "s3_joint_synergy_unique_cell": bool(s3_synergy),
            },
            "H104b": {
                "pass": h104b_pass,
                "s1_beats_null_and_frozen": bool(s1_nulls),
                "s2_frozen_flat_zero_force": bool(s2_ff),
                "s3_bulk_geometry_integrity": bool(s3_geom),
            },
            "H104c": {
                "pass": h104c_pass,
                "s1_strict_integrity_40snaps": bool(s1_int),
                "s2_literal_same_walker_trips": bool(s2_trips),
                "s3_coarsening_stationarity": bool(s3_coarse),
                "s4_seed_dependence_loso": bool(s4_loso),
            },
            "all_primary_pass": bool(h104a_pass and h104b_pass and h104c_pass),
        },
    }


def build_tasks() -> list[dict]:
    arm_specs = [
        ("cell_a0_t0",      1, 16.0, 0.0,       0.0),
        ("cell_a0_t23",     2, 16.0, 2.0 / 3.0, 0.0),
        ("cell_a3_t0",      3, 16.0, 0.0,       3.0),
        ("cell_a3_t23",     4, 16.0, 2.0 / 3.0, 3.0),
        ("null_B0_2p",      5,  0.0, 0.0,       3.0),
        ("frozen_flat_2p",  6, 16.0, 2.0 / 3.0, 3.0),
        ("interior_a3_t12", 7, 16.0, 0.5,       3.0),
    ]
    tasks: list[dict] = []
    for arm, aid, B0, t_mix, alpha_pos in arm_specs:
        for n, n_seeds in ((36, 10), (48, 8)):
            for s in range(n_seeds):
                tasks.append({
                    "arm": arm, "arm_id": aid, "n": n, "seed_idx": s,
                    "B0": B0, "t_mix": t_mix, "alpha_pos": alpha_pos,
                })
    return tasks


def main() -> None:
    parser = argparse.ArgumentParser(description="Run EXP-062f 2x2 crossed emergent gravity experiment.")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out-dir", type=str, default=str(OUT_DIR))
    parser.add_argument("--single-task-json", type=str, default="")
    args = parser.parse_args()

    if args.single_task_json:
        task = json.loads(args.single_task_json)
        res = _dispatch_task(task)
        print(json.dumps(res["row"], sort_keys=True))
        return

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.perf_counter()

    # Warm up Numba JIT cache in parent before spawning worker pool
    A_w = core.make_canonical_torus(36)
    S_w = np.ones((1, 36), dtype=np.int8)
    phi_w = np.zeros(36, dtype=np.int8)
    phi_w[0] = 1
    phi_w[5] = 1
    A2_w, adj_w, deg_w, kmat_w, sk2_w, skp_w, sc_w, _ = core._compute_full_state_stabilized(A_w)
    sphi_w = core._eval_phi_Rbar_exact(phi_w, adj_w, deg_w, kmat_w, 2.0 / 3.0)
    core._run_stage_eh_stabilized_numba(
        S_w, phi_w, A_w, A2_w, adj_w, deg_w, kmat_w, sk2_w, skp_w, sphi_w, sc_w,
        core.J_SPIN, core.LAM4, core.GAMMA, 3.0, core.ETA, 16.0, 2.0 / 3.0,
        core.T0, 5, 1, 2, 1, 0.01, 0.02, np.uint64(12345),
    )

    tasks = build_tasks()
    ckpt_dir = out_dir / "_ckpt"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    for t in tasks:
        t["_ckpt_dir"] = str(ckpt_dir)
    print(f"Launching EXP-062f: {len(tasks)} trajectories across {args.workers} workers (checkpointed)...")
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(_dispatch_task, tasks))

    rows = [r["row"] for r in results]
    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "runs.csv", index=False)

    arrays = {}
    for r in results:
        k = r["key"]
        arrays[f"{k}__A"] = r["A"]
        arrays[f"{k}__S"] = r["S"]
        arrays[f"{k}__phi"] = r["phi"]
        arrays[f"{k}__R"] = r["R"]
        arrays[f"{k}__Rbar"] = r["Rbar"]
    np.savez_compressed(out_dir / "final_graphs.npz", **arrays)

    summary = evaluate_exp062f(df)
    summary["wall_time_s"] = float(time.perf_counter() - t_start)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"\nEXP-062f completed {len(rows)} trajectories in {summary['wall_time_s']:.1f}s")
    print(f"Gates: H104a={summary['gates']['H104a']['pass']} "
          f"H104b={summary['gates']['H104b']['pass']} "
          f"H104c={summary['gates']['H104c']['pass']} "
          f"ALL={summary['gates']['all_primary_pass']}")


if __name__ == "__main__":
    main()
