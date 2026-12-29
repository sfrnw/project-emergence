"""Standalone zero-import verification script for EXP-062c.

Independently verifies (with ZERO imports from run_exp062c, run_exp062b, or run_exp062
for all curvature, Hamiltonian, aggregation, bootstrap CI, Wilcoxon, and gate checks):
  1. All 84 final graphs in results/EXP-062c/final_graphs.npz:
     - Independent exact alpha=1/2 Ollivier-Ricci curvature via scipy.optimize.linprog
       (exact Wasserstein-1 optimal transport LP) vs archived R_vec (< 1e-10).
     - Exact connectivity (n_comp_final), particle conservation (sum(phi) == n_part),
       triangle count (tri_final), final pair distance (d12_final), and from-scratch
       Einstein-Hilbert energy H_EH vs runs.csv H_final (< 1e-9).
  2. Full independent CSV-to-JSON re-aggregation of ALL 19 arm_summary columns in
     summary.json (including pt_swap_rate and full_round_trips), exact two-sided
     binomial sign tests, two-sided Wilcoxon signed-rank tests, 10,000-resample
     bootstrap 95% CIs, and every single H098a / H098b / H098c subcheck & gate boolean.
  3. Movie trajectory JSON integrity (4 panels, exact frame counts & matter counts).
  4. Bit-exact seed replays (via isolated subprocess) of coupled_2p (N=36, s0) and
     null_g0_2p (N=36, s0), asserting 0.000e+00 numerical diff against archived runs.csv
     and final_graphs.npz.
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
from scipy.stats import binomtest, wilcoxon

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-062c"

J_SPIN = -6.5
LAM4 = 11.0
GAMMA = 5.0
ETA = 2.0
TORUS_BASELINES = {
    36: {"d_unif": 108.0 / 35.0, "p1_unif": 4.0 / 35.0},
    48: {"d_unif": 168.0 / 47.0, "p1_unif": 4.0 / 47.0},
}
ALL_SUMMARY_COLS = (
    "frac_d4", "deg_matter", "bulk_rms_kappa", "tri_ratio",
    "R_matter", "R_bulk", "R_r0", "R_r1", "R_r2", "R_r3plus",
    "mean_d12", "mean_P1", "mean_Ple2", "R_probe", "d_well",
    "reeb_1width", "d_s_loc_15", "pt_swap_rate", "full_round_trips",
)


def exact_orc_edge_lp(G: nx.Graph, dist_all: dict[int, dict[int, int]], u: int, v: int) -> float:
    """Independent exact alpha=1/2 Ollivier-Ricci curvature via SciPy HiGHS LP."""
    nu = list(G.neighbors(u))
    nv = list(G.neighbors(v))
    du, dv = len(nu), len(nv)
    supp_u = [u] + nu
    supp_v = [v] + nv
    mu_u = np.array([0.5] + [0.5 / du] * du, dtype=np.float64)
    mu_v = np.array([0.5] + [0.5 / dv] * dv, dtype=np.float64)
    m, k = len(supp_u), len(supp_v)
    c = np.array(
        [float(dist_all[a][b]) for a in supp_u for b in supp_v],
        dtype=np.float64,
    )
    A_eq = np.zeros((m + k, m * k), dtype=np.float64)
    for i in range(m):
        A_eq[i, i * k : (i + 1) * k] = 1.0
    for j in range(k):
        A_eq[m + j, j::k] = 1.0
    b_eq = np.concatenate([mu_u, mu_v])
    res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
    if not res.success:
        raise RuntimeError(f"LP failed on edge ({u}, {v}): {res.message}")
    return float(1.0 - res.fun)


def independent_graph_eval(A: np.ndarray, S: np.ndarray, phi: np.ndarray, g_coup: float) -> dict:
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    dist_all = dict(nx.all_pairs_shortest_path_length(G))
    kmat = np.zeros((n, n), dtype=np.float64)
    sum_k2 = 0.0
    for u, v in G.edges():
        k = exact_orc_edge_lp(G, dist_all, u, v)
        kmat[u, v] = k
        kmat[v, u] = k
        sum_k2 += k * k
    R_vec = kmat.sum(axis=1)
    degs = A.sum(axis=1).astype(np.float64)
    A_i64 = A.astype(np.int64)
    A2 = A_i64 @ A_i64
    iu, iv = np.triu_indices(n, k=1)
    non_e = A[iu, iv] == 0
    sum_cong = int(np.sum(np.maximum(0, A2[iu[non_e], iv[non_e]] - 2) ** 2))
    e_spin = -0.5 * J_SPIN * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
    e_deg = LAM4 * float(np.sum((degs - 4.0) ** 2))
    sum_phiR = float(np.dot(phi.astype(np.float64), R_vec))
    H_eh = e_spin + e_deg + GAMMA * sum_k2 + ETA * float(sum_cong) - g_coup * sum_phiR
    tri_cnt = int(np.trace(A_i64 @ A_i64 @ A_i64)) // 6
    p_idx = np.where(phi == 1)[0]
    d12 = int(dist_all[int(p_idx[0])][int(p_idx[1])]) if len(p_idx) == 2 else -1
    return {
        "n_comp": int(nx.number_connected_components(G)),
        "R_vec": R_vec,
        "H_eh": H_eh,
        "tri": tri_cnt,
        "d12": d12,
        "n_part": int(phi.sum()),
    }


def bootstrap_ci(vals: np.ndarray, n_boot: int = 10000, seed: int = 62063251) -> list[float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = vals[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return [float(lo), float(hi)]


def safe_wilcoxon_p(a: np.ndarray, b: np.ndarray) -> float:
    diff = np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64)
    if np.all(diff == 0.0):
        return 1.0
    return float(wilcoxon(diff, zero_method="wilcox", alternative="two-sided").pvalue)


def recompute_gates(df: pd.DataFrame) -> dict:
    dyn = df[df["do_graph"] == 1]
    c2 = df[df["arm"] == "coupled_2p"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    n0 = df[df["arm"] == "null_g0_2p"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    ff = df[df["arm"] == "frozen_flat_g475_2p"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    c1 = df[df["arm"] == "coupled_1p_halo"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    fw = df[df["arm"] == "fixed_curved_well_probe"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    fg = df[df["arm"] == "fixed_curved_g0_probe"].sort_values(["n", "seed_idx"]).reset_index(drop=True)

    c2_36, c2_48 = c2[c2["n"] == 36], c2[c2["n"] == 48]
    n0_36, n0_48 = n0[n0["n"] == 36], n0[n0["n"] == 48]
    ff_36, ff_48 = ff[ff["n"] == 36], ff[ff["n"] == 48]

    s1_int = bool(
        len(dyn) == 46
        and int(dyn["all_connected"].sum()) == 46
        and int(dyn["all_conserved"].sum()) == 46
        and float(dyn["max_inc_err"].max()) < 1e-10
    )
    s2_bulk = bool(
        all(
            float(sub["frac_d4"].mean()) >= 0.90
            and 3.70 <= float(sub["deg_matter"].mean()) <= 4.30
            and float(sub["bulk_rms_kappa"].mean()) <= 0.16
            and float(sub["tri_ratio"].mean()) < 0.05
            for sub in (c2_36, c2_48)
        )
    )
    wins_Rm = int(np.sum(c2["R_matter"].to_numpy() > n0["R_matter"].to_numpy()))
    p_Rm = float(binomtest(wins_Rm, len(c2), 0.5, alternative="two-sided").pvalue)
    s3_dir1 = bool(
        all(
            float(sub["R_matter"].mean()) >= 0.50
            and float((sub["R_matter"] - sub["R_bulk"]).mean()) >= 0.55
            for sub in (c2_36, c2_48)
        )
        and wins_Rm >= 17
        and p_Rm < 0.001
    )
    halo_mono = int(
        np.sum(
            (c1["R_r0"].to_numpy() > 0.0)
            & (c1["R_r0"].to_numpy() > c1["R_r1"].to_numpy())
            & (c1["R_r1"].to_numpy() > c1["R_bulk"].to_numpy())
        )
    )
    p_halo = float(binomtest(halo_mono, len(c1), 0.5, alternative="two-sided").pvalue)
    s4_halo = bool(
        float(c1["R_r0"].mean()) >= 0.55
        and float((c1["R_r1"] - c1["R_bulk"]).mean()) >= 0.10
        and halo_mono >= 9
        and p_halo < 0.025
    )

    wins_dir2 = int(
        np.sum(
            (fw["R_probe"].to_numpy() > fg["R_probe"].to_numpy())
            & (fw["d_well"].to_numpy() < fg["d_well"].to_numpy())
        )
    )
    p_dir2 = float(binomtest(wins_dir2, len(fw), 0.5, alternative="two-sided").pvalue)
    s1_dir2 = bool(
        float(fw["R_probe"].mean()) >= 0.50
        and float(fw["d_well"].mean()) <= 1.20
        and float(fg["d_well"].mean()) >= 2.20
        and wins_dir2 == 10
        and p_dir2 < 0.002
    )
    s2_flat_null = bool(
        all(
            abs(float(sub["mean_d12"].mean()) - TORUS_BASELINES[sz]["d_unif"]) <= 0.25
            and abs(float(sub["mean_P1"].mean()) - TORUS_BASELINES[sz]["p1_unif"]) <= 0.05
            for sz, sub in ((36, ff_36), (48, ff_48))
        )
    )

    c2_d12, n0_d12, ff_d12 = c2["mean_d12"].to_numpy(), n0["mean_d12"].to_numpy(), ff["mean_d12"].to_numpy()
    wins_d12_n0 = int(np.sum(c2_d12 < n0_d12))
    wins_d12_ff = int(np.sum(c2_d12 < ff_d12))
    p_d12_n0 = float(binomtest(wins_d12_n0, len(c2), 0.5, alternative="two-sided").pvalue)
    p_d12_ff = float(binomtest(wins_d12_ff, len(c2), 0.5, alternative="two-sided").pvalue)
    pw_d12_n0 = safe_wilcoxon_p(c2_d12, n0_d12)
    pw_d12_ff = safe_wilcoxon_p(c2_d12, ff_d12)

    ci_c2 = bootstrap_ci(c2_d12, seed=62063251)
    ci_n0 = bootstrap_ci(n0_d12, seed=62063252)
    ci_ff = bootstrap_ci(ff_d12, seed=62063253)

    s1_attr = bool(
        float(c2_36["mean_d12"].mean()) <= 2.10
        and float(n0_36["mean_d12"].mean()) >= 2.60
        and float(ff_36["mean_d12"].mean()) >= 2.80
        and float(c2_48["mean_d12"].mean()) <= 2.30
        and float(n0_48["mean_d12"].mean()) >= 2.90
        and float(ff_48["mean_d12"].mean()) >= 3.20
        and wins_d12_n0 >= 14
        and p_d12_n0 < 0.035
        and pw_d12_n0 < 0.005
        and wins_d12_ff >= 14
        and p_d12_ff < 0.035
        and pw_d12_ff < 0.005
        and ci_c2[1] < ci_n0[0]
        and ci_c2[1] < ci_ff[0]
    )

    c2_p1, n0_p1, ff_p1 = c2["mean_P1"].to_numpy(), n0["mean_P1"].to_numpy(), ff["mean_P1"].to_numpy()
    c2_p2, n0_p2, ff_p2 = c2["mean_Ple2"].to_numpy(), n0["mean_Ple2"].to_numpy(), ff["mean_Ple2"].to_numpy()
    wins_p1_n0 = int(np.sum(c2_p1 > n0_p1))
    wins_p1_ff = int(np.sum(c2_p1 > ff_p1))
    p_p1_n0 = float(binomtest(wins_p1_n0, len(c2), 0.5, alternative="two-sided").pvalue)
    p_p1_ff = float(binomtest(wins_p1_ff, len(c2), 0.5, alternative="two-sided").pvalue)
    pw_p1_n0 = safe_wilcoxon_p(c2_p1, n0_p1)
    pw_p1_ff = safe_wilcoxon_p(c2_p1, ff_p1)

    wins_ple2_n0 = int(np.sum(c2_p2 > n0_p2))
    wins_ple2_ff = int(np.sum(c2_p2 > ff_p2))
    p_ple2_n0 = float(binomtest(wins_ple2_n0, len(c2), 0.5, alternative="two-sided").pvalue)
    p_ple2_ff = float(binomtest(wins_ple2_ff, len(c2), 0.5, alternative="two-sided").pvalue)
    pw_ple2_n0 = safe_wilcoxon_p(c2_p2, n0_p2)
    pw_ple2_ff = safe_wilcoxon_p(c2_p2, ff_p2)

    s2_bind = bool(
        all(
            float(sc2["mean_P1"].mean()) >= 0.55
            and float(sc2["mean_P1"].mean()) >= 4.0 * max(1e-9, float(sn0["mean_P1"].mean()))
            and float(sc2["mean_P1"].mean()) >= 4.0 * max(1e-9, float(sff["mean_P1"].mean()))
            and float(sc2["mean_Ple2"].mean()) >= 0.65
            for sc2, sn0, sff in ((c2_36, n0_36, ff_36), (c2_48, n0_48, ff_48))
        )
        and wins_p1_n0 >= 14
        and p_p1_n0 < 0.035
        and pw_p1_n0 < 0.005
        and wins_p1_ff >= 14
        and p_p1_ff < 0.035
        and pw_p1_ff < 0.005
        and wins_ple2_n0 >= 14
        and p_ple2_n0 < 0.035
        and pw_ple2_n0 < 0.005
        and wins_ple2_ff >= 14
        and p_ple2_ff < 0.035
        and pw_ple2_ff < 0.005
    )

    s3_active = bool(
        int((c2["eq_graph_acc"] > 0).sum()) == 18
        and int((c2["total_matter_acc"] > 0).sum()) == 18
        and int((c2["pt_swap_acc"] > 0).sum()) == 18
    )

    return {
        "H098a": {
            "pass": bool(s1_int and s2_bulk and s3_dir1 and s4_halo),
            "subchecks": {
                "s1_integrity": s1_int,
                "s2_bulk_flatness": s2_bulk,
                "s3_dir1_well": s3_dir1,
                "s4_single_mass_halo": s4_halo,
            },
        },
        "H098b": {
            "pass": bool(s1_dir2 and s2_flat_null),
            "subchecks": {
                "s1_dir2_capture": s1_dir2,
                "s2_frozen_flat_zero_force": s2_flat_null,
            },
        },
        "H098c": {
            "pass": bool(s1_attr and s2_bind and s3_active),
            "subchecks": {
                "s1_pair_attraction": s1_attr,
                "s2_binding_enhancement": s2_bind,
                "s3_active_coevolution": s3_active,
            },
            "ci": {"coupled": ci_c2, "null": ci_n0, "frozen": ci_ff},
        },
    }


def run_bit_exact_replays(df: pd.DataFrame, npz: np.lib.npyio.NpzFile) -> tuple[int, float]:
    """Replay coupled_2p (N=36, s0) and null_g0_2p (N=36, s0) via isolated subprocess."""
    replay_code = r"""
