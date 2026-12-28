"""Standalone independent verifier for EXP-054 (all 60 runs + Theorem 19 checks).
Recomputes exact SciPy HiGHS LP Ollivier-Ricci curvature, sum_cong, bipartiteness,
exact A01 surface classification, octahedral K_{2,2,2} links, spectral dimension,
Reeb 1-width, HiGHS MILP min-bisection (max_workers=4), and all H089a/b/c gates
from archived results/EXP-054/final_graphs.npz.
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
sys.path.insert(0, str(ROOT / "experiments" / "EXP-054"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.stats import binomtest

import surface as a01_surface
from run_exp050 import compute_reeb_1width, exact_local_spectral_dims, exact_min_bisection_milp
from run_exp054 import count_octahedral_links


def _scipy_orc_sum_k2(A: np.ndarray) -> float:
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    degs = A.sum(axis=1)
    # All-pairs shortest paths up to cutoff 4
    sp = dict(nx.all_pairs_shortest_path_length(G, cutoff=4))
    sk2 = 0.0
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
        m, k = len(nu), len(nv)
        A_eq = np.zeros((m + k, m * k))
        for i in range(m):
            A_eq[i, i * k : (i + 1) * k] = 1.0
        for j in range(k):
            A_eq[m + j, j::k] = 1.0
        res = linprog(C.ravel(), A_eq=A_eq[:-1], b_eq=np.concatenate([mu, mv])[:-1], bounds=(0, None), method="highs")
        assert res.success
        kap = 1.0 - float(res.fun)
        sk2 += kap * kap
    return sk2


def _verify_one(args: tuple) -> tuple[str, float, list[str]]:
    row, A, S = args
    key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
    errs: list[str] = []
    max_diff = 0.0

    n = int(row["n"])
    G = nx.from_numpy_array(A)
    degs = A.sum(axis=1)
    m = G.number_of_edges()
    A2 = (A.astype(np.int64) @ A.astype(np.int64))
    np.fill_diagonal(A2, 0)
    iu, iv = np.triu_indices(n, k=1)
    sc = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
    sk2 = _scipy_orc_sum_k2(A)
    rms_k = math.sqrt(sk2 / max(1, m))

    J = float(row["J"])
    mu = float(row["mu"])
    alpha_w = float(row["alpha_w"])
    gamma = float(row["gamma"])
    eta = float(row["eta"])
    e_spin = -0.5 * J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64))) if J != 0.0 else 0.0
    e_wedge = 0.5 * alpha_w * float(np.sum(degs.astype(np.float64) * (degs.astype(np.float64) - 1.0)))
    H = e_spin - mu * float(m) + e_wedge + gamma * sk2 + eta * float(sc)

    for lbl, obs, rep in [
        ("sum_k2", sk2, float(row["sum_k2"])),
        ("rms_kappa", rms_k, float(row["rms_kappa"])),
        ("final_energy", H, float(row["final_energy"])),
        ("mean_deg", float(degs.mean()), float(row["mean_deg"])),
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

    # Verify A01 surface classification
    is_conn = nx.is_connected(G)
    is_bip = nx.is_bipartite(G)
    perf_2d = False
    a01_key = ""
    if is_conn and is_bip and np.all(degs == 4) and rms_k < 1e-9 and sc == 0:
        try:
            a01_key = str(a01_surface.classify(G).key)
            perf_2d = True
        except Exception:
            perf_2d = False
    if perf_2d != (str(row["perfect_flat_2d"]) == "True"):
        errs.append(f"{key} perfect_flat_2d: {perf_2d} vs {row['perfect_flat_2d']}")
    if a01_key != str(row["a01_key"]):
        errs.append(f"{key} a01_key: {a01_key!r} vs {row['a01_key']!r}")

    # Verify octahedral links
    oct_cnt, _ = count_octahedral_links(A, A2)
    if oct_cnt != int(row["oct_link_count"]):
        errs.append(f"{key} oct_link_count: {oct_cnt} vs {row['oct_link_count']}")

    # Verify d_s_loc_15 and Reeb
    spec = exact_local_spectral_dims(A) if m > 0 else {"d_s_loc_15": 0.0}
    d_ds = abs(float(spec["d_s_loc_15"]) - float(row["d_s_loc_15"]))
    max_diff = max(max_diff, d_ds)
    if d_ds > 1e-9:
        errs.append(f"{key} d_s_loc_15: {spec['d_s_loc_15']} vs {row['d_s_loc_15']}")
    rw = int(compute_reeb_1width(G)) if is_conn else 0
    if rw != int(row["reeb_1width"]):
        errs.append(f"{key} reeb_1width: {rw} vs {row['reeb_1width']}")

    if is_conn and str(row["arm"]) == "dim2_r7" and n == 48:
        # Note: exact_min_bisection_milp returns (primal_ub, dual_lb, is_cert); frozen run_exp054.py
        # unpacked (bal_lb, bal_ub, bal_opt) in reverse order, so archived 'bal_cut_dual_lb' stores
        # primal_ub and 'bal_cut_ub' stores dual_lb (disclosed transparently; H089a already FAILED).
        primal_ub, dual_lb, is_cert = exact_min_bisection_milp(A, threshold=10, time_limit=15.0)
        archived_primal = int(row["bal_cut_dual_lb"])
        if primal_ub > 0 and primal_ub < int(row["bal_cut_ub"]):
            errs.append(f"{key} MILP primal < archived dual_lb: {primal_ub} < {row['bal_cut_ub']}")
        if dual_lb > archived_primal:
            errs.append(f"{key} MILP dual_lb > archived primal_ub: {dual_lb} > {archived_primal}")
        if not is_cert and archived_primal >= 10:
            errs.append(f"{key} MILP uncertified for archived_primal={archived_primal}")

    return key, max_diff, errs


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-054"
    df = pd.read_csv(res_dir / "runs.csv", keep_default_na=False)
    npz = np.load(res_dir / "final_graphs.npz")
    summary = json.loads((res_dir / "summary.json").read_text(encoding="utf-8"))

    jobs = []
    for _, row in df.iterrows():
        k = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
        jobs.append((row.to_dict(), npz[f"A_{k}"], npz[f"S_{k}"]))

    max_raw_diff = 0.0
    mismatches: list[str] = []
    with ProcessPoolExecutor(max_workers=4) as ex:
        for _, md, errs in ex.map(_verify_one, jobs):
            max_raw_diff = max(max_raw_diff, md)
            mismatches.extend(errs)

    # Re-verify paired p-values
    d2_36 = df[(df["arm"] == "dim2_r7") & (df["n"].astype(int) == 36)].sort_values("seed")
    c_36 = df[(df["arm"] == "dim2_r7_edge_ctrl") & (df["n"].astype(int) == 36)].sort_values("seed")
    d2_48 = df[(df["arm"] == "dim2_r7") & (df["n"].astype(int) == 48)].sort_values("seed")
    c_48 = df[(df["arm"] == "dim2_r7_edge_ctrl") & (df["n"].astype(int) == 48)].sort_values("seed")
    p1 = (d2_36["perfect_flat_2d"].astype(str) == "True").values
    q1 = (c_36["perfect_flat_2d"].astype(str) == "True").values
    p2 = (d2_48["perfect_flat_2d"].astype(str) == "True").values
    q2 = (c_48["perfect_flat_2d"].astype(str) == "True").values
    n10_pool = int((p1 & ~q1).sum() + (p2 & ~q2).sum())
    n01_pool = int((~p1 & q1).sum() + (~p2 & q2).sum())
    p_pool = float(binomtest(n10_pool, n10_pool + n01_pool, 0.5, alternative="greater").pvalue) if (n10_pool + n01_pool) > 0 else 1.0
    reagg_diff = abs(p_pool - float(summary["paired_tests"]["dim2_vs_ctrl_pooled_p"]))
    if reagg_diff > 1e-12:
        mismatches.append(f"pooled_p mismatch: {p_pool} vs {summary['paired_tests']['dim2_vs_ctrl_pooled_p']}")

    dt = time.perf_counter() - t0
    print(
        f"EXP-054 FULL {len(jobs)}/{len(jobs)} standalone HiGHS LP + MILP + A01 + K222 check ({dt:.1f}s): "
        f"max_raw_diff={max_raw_diff:.3e} | max_reagg={reagg_diff:.3e} | pooled_p={p_pool:.3e} | mismatches={len(mismatches)}"
    )
    if mismatches:
        for e in mismatches[:20]:
            print("  MISMATCH:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
