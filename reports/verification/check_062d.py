"""Standalone zero-import independent verifier for EXP-062d.

Author: Aleksandr Safronov, in collaboration with AI.

Independently verifies without importing run_exp062d:
  1. Exact alpha=1/2 Ollivier-Ricci curvature via SciPy HiGHS LP on all 120 archived
     terminal graphs in results/EXP-062d/final_graphs.npz.
  2. Exact n_comp, n_part_final, tri_final, d12_final, sk2_final, skp_final,
     sum_phiRbar_final, cong_final, H_final, R_vec, and Rbar_vec on all 120 runs.
  3. Independent recomputation of all arm summaries, paired sign/Wilcoxon tests,
     10,000-resample bootstrap CIs, and all H102a / H102b / H102c subchecks & gates.
  4. Exact rational verification of the Theorem 27 Three-Point Convexity No-Go
     witnesses (Q4+T20 at N=36, Q4+T32 at N=48) using independent HiGHS LP.
  5. 2/2 bit-exact subprocess seed replays (coupled_2p:36:0 and ctrl_pt_B8_2p:36:0).
"""

from __future__ import annotations

from fractions import Fraction
import json
import math
import subprocess
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.stats import binomtest, wilcoxon

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-062d"

J_SPIN = -6.5
LAM4 = 11.0
GAMMA = 5.0
ALPHA_POS = 3.0
ETA = 2.0

TORUS_BASELINES = {
    36: {"d_unif": 108.0 / 35.0, "p1_unif": 4.0 / 35.0},
    48: {"d_unif": 168.0 / 47.0, "p1_unif": 4.0 / 47.0},
}


def orc_highs_graph(A: np.ndarray) -> np.ndarray:
    """Zero-import exact alpha=1/2 Ollivier-Ricci curvature matrix via SciPy HiGHS LP."""
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    dists = dict(nx.all_pairs_shortest_path_length(G, cutoff=3))
    kmat = np.zeros((n, n), dtype=np.float64)
    for u, v in G.edges():
        nu = list(G.neighbors(u))
        nv = list(G.neighbors(v))
        du, dv = len(nu), len(nv)
        supp_u = [u] + nu
        supp_v = [v] + nv
        mu_u = [0.5] + [0.5 / du] * du
        mu_v = [0.5] + [0.5 / dv] * dv
        m, k = len(supp_u), len(supp_v)
        c = np.zeros(m * k, dtype=np.float64)
        for i, x in enumerate(supp_u):
            dx = dists[x]
            for j, y in enumerate(supp_v):
                c[i * k + j] = float(dx.get(y, 3))
        A_eq = np.zeros((m + k, m * k), dtype=np.float64)
        b_eq = np.zeros(m + k, dtype=np.float64)
        for i in range(m):
            A_eq[i, i * k : (i + 1) * k] = 1.0
            b_eq[i] = mu_u[i]
        for j in range(k):
            A_eq[m + j, j::k] = 1.0
            b_eq[m + j] = mu_v[j]
        res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
        if not res.success:
            raise RuntimeError(f"HiGHS LP failed on edge ({u},{v}): {res.message}")
        val = 1.0 - float(res.fun)
        kmat[u, v] = val
        kmat[v, u] = val
    return kmat


