"""Standalone independent verifier for EXP-030 (zero imports from run_exp030.py).

Verifies all 64 graphs in results/EXP-030/final_graphs.npz against runs.csv and
summary.json, including independent SciPy HiGHS LP Ollivier-Ricci curvature verification
on seeds 0 and 1 of every (arm, N) cell (16 graphs), exact node_connectivity, bipartiteness,
triangles, squares, exact local spectral dimension d_s_loc(t=6), and summary re-aggregation.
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
RES_DIR = ROOT / "results" / "EXP-030"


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

    for _, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
        A = npz[f"A_{key}"]
        S = npz[f"S_{key}"]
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
        nc = int(nx.node_connectivity(G))
        md = float(nx.average_shortest_path_length(G))
        diam = int(nx.diameter(G))

        # Exact local spectral dimension at t=6
        inv_sqrt = 1.0 / np.sqrt(deg.astype(np.float64))
        M = 0.5 * (np.eye(n) + (inv_sqrt[:, None] * A.astype(np.float64)) * inv_sqrt[None, :])
        evals = np.clip(np.linalg.eigvalsh(M), 0.0, 1.0)
        p5 = float(np.mean(evals ** 5))
        p6 = float(np.mean(evals ** 6))
        p7 = float(np.mean(evals ** 7))
        ds6 = -2.0 * (math.log(p7) - math.log(p5)) / (math.log(7.0) - math.log(5.0))

        # Full HiGHS LP ORC check on seeds 0, 1 of each cell
        if int(row["seed"]) in (0, 1):
            ks = np.array([indep_orc_edge_lp(A_i, A2, deg, u, v) for u, v in G.edges()], dtype=np.float64)
            mk = float(np.mean(ks))
            rmsk = math.sqrt(float(np.mean(ks ** 2)))
            ffe = float(np.mean(np.abs(ks) < 1e-9))
            e_spin = -0.5 * float(row["J"]) * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
            e_deg = float(row["lam"]) * float(np.sum((deg - 4) ** 2))
            en = e_spin + float(row["gamma"]) * float(np.sum(ks ** 2)) + e_deg
            for name, av, bv in [
                ("mean_kappa", mk, float(row["mean_kappa"])),
                ("rms_kappa", rmsk, float(row["rms_kappa"])),
                ("frac_flat_edges", ffe, float(row["frac_flat_edges"])),
                ("final_energy", en, float(row["final_energy"])),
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
            ("node_connectivity", nc, int(row["node_connectivity"])),
            ("diam", diam, int(row["diam"])),
        ]:
            if av != bv:
                mismatches.append(f"{key} {name}: {av} != {bv}")

        for name, av, bv in [
            ("mean_deg", float(np.mean(deg)), float(row["mean_deg"])),
            ("mean_dist", md, float(row["mean_dist"])),
            ("d_s_loc_6", ds6, float(row["d_s_loc_6"])),
            ("p6_over_inv_n", p6 * n, float(row["p6_over_inv_n"])),
        ]:
            d = abs(av - bv)
            max_diff = max(max_diff, d)
            if d > 1e-10:
                mismatches.append(f"{key} {name}: diff={d:.3e}")

    max_reagg = 0.0
    for arm_name, cells in summary["arms"].items():
        for n_str, cell in cells.items():
            sub = df[(df["arm"] == arm_name) & (df["n"] == int(n_str))]
            if int(sub["odd_cycle_free"].sum()) != int(cell["bipartite_count"]):
                mismatches.append(f"summary bip mismatch {arm_name} N={n_str}")
            if int(sub["is_3connected"].sum()) != int(cell["n_3connected"]):
                mismatches.append(f"summary 3c mismatch {arm_name} N={n_str}")
            for col in ("mean_deg", "rms_kappa", "frac_flat_edges", "mean_dist", "dist_ratio_vs_rewired", "d_s_loc_6"):
                d = abs(float(sub[col].mean()) - float(cell[col]["mean"]))
                max_reagg = max(max_reagg, d)
                if d > 1e-12:
                    mismatches.append(f"summary {arm_name} N={n_str} {col}: diff={d:.3e}")

    print(
        f"EXP-030 standalone check: {len(df)} graphs verified (16 full SciPy HiGHS LP) | "
        f"max_raw_diff={max_diff:.3e} | max_reagg={max_reagg:.3e} | mismatches={len(mismatches)}"
    )
    if mismatches:
        for msg in mismatches[:20]:
            print("  MISMATCH:", msg)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
