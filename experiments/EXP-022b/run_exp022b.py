"""EXP-022b (H071a / H071b / H071c): Repaired Un-Permutation & Prospective Confirmation of
Unified Coordinate-Free Emergence (METRIC + SCALE + REVERSIBLE CAUSALITY) on Archived EXP-017 Surfaces.

Pre-registered at commit 295d8df (experiments/EXP-022b/SPECIFICATION.md).
Fresh disjoint seed stream: np.random.SeedSequence([22023, 46]).
"""

from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.compute import full_speed
from emergence.provenance import collect_provenance, save_json

_spec22 = importlib.util.spec_from_file_location("exp022_base_mod", ROOT / "experiments" / "EXP-022" / "run_exp022.py")
assert _spec22 is not None and _spec22.loader is not None
exp22 = importlib.util.module_from_spec(_spec22)
_spec22.loader.exec_module(exp22)

OUT_DIR = ROOT / "results" / "EXP-022b"


def unpermute_adjacency(adj_perm: np.ndarray, perm: np.ndarray) -> np.ndarray:
    """Undo relabeling u -> perm[u]: original pair (u, v) lives at (perm[u], perm[v])."""
    return adj_perm[np.ix_(perm, perm)]


def main() -> None:
    full_speed()
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ss = np.random.SeedSequence([22023, 46])
    ss_rrg, ss_a, ss_b, ss_c = ss.spawn(4)

    print("[EXP-022b] Loading 59 archived EXP-017 crystallized surfaces, 15 chains & generating 59 fresh RRG-4 controls...")
    graphs = exp22.load_exp017_substrates(ss_rrg)
    for g in graphs:
        g["color"], g["dist"] = exp22.bfs_bipartition_and_dist(g["nb"])

    # --- PART A: Blind Spin-Correlation Metric & Adjacency Recovery (Un-Permutation Fixed!) ---
    print(f"[EXP-022b] Running Part A: Blind metric recovery on {len(graphs)} permuted graphs (T=12,000, beta={exp22.BETA_SUBCRIT})...")
    a_streams = ss_a.spawn(len(graphs))
    part_a_rows: list[dict[str, Any]] = []
    for idx, g in enumerate(graphs):
        rng = np.random.default_rng(a_streams[idx])
        n = g["n"]
        perm = rng.permutation(n).astype(np.int32)
        nb_perm = exp22.permute_nb(g["nb"], perm)
        seed_u64 = np.uint64(rng.integers(1, 2**63 - 1))
        spins_perm = exp22._wolff_ising_samples_numba(nb_perm, exp22.BETA_SUBCRIT, 200, 12000, 2, seed_u64)
        adj_hat_perm = exp22.blind_precision_bonferroni_graph(spins_perm, alpha=0.05)
        adj_hat = unpermute_adjacency(adj_hat_perm, perm)
        ev = exp22.evaluate_inferred_graph(adj_hat, g["nb"], g["dist"])
        part_a_rows.append({"graph_id": g["graph_id"], "group": g["group"], "family": g["family"], "n": n, **ev})
    df_a = pd.DataFrame(part_a_rows)

    # --- PART B: Double Critical Crossover (2D Ising vs Bethe RRG-4) ---
    sc_graphs = [g for g in graphs if g["group"] in ("surface", "rrg4")]
    print(f"[EXP-022b] Running Part B: Double critical crossover on {len(sc_graphs)} graphs x 2 couplings (236 Wolff chains)...")
    b_streams = ss_b.spawn(len(sc_graphs) * 2)
    part_b_rows: list[dict[str, Any]] = []
    b_idx = 0
    for g in sc_graphs:
        n = g["n"]
        for beta_name, beta_val in [("beta_2d", exp22.BETA_2D_CRIT), ("beta_rrg4", exp22.BETA_RRG4_CRIT)]:
            rng = np.random.default_rng(b_streams[b_idx])
            b_idx += 1
            seed_u64 = np.uint64(rng.integers(1, 2**63 - 1))
            spins = exp22._wolff_ising_samples_numba(g["nb"], beta_val, 300, 8000, 3, seed_u64)
            m = spins.mean(axis=1, dtype=np.float64)
            abs_m = np.abs(m)
            m2 = float(np.mean(m ** 2))
            m4 = float(np.mean(m ** 4))
            m1 = float(np.mean(abs_m))
            u4 = float(1.0 - m4 / (3.0 * max(m2 * m2, 1e-18)))
            chi_full = float(n * beta_val * m2)
            chi_conn = float(n * beta_val * max(m2 - m1 * m1, 0.0))
            teff = exp22.first_zero_sokal_teff(abs_m)
            part_b_rows.append({
                "graph_id": g["graph_id"], "group": g["group"], "family": g["family"], "n": n,
                "beta_name": beta_name, "beta": beta_val,
                "teff_abs_m": teff, "abs_m": m1, "U4": u4, "chi_full": chi_full, "chi_conn": chi_conn,
            })
    df_b = pd.DataFrame(part_b_rows)

    # --- PART C: Coordinate-Free Bijective Bipartite Graph CA ---
    print(f"[EXP-022b] Running Part C: Bijective bipartite graph CA on {len(graphs)} graphs x 16 seeds (2,128 runs)...")
    c_streams = ss_c.spawn(len(graphs))
    part_c_rows: list[dict[str, Any]] = []
    curve_c_rows: list[dict[str, Any]] = []
    n_ca_seeds = 16
    for idx, g in enumerate(graphs):
        rng = np.random.default_rng(c_streams[idx])
        n = g["n"]
        nb = g["nb"]
        color = g["color"]
        dist = g["dist"]

        tot_rev_err = 0
        tot_lc_viol = 0
        max_exact_out_dens = 0.0
        fdmg3_list = []
        t25_list = []
        hecho_list = []
        out_dens_list = []
        dmg_curve = np.zeros(17, dtype=np.float64)

        for _ in range(n_ca_seeds):
            s0 = (rng.random(n) < 0.50).astype(np.uint8)
            s_f = exp22.evolve_bipartite_ca(s0, nb, color, 40, 0, False)
            s_r = exp22.evolve_bipartite_ca(s_f, nb, color, 40, 39, True)
            s_b = exp22.evolve_bipartite_ca(s0, nb, color, 40, -1, True)
            s_ret = exp22.evolve_bipartite_ca(s_b, nb, color, 40, -40, False)
            tot_rev_err += int(np.sum(s_r != s0)) + int(np.sum(s_ret != s0))

            x0 = int(rng.integers(0, n))
            rmax, mass = exp22.bipartite_ca_damage_profile(s0, x0, nb, color, dist[x0], 16)
            tot_lc_viol += int(np.sum(rmax > np.arange(17, dtype=np.int32)))
            frac = mass / float(n)
            dmg_curve += frac
            fdmg3_list.append(float(frac[3]))
            hit25 = np.nonzero(frac >= 0.25)[0]
            t25_list.append(float(hit25[0]) if hit25.size > 0 else 17.0)

            r0 = 1
            while int(np.sum(dist[x0] <= r0)) < (n // 4):
                r0 += 1
            ball_mask = (dist[x0] <= r0)
            s_ball = ball_mask.astype(np.uint8)
            s_mid = exp22.evolve_bipartite_ca(s_ball, nb, color, 24, 0, False)
            s_ex = exp22.evolve_bipartite_ca(s_mid, nb, color, 24, 23, True)
            tot_rev_err += int(np.sum(s_ex != s_ball))
            max_exact_out_dens = max(max_exact_out_dens, float(s_ex[~ball_mask].mean()))

            flip_v = int(rng.integers(0, n))
            s_mid_p = s_mid.copy()
            s_mid_p[flip_v] ^= np.uint8(1)
            s_ec = exp22.evolve_bipartite_ca(s_mid_p, nb, color, 24, 23, True)
            hecho_list.append(float(np.mean(s_ec != s_ball)))
            out_dens_list.append(float(s_ec[~ball_mask].mean()))

        dmg_curve /= float(n_ca_seeds)
        part_c_rows.append({
            "graph_id": g["graph_id"], "group": g["group"], "family": g["family"], "n": n,
            "total_rev_errors": tot_rev_err,
            "total_lc_violations": tot_lc_viol,
            "max_exact_out_density": max_exact_out_dens,
            "f_dmg_t3": float(np.mean(fdmg3_list)),
            "t_25": float(np.mean(t25_list)),
            "echo_hamming": float(np.mean(hecho_list)),
            "echo_out_density": float(np.mean(out_dens_list)),
        })
        for t in range(17):
            curve_c_rows.append({"graph_id": g["graph_id"], "group": g["group"], "n": n, "t": t, "dmg_frac": float(dmg_curve[t])})

    df_c = pd.DataFrame(part_c_rows)
    df_c_curves = pd.DataFrame(curve_c_rows)

    boot_rng = np.random.default_rng(np.random.SeedSequence([22023, 46, 777]))

    def agg_group(df_in: pd.DataFrame, cols: list[str], by_cols: list[str]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for keys, grp in df_in.groupby(by_cols):
            k_str = "_".join(str(k) for k in (keys if isinstance(keys, tuple) else (keys,)))
            rec: dict[str, Any] = {"n_graphs": int(len(grp))}
            for col in cols:
                m, lo, hi = exp22.bootstrap_mean_ci(grp[col].to_numpy(), boot_rng)
                rec[f"{col}_mean"] = m
                rec[f"{col}_ci95"] = [lo, hi]
                rec[f"{col}_min"] = float(grp[col].min())
                rec[f"{col}_max"] = float(grp[col].max())
            out[k_str] = rec
        return out

    sum_a = agg_group(df_a, ["f1", "rho_s", "mean_dist_hat", "diam_hat"], ["group", "n"])
    sum_b = agg_group(df_b, ["teff_abs_m", "abs_m", "U4", "chi_full", "chi_conn"], ["group", "beta_name", "n"])
    sum_c = agg_group(df_c, ["f_dmg_t3", "t_25", "echo_hamming", "echo_out_density"], ["group", "n"])

    # Evaluate Pre-Registered H071a, H071b, H071c Gates
    g1 = (
        all(sum_a[f"surface_{n}"]["f1_mean"] >= 0.97 and sum_a[f"surface_{n}"]["rho_s_mean"] >= 0.96 for n in (36, 48, 64, 80))
        and float(df_a[df_a["group"] == "surface"]["f1"].mean()) >= 0.98
        and float(df_a[df_a["group"] == "surface"]["rho_s"].mean()) >= 0.97
    )
    g2 = (
        all(sum_a[f"surface_{n}"]["mean_dist_hat_ci95"][0] > sum_a[f"rrg4_{n}"]["mean_dist_hat_ci95"][1] for n in (36, 48, 64))
        and sum_a["surface_80"]["mean_dist_hat_min"] > sum_a["rrg4_80"]["mean_dist_hat_max"]
        and sum_a["rrg4_48"]["mean_dist_hat_ci95"][1] < sum_a["surface_48"]["mean_dist_hat_ci95"][0]
        and sum_a["surface_48"]["mean_dist_hat_ci95"][1] < sum_a["chain_48"]["mean_dist_hat_ci95"][0]
    )
    h071a_pass = bool(g1 and g2)

    min_teff = float(df_b["teff_abs_m"].min())
    g3 = bool(min_teff >= 100.0)
    chi_s = [sum_b[f"surface_beta_2d_{n}"]["chi_conn_mean"] for n in (36, 48, 64, 80)]
    g4 = (
        all(0.55 <= sum_b[f"surface_beta_2d_{n}"]["U4_mean"] <= 0.625 for n in (64, 80))
        and all(sum_b[f"rrg4_beta_2d_{n}"]["U4_mean"] >= 0.630 for n in (64, 80))
        and all(sum_b[f"surface_beta_2d_{n}"]["U4_ci95"][1] < sum_b[f"rrg4_beta_2d_{n}"]["U4_ci95"][0] for n in (36, 48, 64))
        and all(chi_s[i] < chi_s[i + 1] for i in range(3))
        and sum_b["surface_beta_2d_64"]["chi_conn_mean"] >= 1.8 * sum_b["rrg4_beta_2d_64"]["chi_conn_mean"]
        and sum_b["surface_beta_2d_64"]["chi_conn_ci95"][0] > sum_b["rrg4_beta_2d_64"]["chi_conn_ci95"][1]
        and sum_b["surface_beta_2d_80"]["chi_conn_mean"] >= 2.5 * sum_b["rrg4_beta_2d_80"]["chi_conn_mean"]
        and sum_b["surface_beta_2d_80"]["chi_conn_min"] > sum_b["rrg4_beta_2d_80"]["chi_conn_max"]
        and all((sum_b[f"surface_beta_2d_{n}"]["U4_mean"] - sum_b[f"surface_beta_rrg4_{n}"]["U4_mean"]) >= 0.25 for n in (64, 80))
        and all(sum_b[f"surface_beta_rrg4_{n}"]["U4_ci95"][1] < sum_b[f"rrg4_beta_rrg4_{n}"]["U4_ci95"][0] for n in (36, 48, 64))
        and all(0.22 <= sum_b[f"rrg4_beta_rrg4_{n}"]["U4_mean"] <= 0.46 for n in (64, 80))
    )
    h071b_pass = bool(g3 and g4)

    tot_rev_all = int(df_c["total_rev_errors"].sum())
    tot_lc_all = int(df_c["total_lc_violations"].sum())
    max_ex_out = float(df_c["max_exact_out_density"].max())
    g5 = (tot_rev_all == 0) and (tot_lc_all == 0)
    g6 = (
        sum_c["surface_64"]["f_dmg_t3_ci95"][1] < sum_c["rrg4_64"]["f_dmg_t3_ci95"][0]
        and sum_c["surface_64"]["t_25_ci95"][0] > sum_c["rrg4_64"]["t_25_ci95"][1]
        and sum_c["surface_80"]["f_dmg_t3_max"] < sum_c["rrg4_80"]["f_dmg_t3_min"]
        and sum_c["surface_80"]["t_25_min"] > sum_c["rrg4_80"]["t_25_max"]
        and sum_c["rrg4_48"]["t_25_ci95"][1] < sum_c["surface_48"]["t_25_ci95"][0]
        and sum_c["surface_48"]["t_25_ci95"][1] < sum_c["chain_48"]["t_25_ci95"][0]
    )
    g7 = (
        max_ex_out == 0.0
        and all(
            sum_c[f"surface_{n}"]["echo_hamming_mean"] >= 0.35 and sum_c[f"surface_{n}"]["echo_out_density_mean"] >= 0.35
            for n in (36, 48, 64, 80)
        )
    )
    h071c_pass = bool(g5 and g6 and g7)

    elapsed = round(time.perf_counter() - t0, 2)
    summary = {
        "experiment": "EXP-022b",
        "elapsed_seconds": elapsed,
        "n_graphs": {"surface": 59, "rrg4": 59, "chain": 15, "total": len(graphs)},
        "overall_surface_f1": float(df_a[df_a["group"] == "surface"]["f1"].mean()),
        "overall_surface_rho_s": float(df_a[df_a["group"] == "surface"]["rho_s"].mean()),
        "min_wolff_teff_all_236": min_teff,
        "total_ca_rev_errors": tot_rev_all,
        "total_ca_lc_violations": tot_lc_all,
        "max_exact_out_density": max_ex_out,
        "part_a_metric": sum_a,
        "part_b_criticality": sum_b,
        "part_c_causal_ca": sum_c,
        "gates": {
            "H071a_g1_blind_graph_and_geodesic_recovery": g1,
            "H071a_g2_blind_geometric_hierarchy": g2,
            "H071a_pass": h071a_pass,
            "H071b_g3_equilibration_certificate": g3,
            "H071b_g4_double_critical_crossover": g4,
            "H071b_pass": h071b_pass,
            "H071c_g5_exact_graph_reversibility_and_lightcone": g5,
            "H071c_g6_three_way_causal_cone_hierarchy": g6,
            "H071c_g7_coordinate_free_loschmidt_echo": g7,
            "H071c_pass": h071c_pass,
        },
    }

    df_a.to_csv(OUT_DIR / "part_a_metric_recovery.csv", index=False)
    df_b.to_csv(OUT_DIR / "part_b_criticality.csv", index=False)
    df_c.to_csv(OUT_DIR / "part_c_causal_ca.csv", index=False)
    df_c_curves.groupby(["group", "n", "t"])["dmg_frac"].mean().reset_index().to_csv(OUT_DIR / "part_c_damage_curves.csv", index=False)
    save_json(OUT_DIR / "summary.json", summary)
    save_json(OUT_DIR / "provenance.json", collect_provenance({"experiment": "EXP-022b", "seed_root": [22023, 46]}))

    print(f"\n[EXP-022b] Completed in {elapsed:.2f}s. surf F1={summary['overall_surface_f1']:.4f}, rho_S={summary['overall_surface_rho_s']:.4f}, min_teff={min_teff:.1f}, rev_err={tot_rev_all}, lc_viol={tot_lc_all}")
    print("\n--- Part A (Repaired Blind Metric Recovery) ---")
    for k in ["surface_36", "rrg4_36", "surface_48", "rrg4_48", "chain_48", "surface_64", "rrg4_64", "surface_80", "rrg4_80"]:
        r = sum_a[k]
        print(f"  {k:12s}: F1={r['f1_mean']:.4f}, rho_S={r['rho_s_mean']:.4f}, d_hat={r['mean_dist_hat_mean']:.3f} [{r['mean_dist_hat_ci95'][0]:.3f},{r['mean_dist_hat_ci95'][1]:.3f}]")
    print("\n--- Part B (Double Critical Crossover) ---")
    for bname in ("beta_rrg4", "beta_2d"):
        print(f"  {bname}:")
        for n in (36, 48, 64, 80):
            rs = sum_b[f"surface_{bname}_{n}"]
            rr = sum_b[f"rrg4_{bname}_{n}"]
            print(f"    N={n:2d}: Surf U4={rs['U4_mean']:.4f} chi_c={rs['chi_conn_mean']:6.3f} | RRG4 U4={rr['U4_mean']:.4f} chi_c={rr['chi_conn_mean']:6.3f}")
    print("\n--- Part C (Bijective Graph CA) ---")
    for k in ["surface_48", "rrg4_48", "chain_48", "surface_64", "rrg4_64", "surface_80", "rrg4_80"]:
        r = sum_c[k]
        print(f"  {k:12s}: f_dmg(3)={r['f_dmg_t3_mean']:.4f}, t_25={r['t_25_mean']:.2f} [{r['t_25_ci95'][0]:.2f},{r['t_25_ci95'][1]:.2f}], H_echo={r['echo_hamming_mean']:.4f}, out_dens={r['echo_out_density_mean']:.4f}")
    print("\n--- Gates ---")
    print(json.dumps(summary["gates"], indent=2))


if __name__ == "__main__":
    main()
