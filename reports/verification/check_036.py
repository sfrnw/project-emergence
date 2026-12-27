"""Standalone independent verifier for EXP-036 (zero imports from run_exp036.py).

Verifies all 64 graphs in results/EXP-036/final_graphs.npz against runs.csv and
summary.json, including independent SciPy HiGHS LP Ollivier-Ricci curvature verification
and Reeb 1-width on seeds 0 and 1 of every (arm, N) cell (16 graphs) PLUS every
perfect_flat_surface graph, exact sum_cong, square multiplicities, and summary re-aggregation.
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
RES_DIR = ROOT / "results" / "EXP-036"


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


def indep_reeb_1width(G: nx.Graph) -> int:
    dist = dict(nx.all_pairs_shortest_path_length(G))
    best = 10**9
    for s in G.nodes():
        layers: dict[int, list[int]] = {}
        for v, d in dist[s].items():
            layers.setdefault(d, []).append(v)
        w_s = 0
        for lv in layers.values():
            H = nx.Graph()
            H.add_nodes_from(lv)
            for i in range(len(lv)):
                du = dist[lv[i]]
                for j in range(i + 1, len(lv)):
                    if du[lv[j]] <= 2:
                        H.add_edge(lv[i], lv[j])
            for comp in nx.connected_components(H):
                cl = list(comp)
                cd = 0
                for i in range(len(cl)):
                    du = dist[cl[i]]
                    for j in range(i + 1, len(cl)):
                        if du[cl[j]] > cd:
                            cd = du[cl[j]]
                if cd > w_s:
                    w_s = cd
        if w_s < best:
            best = w_s
    return int(best)


def main() -> int:
    df = pd.read_csv(RES_DIR / "runs.csv")
    with open(RES_DIR / "summary.json", encoding="utf-8") as f:
        summary = json.load(f)
    npz = np.load(RES_DIR / "final_graphs.npz")

    max_diff = 0.0
    mismatches: list[str] = []
    lp_checked = 0

    for _, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
        A = npz[f"A_{key}"]
        S = npz[f"S_{key}"]
        n = A.shape[0]
        assert n == int(row["n"]) and S.shape == (1, n)
        assert np.array_equal(A, A.T) and np.all(np.diag(A) == 0)

        G = nx.from_numpy_array(A)
        assert nx.is_connected(G)
        m = G.number_of_edges()
        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        deg = A_i.sum(axis=1)
        iu, iv = np.triu_indices(n, k=1)
        off_cn = A2[iu, iv]
        sum_cong = int(np.sum(np.maximum(0, off_cn - 2) ** 2))
        n_gt2_pairs = int(np.sum(off_cn > 2))
        is_bip = bool(nx.is_bipartite(G))
        nc = int(nx.node_connectivity(G))
        md = float(nx.average_shortest_path_length(G))
        diam = int(nx.diameter(G))

        inv_sqrt = 1.0 / np.sqrt(deg.astype(np.float64))
        M_rw = 0.5 * (np.eye(n) + (inv_sqrt[:, None] * A.astype(np.float64)) * inv_sqrt[None, :])
        evals = np.clip(np.linalg.eigvalsh(M_rw), 0.0, 1.0)
        P = {t: float(np.mean(evals ** t)) for t in (5, 6, 7, 14, 16)}
        ds15 = -2.0 * (math.log(P[16]) - math.log(P[14])) / (math.log(16.0) - math.log(14.0))

        n_eq2, n_gt2 = 0, 0
        for u, v in G.edges():
            au = [x for x in G.neighbors(u) if x != v]
            bv = [y for y in G.neighbors(v) if y != u]
            c = sum(1 for x in au for y in bv if G.has_edge(x, y))
            if c == 2:
                n_eq2 += 1
            elif c > 2:
                n_gt2 += 1

        if int(row["seed"]) in (0, 1) or bool(row["perfect_flat_surface"]):
            lp_checked += 1
            ks = np.array([indep_orc_edge_lp(A_i, A2, deg, u, v) for u, v in G.edges()], dtype=np.float64)
            mk = float(np.mean(ks))
            rmsk = math.sqrt(float(np.mean(ks ** 2)))
            ffe = float(np.mean(np.abs(ks) < 1e-9))
            e_spin = -0.5 * float(row["J"]) * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
            e_deg = float(row["lam"]) * float(np.sum((deg - 4) ** 2))
            e_cong = float(row["eta"]) * float(sum_cong)
            en = e_spin + float(row["gamma"]) * float(np.sum(ks ** 2)) + e_deg + e_cong
            rw = indep_reeb_1width(G)
            if rw != int(row["reeb_1width"]):
                mismatches.append(f"{key} reeb_1width: {rw} != {int(row['reeb_1width'])}")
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
            ("sum_cong", sum_cong, int(row["sum_cong"])),
            ("n_cn_gt2_pairs", n_gt2_pairs, int(row["n_cn_gt2_pairs"])),
            ("n_edges", m, int(row["n_edges"])),
            ("odd_cycle_free", int(is_bip), int(bool(row["odd_cycle_free"]))),
            ("node_connectivity", nc, int(row["node_connectivity"])),
            ("diam", diam, int(row["diam"])),
        ]:
            if av != bv:
                mismatches.append(f"{key} {name}: {av} != {bv}")

        for name, av, bv in [
            ("frac_edges_in_2sq", n_eq2 / float(m), float(row["frac_edges_in_2sq"])),
            ("frac_edges_in_gt2_sq", n_gt2 / float(m), float(row["frac_edges_in_gt2_sq"])),
            ("mean_dist", md, float(row["mean_dist"])),
            ("d_s_loc_15", ds15, float(row["d_s_loc_15"])),
            ("p6_over_inv_n", P[6] * n, float(row["p6_over_inv_n"])),
        ]:
            d = abs(av - bv)
            max_diff = max(max_diff, d)
            if d > 1e-10:
                mismatches.append(f"{key} {name}: diff={d:.3e}")

    max_reagg = 0.0
    for arm_name, cells in summary["arms"].items():
        for n_str, cell in cells.items():
            sub = df[(df["arm"] == arm_name) & (df["n"] == int(n_str))]
            if int(sub["perfect_flat_surface"].sum()) != int(cell["perfect_flat_surface_count"]):
                mismatches.append(f"summary perf mismatch {arm_name} N={n_str}")
            for col in ("rms_kappa", "frac_flat_edges", "frac_edges_in_2sq", "frac_edges_in_gt2_sq", "mean_dist", "d_s_loc_15"):
                d = abs(float(sub[col].mean()) - float(cell[col]["mean"]))
                max_reagg = max(max_reagg, d)
                if d > 1e-12:
                    mismatches.append(f"summary {arm_name} N={n_str} {col}: diff={d:.3e}")

    print(
        f"EXP-036 standalone check: {len(df)} graphs verified ({lp_checked} full SciPy HiGHS LP + Reeb 1-width) | "
        f"max_raw_diff={max_diff:.3e} | max_reagg={max_reagg:.3e} | mismatches={len(mismatches)}"
    )
    if mismatches:
        for msg in mismatches[:20]:
            print("  MISMATCH:", msg)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
