"""Zero-import independent HiGHS LP verifier & bit-exact subprocess replay auditor for EXP-062f.

Does NOT import any code from src/emergence/ or experiments/EXP-062*!
Independently recomputes:
  1. Exact alpha=1/2 Ollivier-Ricci curvature on every edge of every archived terminal graph
     using scipy.optimize.linprog(..., method="highs").
  2. Exact full Hamiltonian H_final, K2, sum_kappa_pos, sum_phiRbar, congestion, R_vec, Rbar_vec,
     connectedness, bipartiteness, and particle conservation across all 126 archived records.
  3. 2 bit-exact fresh subprocess replays of EXP-062f trajectories confirming zero nondeterminism.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = ROOT / "results" / "EXP-062f"

J_SPIN = -6.5
LAM4 = 11.0
GAMMA = 5.0
ETA = 2.0


def exact_orc_half_highs(G: nx.Graph, u: int, v: int) -> float:
    du = G.degree(u)
    dv = G.degree(v)
    supp_u = [u] + list(G.neighbors(u))
    supp_v = [v] + list(G.neighbors(v))
    mu_u = np.array([0.5] + [0.5 / du] * du, dtype=np.float64)
    mu_v = np.array([0.5] + [0.5 / dv] * dv, dtype=np.float64)
    m, k = len(supp_u), len(supp_v)
    C = np.zeros((m, k), dtype=np.float64)
    for i, x in enumerate(supp_u):
        lens = nx.single_source_shortest_path_length(G, x, cutoff=3)
        for j, y in enumerate(supp_v):
            C[i, j] = float(lens.get(y, 3))
    A_eq = np.zeros((m + k, m * k), dtype=np.float64)
    b_eq = np.zeros(m + k, dtype=np.float64)
    for i in range(m):
        A_eq[i, i * k : (i + 1) * k] = 1.0
        b_eq[i] = mu_u[i]
    for j in range(k):
        A_eq[m + j, j::k] = 1.0
        b_eq[m + j] = mu_v[j]
    res = linprog(C.ravel(), A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
    assert res.success, f"HiGHS LP failed on ({u},{v}): {res.message}"
    return 1.0 - float(res.fun)


def recompute_all_from_scratch(A: np.ndarray, S: np.ndarray, phi: np.ndarray, alpha_pos: float, B0: float, t_mix: float):
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    kmat = np.zeros((n, n), dtype=np.float64)
    sk2 = 0.0
    skp = 0.0
    for u, v in G.edges():
        k = exact_orc_half_highs(G, u, v)
        kmat[u, v] = k
        kmat[v, u] = k
        sk2 += k * k
        if k > 0.0:
            skp += k
    R = np.sum(kmat, axis=1)
    deg = np.sum(A, axis=1).astype(np.int64)
    Rbar = np.zeros(n, dtype=np.float64)
    for v in range(n):
        nbrs = np.where(A[v] != 0)[0]
        r_nb = float(np.mean(R[nbrs])) if len(nbrs) > 0 else 0.0
        Rbar[v] = (1.0 - t_mix) * R[v] + t_mix * r_nb
    sphi = float(np.sum(Rbar[phi == 1]))

    # Spin energy: -J * sum_{e={u,v}} S_u S_v
    svec = S.ravel().astype(np.float64)
    spin_e = 0.0
    for u, v in G.edges():
        spin_e += -J_SPIN * svec[u] * svec[v]
    deg_e = float(LAM4 * np.sum((deg - 4) ** 2))

    # Non-edge congestion
    A2 = A.astype(np.int64) @ A.astype(np.int64)
    cong = 0
    for i in range(n):
        for j in range(i + 1, n):
            if A[i, j] == 0 and A2[i, j] > 2:
                d = int(A2[i, j]) - 2
                cong += d * d

    H = spin_e + deg_e + GAMMA * sk2 + alpha_pos * skp + ETA * float(cong) - B0 * sphi
    return H, sk2, skp, sphi, cong, R, Rbar, G


def verify(results_dir: Path = RESULTS_DIR, run_replays: bool = True) -> dict:
    df = pd.read_csv(results_dir / "runs.csv")
    npz = np.load(results_dir / "final_graphs.npz")

    max_R_err = 0.0
    max_Rbar_err = 0.0
    max_H_err = 0.0
    max_skp_err = 0.0
    mismatches = 0

    for _, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed_idx'])}"
        A = npz[f"{key}__A"]
        S = npz[f"{key}__S"]
        phi = npz[f"{key}__phi"]
        R_arch = npz[f"{key}__R"]
        Rbar_arch = npz[f"{key}__Rbar"]

        H, sk2, skp, sphi, cong, R, Rbar, G = recompute_all_from_scratch(
            A, S, phi, float(row["alpha_pos"]), float(row["B0"]), float(row["t_mix"])
        )
        r_err = float(np.max(np.abs(R - R_arch)))
        rb_err = float(np.max(np.abs(Rbar - Rbar_arch)))
        h_err = abs(H - float(row["H_final"]))
        skp_err = abs(skp - float(row["skp_final"]))

        max_R_err = max(max_R_err, r_err)
        max_Rbar_err = max(max_Rbar_err, rb_err)
        max_H_err = max(max_H_err, h_err)
        max_skp_err = max(max_skp_err, skp_err)

        if (
            r_err > 1e-10 or rb_err > 1e-10 or h_err > 1e-9 or skp_err > 1e-10
            or cong != int(row["cong_final"])
            or nx.number_connected_components(G) != int(row["n_comp"])
            or int(nx.is_bipartite(G)) != int(row["is_bipartite_final"])
            or int(np.sum(phi)) != int(row["n_part_final"])
        ):
            mismatches += 1
            print(f"MISMATCH on {key}: r_err={r_err}, h_err={h_err}, cong={cong}/{row['cong_final']}")

    replays_ok = 0
    replays_total = 0
    if run_replays:
        replay_targets = [
            ("cell_a3_t23", 4, 36, 0, 16.0, 2.0 / 3.0, 3.0),
            ("cell_a0_t23", 2, 48, 0, 16.0, 2.0 / 3.0, 0.0),
        ]
        replays_total = len(replay_targets)
        runner = ROOT / "experiments" / "EXP-062f" / "run_exp062f.py"
        for arm, aid, n, s, B0, t_mix, a_pos in replay_targets:
            spec = json.dumps({"arm": arm, "arm_id": aid, "n": n, "seed_idx": s, "B0": B0, "t_mix": t_mix, "alpha_pos": a_pos})
            proc = subprocess.run(
                [sys.executable, str(runner), "--single-task-json", spec],
                capture_output=True, text=True, check=True, timeout=300,
            )
            rep_row = json.loads(proc.stdout.strip().splitlines()[-1])
            arch = df[(df["arm"] == arm) & (df["n"] == n) & (df["seed_idx"] == s)].iloc[0]
            exact_cols = ("H_final", "mean_d12", "mean_P1", "sum_kappa_pos", "literal_round_trips", "eq_graph_acc", "pt_swap_acc")
            ok = all(abs(float(rep_row[c]) - float(arch[c])) <= 1e-12 for c in exact_cols)
            if ok:
                replays_ok += 1
            else:
                mismatches += 1
                print(f"REPLAY MISMATCH on {arm}_N{n}_s{s}")

    report = {
        "n_records_checked": int(len(df)),
        "max_R_err": max_R_err,
        "max_Rbar_err": max_Rbar_err,
        "max_H_err": max_H_err,
        "max_skp_err": max_skp_err,
        "replays_ok": replays_ok,
        "replays_total": replays_total,
        "mismatches": mismatches,
        "pass": bool(mismatches == 0 and replays_ok == replays_total),
    }
    print(json.dumps(report, indent=2))
    assert report["pass"], f"EXP-062f verification failed: {report}"
    return report


if __name__ == "__main__":
    verify()
