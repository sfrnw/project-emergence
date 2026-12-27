"""Standalone independent verifier for EXP-026 (zero imports from run_exp026.py).

Recomputes every graph observable (triangles, squares, bipartiteness, LCC size,
component count, degree statistics, cn_excess_pairs, frac_cn_in_02, LCC mean distance,
and diameter) directly from raw saved adjacency matrices in results/EXP-026/final_graphs.npz
and cross-checks against runs.csv and summary.json.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-026"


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
        n = A.shape[0]
        assert n == int(row["n"])
        assert np.array_equal(A, A.T) and np.all(np.diag(A) == 0)

        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        n_tri = int(np.sum(A_i * A2)) // 6
        cn = A2.copy()
        np.fill_diagonal(cn, 0)
        n_sq = int(np.sum(cn * (cn - 1) // 2)) // 4
        iu, iv = np.triu_indices(n, k=1)
        cn_u = cn[iu, iv]
        cn_ex = int(np.sum(cn_u > 2))
        cn_pos = cn_u[cn_u > 0]
        f_cn02 = float(np.mean(cn_pos == 2)) if len(cn_pos) > 0 else 0.0

        G = nx.from_numpy_array(A)
        is_bip = bool(nx.is_bipartite(G))
        comps = list(nx.connected_components(G))
        lcc = max(comps, key=len)
        G_lcc = G.subgraph(lcc)
        mean_d = float(nx.average_shortest_path_length(G_lcc)) if len(lcc) > 1 else 0.0
        diam = int(nx.diameter(G_lcc)) if len(lcc) > 1 else 0
        deg = A_i.sum(axis=1)

        for name, av, bv in [
            ("n_edges", G.number_of_edges(), int(row["n_edges"])),
            ("triangles", n_tri, int(row["triangles"])),
            ("squares", n_sq, int(row["squares"])),
            ("odd_cycle_free", int(is_bip), int(bool(row["odd_cycle_free"]))),
            ("n_components", len(comps), int(row["n_components"])),
            ("max_comp_size", len(lcc), int(row["max_comp_size"])),
            ("cn_excess_pairs", cn_ex, int(row["cn_excess_pairs"])),
            ("diam_lcc", diam, int(row["diam_lcc"])),
        ]:
            if av != bv:
                mismatches.append(f"{key} {name}: {av} != {bv}")

        for name, av, bv in [
            ("mean_deg", float(np.mean(deg)), float(row["mean_deg"])),
            ("frac_deg4", float(np.mean(deg == 4)), float(row["frac_deg4"])),
            ("frac_cn_in_02", f_cn02, float(row["frac_cn_in_02"])),
            ("mean_dist_lcc", mean_d, float(row["mean_dist_lcc"])),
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
                mismatches.append(f"summary bip_count mismatch {arm_name} N={n_str}")
            for col in (
                "triangles_per_n",
                "squares_per_n",
                "lcc_frac",
                "mean_deg",
                "cn_excess_pairs",
                "frac_cn_in_02",
                "mean_dist_lcc",
                "dist_ratio_vs_rewired",
            ):
                m_csv = float(sub[col].mean())
                m_sum = float(cell[col]["mean"])
                d = abs(m_csv - m_sum)
                max_reagg = max(max_reagg, d)
                if d > 1e-12:
                    mismatches.append(f"summary {arm_name} N={n_str} {col}: diff={d:.3e}")

    print(
        f"EXP-026 standalone check: {len(df)} graphs verified | "
        f"max_raw_diff={max_diff:.3e} | max_reagg={max_reagg:.3e} | mismatches={len(mismatches)}"
    )
    if mismatches:
        for msg in mismatches[:20]:
            print("  MISMATCH:", msg)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