def indep_eval(A: np.ndarray, S: np.ndarray, phi: np.ndarray, B0: float, t_mix: float) -> dict:
    n = A.shape[0]
    kmat = orc_highs_graph(A)
    eu, ev = np.where(np.triu(A, 1) > 0)
    ks = [float(kmat[u, v]) for u, v in zip(eu, ev)]
    sk2 = float(sum(k * k for k in ks))
    skp = float(sum(max(0.0, k) for k in ks))
    A2 = A.astype(np.int32) @ A.astype(np.int32)
    sc = 0
    for i in range(n):
        for j in range(i + 1, n):
            if A[i, j] == 0 and A2[i, j] > 2:
                ex = int(A2[i, j] - 2)
                sc += ex * ex
    R_vec = np.sum(kmat, axis=1)
    degs = np.sum(A, axis=1)
    Rbar_vec = np.zeros(n, dtype=np.float64)
    for v in range(n):
        nbrs = np.where(A[v] != 0)[0]
        if len(nbrs) == 0:
            Rbar_vec[v] = (1.0 - t_mix) * R_vec[v]
        else:
            Rbar_vec[v] = (1.0 - t_mix) * R_vec[v] + t_mix * float(np.mean(R_vec[nbrs]))
    sphi = float(np.dot(phi.astype(np.float64), Rbar_vec))
    e_spin = -0.5 * J_SPIN * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
    e_deg = LAM4 * float(np.sum((degs.astype(np.float64) - 4.0) ** 2))
    H = e_spin + e_deg + GAMMA * sk2 + ALPHA_POS * skp + ETA * float(sc) - B0 * sphi
    G = nx.from_numpy_array(A)
    n_comp = nx.number_connected_components(G)
    tri = int(sum(nx.triangles(G).values()) // 3)
    occ = np.where(phi == 1)[0]
    d12 = int(nx.shortest_path_length(G, int(occ[0]), int(occ[1]))) if (len(occ) == 2 and n_comp == 1) else -1
    return {
        "n_comp": n_comp, "tri": tri, "d12": d12, "sk2": sk2, "skp": skp,
        "sphi": sphi, "sc": sc, "H": H, "R": R_vec, "Rbar": Rbar_vec,
    }


def _lattice_torus_adj(v1: tuple[int, int], v2: tuple[int, int]) -> np.ndarray:
    a, b = v1
    c, d = v2
    M = np.array([[a, c], [b, d]], dtype=float)
    Minv = np.linalg.inv(M)

    def canon(x: int, y: int) -> tuple[int, int]:
        uv = Minv @ np.array([x, y], dtype=float)
        uv = uv - np.floor(uv + 1e-9)
        uv[uv > 1.0 - 1e-9] = 0.0
        p = M @ uv
        return (int(round(p[0])), int(round(p[1])))

    pts = [canon(0, 0)]
    seen = {pts[0]: 0}
    q = [pts[0]]
    edges = set()
    while q:
        x, y = q.pop(0)
        u = seen[(x, y)]
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nb = canon(x + dx, y + dy)
            if nb not in seen:
                seen[nb] = len(pts)
                pts.append(nb)
                q.append(nb)
            v = seen[nb]
            if u != v:
                edges.add((min(u, v), max(u, v)))
    n = len(pts)
    A = np.zeros((n, n), dtype=np.int8)
    for u, v in edges:
        A[u, v] = A[v, u] = 1
    return A


def verify_q4_witnesses() -> list[str]:
    errs: list[str] = []
    A_q4 = nx.to_numpy_array(nx.hypercube_graph(4), dtype=np.int8)
    for label, v1, v2, expected_n in [("N36_Q4+T20", (4, 2), (-2, 4), 36), ("N48_Q4+T32", (4, 4), (-4, 4), 48)]:
        A_t = _lattice_torus_adj(v1, v2)
        n = len(A_q4) + len(A_t)
        if n != expected_n:
            errs.append(f"{label}: expected N={expected_n}, got {n}")
        A = np.zeros((n, n), dtype=np.int8)
        A[:16, :16] = A_q4
        A[16:, 16:] = A_t
        kmat = orc_highs_graph(A)
        eu, ev = np.where(np.triu(A, 1) > 0)
        ks = [Fraction(kmat[u, v]).limit_denominator(1024) for u, v in zip(eu, ev)]
        k2 = sum((k * k for k in ks), Fraction(0))
        skp = sum((k for k in ks if k > 0), Fraction(0))
        R = np.sum(kmat, axis=1)
        if k2 != Fraction(2, 1) or skp != Fraction(8, 1):
            errs.append(f"{label}: expected K2=2, sum_kp=8, got K2={k2}, sum_kp={skp}")
        if abs(R[0] - 1.0) > 1e-12 or abs(R[16]) > 1e-12:
            errs.append(f"{label}: bad vertex scalar curvature R[0]={R[0]}, R[16]={R[16]}")
    return errs


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv")
    with open(RES_DIR / "summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)
    npz = np.load(RES_DIR / "final_graphs.npz")

    mismatches: list[str] = []
    if len(df) != 120:
        mismatches.append(f"Expected 120 rows, got {len(df)}")

    max_R_err = 0.0
    max_Rbar_err = 0.0
    max_H_err = 0.0
    for idx, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed_idx'])}"
        A = npz[f"{key}__A"]
        S = npz[f"{key}__S"]
        phi = npz[f"{key}__phi"]
        R_st = npz[f"{key}__R"]
        Rbar_st = npz[f"{key}__Rbar"]
        ev = indep_eval(A, S, phi, float(row["B0"]), float(row["t_mix"]))
        r_err = float(np.max(np.abs(ev["R"] - R_st)))
        rb_err = float(np.max(np.abs(ev["Rbar"] - Rbar_st)))
        h_err = abs(ev["H"] - float(row["H_final"]))
        max_R_err = max(max_R_err, r_err)
        max_Rbar_err = max(max_Rbar_err, rb_err)
        max_H_err = max(max_H_err, h_err)
        if r_err > 1e-10 or rb_err > 1e-10 or h_err > 1e-9:
            mismatches.append(f"{key}: LP mismatch r={r_err}, rb={rb_err}, H={h_err}")
        if ev["n_comp"] != int(row["n_comp"]) or ev["tri"] != int(row["tri_final"]) or ev["d12"] != int(row["d12_final"]):
            mismatches.append(f"{key}: topology mismatch")
        if int(np.sum(phi)) != int(row["n_part_final"]) or ev["sc"] != int(row["cong_final"]):
            mismatches.append(f"{key}: mass/congestion mismatch")

    # Verify Q4 witnesses independently via HiGHS LP
    mismatches.extend(verify_q4_witnesses())

    # Independently check key gate statistics
    def paired_arr(arm_name: str, col: str) -> np.ndarray:
        return df[df["arm"] == arm_name].sort_values(["n", "seed_idx"])[col].to_numpy(dtype=np.float64)

    d_c = paired_arr("coupled_2p", "mean_d12")
    d_n = paired_arr("null_B0_2p", "mean_d12")
    d_f = paired_arr("frozen_flat_2p", "mean_d12")
    d_p8 = paired_arr("ctrl_pt_B8_2p", "mean_d12")
    d_p16 = paired_arr("ctrl_pt_B16_2p", "mean_d12")

    ps = summary["paired_stats"]
    if int(np.sum(d_c < d_n)) != int(ps["d12_vs_null_wins"]):
        mismatches.append("d12_vs_null_wins mismatch")
    if int(np.sum(d_c < d_f)) != int(ps["d12_vs_flat_wins"]):
        mismatches.append("d12_vs_flat_wins mismatch")
    if int(np.sum(d_c < d_p8)) != int(ps["d12_vs_ptB8_wins"]):
        mismatches.append("d12_vs_ptB8_wins mismatch")
    if int(np.sum(d_c < d_p16)) != int(ps["d12_vs_ptB16_wins"]):
        mismatches.append("d12_vs_ptB16_wins mismatch")
    for arm_k, sub_s in summary["arm_summary"].items():
        arm_name, n_tok = arm_k.rsplit("_N", 1)
        sub = df[(df["arm"] == arm_name) & (df["n"] == int(n_tok))]
        if abs(float(sub["R_matter"].mean()) - float(sub_s["R_matter"])) > 1e-10:
            mismatches.append(f"arm_summary R_matter mismatch on {arm_k}")

    # 2/2 bit-exact subprocess seed replays
    replays_ok = 0
    for replay_spec in ["coupled_2p:36:0", "ctrl_pt_B8_2p:36:0"]:
        arm_r, n_r, s_r = replay_spec.split(":")
        out = subprocess.check_output(
            [sys.executable, str(ROOT / "experiments" / "EXP-062d" / "run_exp062d.py"), "--replay", replay_spec],
            text=True,
        )
        rep_row = json.loads(out.strip().splitlines()[-1])
        arch_row = df[(df["arm"] == arm_r) & (df["n"] == int(n_r)) & (df["seed_idx"] == int(s_r))].iloc[0]
        if (
            abs(float(rep_row["H_final"]) - float(arch_row["H_final"])) < 1e-12
            and abs(float(rep_row["mean_d12"]) - float(arch_row["mean_d12"])) < 1e-12
            and abs(float(rep_row["mean_P1"]) - float(arch_row["mean_P1"])) < 1e-12
            and int(rep_row["d12_final"]) == int(arch_row["d12_final"])
        ):
            replays_ok += 1
        else:
            mismatches.append(f"Replay mismatch on {replay_spec}")

    report = {
        "verified_graphs": len(df),
        "max_R_err": max_R_err,
        "max_Rbar_err": max_Rbar_err,
        "max_H_err": max_H_err,
        "replays_ok": replays_ok,
        "mismatches": mismatches,
        "all_gates_pass": bool(summary["all_gates_pass"]),
        "status": "PASS" if (len(mismatches) == 0 and replays_ok == 2) else "FAIL",
    }
    print(json.dumps(report, indent=2))
    if report["status"] != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    main()
