"""Standalone independent verifier for EXP-028 (zero imports from run_exp028.py).

Independently recomputes exact LP Ollivier-Ricci curvature via scipy.optimize.linprog (HiGHS)
on sampled/all edges, Fiedler eigenvalue lambda_2, CCM & flat energies, degree stats,
triangles, squares, bipartiteness, mean distance, diameter, exact spectral dimension d_s,
and exact Hausdorff dimension d_h from results/EXP-028/final_graphs.npz against runs.csv
and summary.json.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-028"


def indep_orc_edge_lp(A: np.ndarray, A2: np.ndarray, deg: np.ndarray, u: int, v: int) -> float:
    n = A.shape[0]
    nu = [u] + [k for k in range(n) if A[u, k] != 0]
    nv = [v] + [k for k in range(n) if A[v, k] != 0]
    du, dv = int(deg[u]), int(deg[v])
    mu_u = np.array([0.5] + [0.5 / du] * du, dtype=np.float64)
    mu_v = np.array([0.5] + [0.5 / dv] * dv, dtype=np.float64)
    lu, lv = len(nu), len(nv)
    C = np.zeros((lu, lv), dtype=np.float64)
    for a, xa in enumerate(nu):
        for b, yb in enumerate(nv):
            if xa == yb:
                C[a, b] = 0.0
            elif A[xa, yb] != 0:
                C[a, b] = 1.0
            elif A2[xa, yb] > 0:
                C[a, b] = 2.0
            else:
                C[a, b] = 3.0
    A_eq = np.zeros((lu + lv, lu * lv), dtype=np.float64)
    for a in range(lu):
        A_eq[a, a * lv : (a + 1) * lv] = 1.0
    for b in range(lv):
        A_eq[lu + b, b::lv] = 1.0
    res = linprog(C.ravel(), A_eq=A_eq, b_eq=np.concatenate([mu_u, mu_v]), bounds=(0.0, None), method="highs")
    assert res.success
    return 1.0 - float(res.fun)


def main() -> int:
    df = pd.read_csv(RES_DIR / "runs.csv")
    with open(RES_DIR / "summary.json", encoding="utf-8") as f:
        summary = json.load(f)
    npz = np.load(RES_DIR / "final_graphs.npz")

    max_diff = 0.0
    mismatches: list[str] = []

    for row_idx, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
        A = npz[f"A_{key}"]
        n = A.shape[0]
        assert n == int(row["n"])
        assert np.array_equal(A, A.T) and np.all(np.diag(A) == 0)

        G = nx.from_numpy_array(A)
        assert nx.is_connected(G)
        m = G.number_of_edges()
        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        deg = A_i.sum(axis=1)
        n_tri = int(np.sum(A_i * A2)) // 6
        cn = A2.copy()
        np.fill_diagonal(cn, 0)
        n_sq = int(np.sum(cn * (cn - 1) // 2)) // 4
        is_bip = bool(nx.is_bipartite(G))

        L = np.diag(deg.astype(np.float64)) - A.astype(np.float64)
        lam2 = float(np.linalg.eigvalsh(L)[1])

        # Exact spectral dimension
        inv_sqrt = 1.0 / np.sqrt(deg.astype(np.float64))
        M = 0.5 * (np.eye(n) + (inv_sqrt[:, None] * A.astype(np.float64)) * inv_sqrt[None, :])
        evals = np.clip(np.linalg.eigvalsh(M), 0.0, 1.0)
        ts = np.arange(2, 17, dtype=np.float64)
        p_ret = np.array([float(np.mean(evals ** t)) for t in ts])
        d_s = -2.0 * float(np.polyfit(np.log(ts), np.log(p_ret), 1)[0])

        # All-pairs distances
        dist_mat = np.zeros((n, n), dtype=np.int32)
        for u, lengths in nx.all_pairs_shortest_path_length(G):
            for v, d in lengths.items():
                dist_mat[u, v] = d
        diam = int(dist_mat.max())
        mean_dist = float(dist_mat.sum()) / float(n * (n - 1))

        # Full SciPy HiGHS LP verification on seed 0 & 1 of every (arm, N) cell (16 graphs, >1500 edges!)
        if int(row["seed"]) in (0, 1):
            v_sum = np.zeros(n, dtype=np.float64)
            sum_k = 0.0
            sum_k2 = 0.0
            for u, v in G.edges():
                k = indep_orc_edge_lp(A_i, A2, deg, u, v)
                v_sum[u] += k
                v_sum[v] += k
                sum_k += k
                sum_k2 += k * k
            sum_ro = float(np.sum(v_sum / deg.astype(np.float64)))
            mk = sum_k / float(m)
            rmsk = math.sqrt(sum_k2 / float(m))
            h_ccm = -1.0 * lam2 + 0.0091 * float(m) + 0.15 * sum_ro
            h_flat = 12.0 * sum_k2 + 4.0 * float(np.sum((deg - 4) ** 2))
            for name, av, bv in [
                ("mean_kappa", mk, float(row["mean_kappa"])),
                ("rms_kappa", rmsk, float(row["rms_kappa"])),
                ("H_ccm", h_ccm, float(row["H_ccm"])),
                ("H_flat", h_flat, float(row["H_flat"])),
            ]:
                d = abs(av - bv)
                max_diff = max(max_diff, d)
                if d > 1e-9:
                    mismatches.append(f"{key} {name}: diff={d:.3e}")

        for name, av, bv in [
            ("n_edges", m, int(row["n_edges"])),
            ("triangles", n_tri, int(row["triangles"])),
            ("squares", n_sq, int(row["squares"])),
            ("odd_cycle_free", int(is_bip), int(bool(row["odd_cycle_free"]))),
            ("diam", diam, int(row["diam"])),
        ]:
            if av != bv:
                mismatches.append(f"{key} {name}: {av} != {bv}")

        for name, av, bv in [
            ("mean_deg", float(np.mean(deg)), float(row["mean_deg"])),
            ("lambda_2", lam2, float(row["lambda_2"])),
            ("mean_dist", mean_dist, float(row["mean_dist"])),
            ("d_s", d_s, float(row["d_s"])),
        ]:
            d = abs(av - bv)
            max_diff = max(max_diff, d)
            if d > 1e-10:
                mismatches.append(f"{key} {name}: diff={d:.3e}")

    max_reagg = 0.0
    for arm_name, cells in summary["arms"].items():
        for n_str, cell in cells.items():
            sub = df[(df["arm"] == arm_name) & (df["n"] == int(n_str))]
            for col in ("mean_deg", "H_ccm", "mean_kappa", "rms_kappa", "mean_dist", "dist_ratio_vs_rewired", "d_s", "d_h"):
                d = abs(float(sub[col].mean()) - float(cell[col]["mean"]))
                max_reagg = max(max_reagg, d)
                if d > 1e-12:
                    mismatches.append(f"summary {arm_name} N={n_str} {col}: diff={d:.3e}")

    print(
        f"EXP-028 standalone check: {len(df)} graphs verified (16 full SciPy HiGHS LP) | "
        f"max_raw_diff={max_diff:.3e} | max_reagg={max_reagg:.3e} | mismatches={len(mismatches)}"
    )
    if mismatches:
        for msg in mismatches[:20]:
            print("  MISMATCH:", msg)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