import json, sys
from pathlib import Path
ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "experiments" / "EXP-062c"))
import run_exp062c as r
out = {}
for arm, aid, g in [("coupled_2p", 1, 4.75), ("null_g0_2p", 2, 0.0)]:
    res = r.run_dynamic_trajectory({
        "arm": arm, "arm_id": aid, "n": 36, "seed_idx": 0,
        "n_part": 2, "g_coup": g, "capture_movie": False
    })
    out[res["key"]] = {
        "H_final": res["row"]["H_final"],
        "mean_d12": res["row"]["mean_d12"],
        "mean_P1": res["row"]["mean_P1"],
        "R_matter": res["row"]["R_matter"],
        "pt_swap_acc": res["row"]["pt_swap_acc"],
        "full_round_trips": res["row"]["full_round_trips"],
        "A_flat": res["A"].flatten().tolist(),
        "phi": res["phi"].tolist(),
    }
print(json.dumps(out))
"""
    proc = subprocess.run(
        [sys.executable, "-c", replay_code, str(ROOT)],
        capture_output=True,
        text=True,
        check=True,
    )
    replayed = json.loads(proc.stdout.strip().splitlines()[-1])
    mismatches = 0
    max_diff = 0.0
    for key, rinfo in replayed.items():
        arm, n_str, s_str = key.rsplit("_", 2)
        n_val = int(n_str[1:])
        s_val = int(s_str[1:])
        row = df[(df["arm"] == arm) & (df["n"] == n_val) & (df["seed_idx"] == s_val)].iloc[0]
        for col in ("H_final", "mean_d12", "mean_P1", "R_matter", "pt_swap_acc", "full_round_trips"):
            diff = abs(float(row[col]) - float(rinfo[col]))
            max_diff = max(max_diff, diff)
            if diff > 0.0:
                mismatches += 1
        A_arch = npz[f"{key}__A"].flatten().tolist()
        phi_arch = npz[f"{key}__phi"].tolist()
        if A_arch != rinfo["A_flat"] or phi_arch != rinfo["phi"]:
            mismatches += 1
    return mismatches, max_diff


def main() -> None:
    df = pd.read_csv(RES_DIR / "runs.csv")
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    npz = np.load(RES_DIR / "final_graphs.npz")
    movie = json.loads((RES_DIR / "movie_trajectories.json").read_text(encoding="utf-8"))

    mismatches = 0
    max_R_err = 0.0
    max_H_err = 0.0
    max_agg_err = 0.0

    # 1. Independent LP Ollivier-Ricci & Hamiltonian verification on ALL 84 graphs
    assert len(df) == 84, f"Expected 84 rows, got {len(df)}"
    for _, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed_idx'])}"
        A = npz[f"{key}__A"]
        S = npz[f"{key}__S"]
        phi = npz[f"{key}__phi"]
        R_arch = npz[f"{key}__R"]
        ev = independent_graph_eval(A, S, phi, float(row["g_coup"]))
        r_err = float(np.max(np.abs(ev["R_vec"] - R_arch)))
        h_err = abs(ev["H_eh"] - float(row["H_final"]))
        max_R_err = max(max_R_err, r_err)
        max_H_err = max(max_H_err, h_err)
        if r_err > 1e-10 or h_err > 1e-9:
            print(f"MISMATCH graph {key}: r_err={r_err:.2e}, h_err={h_err:.2e}")
            mismatches += 1
        if ev["n_comp"] != int(row["n_comp_final"]) or ev["tri"] != int(row["tri_final"]):
            print(f"MISMATCH topo {key}")
            mismatches += 1
        if ev["n_part"] != int(row["n_part"]) or ev["d12"] != int(row["d12_final"]):
            print(f"MISMATCH matter {key}")
            mismatches += 1

    # 2. Independent arm summary verification on ALL 19 columns (100% coverage)
    n_agg_checked = 0
    for (arm, n), grp in df.groupby(["arm", "n"]):
        key = f"{arm}_N{int(n)}"
        arch = summary["arm_summary"][key]
        if int(arch["n_runs"]) != int(len(grp)):
            print(f"MISMATCH n_runs {key}")
            mismatches += 1
        for col in ALL_SUMMARY_COLS:
            vals = grp[col].dropna()
            if len(vals) == 0:
                if arch[col] is not None:
                    print(f"MISMATCH expected None {key}.{col}")
                    mismatches += 1
                continue
            err = abs(float(vals.mean()) - float(arch[col]))
            max_agg_err = max(max_agg_err, err)
            n_agg_checked += 1
            if err > 1e-12:
                print(f"MISMATCH agg {key}.{col}: {err}")
                mismatches += 1

    re_gates = recompute_gates(df)
    for gname in ("H098a", "H098b", "H098c"):
        if re_gates[gname]["pass"] != summary["gates"][gname]["pass"]:
            print(f"MISMATCH gate {gname}")
            mismatches += 1
        if re_gates[gname]["subchecks"] != summary["gates"][gname]["subchecks"]:
            print(f"MISMATCH subchecks {gname}")
            mismatches += 1
    for ck, arch_k in (("coupled", "ci_coupled_d12"), ("null", "ci_null_d12"), ("frozen", "ci_frozen_d12")):
        ci_diff = max(
            abs(a - b) for a, b in zip(re_gates["H098c"]["ci"][ck], summary["gates"]["H098c"]["stats"][arch_k])
        )
        max_agg_err = max(max_agg_err, ci_diff)
        if ci_diff > 1e-12:
            print(f"MISMATCH bootstrap CI {arch_k}: {ci_diff}")
            mismatches += 1

    # 3. Movie trajectory JSON check
    expected_movie_keys = {
        "coupled_2p_N36_s0",
        "null_g0_2p_N36_s0",
        "frozen_flat_g475_2p_N36_s0",
        "coupled_1p_halo_N36_s0",
    }
    if set(movie.keys()) != expected_movie_keys:
        print(f"MISMATCH movie keys: {set(movie.keys())}")
        mismatches += 1
    for mk, frames in movie.items():
        exp_m = 1 if "1p" in mk else 2
        if len(frames) != 18:
            print(f"MISMATCH movie frame count {mk}: {len(frames)}")
            mismatches += 1
        for fr in frames:
            if sum(fr["phi"]) != exp_m:
                print(f"MISMATCH movie matter count {mk}")
                mismatches += 1

    # 4. Bit-exact replays
    rep_mis, rep_diff = run_bit_exact_replays(df, npz)
    mismatches += rep_mis

    print(
        f"EXP-062c standalone zero-import check: 84/84 LP-ORC graphs + {n_agg_checked} arm_summary entries + "
        f"2/2 bit-exact replays | max_R_err={max_R_err:.3e} | max_H_err={max_H_err:.3e} | "
        f"max_agg_err={max_agg_err:.3e} | replay_diff={rep_diff:.3e} | mismatches={mismatches}"
    )
    for gname in ("H098a", "H098b", "H098c"):
        print(f"  {gname}: {'PASS' if re_gates[gname]['pass'] else 'FAIL'} {re_gates[gname]['subchecks']}")
    if mismatches != 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
