"""Independent zero-import decoupled verifier for EXP-066d.

Verifies:
  1. AST static check of run_strictly_local_mem (zero global moves, Tarjan, BFS, Wolff, target-4, A1 access).
  2. 120/120 archived terminal graphs & Phase-1/shuffle integrity (runs.csv vs final_graphs.npz).
  3. 100% HiGHS LP lazy (alpha = 1/2) Ollivier-Ricci curvature on EVERY closed flat 2D sheet + non-closed spot checks.
  4. Independent recomputation of all 7 pre-registered subchecks across H100g, H100h, H100i.
  5. 2/2 bit-exact fresh subprocess trajectory replays (zero import of run_exp066d).
"""

from __future__ import annotations

import ast
import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.stats import binomtest, fisher_exact, spearmanr, ttest_ind, wilcoxon

import surface as a01_surface

DATA_DIR = ROOT / "results" / "EXP-066d"
RUNNER_PATH = ROOT / "experiments" / "EXP-066d" / "run_exp066d.py"

P2_J2 = -28.0
P2_ALPHA = 4.0
P2_GAMMA = 10.0
P2_ETA = 2.0


def exact_orc_highs_lp(A: np.ndarray) -> tuple[float, float, float]:
    """Completely independent lazy (alpha=1/2) Ollivier-Ricci curvature via SciPy HiGHS LP."""
    G = nx.from_numpy_array(A)
    D = dict(nx.all_pairs_shortest_path_length(G))
    k2_sum = 0.0
    flat_cnt = 0
    edges = list(G.edges())
    for u, v in edges:
        du = G.degree(u)
        dv = G.degree(v)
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
        assert res.success, f"HiGHS LP failed on edge ({u}, {v}): {res.message}"
        kap = 1.0 - float(res.fun)
        k2_sum += kap * kap
        if abs(kap) < 1e-9:
            flat_cnt += 1
    rms = math.sqrt(k2_sum / max(1, len(edges)))
    return k2_sum, rms, flat_cnt / max(1, len(edges))


