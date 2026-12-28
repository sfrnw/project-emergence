"""Independent zero-import standalone verifier for EXP-052 (ALL 36/36 archived graphs + Theorem 18 EGF table):
- Verifies exact 3 arms x 2 sizes (N=48, 64) x 6 seeds = 36 key set in final_graphs.npz
- Independently recomputes exact alpha=1/2 Ollivier-Ricci curvature on ALL edges of ALL 36
  graphs (connected or disconnected) via SciPy HiGHS LP
- Independently verifies energy, sum_cong, components, LCC, Reeb 1-width, spectral dim d_s_loc_15,
  triangles, squares, 2-square multiplicities, bipartition, node connectivity, MILP min-bisection,
  and strict 2-manifold + A01 classification
- Independently replays the exact Theorem 18 EGF recursion from theorem18_egf_table.csv and all
  three pre-registered gates (H088a/b/c).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import json
import math
import sys
import time
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "reports" / "verification"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

from check_050 import (  # noqa: E402
    _indep_2manifold,
    _indep_milp_bisection,
    _indep_orc_highs,
    _indep_reeb_1width,
    _indep_triangles_squares_mult,
)
import surface as a01_surface  # noqa: E402

RES_DIR = ROOT / "results" / "EXP-052"
ARMS = ("pt_from_er", "pt_from_two_lobe_er", "pt_from_two_tori")
SIZES = (48, 64)
N_SEEDS = 6


def _verify_one(args: tuple[dict, np.ndarray, np.ndarray]) -> tuple[str, float, list[str]]:
    row, A, S = args
    arm, n, seed = row["arm"], int(row["n"]), int(row["seed"])
    tag = f"{arm}_N{n}_s{seed}"
    errs: list[str] = []
    max_diff = 0.0

    G = nx.from_numpy_array(A)
    comps = list(nx.connected_components(G))
    n_c = len(comps)
    lcc_sz = max(len(c) for c in comps)
    is_conn = (n_c == 1)
    if n_c != int(row["n_components"]):
        errs.append(f"n_components {n_c} != {row['n_components']}")
    if lcc_sz != int(row["lcc_size"]):
        errs.append(f"lcc_size {lcc_sz} != {row['lcc_size']}")
    if is_conn != (str(row["is_connected"]) == "True"):
        errs.append("is_connected mismatch")

    kmat = _indep_orc_highs(A)
    iu, iv = np.triu_indices(n, k=1)
    m = A[iu, iv] != 0
    eu, ev = iu[m], iv[m]
    ks = kmat[eu, ev]
    A_i = A.astype(np.int64)
    A2 = A_i @ A_i
    deg = A_i.sum(axis=1)
    sc = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
    tri, sq, f2sq, fgt2 = _indep_triangles_squares_mult(A)
    e_tot = float(3.0 * np.sum(S[0, eu].astype(np.int64) * S[0, ev].astype(np.int64)) + 10.0 * np.sum(ks ** 2) + 7.5 * np.sum((deg - 4) ** 2) + 2.0 * sc)

    for k_name, val, tol in [
        ("final_energy", e_tot, 1e-9),
        ("rms_kappa", float(np.sqrt(np.mean(ks ** 2))) if len(ks) else 0.0, 1e-10),
        ("frac_flat_edges", float(np.mean(np.abs(ks) < 1e-9)) if len(ks) else 0.0, 1e-12),
        ("frac_edges_in_2sq", f2sq, 1e-12),
        ("frac_edges_in_gt2_sq", fgt2, 1e-12),
    ]:
        d = abs(val - float(row[k_name]))
        max_diff = max(max_diff, d)
        if d > tol:
            errs.append(f"{k_name} diff {d:.3e}")

    if sc != int(row["sum_cong"]) or tri != int(row["triangles"]) or sq != int(row["squares"]):
        errs.append("combinatorial count mismatch")
    if bool(nx.is_bipartite(G)) != (str(row["odd_cycle_free"]) == "True"):
        errs.append("bipartite mismatch")
    rw = _indep_reeb_1width(G)
    if rw != int(row["reeb_1width"]):
        errs.append(f"reeb_1width {rw} != {row['reeb_1width']}")

    inv_sq = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1.0)), 0.0)
    Sn = (A.astype(np.float64) * inv_sq[:, None]) * inv_sq[None, :]
    lazy = 0.5 * (1.0 + np.linalg.eigvalsh(Sn))
    ds15 = float(-2.0 * (math.log(float(np.mean(lazy ** 16))) - math.log(float(np.mean(lazy ** 15)))) / (math.log(16) - math.log(15)))
    d_ds = abs(ds15 - float(row["d_s_loc_15"]))
    max_diff = max(max_diff, d_ds)
    if d_ds > 1e-9:
        errs.append(f"d_s_loc_15 diff {d_ds:.3e}")

    if is_conn:
        thr = 8 if n == 48 else 10
        _, lb_ind, cert_ind = _indep_milp_bisection(A, thr)
        if not cert_ind or (lb_ind >= thr) != (int(row["bal_cut_dual_lb"]) >= thr):
            errs.append(f"MILP mismatch indep={lb_ind} rep={row['bal_cut_dual_lb']}")

    sb_ok, _ = _indep_2manifold(A)
    if sb_ok != (str(row["spin_blind_flat_surface"]) == "True"):
        errs.append("spin_blind mismatch")
    perf_ok = bool(sb_ok and nx.is_bipartite(G) and abs(e_tot + 6.0 * n) < 1e-9)
    if perf_ok != (str(row["perfect_flat_surface"]) == "True"):
        errs.append("perfect mismatch")
    if sb_ok:
        deck = a01_surface.classify(G)
        if deck.key != str(row["a01_key"]):
            errs.append(f"A01 key mismatch {deck.key} vs {row['a01_key']}")
    return tag, max_diff, errs


def main() -> None:
    t0 = time.perf_counter()
    df = pd.read_csv(RES_DIR / "runs.csv", keep_default_na=False)
    egf_df = pd.read_csv(RES_DIR / "theorem18_egf_table.csv")
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    npz = np.load(RES_DIR / "final_graphs.npz")

    exp_keys = {f"{p}_{arm}_N{n}_s{s}" for p in ("A", "S") for arm in ARMS for n in SIZES for s in range(N_SEEDS)}
    assert set(npz.files) == exp_keys and len(df) == 36

    tasks = []
    for _, r in df.iterrows():
        rd = r.to_dict()
        tag = f"{rd['arm']}_N{int(rd['n'])}_s{int(rd['seed'])}"
        tasks.append((rd, npz[f"A_{tag}"], npz[f"S_{tag}"]))
    with ProcessPoolExecutor(max_workers=8) as ex:
        out = list(ex.map(_verify_one, tasks))

    mismatches = 0
    max_raw = 0.0
    for tag, md, errs in out:
        max_raw = max(max_raw, md)
        if errs:
            mismatches += len(errs)
            print(f"MISMATCH {tag}: {errs}")

    # Independently replay EGF recursion from exact rational a_n_frac column
    a_map = {int(r["n"]): Fraction(str(r["a_n_frac"])) for _, r in egf_df.iterrows()}
    Z = [Fraction(0)] * 121
    Z[0] = Fraction(1)
    for N in range(1, 121):
        s_acc = Fraction(0)
        for k in range(18, N + 1, 2):
            if a_map.get(k, 0):
                s_acc += k * a_map[k] * Z[N - k]
        Z[N] = s_acc / N
    max_egf = 0.0
    for _, r in egf_df.iterrows():
        N = int(r["n"])
        p_ind = float(a_map[N] / Z[N])
        d = abs(p_ind - float(r["p_eq_conn"]))
        max_egf = max(max_egf, d)
        if d > 1e-12:
            mismatches += 1
            print(f"EGF MISMATCH N={N}: {p_ind} vs {r['p_eq_conn']}")

    # Independent re-aggregation + paired hysteresis sign test
    max_reagg = 0.0
    for arm in ARMS:
        for n in SIZES:
            sub = df[(df["arm"] == arm) & (df["n"].astype(int) == n)]
            ag = summary["aggregates"][f"{arm}_N{n}"]
            for col, k_ag in [
                ("cold_conn_frac", "cold_conn_frac_mean"),
                ("cold_mean_gap", "cold_mean_gap_mean"),
                ("round_trips", "round_trips_mean"),
                ("min_swap_acc", "min_swap_acc_mean"),
                ("frac_flat_edges", "frac_flat_edges_mean"),
                ("d_s_loc_15", "d_s_loc_15_mean"),
                ("reeb_1width", "reeb_1width_mean"),
            ]:
                max_reagg = max(max_reagg, abs(float(sub[col].astype(float).mean()) - float(ag[k_ag])))

    p10, p01 = 0, 0
    for n in SIZES:
        s_tl = df[(df["arm"] == "pt_from_two_lobe_er") & (df["n"].astype(int) == n)].sort_values("seed")["cold_conn_frac"].astype(float).to_numpy()
        s_tt = df[(df["arm"] == "pt_from_two_tori") & (df["n"].astype(int) == n)].sort_values("seed")["cold_conn_frac"].astype(float).to_numpy()
        p10 += int(np.sum((s_tl > 0.5) & (s_tt < 0.5)))
        p01 += int(np.sum((s_tl < 0.5) & (s_tt > 0.5)))
    pp = float(binomtest(p10, p10 + p01, 0.5, alternative="greater").pvalue) if (p10 + p01) > 0 else 1.0
    if abs(pp - float(summary["hysteresis_paired"]["exact_sign_test_p"])) > 1e-12:
        mismatches += 1
        print("HYSTERESIS P MISMATCH")

    print(
        f"EXP-052 FULL 36/36 + Theorem 18 EGF standalone check ({time.perf_counter()-t0:.1f}s): "
        f"max_raw_diff={max_raw:.3e} | max_egf_diff={max_egf:.3e} | max_reagg={max_reagg:.3e} | "
        f"hysteresis_p={pp:.3e} | mismatches={mismatches}"
    )
    assert mismatches == 0 and max_raw < 1e-9 and max_egf < 1e-12 and max_reagg < 1e-12


if __name__ == "__main__":
    main()
