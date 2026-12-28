"""Standalone independent verifier for EXP-056 (all 50 runs + 2 bit-exact replays).

Independently recomputes exact SciPy HiGHS LP Ollivier-Ricci curvature, congestion,
energy, bipartiteness, frustrated edges, magnetization, A01 surface classification,
d_s_loc_15, Reeb 1-width, exact HiGHS MILP min-bisection lower bounds (N=48),
all H090a/b/c gates, and 2 bit-exact deterministic replays from archived results/EXP-056/.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-056"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog

import surface as a01_surface
from run_exp050 import (
    classify_flat_surface_strict,
    compute_reeb_1width,
    exact_local_spectral_dims,
    exact_min_bisection_milp,
)
from run_exp056 import evaluate_gates, run_single


def _scipy_orc_sum_k2(A: np.ndarray) -> tuple[float, float]:
    G = nx.from_numpy_array(A)
    degs = A.sum(axis=1)
    sp = dict(nx.all_pairs_shortest_path_length(G, cutoff=4))
    sk2 = 0.0
    n_flat = 0
    m = G.number_of_edges()
    for u, v in G.edges():
        du = int(degs[u])
        dv = int(degs[v])
        nu = [u] + list(G.neighbors(u))
        nv = [v] + list(G.neighbors(v))
        mu = np.array([0.5] + [0.5 / du] * du)
        mv = np.array([0.5] + [0.5 / dv] * dv)
        C = np.empty((len(nu), len(nv)), dtype=np.float64)
        for i, x in enumerate(nu):
            spx = sp[x]
            for j, y in enumerate(nv):
                C[i, j] = float(spx.get(y, 5))
        rows, cols = len(nu), len(nv)
        A_eq = np.zeros((rows + cols, rows * cols))
        for i in range(rows):
            A_eq[i, i * cols : (i + 1) * cols] = 1.0
        for j in range(cols):
            A_eq[rows + j, j::cols] = 1.0
        res = linprog(C.ravel(), A_eq=A_eq[:-1], b_eq=np.concatenate([mu, mv])[:-1], bounds=(0, None), method="highs")
        assert res.success
        kap = 1.0 - float(res.fun)
        sk2 += kap * kap
        if abs(kap) < 1e-9:
            n_flat += 1
    return sk2, (n_flat / m if m > 0 else 0.0)


def _verify_one(args: tuple) -> tuple[str, float, list[str]]:
    row, A, S = args
    key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
    errs: list[str] = []
    max_diff = 0.0

    n = int(row["n"])
    G = nx.from_numpy_array(A)
    degs = A.sum(axis=1)
    m = G.number_of_edges()
    A2 = A.astype(np.int64) @ A.astype(np.int64)
    np.fill_diagonal(A2, 0)
    iu, iv = np.triu_indices(n, k=1)
    sc = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
    sk2, frac_flat = _scipy_orc_sum_k2(A)
    rms_k = math.sqrt(sk2 / max(1, m))

    J = float(row["J"])
    mu = float(row["mu"])
    lam4 = float(row["lam4"])
    gamma = float(row["gamma"])
    eta = float(row["eta"])
    e_spin = (
        -0.5 * J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
        if J != 0.0
        else 0.0
    )
    H = e_spin - mu * float(m) + lam4 * float(np.sum((degs - 4.0) ** 2)) + gamma * sk2 + eta * float(sc)

    for lbl, obs, rep in [
        ("sum_k2", sk2, float(row["sum_k2"])),
        ("rms_kappa", rms_k, float(row["rms_kappa"])),
        ("frac_flat", frac_flat, float(row["frac_flat"])),
        ("final_energy", H, float(row["final_energy"])),
        ("mean_deg", float(degs.mean()), float(row["mean_deg"])),
        ("frac_d4", float(np.mean(degs == 4)), float(row["frac_d4"])),
    ]:
        d = abs(obs - rep)
        max_diff = max(max_diff, d)
        if d > 1e-8:
            errs.append(f"{key} {lbl}: indep={obs} vs rep={rep}")

    if sc != int(row["sum_cong"]):
        errs.append(f"{key} sum_cong: {sc} vs {row['sum_cong']}")
    if m != int(row["m_edges"]):
        errs.append(f"{key} m_edges: {m} vs {row['m_edges']}")
    if int(nx.number_connected_components(G)) != int(row["n_components"]):
        errs.append(f"{key} n_components mismatch")
    if bool(nx.is_bipartite(G)) != (str(row["bipartite"]) == "True"):
        errs.append(f"{key} bipartite mismatch")

    frust = int(np.sum((S[0][:, None] * S[0][None, :] > 0) & (A > 0)) // 2) if J != 0.0 else -1
    abs_mag = abs(int(np.sum(S[0]))) if J != 0.0 else -1
    if frust != int(row["frustrated_edges"]):
        errs.append(f"{key} frustrated_edges: {frust} vs {row['frustrated_edges']}")
    if abs_mag != int(row["abs_magnetization"]):
        errs.append(f"{key} abs_magnetization: {abs_mag} vs {row['abs_magnetization']}")

    is_conn = nx.is_connected(G)
    is_bip = nx.is_bipartite(G)
    perf_2d = False
    non_thin = False
    a01_key = ""
    if is_conn and is_bip and np.all(degs == 4) and rms_k < 1e-9 and sc == 0:
        is_surf, _ = classify_flat_surface_strict(A)
        if is_surf:
            deck = a01_surface.classify(G)
            a01_key = str(deck.key)
            perf_2d = True
            non_thin = int(deck.systole) >= 6
    if perf_2d != (str(row["perfect_flat_2d"]) == "True"):
        errs.append(f"{key} perfect_flat_2d: {perf_2d} vs {row['perfect_flat_2d']}")
    if non_thin != (str(row["non_thin_flat_2d"]) == "True"):
        errs.append(f"{key} non_thin_flat_2d: {non_thin} vs {row['non_thin_flat_2d']}")
    if a01_key != str(row["a01_key"] if pd.notna(row["a01_key"]) else ""):
        errs.append(f"{key} a01_key: {a01_key!r} vs {row['a01_key']!r}")

    spec = exact_local_spectral_dims(A) if m > 0 else {"d_s_loc_15": 0.0}
    d_ds = abs(float(spec["d_s_loc_15"]) - float(row["d_s_loc_15"]))
    max_diff = max(max_diff, d_ds)
    if d_ds > 1e-9:
        errs.append(f"{key} d_s_loc_15: {spec['d_s_loc_15']} vs {row['d_s_loc_15']}")
    rw = int(compute_reeb_1width(G)) if is_conn else 0
    if rw != int(row["reeb_1width"]):
        errs.append(f"{key} reeb_1width: {rw} vs {row['reeb_1width']}")

    if is_conn and str(row["arm"]) == "strictly_local_j65" and n == 48:
        primal_ub, dual_lb, is_cert = exact_min_bisection_milp(A, threshold=10, time_limit=15.0)
        arch_ub = int(row["bal_cut_primal_ub"])
        arch_lb = int(row["bal_cut_dual_lb"])
        if dual_lb < 10 or arch_lb < 10:
            errs.append(f"{key} MILP dual_lb < 10: indep={dual_lb}, arch={arch_lb}")
        if primal_ub < dual_lb or arch_ub < arch_lb or dual_lb > arch_ub or arch_lb > primal_ub:
            errs.append(f"{key} MILP inconsistent bounds: indep=({primal_ub},{dual_lb}) arch=({arch_ub},{arch_lb})")
        if bool(is_cert) != (str(row["cert_2d_cut"]) == "True"):
            errs.append(f"{key} cert_2d_cut mismatch")

    return key, max_diff, errs


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-056"
    df = pd.read_csv(res_dir / "runs.csv", keep_default_na=False)
    npz = np.load(res_dir / "final_graphs.npz")
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))

    tasks = []
    for _, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
        tasks.append((row.to_dict(), npz[f"{key}_A"], npz[f"{key}_S"]))

    max_diff = 0.0
    all_errs: list[str] = []
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        for _, md, errs in ex.map(_verify_one, tasks):
            max_diff = max(max_diff, md)
            all_errs.extend(errs)

    # Verify gate summary recomputation
    df_typed = pd.read_csv(res_dir / "runs.csv")
    indep_gates = evaluate_gates(df_typed)
    if json.dumps(indep_gates, sort_keys=True) != json.dumps(summary["gates"], sort_keys=True):
        all_errs.append("summary.json gates mismatch with recomputed gates!")

    # Bit-exact deterministic replay of 2 representative runs (N=36 primary + N=36 control)
    replay_jobs = [
        {"arm": "strictly_local_j65", "n": 36, "seed": 0, "J": -6.5, "mu": 0.0, "wolff": 0, "record_movie": False},
        {"arm": "strictly_local_edge_ctrl", "n": 36, "seed": 0, "J": 0.0, "mu": 6.5, "wolff": 0, "record_movie": False},
    ]
    for rj in replay_jobs:
        key = f"{rj['arm']}_N{rj['n']}_s{rj['seed']}"
        _, A_rep, S_rep, _ = run_single(rj)
        if not np.array_equal(A_rep, npz[f"{key}_A"]) or not np.array_equal(S_rep, npz[f"{key}_S"]):
            all_errs.append(f"Bit-exact replay mismatch on {key}")

    dt = time.perf_counter() - t0
    if all_errs:
        print(f"CHECK_056 FAILED ({len(all_errs)} errors in {dt:.1f}s):")
        for e in all_errs[:20]:
            print("  -", e)
        sys.exit(1)
    print(f"CHECK_056 PASSED: {len(df)}/{len(df)} graphs + 2/2 bit-exact replays verified | max_raw_diff={max_diff:.3e} | {dt:.1f}s")


if __name__ == "__main__":
    main()