def independent_flat_surface_check(A: np.ndarray) -> tuple[bool, str]:
    """Independent 2-manifold + A01 surface classification."""
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    if not nx.is_connected(G) or not nx.is_bipartite(G):
        return False, ""
    if any(d != 4 for _, d in G.degree()):
        return False, ""
    Af = A.astype(np.int64)
    A2 = Af @ Af
    iu, iv = np.triu_indices(n, k=1)
    if int(np.max(A2[iu, iv])) > 2:
        return False, ""
    if int(np.trace(A2 @ Af) // 6) != 0:
        return False, ""
    sq = int(np.sum(A2[iu, iv] * (A2[iu, iv] - 1) // 2) // 2)
    if sq != n:
        return False, ""
    try:
        key = str(a01_surface.classify(G).key)
    except Exception:
        return False, ""
    return key != "", key


def check_ast_strictly_local() -> None:
    """AST static check confirming zero global moves/Tarjan/BFS/Wolff/target-4/A1 access in Phase-2 kernel."""
    tree = ast.parse(RUNNER_PATH.read_text(encoding="utf-8"))
    fn = next(
        n for n in ast.walk(tree)
        if isinstance(n, ast.FunctionDef) and n.name == "run_strictly_local_mem"
    )
    idents: set[str] = set()
    for node in ast.walk(fn):
        if isinstance(node, ast.Name):
            idents.add(node.id.lower())
        elif isinstance(node, ast.Attribute):
            idents.add(node.attr.lower())
    for forbidden in ("tarjan", "bfs", "wolff", "is_connected", "non_bridge", "target_deg", "a1"):
        bad = [x for x in idents if forbidden == x or (len(forbidden) > 2 and forbidden in x)]
        assert not bad, f"Forbidden identifier(s) {bad} found in run_strictly_local_mem!"
    print("AST static strictly-local check PASSED (zero global/Tarjan/BFS/Wolff/target-4/A1).", flush=True)


def _sha256_arr(arr: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()


def _sign_gt(x: np.ndarray, y: np.ndarray) -> tuple[int, float]:
    w = int(np.sum(x > y))
    l = int(np.sum(x < y))
    p = float(binomtest(w, w + l, 0.5, alternative="greater").pvalue) if (w + l) > 0 else 1.0
    return w, p


def _wilcox_gt(x: np.ndarray, y: np.ndarray) -> tuple[int, float]:
    d = np.asarray(x, dtype=np.float64) - np.asarray(y, dtype=np.float64)
    nz = d[d != 0.0]
    w = int(np.sum(d > 0.0))
    p = float(wilcoxon(nz, alternative="greater", method="exact").pvalue) if len(nz) > 0 else 1.0
    return w, p


def main() -> None:
    check_ast_strictly_local()

    df = pd.read_csv(DATA_DIR / "runs.csv")
    npz = np.load(DATA_DIR / "final_graphs.npz")
    summary = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))
    assert len(df) == 120, f"Expected 120 rows, got {len(df)}"
    assert bool(df["is_connected"].all()), "Not all 120 runs are connected!"
    assert float(df["max_inc_err"].max()) < 1e-10, f"max_inc_err too large: {df['max_inc_err'].max()}"

    # Check A1_shuf integrity across all 24 (N, seed) pairs
    for n in (48, 64):
        for seed in range(12):
            A1p = npz[f"A1_af_plaq_N{n}_s{seed}"].astype(np.int8)
            A1s = npz[f"A1_shuf_N{n}_s{seed}"].astype(np.int8)
            assert np.array_equal(A1p.sum(axis=1), A1s.sum(axis=1)), f"Degree mismatch in A1_shuf N={n} s={seed}"
            Gs = nx.from_numpy_array(A1s)
            assert nx.is_connected(Gs) and nx.is_bipartite(Gs), f"Shuf graph invalid N={n} s={seed}"

    mismatches = 0
    max_diff = 0.0
    lp_checked = 0
    closed_lp_checked = 0
    max_lp_diff = 0.0

    for _, row in df.iterrows():
        arm = str(row["arm"])
        fam = str(row["family"])
        mu = float(row["mu_mem"])
        n = int(row["n"])
        seed = int(row["seed"])

        W0 = npz[f"W0_N{n}_s{seed}"].astype(np.float64)
        A1 = npz[f"A1_{fam}_N{n}_s{seed}"].astype(np.int8)
        S1 = npz[f"S1_{fam}_N{n}_s{seed}"].astype(np.int8)
        A = npz[f"A_{arm}_N{n}_s{seed}"].astype(np.int8)
        S = npz[f"S_{arm}_N{n}_s{seed}"].astype(np.int8)
        iu, iv = np.triu_indices(n, k=1)

        assert np.array_equal(A, A.T) and np.all(np.diag(A) == 0)
        assert set(np.unique(A)).issubset({0, 1})
        assert np.min(W0[iu, iv]) >= 0.4 - 1e-12 and np.max(W0[iu, iv]) <= 0.6 + 1e-12

        G = nx.from_numpy_array(A)
        G1 = nx.from_numpy_array(A1)
        m1 = int(G1.number_of_edges())
        m_e = int(G.number_of_edges())
        Af = A.astype(np.int64)
        A2 = Af @ Af
        tri = int(np.trace(A2 @ Af) // 6)
        cn = A2[iu, iv]
        sq = int(np.sum(cn * (cn - 1) // 2) // 2)
        sc = int(np.sum(np.maximum(0, cn - 2) ** 2))
        inter = int(np.sum((A1[iu, iv] > 0) & (A[iu, iv] > 0)))
        ret = inter / max(1, m1)

        # Within-bipartition W0 memory
        s_fin = S[0]
        opp = s_fin[iu] != s_fin[iv]
        w_on = W0[iu, iv][opp & (A[iu, iv] > 0)]
        w_off = W0[iu, iv][opp & (A[iu, iv] == 0)]
        w0_diff = float(np.mean(w_on) - np.mean(w_off))
        w0_p = float(ttest_ind(w_on, w_off, equal_var=False, alternative="greater").pvalue)
        sum_w0c = float(np.sum((W0[iu, iv] - 0.5)[A[iu, iv] > 0]))

        # Mesoscopic rho_S
        D1 = dict(nx.all_pairs_shortest_path_length(G1))
        D2 = dict(nx.all_pairs_shortest_path_length(G))
        d1v, d2v = [], []
        for u in range(n):
            du1, du2 = D1[u], D2[u]
            for v in range(u + 1, n):
                d1v.append(du1[v])
                d2v.append(du2[v])
        rho_s = float(spearmanr(d1v, d2v).statistic)
        md = float(nx.average_shortest_path_length(G))
        diam = int(nx.diameter(G))
        lam2 = float(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray().astype(np.float64))[1])
        is_flat, key = independent_flat_surface_check(A)

        int_checks = [
            (m1, int(row["m1_edges"])),
            (m_e, int(row["m_edges"])),
            (tri, int(row["triangles"])),
            (sq, int(row["squares"])),
            (sc, int(row["sum_cong"])),
            (inter, int(row["inter_edges"])),
            (diam, int(row["diam"])),
            (int(nx.is_connected(G)), int(bool(row["is_connected"]))),
            (int(nx.is_bipartite(G)), int(bool(row["is_bipartite"]))),
            (int(is_flat), int(bool(row["is_closed"]))),
        ]
        for a_v, b_v in int_checks:
            if a_v != b_v:
                mismatches += 1
        if is_flat:
            assert key == str(row["a01_key"])

        for a_f, b_f in [
            (ret, float(row["edge_retention"])),
            (w0_diff, float(row["w0_diff_bip"])),
            (w0_p, float(row["w0_bip_p"])),
            (sum_w0c, float(row["sum_w0c"])),
            (rho_s, float(row["rho_S"])),
            (md, float(row["mean_dist"])),
            (lam2, float(row["lambda2"])),
        ]:
            diff = abs(a_f - b_f)
            max_diff = max(max_diff, diff)
            if diff > 1e-10:
                mismatches += 1

        # 100% HiGHS LP check on EVERY closed sheet + seed==0 across all 5 arms (both sizes)
        if is_flat or seed == 0:
            lp_k2, lp_rms, lp_flat = exact_orc_highs_lp(A)
            # Also verify full terminal H_final independently
            spin_term = -P2_J2 * float(np.sum((s_fin[iu] * s_fin[iv])[A[iu, iv] > 0]))
            degs = A.sum(axis=1).astype(np.float64)
            deg_term = P2_ALPHA * float(np.sum(degs * (degs - 1.0) / 2.0))
            H_indep = spin_term + deg_term + P2_GAMMA * lp_k2 + P2_ETA * float(sc) - mu * sum_w0c
            lp_d = max(
                abs(lp_rms - float(row["rms_kappa"])),
                abs(lp_flat - float(row["frac_flat_edges"])),
                abs(H_indep - float(row["H_final"])),
            )
            max_lp_diff = max(max_lp_diff, lp_d)
            assert lp_d < 1e-10, f"HiGHS LP / H_final mismatch on {arm} N={n} s={seed}: {lp_d}"
            lp_checked += 1
            if is_flat:
                closed_lp_checked += 1

    assert mismatches == 0, f"Found {mismatches} mismatches!"
    total_closed = int(df["is_closed"].sum())
    assert closed_lp_checked == total_closed, f"Closed HiGHS LP count {closed_lp_checked} != {total_closed}"
    print(f"120/120 archive checks PASSED: 0 mismatches, max_diff={max_diff:.3e}", flush=True)
    print(
        f"{lp_checked}/{lp_checked} independent HiGHS LP ORC + H_final checks PASSED "
        f"(100% of {total_closed} closed sheets verified, max_lp_diff={max_lp_diff:.3e})",
        flush=True,
    )

    # Independent recomputation of H100g/h/i gates
    def arm_sub(name: str) -> pd.DataFrame:
        return df[df["arm"] == name].sort_values(["n", "seed"]).reset_index(drop=True)

    d_int = arm_sub("mem_int")
    d_m0 = arm_sub("mem0")
    d_over = arm_sub("mem_over")
    d_shuf = arm_sub("shuf_mem_int")
    d_b0 = arm_sub("ablate_b0_mem_int")

    c48 = int(d_int[d_int["n"] == 48]["is_closed"].sum())
    c64 = int(d_int[d_int["n"] == 64]["is_closed"].sum())
    ctot = c48 + c64
    cov = int(d_over["is_closed"].sum())
    csh = int(d_shuf["is_closed"].sum())

    cl48 = d_int[(d_int["n"] == 48) & d_int["is_closed"]]
    cl64 = d_int[(d_int["n"] == 64) & d_int["is_closed"]]
    cl_all = d_int[d_int["is_closed"]]

    w_w0, p_w0 = _sign_gt(d_int["w0_diff_bip"].to_numpy(), d_m0["w0_diff_bip"].to_numpy())
    _, p_ret = _wilcox_gt(d_int["edge_retention"].to_numpy(), d_m0["edge_retention"].to_numpy())
    _, p_rho = _wilcox_gt(d_int["rho_S"].to_numpy(), d_m0["rho_S"].to_numpy())
    p_fish = float(fisher_exact([[ctot, 24 - ctot], [cov, 24 - cov]], alternative="greater").pvalue)
    w_rk, p_rk = _wilcox_gt(d_over["rms_kappa"].to_numpy(), d_int["rms_kappa"].to_numpy())
    w_ow, _ = _wilcox_gt(d_over["w0_diff_bip"].to_numpy(), d_int["w0_diff_bip"].to_numpy())
    w_sw, p_sw = _sign_gt(d_shuf["w0_diff_bip"].to_numpy(), d_m0["w0_diff_bip"].to_numpy())
    _, p_b0 = _wilcox_gt(d_int["rho_S"].to_numpy(), d_b0["rho_S"].to_numpy())

    indep_gates = {
        "H100g_simultaneous_closure_and_memory": {
            "s1_closure_yield": bool(c48 >= 5 and c64 >= 4 and ctot >= 10),
            "s2_closed_w0_memory": bool(
                len(cl48) > 0 and len(cl64) > 0
                and float(cl48["w0_diff_bip"].mean()) >= 0.025
                and float(cl64["w0_diff_bip"].mean()) >= 0.025
                and bool((cl_all["w0_bip_p"] < 1e-3).all())
                and w_w0 >= 22 and p_w0 < 1e-4
            ),
            "s3_closed_ret_and_rho": bool(
                len(cl48) > 0 and len(cl64) > 0
                and float(cl48["edge_retention"].mean()) >= 0.27
                and float(cl64["edge_retention"].mean()) >= 0.20
                and float(cl48["rho_S"].mean()) >= 0.08
                and float(cl64["rho_S"].mean()) >= 0.08
                and p_ret < 1e-3 and p_rho < 1e-3
            ),
        },
        "H100h_lean4_overpinning_ceiling": {
            "s1_overpin_kills_closure": bool(ctot > cov and p_fish < 0.01 and cov <= 3),
            "s2_overpin_raises_curvature_while_pinning_w0": bool(w_rk >= 20 and p_rk < 1e-3 and w_ow >= 20),
        },
        "H100i_equilibrium_anchoring_vs_plaquette_prewiring": {
            "s1_shuf_equilibrium_anchoring": bool(csh >= 6 and w_sw >= 22 and p_sw < 1e-4),
            "s2_plaq_beats_ablate_rho": bool(p_b0 < 0.05),
        },
    }
    for gname, checks in indep_gates.items():
        assert summary["gates"][gname]["checks"] == checks, f"Gate mismatch on {gname}!"
        assert summary["gates"][gname]["passed"] == all(checks.values())
        print(f"  Gate {gname}: {'PASS' if all(checks.values()) else 'FAIL'} ({sum(checks.values())}/{len(checks)})", flush=True)

    # 2/2 bit-exact fresh subprocess replays (zero import of run_exp066d)
    replay_targets = [("mem_int", 48, 0), ("shuf_mem_int", 64, 0)]
    for arm_t, n_t, s_t in replay_targets:
        proc = subprocess.run(
            [sys.executable, str(RUNNER_PATH), "--single-run-json", "--arm", arm_t, "--n", str(n_t), "--seed", str(s_t)],
            capture_output=True, text=True, check=True,
        )
        rep = json.loads(proc.stdout.strip().splitlines()[-1])
        h = rep["hashes"]
        assert h["W0"] == _sha256_arr(npz[f"W0_N{n_t}_s{s_t}"].astype(np.float64))
        assert h["A"] == _sha256_arr(npz[f"A_{arm_t}_N{n_t}_s{s_t}"].astype(np.int8))
        assert h["S"] == _sha256_arr(npz[f"S_{arm_t}_N{n_t}_s{s_t}"].astype(np.int8))
        row_arch = df[(df["arm"] == arm_t) & (df["n"] == n_t) & (df["seed"] == s_t)].iloc[0]
        assert abs(float(rep["row"]["H_final"]) - float(row_arch["H_final"])) < 1e-12
        assert int(rep["row"]["steps_done"]) == int(row_arch["steps_done"])
    print("2/2 bit-exact fresh subprocess trajectory replays (mem_int N=48 s=0, shuf_mem_int N=64 s=0) PASSED!", flush=True)


if __name__ == "__main__":
    main()
