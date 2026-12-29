"""EXP-062e: Confirmatory Fresh-Seed Verification of Positive-Curvature Stabilized
Discrete Einstein-Hilbert Gravity & 1-Ball Curvature Back-Reaction (H103a, H103b, H103c).

Author: Aleksandr Safronov, in collaboration with AI.
Pre-registered in experiments/EXP-062e/SPECIFICATION.md (commit aa7753f).

Fresh disjoint seed stream: np.random.SeedSequence([62065, 353]).
Reuses the exact verified strictly local stabilized kernel from EXP-062d with
4x tighter frozen-flat sampling (120 snapshots x 8 rounds) and matched constant-field-weight
control adjudication (H103c s3_matched_weight_control).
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

OUT_DIR = ROOT / "results" / "EXP-062e"
SEED_STREAM = (62065, 353)

FROZEN_FLAT_EQ_SAMPLES = 120
FROZEN_FLAT_ROUNDS_PER_SNAP = 8


def make_paired_initial_state_062e(n: int, seed_idx: int, n_part: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    tag = 100 if n_part == 2 else 200
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], tag, n, seed_idx])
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
    idx = rng.choice(n, size=n_part, replace=False)
    phi[idx] = 1
    return A, S, phi


def derive_slot_seed_u64_062e(arm_id: int, n: int, seed_idx: int, slot: int) -> np.uint64:
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 9000 + arm_id, n, seed_idx, slot])
    return np.uint64(int(ss.generate_state(1, dtype=np.uint64)[0]))


def derive_swap_rng_062e(arm_id: int, n: int, seed_idx: int) -> np.random.Generator:
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 9000 + arm_id, n, seed_idx, 99])
    return np.random.default_rng(ss)


def run_dynamic_062e(task: dict) -> dict:
    arm = str(task["arm"])
    arm_id = int(task["arm_id"])
    n = int(task["n"])
    seed_idx = int(task["seed_idx"])
    n_part = int(task["n_part"])
    B0 = float(task["B0"])
    t_mix = float(task["t_mix"])
    B_ladder = core.make_B_ladder(B0)
    K = len(B_ladder)

    t0 = time.perf_counter()
    A, S, phi = make_paired_initial_state_062e(n, seed_idx, n_part)
    A2, adj, deg, kmat, sk2, skp, sc, _ = core._compute_full_state_stabilized(A)
    sum_phiRbar = core._eval_phi_Rbar_exact(phi, adj, deg, kmat, t_mix)
    rs_pre = derive_slot_seed_u64_062e(arm_id, n, seed_idx, 0)

    total_graph_acc = 0
    total_matter_acc = 0
    for _, T, n_steps, p2, p3 in core.PRE_SCHEDULE:
        sk2, skp, sum_phiRbar, sc, _, g_acc, m_acc, rs_pre = core._run_stage_eh_stabilized_numba(
            S, phi, A, A2, adj, deg, kmat, sk2, skp, sum_phiRbar, sc,
            core.J_SPIN, core.LAM4, core.GAMMA, core.ALPHA_POS, core.ETA,
            0.0, t_mix, T, n_steps, core.SPIN_PICKS, core.MATTER_PICKS, 1, p2, p3, np.uint64(rs_pre),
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
            "rs": derive_slot_seed_u64_062e(arm_id, n, seed_idx, r + 1),
            "wid": r,
        })
    rng_sw = derive_swap_rng_062e(arm_id, n, seed_idx)
    w_last_end = [0] * K
    w_last_end[0] = 1
    w_last_end[K - 1] = -1
    half_trips_tot = 0
    pt_swap_prop = 0
    pt_swap_acc = 0

    for ridx in range(core.REMD_BURN_ROUNDS):
        ga0, ma_t, sp, sa, ht = core.run_ghremd_round(
            reps, ridx, core.REMD_BURN_STEPS_PER_ROUND, B_ladder, t_mix, core.T0,
            core.P2_REMD, core.P3_REMD, core.J_SPIN, core.LAM4, core.GAMMA,
            core.ALPHA_POS, core.ETA, core.SPIN_PICKS, core.MATTER_PICKS, 1, rng_sw, w_last_end,
        )
        total_graph_acc += ga0
        total_matter_acc += ma_t
        pt_swap_prop += sp
        pt_swap_acc += sa
        half_trips_tot += ht

    eq_graph_acc = 0
    snaps: list[dict] = []
    max_inc_err = 0.0
    for sidx in range(core.N_EQ_SAMPLES):
        for kidx in range(core.REMD_SAMPLE_ROUNDS_PER_SNAP):
            ga0, ma_t, sp, sa, ht = core.run_ghremd_round(
                reps, core.REMD_BURN_ROUNDS + sidx * core.REMD_SAMPLE_ROUNDS_PER_SNAP + kidx,
                core.REMD_SAMPLE_STEPS_PER_ROUND, B_ladder, t_mix, core.T0,
                core.P2_REMD, core.P3_REMD, core.J_SPIN, core.LAM4, core.GAMMA,
                core.ALPHA_POS, core.ETA, core.SPIN_PICKS, core.MATTER_PICKS, 1, rng_sw, w_last_end,
            )
            eq_graph_acc += ga0
            total_graph_acc += ga0
            total_matter_acc += ma_t
            pt_swap_prop += sp
            pt_swap_acc += sa
            half_trips_tot += ht
        rep0 = reps[0]
        snaps.append(core._snapshot_metrics(rep0["A"], rep0["S"], rep0["phi"], rep0["kmat"], t_mix))
        if sidx in (0, core.N_EQ_SAMPLES - 1):
            H_ex, _, _, _, _, _, _ = core.total_eh_stabilized_energy(
                rep0["A"], rep0["S"], rep0["phi"],
                core.J_SPIN, core.LAM4, core.GAMMA, core.ALPHA_POS, core.ETA, B0, t_mix,
            )
            H_inc = core.replica_H(
                rep0["A"], rep0["S"], rep0["deg"],
                rep0["sk2"], rep0["skp"], rep0["sum_phiRbar"], rep0["sc"],
                core.J_SPIN, core.LAM4, core.GAMMA, core.ALPHA_POS, core.ETA, B0,
            )
            max_inc_err = max(max_inc_err, abs(H_ex - H_inc))

    rep0 = reps[0]
    Af, Sf, phif = rep0["A"], rep0["S"], rep0["phi"]
    H_final, sk2_f, skp_f, sphi_f, sc_f, R_vec_f, Rbar_vec_f = core.total_eh_stabilized_energy(
        Af, Sf, phif, core.J_SPIN, core.LAM4, core.GAMMA, core.ALPHA_POS, core.ETA, B0, t_mix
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

    row = {
        "arm": arm, "arm_id": arm_id, "n": n, "seed_idx": seed_idx, "n_part": n_part,
        "B0": B0, "t_mix": t_mix, "alpha_pos": core.ALPHA_POS,
        "n_comp": int(n_comp), "n_part_final": int(np.sum(phif)),
        "is_bipartite_final": int(nx.is_bipartite(Gf)), "tri_final": tri_final,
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
        "R_r0": float(np.mean([s["R_r0"] for s in snaps])),
        "R_r1": float(np.mean([s["R_r1"] for s in snaps])),
        "R_r2": float(np.mean([s["R_r2"] for s in snaps])),
        "R_rge2": float(np.mean([s["R_rge2"] for s in snaps])),
        "mean_d12": float(np.mean([s["d12"] for s in snaps])) if n_part == 2 else float("nan"),
        "mean_P1": float(np.mean([s["p1"] for s in snaps])) if n_part == 2 else float("nan"),
        "mean_Ple2": float(np.mean([s["ple2"] for s in snaps])) if n_part == 2 else float("nan"),
        "R_probe": float("nan"), "Rbar_probe": float("nan"), "d_well": float("nan"),
        "d_s_loc_15": core.compute_d_s_loc_15(Af),
        "reeb_1width": core.compute_reeb_1width(Gf) if n_comp == 1 else 0,
        "eq_graph_acc": int(eq_graph_acc), "total_graph_acc": int(total_graph_acc),
        "total_matter_acc": int(total_matter_acc),
        "pt_swap_prop": int(pt_swap_prop), "pt_swap_acc": int(pt_swap_acc),
        "pt_swap_rate": float(pt_swap_acc) / float(max(1, pt_swap_prop)),
        "full_round_trips": float(half_trips_tot) / 2.0,
        "runtime_s": float(time.perf_counter() - t0),
    }
    return {"row": row, "key": f"{arm}_N{n}_s{seed_idx}", "A": Af, "S": Sf, "phi": phif, "R": R_vec_f, "Rbar": Rbar_vec_f}


def run_frozen_062e(task: dict) -> dict:
    arm = str(task["arm"])
    arm_id = int(task["arm_id"])
    n = int(task["n"])
    seed_idx = int(task["seed_idx"])
    n_part = int(task["n_part"])
    B0 = float(task["B0"])
    t_mix = float(task["t_mix"])
    B_ladder = core.make_B_ladder(B0)
    K = len(B_ladder)
    t0 = time.perf_counter()

    if arm == "frozen_flat_2p":
        A = core.make_canonical_torus(n)
        _, S, phi0 = make_paired_initial_state_062e(n, seed_idx, 2)
        S = S.copy()
        phi = phi0.copy()
        peak_set: list[int] = []
        dist_all = dict(nx.all_pairs_shortest_path_length(nx.from_numpy_array(A)))
        n_eq_snaps = FROZEN_FLAT_EQ_SAMPLES
        rounds_per_snap = FROZEN_FLAT_ROUNDS_PER_SNAP
    else:
        A = task["fixed_A"].copy()
        S = task["fixed_S"].copy()
        G = nx.from_numpy_array(A)
        dist_all = dict(nx.all_pairs_shortest_path_length(G))
        _, adj0, deg0, kmat0, _, _, _, _ = core._compute_full_state_stabilized(A)
        Rbar0 = np.array([core._eval_R_bar_vertex(adj0, deg0, kmat0, v, t_mix) for v in range(n)], dtype=np.float64)
        rmax = float(np.max(Rbar0))
        peak_set = [v for v in range(n) if Rbar0[v] >= rmax - 1e-9]
        d_to_peak = [min(dist_all[v][w] for w in peak_set) for v in range(n)]
        far_v = max(range(n), key=lambda v: (d_to_peak[v], -v))
        phi = np.zeros(n, dtype=np.int8)
        phi[far_v] = 1
        n_eq_snaps = core.N_EQ_SAMPLES
        rounds_per_snap = core.FROZEN_SAMPLE_ROUNDS_PER_SNAP

    A2, adj, deg, kmat, sk2, skp, sc, _ = core._compute_full_state_stabilized(A)
    R_vec = np.sum(kmat, axis=1)
    Rbar_vec = np.array([core._eval_R_bar_vertex(adj, deg, kmat, v, t_mix) for v in range(n)], dtype=np.float64)
    sum_phiRbar = core._eval_phi_Rbar_exact(phi, adj, deg, kmat, t_mix)

    reps: list[dict] = []
    for r in range(K):
        reps.append({
            "A": A, "S": S, "phi": phi.copy(),
            "A2": A2, "adj": adj, "deg": deg, "kmat": kmat,
            "sk2": float(sk2), "skp": float(skp), "sum_phiRbar": float(sum_phiRbar), "sc": int(sc),
            "rs": derive_slot_seed_u64_062e(arm_id, n, seed_idx, r + 1),
            "wid": r,
        })
    rng_sw = derive_swap_rng_062e(arm_id, n, seed_idx)
    w_last_end = [0] * K; w_last_end[0] = 1; w_last_end[K - 1] = -1
    half_trips_tot = pt_swap_prop = pt_swap_acc = total_matter_acc = 0

    for ridx in range(core.FROZEN_REMD_BURN_ROUNDS):
        _, ma_t, sp, sa, ht = core.run_ghremd_round(
            reps, ridx, core.FROZEN_REMD_STEPS_PER_ROUND, B_ladder, t_mix, core.T0,
            0.0, 0.0, 0.0, core.LAM4, core.GAMMA, core.ALPHA_POS, core.ETA,
            0, core.MATTER_PICKS, 0, rng_sw, w_last_end,
        )
        total_matter_acc += ma_t; pt_swap_prop += sp; pt_swap_acc += sa; half_trips_tot += ht

    d12_list, p1_list, ple2_list = [], [], []
    r_probe_list, rbar_probe_list, d_well_list = [], [], []
    for sidx in range(n_eq_snaps):
        for kidx in range(rounds_per_snap):
            _, ma_t, sp, sa, ht = core.run_ghremd_round(
                reps, core.FROZEN_REMD_BURN_ROUNDS + sidx * rounds_per_snap + kidx,
                core.FROZEN_REMD_STEPS_PER_ROUND, B_ladder, t_mix, core.T0,
                0.0, 0.0, 0.0, core.LAM4, core.GAMMA, core.ALPHA_POS, core.ETA,
                0, core.MATTER_PICKS, 0, rng_sw, w_last_end,
            )
            total_matter_acc += ma_t; pt_swap_prop += sp; pt_swap_acc += sa; half_trips_tot += ht
        occ = np.where(reps[0]["phi"] == 1)[0]
        if n_part == 2:
            d = dist_all[int(occ[0])][int(occ[1])]
            d12_list.append(float(d))
            p1_list.append(1.0 if d == 1 else 0.0)
            ple2_list.append(1.0 if d <= 2 else 0.0)
        else:
            v = int(occ[0])
            r_probe_list.append(float(R_vec[v]))
            rbar_probe_list.append(float(Rbar_vec[v]))
            d_well_list.append(float(min(dist_all[v][w] for w in peak_set)))

    phif = reps[0]["phi"]
    H_final, sk2_f, skp_f, sphi_f, sc_f, R_vec_f, Rbar_vec_f = core.total_eh_stabilized_energy(
        A, S, phif, core.J_SPIN, core.LAM4, core.GAMMA, core.ALPHA_POS, core.ETA, B0, t_mix
    )
    Gf = nx.from_numpy_array(A)
    n_comp = nx.number_connected_components(Gf)
    tri_final = int(sum(nx.triangles(Gf).values()) // 3)
    occ_f = np.where(phif == 1)[0]
    d12_final = int(dist_all[int(occ_f[0])][int(occ_f[1])]) if len(occ_f) == 2 else -1

    row = {
        "arm": arm, "arm_id": arm_id, "n": n, "seed_idx": seed_idx, "n_part": n_part,
        "B0": B0, "t_mix": t_mix, "alpha_pos": core.ALPHA_POS,
        "n_comp": int(n_comp), "n_part_final": int(np.sum(phif)),
        "is_bipartite_final": int(nx.is_bipartite(Gf)), "tri_final": tri_final,
        "d12_final": d12_final, "H_final": float(H_final), "sk2_final": float(sk2_f),
        "skp_final": float(skp_f), "sum_phiRbar_final": float(sphi_f), "cong_final": int(sc_f),
        "max_inc_err": 0.0, "frac_d4": float(np.mean(np.sum(A, axis=1) == 4)),
        "deg_matter": float(np.mean(np.sum(A, axis=1)[occ_f])),
        "bulk_rms_kappa": 0.0, "tri_ratio": float(tri_final) / float(max(1, Gf.number_of_edges())),
        "sum_kappa_pos": float(skp_f),
        "R_matter": float(np.mean(R_vec_f[occ_f])), "Rbar_matter": float(np.mean(Rbar_vec_f[occ_f])),
        "R_bulk": 0.0, "R_r0": float("nan"), "R_r1": float("nan"), "R_r2": float("nan"), "R_rge2": float("nan"),
        "mean_d12": float(np.mean(d12_list)) if n_part == 2 else float("nan"),
        "mean_P1": float(np.mean(p1_list)) if n_part == 2 else float("nan"),
        "mean_Ple2": float(np.mean(ple2_list)) if n_part == 2 else float("nan"),
        "R_probe": float(np.mean(r_probe_list)) if n_part == 1 else float("nan"),
        "Rbar_probe": float(np.mean(rbar_probe_list)) if n_part == 1 else float("nan"),
        "d_well": float(np.mean(d_well_list)) if n_part == 1 else float("nan"),
        "d_s_loc_15": core.compute_d_s_loc_15(A),
        "reeb_1width": core.compute_reeb_1width(Gf) if n_comp == 1 else 0,
        "eq_graph_acc": 0, "total_graph_acc": 0, "total_matter_acc": int(total_matter_acc),
        "pt_swap_prop": int(pt_swap_prop), "pt_swap_acc": int(pt_swap_acc),
        "pt_swap_rate": float(pt_swap_acc) / float(max(1, pt_swap_prop)),
        "full_round_trips": float(half_trips_tot) / 2.0,
        "runtime_s": float(time.perf_counter() - t0),
    }
    return {"row": row, "key": f"{arm}_N{n}_s{seed_idx}", "A": A.copy(), "S": S.copy(), "phi": phif.copy(), "R": R_vec_f, "Rbar": Rbar_vec_f}


def evaluate_gates_062e(df: pd.DataFrame) -> dict:
    base = core.evaluate_gates(df)
    arm_summary = base["arm_summary"]
    ps = base["paired_stats"]

    # Re-evaluate H103c s3_matched_weight_control cleanly per EXP-062e SPECIFICATION.md
    c36 = arm_summary["coupled_2p_N36"]
    c48 = arm_summary["coupled_2p_N48"]
    p16_36 = arm_summary["ctrl_pt_B16_2p_N36"]
    p16_48 = arm_summary["ctrl_pt_B16_2p_N48"]
    w_p16 = int(ps["d12_vs_ptB16_wins"])
    p_p16_sign = float(binomtest(w_p16, 18, 0.5, alternative="two-sided").pvalue)
    p_p16_wil = float(ps["d12_vs_ptB16_wilcoxon_p"])
    ps["d12_vs_ptB16_sign_p"] = p_p16_sign

    s3_mw = bool(
        w_p16 >= 15 and p_p16_sign < 0.01 and p_p16_wil < 0.002
        and c36["mean_P1"] > p16_36["mean_P1"] + 0.25
        and c48["mean_P1"] > p16_48["mean_P1"] + 0.25
    )

    g_a = base["gates"]["H102a"]
    g_b = base["gates"]["H102b"]
    g_c_old = base["gates"]["H102c"]
    H103c_pass = bool(
        g_c_old["s1_pair_attraction"]
        and g_c_old["s2_binding_enhancement"]
        and s3_mw
        and g_c_old["s4_active_coevolution"]
    )
    gates = {
        "H103a": g_a,
        "H103b": g_b,
        "H103c": {
            "pass": H103c_pass,
            "s1_pair_attraction": g_c_old["s1_pair_attraction"],
            "s2_binding_enhancement": g_c_old["s2_binding_enhancement"],
            "s3_matched_weight_control": s3_mw,
            "s4_active_coevolution": g_c_old["s4_active_coevolution"],
        },
    }
    return {
        "arm_summary": arm_summary,
        "paired_stats": ps,
        "gates": gates,
        "all_gates_pass": bool(g_a["pass"] and g_b["pass"] and H103c_pass),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="EXP-062e Confirmatory Stabilized Emergent Gravity Runner")
    parser.add_argument("--replay", type=str, default=None, help="Single replay key, e.g. coupled_2p:36:0")
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4))
    args = parser.parse_args()

    if args.replay is not None:
        arm, n_s, s_s = args.replay.split(":")
        n_v, s_v = int(n_s), int(s_s)
        arm_map = {
            "coupled_2p": (1, 2, core.B_PRIMARY, core.T_MIX_PRIMARY),
            "null_B0_2p": (2, 2, 0.0, 0.0),
            "ctrl_pt_B8_2p": (3, 2, core.B_CTRL_PT_DIMER, 0.0),
            "ctrl_pt_B16_2p": (4, 2, core.B_CTRL_PT_WEIGHT, 0.0),
            "coupled_1p_halo": (6, 1, core.B_PRIMARY, core.T_MIX_PRIMARY),
        }
        arm_id, n_part, B0, t_mix = arm_map[arm]
        res = run_dynamic_062e({
            "arm": arm, "arm_id": arm_id, "n": n_v, "seed_idx": s_v,
            "n_part": n_part, "B0": B0, "t_mix": t_mix,
        })
        print(json.dumps(res["row"]))
        return

    t_start = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Warm up JIT
    _A_w, _S_w, _phi_w = make_paired_initial_state_062e(12, 0, 2)
    _A2_w, _adj_w, _deg_w, _kmat_w, _sk2_w, _skp_w, _sc_w, _ = core._compute_full_state_stabilized(_A_w)
    _sp_w = core._eval_phi_Rbar_exact(_phi_w, _adj_w, _deg_w, _kmat_w, core.T_MIX_PRIMARY)
    core._run_stage_eh_stabilized_numba(
        _S_w, _phi_w, _A_w, _A2_w, _adj_w, _deg_w, _kmat_w, _sk2_w, _skp_w, _sp_w, _sc_w,
        core.J_SPIN, core.LAM4, core.GAMMA, core.ALPHA_POS, core.ETA,
        core.B_PRIMARY, core.T_MIX_PRIMARY, core.T0, 5, 1, 1, 1, 0.1, 0.1, np.uint64(1),
    )

    dyn_tasks: list[dict] = []
    for n, n_seeds in [(36, 10), (48, 8)]:
        for s in range(n_seeds):
            dyn_tasks.append({"arm": "coupled_2p", "arm_id": 1, "n": n, "seed_idx": s, "n_part": 2, "B0": core.B_PRIMARY, "t_mix": core.T_MIX_PRIMARY})
            dyn_tasks.append({"arm": "null_B0_2p", "arm_id": 2, "n": n, "seed_idx": s, "n_part": 2, "B0": 0.0, "t_mix": 0.0})
            dyn_tasks.append({"arm": "ctrl_pt_B8_2p", "arm_id": 3, "n": n, "seed_idx": s, "n_part": 2, "B0": core.B_CTRL_PT_DIMER, "t_mix": 0.0})
            dyn_tasks.append({"arm": "ctrl_pt_B16_2p", "arm_id": 4, "n": n, "seed_idx": s, "n_part": 2, "B0": core.B_CTRL_PT_WEIGHT, "t_mix": 0.0})
    for s in range(10):
        dyn_tasks.append({"arm": "coupled_1p_halo", "arm_id": 6, "n": 36, "seed_idx": s, "n_part": 1, "B0": core.B_PRIMARY, "t_mix": core.T_MIX_PRIMARY})

    print(f"Running {len(dyn_tasks)} dynamic EXP-062e trajectories on {args.workers} workers...", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        dyn_results = list(ex.map(run_dynamic_062e, dyn_tasks))

    halo_by_seed = {r["row"]["seed_idx"]: r for r in dyn_results if r["row"]["arm"] == "coupled_1p_halo"}
    frz_tasks: list[dict] = []
    for n, n_seeds in [(36, 10), (48, 8)]:
        for s in range(n_seeds):
            frz_tasks.append({"arm": "frozen_flat_2p", "arm_id": 5, "n": n, "seed_idx": s, "n_part": 2, "B0": core.B_PRIMARY, "t_mix": core.T_MIX_PRIMARY})
    for s in range(10):
        hr = halo_by_seed[s]
        frz_tasks.append({
            "arm": "fixed_curved_well_probe", "arm_id": 7, "n": 36, "seed_idx": s,
            "n_part": 1, "B0": core.B_PRIMARY, "t_mix": core.T_MIX_PRIMARY,
            "fixed_A": hr["A"], "fixed_S": hr["S"],
        })
        frz_tasks.append({
            "arm": "fixed_curved_B0_probe", "arm_id": 8, "n": 36, "seed_idx": s,
            "n_part": 1, "B0": 0.0, "t_mix": core.T_MIX_PRIMARY,
            "fixed_A": hr["A"], "fixed_S": hr["S"],
        })

    print(f"Running {len(frz_tasks)} frozen-geometry EXP-062e trajectories...", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        frz_results = list(ex.map(run_frozen_062e, frz_tasks))

    all_results = dyn_results + frz_results
    df = pd.DataFrame([r["row"] for r in all_results])
    df.to_csv(OUT_DIR / "runs.csv", index=False)

    npz_dict: dict[str, np.ndarray] = {}
    for r in all_results:
        k = r["key"]
        npz_dict[f"{k}__A"] = r["A"]
        npz_dict[f"{k}__S"] = r["S"]
        npz_dict[f"{k}__phi"] = r["phi"]
        npz_dict[f"{k}__R"] = r["R"]
        npz_dict[f"{k}__Rbar"] = r["Rbar"]
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_dict)

    summary = evaluate_gates_062e(df)
    summary["experiment_id"] = "EXP-062e"
    summary["seed_stream"] = list(SEED_STREAM)
    summary["params"] = {
        "J": core.J_SPIN, "lam4": core.LAM4, "gamma": core.GAMMA, "alpha_pos": core.ALPHA_POS, "eta": core.ETA,
        "B_primary": core.B_PRIMARY, "t_mix_primary": core.T_MIX_PRIMARY,
        "B_ctrl_pt_dimer": core.B_CTRL_PT_DIMER, "B_ctrl_pt_weight": core.B_CTRL_PT_WEIGHT,
        "T0": core.T0, "K_replicas": len(core.FRAC_14), "frac_ladder": list(core.FRAC_14),
        "frozen_flat_eq_samples": FROZEN_FLAT_EQ_SAMPLES,
        "frozen_flat_rounds_per_snap": FROZEN_FLAT_ROUNDS_PER_SNAP,
    }
    summary["total_trajectories"] = int(len(df))
    summary["total_runtime_s"] = float(time.perf_counter() - t_start)

    with open(OUT_DIR / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"\n=== EXP-062e COMPLETE ({summary['total_runtime_s']:.1f}s, {len(df)} runs) ===", flush=True)
    for gname, ginfo in summary["gates"].items():
        print(f"  {gname}: {'PASS' if ginfo['pass'] else 'FAIL'} -> {ginfo}", flush=True)


if __name__ == "__main__":
    main()
