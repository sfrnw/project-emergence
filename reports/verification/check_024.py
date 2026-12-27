"""Standalone independent verifier for EXP-024 (zero imports from run_exp024.py).

Recomputes every graph observable (triangles, squares, bipartiteness, frustration,
LCC size, component count, degree-4 fraction, LCC mean distance, diameter, and
Hamiltonian energy) directly from raw saved arrays in results/EXP-024/final_graphs.npz
and cross-checks against runs.csv and summary.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-024"


def indep_energy(S: np.ndarray, A: np.ndarray, J: float, lam: float, kappa: float) -> float:
    A_i = A.astype(np.int64)
    S_f = S.astype(np.float64)
    e_spin = -0.5 * J * float(np.sum((S_f @ A_i) * S_f))
    deg = A_i.sum(axis=1)
    e_deg = lam * float(np.sum((deg - 4) ** 2))
    cn = A_i @ A_i
    np.fill_diagonal(cn, 0)
    e_cn = 0.5 * kappa * float(np.sum(np.maximum(0, cn - 2)))
    return e_spin + e_deg + e_cn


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

        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        n_tri = int(np.sum(A_i * A2)) // 6
        cn = A2.copy()
        np.fill_diagonal(cn, 0)
        n_sq = int(np.sum(cn * (cn - 1) // 2)) // 4

        G = nx.from_numpy_array(A)
        is_bip = bool(nx.is_bipartite(G))
        comps = list(nx.connected_components(G))
        lcc = max(comps, key=len)
        G_lcc = G.subgraph(lcc)
        mean_d = float(nx.average_shortest_path_length(G_lcc)) if len(lcc) > 1 else 0.0
        diam = int(nx.diameter(G_lcc)) if len(lcc) > 1 else 0
        deg4 = float(np.mean(A_i.sum(axis=1) == 4))

        m = G.number_of_edges()
        if m == 0:
            frust = 0.0
        else:
            iu, iv = np.triu_indices(n, k=1)
            mask = A[iu, iv] != 0
            prods = S[:, iu[mask]] * S[:, iv[mask]]
            frust = float(np.mean(prods > 0)) if float(row["J"]) < 0.0 else float(np.mean(prods < 0))

        en = indep_energy(S, A, float(row["J"]), float(row["lam"]), float(row["kappa"]))

        checks = [
            ("triangles", n_tri, int(row["triangles"])),
            ("squares", n_sq, int(row["squares"])),
            ("n_components", len(comps), int(row["n_components"])),
            ("lcc_size", len(lcc), int(row["lcc_size"])),
            ("diam_lcc", diam, int(row["diam_lcc"])),
            ("odd_cycle_free", int(is_bip), int(bool(row["odd_cycle_free"]))),
        ]
        for name, a_v, b_v in checks:
            if a_v != b_v:
                mismatches.append(f"{key} {name}: {a_v} != {b_v}")

        for name, a_v, b_v in [
            ("mean_dist_lcc", mean_d, float(row["mean_dist_lcc"])),
            ("frac_deg4", deg4, float(row["frac_deg4"])),
            ("frustrated_edge_frac", frust, float(row["frustrated_edge_frac"])),
            ("final_energy", en, float(row["final_energy"])),
        ]:
            diff = abs(a_v - b_v)
            if diff > max_diff:
                max_diff = diff
            if diff > 1e-10:
                mismatches.append(f"{key} {name}: diff={diff:.3e}")

    # Re-aggregate cell means from runs.csv and verify summary.json
    max_reagg = 0.0
    for arm_name, cells in summary["arms"].items():
        for n_str, cell in cells.items():
            sub = df[(df["arm"] == arm_name) & (df["n"] == int(n_str))]
            if int(sub["odd_cycle_free"].sum()) != int(cell["bipartite_count"]):
                mismatches.append(f"summary bip_count mismatch {arm_name} N={n_str}")
            for col in (
                "triangles_per_n",
                "squares_per_n",
                "frustrated_edge_frac",
                "lcc_frac",
                "mean_dist_lcc",
                "dist_ratio_vs_rewired",
            ):
                d = abs(float(sub[col].mean()) - float(cell[col]["mean"]))
                max_reagg = max(max_reagg, d)
                if d > 1e-12:
                    mismatches.append(f"summary {arm_name} N={n_str} {col}: diff={d:.3e}")

    print(
        f"EXP-024 standalone check: {len(df)} graphs verified | "
        f"max_raw_diff={max_diff:.3e} | max_reagg={max_reagg:.3e} | mismatches={len(mismatches)}"
    )
    if mismatches:
        for msg in mismatches[:20]:
            print("  MISMATCH:", msg)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
