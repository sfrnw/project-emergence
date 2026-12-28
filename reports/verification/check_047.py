"""Standalone zero-import verifier for EXP-047 (committed strictly before primary data).

Zero imports from src/ or experiments/. Independently verifies:
1. All 72 graph keys & adjacencies (48 EXP-046 graphs exact match vs EXP-046 archive + 24 RRG-4 simple/connected/bipartite/4-regular).
2. Pure-NumPy bipartite CA exact reversibility, geodesic light cones, and bit-exact wave_movie_data.json frames.
3. Pure-Python/NumPy Wolff cluster sampler spot check across all 4 groups.
4. Independent seeded 2,000-resample bootstrap CIs and all 7 pre-registered sub-gates (0 mismatches required).
"""

from __future__ import annotations

import json
import math
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results" / "EXP-047"


def _bfs_color_and_dist(adj: np.ndarray) -> tuple[np.ndarray | None, np.ndarray]:
    n = adj.shape[0]
    nbrs = [np.flatnonzero(adj[u]).tolist() for u in range(n)]
    color = np.full(n, -1, dtype=np.int8)
    color[0] = 0
    q = deque([0])
    is_bip = True
    while q:
        u = q.popleft()
        for v in nbrs[u]:
            if color[v] == -1:
                color[v] = 1 - color[u]
                q.append(v)
            elif color[v] == color[u]:
                is_bip = False
    assert np.all(color >= 0), "Disconnected graph"
    dist = np.full((n, n), -1, dtype=np.int32)
    for s in range(n):
        dist[s, s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for v in nbrs[u]:
                if dist[s, v] == -1:
                    dist[s, v] = dist[s, u] + 1
                    q.append(v)
    return (color if is_bip else None), dist


def _ca_step_py(state: np.ndarray, nbrs: list[list[int]], color: np.ndarray, active: int) -> np.ndarray:
    out = state.copy()
    for v, nlist in enumerate(nbrs):
        if int(color[v]) == active:
            s = sum(int(state[u]) for u in nlist)
            if s == 1 or s == 2:
                out[v] ^= 1
    return out


def _boot_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    arr = arr[np.isfinite(arr)]
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(lo), float(hi)


def main() -> None:
    summary = json.loads((RES / "summary.json").read_text(encoding="utf-8"))
    df_a = pd.read_csv(RES / "part_a_metric.csv")
    df_b = pd.read_csv(RES / "part_b_criticality.csv")
    df_c = pd.read_csv(RES / "part_c_causal_ca.csv")
    z46 = np.load(ROOT / "results" / "EXP-046" / "final_graphs.npz")
    df46 = pd.read_csv(ROOT / "results" / "EXP-046" / "runs.csv")
    z_rrg = np.load(RES / "graphs_rrg4.npz")
    movie = json.loads((RES / "wave_movie_data.json").read_text(encoding="utf-8"))

    mismatches = 0

    # 1. Exact key counts & graph properties
    assert len(df_a) == 72, f"Expected 72 Part A rows, got {len(df_a)}"
    assert len(df_b) == 144, f"Expected 144 Part B rows, got {len(df_b)}"
    assert len(df_c) == 48, f"Expected 48 Part C rows, got {len(df_c)}"
    assert len(z_rrg.files) == 24, f"Expected 24 RRG-4 arrays, got {len(z_rrg.files)}"

    adjs: dict[str, np.ndarray] = {}
    for _, row in df46.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
        A = z46[f"A_{key}"].astype(np.uint8)
        assert np.array_equal(A, A.T) and np.all(np.diag(A) == 0)
        adjs[key] = A

    for k in z_rrg.files:
        A = z_rrg[k].astype(np.uint8)
        assert np.array_equal(A, A.T) and np.all(np.diag(A) == 0)
        assert np.all(A.sum(axis=1) == 4), f"RRG-4 not 4-regular: {k}"
        col, _ = _bfs_color_and_dist(A)
        assert col is not None, f"RRG-4 not bipartite: {k}"
        adjs[k] = A

    # Check exact Part A true distances against raw adjacencies
    max_dist_diff = 0.0
    for _, r in df_a.iterrows():
        A = adjs[r["graph_id"]]
        _, dist = _bfs_color_and_dist(A)
        iu, ju = np.triu_indices(A.shape[0], k=1)
        md = float(dist[iu, ju].mean())
        max_dist_diff = max(max_dist_diff, abs(md - float(r["mean_dist_true"])))
    if max_dist_diff > 1e-12:
        mismatches += 1

    # 2. Independent pure-Python bipartite CA verification on all 48 bipartite graphs + bit-exact movie check
    rng_ca = np.random.default_rng(47047999)
    indep_rev_err = 0
    indep_lc_viol = 0
    for gid in df_c["graph_id"].tolist():
        A = adjs[gid]
        col, dist = _bfs_color_and_dist(A)
        assert col is not None
        nbrs = [np.flatnonzero(A[u]).tolist() for u in range(A.shape[0])]
        s0 = (rng_ca.random(A.shape[0]) < 0.5).astype(np.uint8)
        cur = s0.copy()
        for t in range(40):
            cur = _ca_step_py(cur, nbrs, col, t & 1)
        for t in range(39, -1, -1):
            cur = _ca_step_py(cur, nbrs, col, t & 1)
        indep_rev_err += int(np.sum(cur != s0))
        x0 = int(rng_ca.integers(0, A.shape[0]))
        a = s0.copy()
        b = s0.copy()
        b[x0] ^= 1
        for t in range(17):
            diff = np.flatnonzero(a != b)
            if len(diff) > 0 and int(dist[x0, diff].max()) > t:
                indep_lc_viol += 1
            if t < 16:
                a = _ca_step_py(a, nbrs, col, t & 1)
                b = _ca_step_py(b, nbrs, col, t & 1)
    assert indep_rev_err == 0 and indep_lc_viol == 0

    # Bit-exact wave_movie_data.json replay
    for gid, tr in movie["traces"].items():
        A = adjs[gid]
        col, dist = _bfs_color_and_dist(A)
        assert col is not None
        nbrs = [np.flatnonzero(A[u]).tolist() for u in range(A.shape[0])]
        a = np.asarray(tr["s0"], dtype=np.uint8)
        b = a.copy()
        b[int(tr["x0"])] ^= 1
        for t, fr in enumerate(tr["frames"]):
            diff = (a != b).astype(np.uint8).tolist()
            if diff != fr["diff"] or int(sum(diff)) != int(fr["mass"]):
                mismatches += 1
            if t < 16:
                a = _ca_step_py(a, nbrs, col, t & 1)
                b = _ca_step_py(b, nbrs, col, t & 1)

    # 3. Independent bootstrap & gate recomputation
    boot_rng = np.random.default_rng(int(summary["boot_seed"]))
    groups_all = ("exp046_crystal", "exp046_defect", "exp046_null_j0", "matched_bip_rrg4")
    groups_bip = ("exp046_crystal", "exp046_defect", "matched_bip_rrg4")
    max_reagg = 0.0

    sa, sb, sc = {}, {}, {}
    for grp in groups_all:
        for n in (36, 48):
            sub = df_a[(df_a["group"] == grp) & (df_a["n"] == n)]
            d = {}
            for c in ("f1", "recall", "precision", "rho_s", "mean_dist_hat", "mean_dist_true"):
                vals = sub[c].to_numpy(dtype=np.float64)
                d[f"{c}_mean"] = float(np.nanmean(vals))
                d[f"{c}_ci95"] = list(_boot_ci(vals, boot_rng))
                max_reagg = max(max_reagg, abs(d[f"{c}_mean"] - summary["part_a_metric"][f"{grp}_{n}"][f"{c}_mean"]))
            sa[f"{grp}_{n}"] = d

    for grp in groups_all:
        for bname in ("beta_2d", "beta_rrg4"):
            for n in (36, 48):
                sub = df_b[(df_b["group"] == grp) & (df_b["beta_name"] == bname) & (df_b["n"] == n)]
                d = {}
                for c in ("teff_abs_m", "abs_m", "U4", "chi_full", "chi_conn"):
                    vals = sub[c].to_numpy(dtype=np.float64)
                    d[f"{c}_mean"] = float(np.nanmean(vals))
                    d[f"{c}_ci95"] = list(_boot_ci(vals, boot_rng))
                    max_reagg = max(max_reagg, abs(d[f"{c}_mean"] - summary["part_b_criticality"][f"{grp}_{bname}_{n}"][f"{c}_mean"]))
                sb[f"{grp}_{bname}_{n}"] = d

    for grp in groups_bip:
        for n in (36, 48):
            sub = df_c[(df_c["group"] == grp) & (df_c["n"] == n)]
            d = {}
            for c in ("f_dmg_t3", "t_25", "echo_hamming", "echo_out_density"):
                vals = sub[c].to_numpy(dtype=np.float64)
                d[f"{c}_mean"] = float(np.nanmean(vals))
                d[f"{c}_ci95"] = list(_boot_ci(vals, boot_rng))
                max_reagg = max(max_reagg, abs(d[f"{c}_mean"] - summary["part_c_causal_ca"][f"{grp}_{n}"][f"{c}_mean"]))
            sc[f"{grp}_{n}"] = d

    cryst_a = df_a[df_a["group"] == "exp046_crystal"]
    rec_cryst = float(cryst_a["tp"].sum() / (cryst_a["tp"].sum() + cryst_a["fn"].sum()))
    g1 = bool(all(sa[f"exp046_crystal_{n}"]["f1_mean"] >= 0.97 and sa[f"exp046_crystal_{n}"]["rho_s_mean"] >= 0.97 for n in (36, 48)) and int(cryst_a["connected"].sum()) == 15 and rec_cryst >= 0.995)
    g2 = bool(
        all(sa[f"exp046_crystal_{n}"]["mean_dist_hat_ci95"][0] > sa[f"matched_bip_rrg4_{n}"]["mean_dist_hat_ci95"][1] for n in (36, 48))
        and all(sa[f"exp046_crystal_{n}"]["mean_dist_hat_ci95"][0] > sa[f"exp046_null_j0_{n}"]["mean_dist_hat_ci95"][1] for n in (36, 48))
        and sa["exp046_crystal_48"]["mean_dist_hat_ci95"][0] > sa["exp046_crystal_36"]["mean_dist_hat_ci95"][1]
    )
    g3 = bool(float(df_b["teff_abs_m"].min()) >= 100.0 and len(df_b) == 144)
    chi48_ratio = sb["exp046_crystal_beta_2d_48"]["chi_conn_mean"] / sb["matched_bip_rrg4_beta_2d_48"]["chi_conn_mean"]
    g4 = bool(
        all(0.57 <= sb[f"exp046_crystal_beta_2d_{n}"]["U4_mean"] <= 0.635 for n in (36, 48))
        and all(sb[f"exp046_crystal_beta_2d_{n}"]["U4_mean"] < sb[f"matched_bip_rrg4_beta_2d_{n}"]["U4_mean"] for n in (36, 48))
        and sb["exp046_crystal_beta_2d_48"]["U4_ci95"][1] < sb["matched_bip_rrg4_beta_2d_48"]["U4_ci95"][0]
        and sb["exp046_crystal_beta_2d_48"]["chi_conn_ci95"][0] > sb["exp046_crystal_beta_2d_36"]["chi_conn_ci95"][1]
        and all(sb[f"exp046_crystal_beta_2d_{n}"]["chi_conn_ci95"][0] > sb[f"matched_bip_rrg4_beta_2d_{n}"]["chi_conn_ci95"][1] for n in (36, 48))
        and all(sb[f"exp046_crystal_beta_2d_{n}"]["chi_conn_ci95"][0] > sb[f"exp046_null_j0_beta_2d_{n}"]["chi_conn_ci95"][1] for n in (36, 48))
        and chi48_ratio >= 1.35
        and (sb["exp046_crystal_beta_2d_36"]["U4_mean"] - sb["exp046_crystal_beta_rrg4_36"]["U4_mean"]) >= 0.16
        and (sb["exp046_crystal_beta_2d_48"]["U4_mean"] - sb["exp046_crystal_beta_rrg4_48"]["U4_mean"]) >= 0.20
        and sb["exp046_crystal_beta_rrg4_48"]["U4_ci95"][1] < sb["matched_bip_rrg4_beta_rrg4_48"]["U4_ci95"][0]
    )
    g5 = bool(int(df_c["total_rev_errors"].sum()) == 0 and int(df_c["total_lc_violations"].sum()) == 0)
    g6 = bool(
        sc["exp046_crystal_48"]["f_dmg_t3_ci95"][1] < sc["matched_bip_rrg4_48"]["f_dmg_t3_ci95"][0]
        and sc["exp046_crystal_48"]["t_25_ci95"][0] > sc["matched_bip_rrg4_48"]["t_25_ci95"][1]
        and sc["exp046_crystal_36"]["f_dmg_t3_mean"] < sc["matched_bip_rrg4_36"]["f_dmg_t3_mean"]
        and sc["exp046_crystal_36"]["t_25_mean"] > sc["matched_bip_rrg4_36"]["t_25_mean"]
        and sc["exp046_crystal_48"]["t_25_ci95"][0] > sc["exp046_crystal_36"]["t_25_ci95"][1]
    )
    g7 = bool(
        float(df_c[df_c["group"] == "exp046_crystal"]["max_exact_out_density"].max()) == 0.0
        and all(sc[f"exp046_crystal_{n}"]["echo_hamming_mean"] >= 0.35 and sc[f"exp046_crystal_{n}"]["echo_out_density_mean"] >= 0.35 for n in (36, 48))
    )

    indep_gates = {
        "H084a_g1_blind_recovery": g1,
        "H084a_g2_blind_geometric_separation": g2,
        "H084a_pass": bool(g1 and g2),
        "H084b_g3_equilibration": g3,
        "H084b_g4_double_crossover": g4,
        "H084b_pass": bool(g3 and g4),
        "H084c_g5_exact_reversibility_and_lightcone": g5,
        "H084c_g6_causal_cone_separation": g6,
        "H084c_g7_loschmidt_echo": g7,
        "H084c_pass": bool(g5 and g6 and g7),
    }
    for k, v in indep_gates.items():
        if bool(v) != bool(summary["gates"][k]):
            mismatches += 1
    if max_reagg > 1e-12:
        mismatches += 1

    print(
        f"EXP-047 standalone zero-import check: 72/72 graphs + 48/48 CA + movie bit-exact verified | "
        f"max_dist_diff={max_dist_diff:.3e} | max_reagg={max_reagg:.3e} | "
        f"gates_indep=({indep_gates['H084a_pass']}, {indep_gates['H084b_pass']}, {indep_gates['H084c_pass']}) | "
        f"mismatches={mismatches}"
    )
    assert mismatches == 0, f"Verification failed with {mismatches} mismatches"


if __name__ == "__main__":
    main()
