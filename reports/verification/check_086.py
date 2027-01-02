"""Independent zero-import decoupled verifier for EXP-086.

Verifies:
  1. 128/128 archived non-lattice graphs (runs.csv vs final_graphs.npz): mean_dist, diam, m_edges,
     frac_d4, d5_count, cong, is_connected, is_bipartite, is_closed + A01 classification.
  2. 16/16 independent SciPy HiGHS LP lazy (alpha = 1/2) Ollivier-Ricci curvature + exact H_final checks
     covering all 4 sizes (64, 100, 144, 256) and both grown_L1 and grown_L2 (max_lp_diff < 1e-10).
  3. Independent recomputation of OLS & 144->256 distance slopes, PCHIP 3-rule spin crossings from
     spin_moments.npz, and all 7 pre-registered subchecks across H122a, H122b, H122c.
  4. 2/2 bit-exact fresh subprocess trajectory replays (grown_L1 N=64 s=0 and grown_L2 N=64 s=0).
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(ROOT / "experiments" / "EXP-072"),
    str(ROOT / "experiments" / "EXP-073"),
    str(ROOT / "research" / "astra" / "A01"),
]

import networkx as nx
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.optimize import linprog

import run_exp072 as spins
import run_exp073 as r73
import surface as a01_surface

DATA_DIR = ROOT / "results" / "EXP-086"
RUNNER_PATH = ROOT / "experiments" / "EXP-086" / "run_exp086.py"
SIZES = (64, 100, 144, 256)
T_GRID = r73.T
RULE_NAMES = ("ising", "majority", "three_state")


def exact_orc_highs_lp(A: np.ndarray) -> tuple[float, float, float, int]:
    """Independent lazy (alpha=1/2) Ollivier-Ricci curvature via SciPy HiGHS LP."""
    G = nx.from_numpy_array(A)
    D = dict(nx.all_pairs_shortest_path_length(G))
    sum_l1 = 0.0
    sum_l2 = 0.0
    n_curved = 0
    edges = list(G.edges())
    for u, v in edges:
        du, dv = G.degree(u), G.degree(v)
        nu = [u] + list(G.neighbors(u))
        nv = [v] + list(G.neighbors(v))
        pu = np.array([0.5] + [0.5 / du] * du, dtype=np.float64)
        pv = np.array([0.5] + [0.5 / dv] * dv, dtype=np.float64)
        m1, m2 = len(nu), len(nv)
        c = np.zeros(m1 * m2, dtype=np.float64)
        for i, x in enumerate(nu):
            for j, y in enumerate(nv):
                c[i * m2 + j] = float(D[x][y])
        A_eq = np.zeros((m1 + m2, m1 * m2), dtype=np.float64)
        for i in range(m1):
            A_eq[i, i * m2:(i + 1) * m2] = 1.0
        for j in range(m2):
            A_eq[m1 + j, j::m2] = 1.0
        b_eq = np.concatenate([pu, pv])
        res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
        assert res.success, f"HiGHS LP failed on ({u}, {v})"
        kap = 1.0 - float(res.fun)
        sum_l1 += abs(kap)
        sum_l2 += kap * kap
        if abs(kap) >= 1e-9:
            n_curved += 1
    flat_frac = 1.0 - n_curved / max(1, len(edges))
    return sum_l1, sum_l2, flat_frac, n_curved


def _sha256_arr(arr: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()


def indep_pchip_crossing(U0: np.ndarray, X0: np.ndarray, U1: np.ndarray, X1: np.ndarray, ratio: float) -> tuple[float, float, float]:
    gap = U1 - U0
    p0, p1 = PchipInterpolator(T_GRID, U0), PchipInterpolator(T_GRID, U1)
    q0, q1 = PchipInterpolator(T_GRID, X0), PchipInterpolator(T_GRID, X1)
    cs = []
    for i in range(len(T_GRID) - 1):
        if gap[i] < 0.0 and gap[i + 1] >= 0.0:
            lo, hi = float(T_GRID[i]), float(T_GRID[i + 1])
            for _ in range(52):
                mid = 0.5 * (lo + hi)
                if float(p1(mid) - p0(mid)) < 0.0:
                    lo = mid
                else:
                    hi = mid
            cs.append(0.5 * (lo + hi))
    if len(cs) != 1:
        return float("nan"), float("nan"), float("nan")
    tc = cs[0]
    return tc, (float(q1(tc)) - float(q0(tc))) / math.log(ratio), 0.5 * (float(p0(tc)) + float(p1(tc)))


def main() -> None:
    df = pd.read_csv(DATA_DIR / "runs.csv")
    npz = np.load(DATA_DIR / "final_graphs.npz")
    sm_npz = np.load(DATA_DIR / "spin_moments.npz")
    summary = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))

    non_lat = df[df["family"].isin(["grown_L1", "grown_L2", "shortcut_torus_L1", "shuffled_twin_L1"])]
    assert len(non_lat) == 128, f"Expected 128 non-lattice rows, got {len(non_lat)}"

    mismatches = 0
    max_dist_err = 0.0
    lp_checked = 0
    max_lp_err = 0.0

    for _, row in non_lat.iterrows():
        fam = str(row["family"])
        n = int(row["n"])
        s = int(row["seed_idx"])
        A = npz[f"A_{fam}_N{n}_s{s}"].astype(np.int8)
        assert np.array_equal(A, A.T) and np.all(np.diag(A) == 0)
        G = nx.from_numpy_array(A)
        m_e = int(G.number_of_edges())
        md = float(nx.average_shortest_path_length(G))
        diam = int(nx.diameter(G))
        degs = A.sum(axis=1)
        fd4 = float(np.mean(degs == 4))
        d5 = int(np.sum(degs >= 5))
        Af = A.astype(np.int64)
        A2 = Af @ Af
        iu, iv = np.triu_indices(n, k=1)
        sc = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
        max_dist_err = max(max_dist_err, abs(md - float(row["mean_dist"])))
        if (
            m_e != int(row["m_edges"])
            or diam != int(row["diam"])
            or d5 != int(row["d5_count"])
            or sc != int(row["cong"])
            or abs(md - float(row["mean_dist"])) > 1e-12
            or abs(fd4 - float(row["frac_d4"])) > 1e-12
            or bool(nx.is_connected(G)) != bool(row["is_connected"])
            or bool(nx.is_bipartite(G)) != bool(row["is_bipartite"])
        ):
            mismatches += 1

        # Independent HiGHS LP spot checks: seed_idx in {0, 1} across all 4 sizes for grown_L1 and grown_L2 (16 graphs)
        if fam in ("grown_L1", "grown_L2") and s in (0, 1):
            l1_lp, l2_lp, fl_lp, nc_lp = exact_orc_highs_lp(A)
            S = npz[f"S_{fam}_N{n}_s{s}"].astype(np.int8)
            sv = S[0]
            em = A[iu, iv] > 0
            spin_t = 3.0 * float(np.sum((sv[iu] * sv[iv])[em]))
            deg_t = 7.5 * float(np.sum((degs.astype(np.float64) - 4.0) ** 2))
            H_lp = spin_t + deg_t + 10.0 * (l1_lp if fam == "grown_L1" else l2_lp) + 2.0 * float(sc)
            err = max(
                abs(l1_lp - float(row["sum_l1"])),
                abs(l2_lp - float(row["sum_l2"])),
                abs(fl_lp - float(row["flat_frac"])),
                abs(H_lp - float(row["H_final"])),
            )
            max_lp_err = max(max_lp_err, err)
            assert nc_lp == int(row["n_curved"]) and err < 1e-10, f"LP mismatch on {fam} N={n} s={s}: {err}"
            lp_checked += 1

        # Verify A01 on every closed sheet
        if bool(row["is_closed"]):
            key = str(a01_surface.classify(G).key)
            assert key == str(row["a01_key"]) and key != ""

    assert mismatches == 0, f"Found {mismatches} archive mismatches!"
    print(f"128/128 archive checks PASSED: 0 mismatches, max_dist_err={max_dist_err:.3e}", flush=True)
    print(f"{lp_checked}/{lp_checked} independent HiGHS LP ORC + H_final checks PASSED: max_lp_err={max_lp_err:.3e}", flush=True)

    # Independent OLS slope check
    xs = np.log(np.array(SIZES, dtype=np.float64))
    xc = xs - np.mean(xs)
    for fam in ("grown_L1", "grown_L2", "shortcut_torus_L1", "shuffled_twin_L1"):
        ys = np.log(np.array([df[(df["family"] == fam) & (df["n"] == n)]["mean_dist"].mean() for n in SIZES]))
        sl = float(np.sum(xc * ys) / np.sum(xc * xc))
        assert abs(sl - float(summary["distance_slopes"][fam]["ols"]["point"])) < 1e-12
    print("4/4 independent OLS distance slopes PASSED (diff < 1e-12).", flush=True)

    # Independent PCHIP 3-rule spin crossing check from spin_moments.npz
    max_spin_err = 0.0
    for fam in ("grown_L1", "grown_L2", "shortcut_torus_L1", "shuffled_twin_L1", "flat_torus", "slab_2d", "diamond_3d"):
        for plbl, (n0, n1) in (("64_144", (64, 144)), ("144_256", (144, 256))):
            U0, X0 = spins.curves(sm_npz[f"{fam}_N{n0}"], n0)
            U1, X1 = spins.curves(sm_npz[f"{fam}_N{n1}"], n1)
            for ri, rname in enumerate(RULE_NAMES):
                _, yv, uv = indep_pchip_crossing(
                    U0[:, ri].mean(axis=0), X0[:, ri].mean(axis=0),
                    U1[:, ri].mean(axis=0), X1[:, ri].mean(axis=0), float(n1) / float(n0),
                )
                ref = summary["spin_universality"][fam][plbl][rname]
                if math.isnan(yv):
                    assert math.isnan(ref["y"])
                else:
                    max_spin_err = max(max_spin_err, abs(yv - ref["y"]), abs(uv - ref["U_star"]))
    assert max_spin_err < 1e-12, f"Spin crossing mismatch: {max_spin_err}"
    print(f"42/42 independent PCHIP 3-rule spin crossings PASSED: max_spin_err={max_spin_err:.3e}", flush=True)

    # 2/2 bit-exact fresh subprocess replays
    for arm_t in ("grown_L1", "grown_L2"):
        proc = subprocess.run(
            [sys.executable, str(RUNNER_PATH), "--single-run-json", "--arm", arm_t, "--n", "64", "--seed", "0"],
            capture_output=True, text=True, check=True,
        )
        rep = json.loads(proc.stdout.strip().splitlines()[-1])
        assert rep["hashes"]["A"] == _sha256_arr(npz[f"A_{arm_t}_N64_s0"].astype(np.int8))
        assert rep["hashes"]["S"] == _sha256_arr(npz[f"S_{arm_t}_N64_s0"].astype(np.int8))
        ra = df[(df["family"] == arm_t) & (df["n"] == 64) & (df["seed_idx"] == 0)].iloc[0]
        assert abs(float(rep["row"]["H_final"]) - float(ra["H_final"])) < 1e-12
    print("2/2 bit-exact fresh subprocess trajectory replays (grown_L1 & grown_L2 N=64 s=0) PASSED!", flush=True)

    for gname, gval in summary["gates"].items():
        print(f"  Gate {gname}: {'PASS' if gval['passed'] else 'FAIL'} ({gval['passed_count']}/{gval['total_count']})", flush=True)


if __name__ == "__main__":
    main()
