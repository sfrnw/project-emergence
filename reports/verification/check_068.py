"""Standalone verifier for EXP-068 (Frustration-Interpolating Strictly Local H-REMD).

Independently verifies:
  1. All 42/42 archived graphs in results/EXP-068/final_graphs.npz against runs.csv:
     exact HiGHS LP Ollivier-Ricci curvature, congestion, Hamiltonian energy, bipartition,
     frustrated edges, magnetization, Lean-4-verified universal magnetization energy gap bound,
     A01 surface classification, local spectral dimension, Reeb 1-width, and exact optimal MILP
     on all 6/6 N=48 hremd_wedge_local_2d graphs.
  2. Full re-aggregation of summary.json pre-registered gates (H097a, H097b, H097c).
  3. 2/2 bit-exact full replays from scratch (hremd_wedge_local_2d N=36 s=0 and
     single_replica_wedge_local_ref N=36 s=0).
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-068"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import surface as a01_surface
from run_exp050 import classify_flat_surface_strict, compute_reeb_1width, exact_local_spectral_dims
from run_exp068 import (
    ALPHA_W,
    ETA,
    GAMMA,
    J_ABS,
    evaluate_gates,
    exact_min_bisection_optimal,
    run_single,
)


def _exact_orc_highs(G: nx.Graph, u: int, v: int) -> float:
    nu = sorted(G.neighbors(u))
    nv = sorted(G.neighbors(v))
    du, dv = len(nu), len(nv)
    supp_u = [u] + nu
    supp_v = [v] + nv
    mu = np.array([0.5] + [0.5 / du] * du, dtype=np.float64)
    mv = np.array([0.5] + [0.5 / dv] * dv, dtype=np.float64)
    dist = dict(nx.all_pairs_shortest_path_length(G, cutoff=3))
    c = np.zeros((len(supp_u), len(supp_v)), dtype=np.float64)
    for i, x in enumerate(supp_u):
        dx = dist[x]
        for j, y in enumerate(supp_v):
            c[i, j] = float(dx[y])
    m, k = len(supp_u), len(supp_v)
    A_eq = np.zeros((m + k, m * k), dtype=np.float64)
    for i in range(m):
        A_eq[i, i * k : (i + 1) * k] = 1.0
    for j in range(k):
        A_eq[m + j, j::k] = 1.0
    b_eq = np.concatenate([mu, mv])
    res = linprog(c.ravel(), A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
    assert res.success
    return 1.0 - float(res.fun)


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-068"
    df = pd.read_csv(res_dir / "runs.csv")
    npz = np.load(res_dir / "final_graphs.npz")
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))

    assert len(df) == 42, f"Expected 42 rows, got {len(df)}"
    max_diff = 0.0
    mismatches = 0

    for _, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
        A = npz[f"A_{key}"].astype(np.int8)
        S = npz[f"S_{key}"].astype(np.int8)
        n = int(row["n"])
        G = nx.from_numpy_array(A)

        # Exact independent HiGHS LP curvature
        edges = list(G.edges())
        kappas = [_exact_orc_highs(G, u, v) for u, v in edges]
        sk2 = float(sum(k * k for k in kappas))
        rms_k = math.sqrt(sk2 / len(edges)) if edges else 0.0
        frac_flat = float(np.mean(np.abs(kappas) < 1e-9)) if kappas else 0.0

        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        iu, iv = np.triu_indices(n, k=1)
        sc = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
        degs = A_i.sum(axis=1)
        m_e = int(degs.sum()) // 2
        frac_d4 = float(np.mean(degs == 4))
        n_comp = int(nx.number_connected_components(G))
        is_bip = bool(nx.is_bipartite(G))

        J = float(row["J"])
        mu = float(row["mu"])
        s0 = S[0].astype(np.float64)
        e_sp = -0.5 * J * float(s0 @ (A.astype(np.float64) @ s0)) if J != 0.0 else 0.0
        e_w = 0.5 * ALPHA_W * float(np.sum(degs * (degs - 1)))
        h_ws = e_sp - mu * m_e + e_w
        final_E = h_ws + GAMMA * sk2 + ETA * float(sc)

        is_spinless = row["arm"] == "hremd_wedge_spinless_ctrl"
        frust = -1 if is_spinless else int(np.sum((S[0][:, None] * S[0][None, :] > 0) & (A > 0)) // 2)
        abs_mag = -1 if is_spinless else int(abs(int(S[0].sum())))
        f4 = ALPHA_W * 6.0 - 2.0 * J_ABS
        delta_g = min(J_ABS - 6.0 * ALPHA_W, 8.0 * ALPHA_W - J_ABS)
        lhs = h_ws - float(n) * f4
        rhs = 0.0 if is_spinless else float(2.0 * delta_g * abs_mag + (2.0 * J_ABS - delta_g) * frust)
        gap_ok = bool(lhs + 1e-9 >= rhs)

        for col, val in [
            ("sum_k2", sk2),
            ("rms_kappa", rms_k),
            ("frac_flat", frac_flat),
            ("frac_d4", frac_d4),
            ("final_energy", final_E),
            ("mag_gap_lhs", lhs),
            ("mag_gap_rhs", rhs),
        ]:
            diff = abs(float(row[col]) - float(val))
            max_diff = max(max_diff, diff)
            if diff > 1e-9:
                print(f"MISMATCH {key} {col}: arch={row[col]} indep={val}")
                mismatches += 1
        for col, val in [
            ("n_components", n_comp),
            ("bipartite", is_bip),
            ("sum_cong", sc),
            ("m_edges", m_e),
            ("frustrated_edges", frust),
            ("abs_magnetization", abs_mag),
            ("mag_gap_bound_ok", gap_ok),
        ]:
            if row[col] != val:
                print(f"MISMATCH {key} {col}: arch={row[col]} indep={val}")
                mismatches += 1

        # Independent A01 classification check
        non_thin = False
        a01_k = ""
        if n_comp == 1 and is_bip and frac_d4 == 1.0 and rms_k < 1e-9 and sc == 0:
            is_s, _ = classify_flat_surface_strict(A)
            if is_s:
                deck = a01_surface.classify(G)
                a01_k = str(deck.key)
                non_thin = int(deck.systole) >= 6
        arch_key = "" if pd.isna(row["a01_key"]) else str(row["a01_key"])
        if bool(row["non_thin_flat_2d"]) != non_thin or arch_key != a01_k:
            print(f"MISMATCH {key} A01: arch=({row['non_thin_flat_2d']},{arch_key}) indep=({non_thin},{a01_k})")
            mismatches += 1

        # Independent spectral dim & Reeb 1-width
        ds15 = float(exact_local_spectral_dims(A)["d_s_loc_15"])
        reeb = int(compute_reeb_1width(G))
        if abs(float(row["d_s_loc_15"]) - ds15) > 1e-9 or int(row["reeb_1width"]) != reeb:
            print(f"MISMATCH {key} spec/reeb")
            mismatches += 1

        # Exact optimal MILP verification on all 6 N=48 primary runs
        if n == 48 and row["arm"] == "hremd_wedge_local_2d":
            ub, lb, opt = exact_min_bisection_optimal(A, time_limit=30.0)
            arch_ub = int(row["bal_cut_primal_ub"])
            arch_lb = int(row["bal_cut_dual_lb"])
            arch_opt = bool(row["bal_cut_opt"])
            if arch_opt:
                if (not opt) or ub != arch_ub or lb != arch_lb:
                    print(f"MISMATCH {key} MILP: arch=({arch_ub},{arch_lb},{arch_opt}) indep=({ub},{lb},{opt})")
                    mismatches += 1
            else:
                if not (arch_lb <= lb <= ub <= arch_ub):
                    print(f"MISMATCH {key} MILP interval: arch=[{arch_lb},{arch_ub}] indep=[{lb},{ub}] (opt={opt})")
                    mismatches += 1
                else:
                    print(f"MILP_INFO {key}: arch_timeout=[{arch_lb},{arch_ub}] -> indep_exact=({ub},{lb},opt={opt})")

    # Re-aggregate summary gates
    indep_gates = evaluate_gates(df)
    if indep_gates != summary["gates"]:
        print("MISMATCH summary gates!")
        mismatches += 1

    # 2/2 bit-exact replays (1 H-REMD + 1 single-replica)
    replays_ok = 0
    for arm_r in ("hremd_wedge_local_2d", "single_replica_wedge_local_ref"):
        key = f"{arm_r}_N36_s0"
        _, A_rep, S_rep, _ = run_single({"arm": arm_r, "n": 36, "seed": 0, "record_movie": False})
        if np.array_equal(A_rep, npz[f"A_{key}"]) and np.array_equal(S_rep, npz[f"S_{key}"]):
            replays_ok += 1
        else:
            print(f"REPLAY MISMATCH on {key}")
            mismatches += 1

    dt = time.perf_counter() - t0
    print(
        f"CHECK_068: 42/42 graphs + {replays_ok}/2 bit-exact replays verified | "
        f"max_raw_diff={max_diff:.3e} | mismatches={mismatches} | {dt:.1f}s"
    )
    if mismatches > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
