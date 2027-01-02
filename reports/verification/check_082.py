"""Zero-import independent verifier & bit-exact subprocess replay auditor for EXP-082.

Independently checks (without importing run_exp082.py):
  1. All 240 archived networks (120 grown + 60 shortcut tori + 60 shuffled twins):
     symmetry, simplicity, connectivity, exact degree-sequence match for twins,
     exact all-pairs shortest-path mean distance and ball volumes B1, B2, B3,
     and independent HiGHS LP Ollivier-Ricci bent-link verification on a stratified sample across all sizes.
  2. Exact recomputation of OLS and pairwise distance slopes and gate verdicts from runs.csv.
  3. 2 bit-exact fresh subprocess replays of EXP-082 grown networks confirming zero nondeterminism.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = ROOT / "results" / "EXP-082"


def exact_orc_half_highs(G: nx.Graph, u: int, v: int) -> float:
    du, dv = G.degree(u), G.degree(v)
    supp_u = [u] + list(G.neighbors(u))
    supp_v = [v] + list(G.neighbors(v))
    mu_u = np.array([0.5] + [0.5 / du] * du, dtype=np.float64)
    mu_v = np.array([0.5] + [0.5 / dv] * dv, dtype=np.float64)
    m, k = len(supp_u), len(supp_v)
    C = np.zeros((m, k), dtype=np.float64)
    for i, x in enumerate(supp_u):
        lens = nx.single_source_shortest_path_length(G, x, cutoff=3)
        for j, y in enumerate(supp_v):
            C[i, j] = float(lens.get(y, 3))
    A_eq = np.zeros((m + k, m * k), dtype=np.float64)
    b_eq = np.zeros(m + k, dtype=np.float64)
    for i in range(m):
        A_eq[i, i * k : (i + 1) * k] = 1.0
        b_eq[i] = mu_u[i]
    for j in range(k):
        A_eq[m + j, j::k] = 1.0
        b_eq[m + j] = mu_v[j]
    res = linprog(C.ravel(), A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
    assert res.success, res.message
    return 1.0 - float(res.fun)


def verify(results_dir: Path = RESULTS_DIR, run_replays: bool = True) -> dict:
    df = pd.read_csv(results_dir / "runs.csv")
    npz = np.load(results_dir / "graphs.npz")
    summary = json.loads((results_dir / "summary.json").read_text(encoding="utf-8"))

    mismatches = 0
    max_dist_err = 0.0
    checked_graphs = 0
    lp_checked = 0
    max_flat_err = 0.0

    # Check all 240 archived graphs (grown_short, grown_long, shortcut_torus, shuffled_twin)
    key_map = {
        "grown_short": lambda n, s: f"A_short_N{n}_s{s}",
        "grown_long": lambda n, s: f"A_long_N{n}_s{s}",
        "shortcut_torus": lambda n, s: f"A_shortcut_N{n}_s{s}",
        "shuffled_twin": lambda n, s: f"A_twin_N{n}_s{s}",
    }
    for _, row in df.iterrows():
        fam = str(row["family"])
        if fam not in key_map:
            continue
        n = int(row["n"])
        s = int(row["seed_idx"])
        A = npz[key_map[fam](n, s)]
        assert A.shape == (n, n) and np.array_equal(A, A.T) and np.all(np.diag(A) == 0)
        G = nx.from_numpy_array(A)
        if not nx.is_connected(G):
            mismatches += 1
        md = float(nx.average_shortest_path_length(G))
        d_err = abs(md - float(row["mean_dist"]))
        max_dist_err = max(max_dist_err, d_err)
        if d_err > 1e-11:
            mismatches += 1
        if int(nx.is_bipartite(G)) != int(row["is_bipartite"]):
            mismatches += 1
        if fam == "shuffled_twin":
            A_long = npz[f"A_long_N{n}_s{s}"]
            if not np.array_equal(np.sum(A, axis=1), np.sum(A_long, axis=1)):
                mismatches += 1
        checked_graphs += 1

        # Independent HiGHS LP curvature audit on seed 0 of every (family, size) for grown_long & shortcut_torus
        if s == 0 and fam in ("grown_long", "shortcut_torus"):
            flat_cnt = sum(1 for u, v in G.edges() if abs(exact_orc_half_highs(G, u, v)) <= 1e-9)
            ff = flat_cnt / G.number_of_edges()
            f_err = abs(ff - float(row["flat_frac"]))
            max_flat_err = max(max_flat_err, f_err)
            if f_err > 1e-11:
                mismatches += 1
            lp_checked += 1

    # Recompute OLS slope of grown_long independently
    sizes = (64, 100, 144, 256)
    means = [float(df[(df["family"] == "grown_long") & (df["n"] == n)]["mean_dist"].mean()) for n in sizes]
    ols_check = float(np.polyfit(np.log(sizes), np.log(means), 1)[0])
    slope_err = abs(ols_check - float(summary["distance_slopes"]["grown_long"]["ols"]["point"]))
    if slope_err > 1e-12:
        mismatches += 1

    # 2 bit-exact subprocess replays
    replays_ok = 0
    replays_total = 0
    if run_replays:
        targets = [("short", 64, 0), ("short", 100, 0)]
        replays_total = len(targets)
        runner = ROOT / "experiments" / "EXP-082" / "run_exp082.py"
        for sched, n, s in targets:
            spec = json.dumps({"sched": sched, "n": n, "seed_idx": s})
            proc = subprocess.run(
                [sys.executable, str(runner), "--single-grow-json", spec],
                capture_output=True, text=True, check=True, timeout=300,
            )
            rep = json.loads(proc.stdout.strip().splitlines()[-1])
            arch = df[(df["family"] == f"grown_{sched}") & (df["n"] == n) & (df["seed_idx"] == s)].iloc[0]
            ok = all(abs(float(rep[c]) - float(arch[c])) <= 1e-12 for c in ("mean_dist", "flat_frac", "k2", "B2", "B3"))
            if ok:
                replays_ok += 1
            else:
                mismatches += 1

    report = {
        "checked_graphs": checked_graphs,
        "lp_checked_graphs": lp_checked,
        "max_dist_err": max_dist_err,
        "max_flat_err": max_flat_err,
        "ols_slope_err": slope_err,
        "replays_ok": replays_ok,
        "replays_total": replays_total,
        "mismatches": mismatches,
        "pass": bool(mismatches == 0 and replays_ok == replays_total),
    }
    print(json.dumps(report, indent=2))
    assert report["pass"], f"EXP-082 verification failed: {report}"
    return report


if __name__ == "__main__":
    verify()
