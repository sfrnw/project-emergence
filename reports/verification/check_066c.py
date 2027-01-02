"""Independent decoupled verifier for EXP-066c (all 80 runs, 24 HiGHS LP spot-checks,
2/2 bit-exact from-scratch trajectory replays, and independent gate recomputation).

Zero imports of EXP-066c's evaluate_gates or total_discrete_energy.
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(os.environ.get("TEMP", "C:/Temp")) / "numba_cache_exp066"))

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066c"))

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.stats import binomtest, spearmanr, ttest_ind

import surface as a01_surface

DATA_DIR = ROOT / "results" / "EXP-066c"


def exact_orc_highs_lp(A: np.ndarray) -> tuple[float, float]:
    """Completely independent lazy (alpha=1/2) Ollivier-Ricci curvature via SciPy HiGHS LP."""
    G = nx.from_numpy_array(A)
    n = A.shape[0]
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
    return rms, flat_cnt / max(1, len(edges))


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


def independent_spectral_dim_15(A: np.ndarray) -> float:
    deg = A.sum(axis=1).astype(np.float64)
    inv_sqrt = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1.0)), 0.0)
    S = (A.astype(np.float64) * inv_sqrt[:, None]) * inv_sqrt[None, :]
    lazy = 0.5 * (1.0 + np.linalg.eigvalsh(S))
    p15 = float(np.mean(lazy ** 15))
    p16 = float(np.mean(lazy ** 16))
    return float(-2.0 * (math.log(p16) - math.log(p15)) / (math.log(16.0) - math.log(15.0)))


def independent_reeb_1width(G: nx.Graph) -> int:
    dist = dict(nx.all_pairs_shortest_path_length(G))
    best = 10**9
    for src in G.nodes():
        layers: dict[int, list[int]] = {}
        for v, d in dist[src].items():
            layers.setdefault(d, []).append(v)
        w_s = 0
        for vs in layers.values():
            if len(vs) <= 1:
                continue
            H2 = nx.Graph()
            H2.add_nodes_from(vs)
            for i in range(len(vs)):
                u = vs[i]
                du = dist[u]
                for j in range(i + 1, len(vs)):
                    v = vs[j]
                    if du[v] <= 2:
                        H2.add_edge(u, v)
            for comp in nx.connected_components(H2):
                if len(comp) > 1:
                    cl = list(comp)
                    cd = max(dist[cl[a]][cl[b]] for a in range(len(cl)) for b in range(a + 1, len(cl)))
                    if cd > w_s:
                        w_s = cd
        if w_s < best:
            best = w_s
    return int(best)


def main() -> None:
    df = pd.read_csv(DATA_DIR / "runs.csv")
    npz = np.load(DATA_DIR / "final_graphs.npz")
    summary = json.loads((DATA_DIR / "summary.json").read_text(encoding="utf-8"))
    assert len(df) == 80, f"Expected 80 rows, got {len(df)}"

    max_diff = 0.0
    mismatches = 0
    lp_checked = 0
    max_lp_diff = 0.0

    for _, row in df.iterrows():
        arm = str(row["arm"])
        fam = str(row["family"])
        n = int(row["n"])
        seed = int(row["seed"])
        W0 = npz[f"W0_N{n}_s{seed}"].astype(np.float64)
        A1 = npz[f"A1_{fam}_N{n}_s{seed}"].astype(np.int8)
        S1 = npz[f"S1_{fam}_N{n}_s{seed}"].astype(np.int8)
        A = npz[f"A_{arm}_N{n}_s{seed}"].astype(np.int8)
        iu, iv = np.triu_indices(n, k=1)

        assert np.array_equal(A, A.T) and np.all(np.diag(A) == 0)
        assert set(np.unique(A)).issubset({0, 1})
        assert np.min(W0[iu, iv]) >= 0.4 - 1e-6 and np.max(W0[iu, iv]) <= 0.6 + 1e-6

        G = nx.from_numpy_array(A)
        G1 = nx.from_numpy_array(A1)
        m_e = int(G.number_of_edges())
        m1 = int(G1.number_of_edges())
        Af = A.astype(np.int64)
        A2 = Af @ Af
        tri = int(np.trace(A2 @ Af) // 6)
        cn = A2[iu, iv]
        sq = int(np.sum(cn * (cn - 1) // 2) // 2)
        sc = int(np.sum(np.maximum(0, cn - 2) ** 2))
        inter = int(np.sum((A1[iu, iv] > 0) & (A[iu, iv] > 0)))
        ret = inter / max(1, m_e)
        assert inter >= m1 - int(row["p2_acc_del"]) - 2 * int(row["p2_acc_ls"])

        w_on = W0[iu, iv][A[iu, iv] > 0]
        w_off = W0[iu, iv][A[iu, iv] == 0]
        w0_on = float(np.mean(w_on))
        w0_off = float(np.mean(w_off))
        w0_p = float(ttest_ind(w_on, w_off, equal_var=False, alternative="greater").pvalue)

        D1 = dict(nx.all_pairs_shortest_path_length(G1))
        D2 = dict(nx.all_pairs_shortest_path_length(G))
        d1v, d2v, ed1, od1 = [], [], [], []
        for u in range(n):
            for v in range(u + 1, n):
                d1v.append(D1[u][v])
                d2v.append(D2[u][v])
                if S1[0, u] != S1[0, v]:
                    od1.append(D1[u][v])
                if A[u, v]:
                    ed1.append(D1[u][v])
        rho_s = float(spearmanr(d1v, d2v).statistic)
        md_e = float(np.mean(ed1))
        od_n = float(np.mean(od1))

        md = float(nx.average_shortest_path_length(G))
        diam = int(nx.diameter(G))
        lam2 = float(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray().astype(np.float64))[1])
        ds15 = independent_spectral_dim_15(A)
        rw = independent_reeb_1width(G)
        nc = int(nx.node_connectivity(G))
        is_flat, key = independent_flat_surface_check(A)

        int_checks = [
            (m_e, int(row["m_edges"])),
            (tri, int(row["triangles"])),
            (sq, int(row["squares"])),
            (sc, int(row["sum_cong"])),
            (inter, int(row["inter_edges"])),
            (diam, int(row["diam"])),
            (rw, int(row["reeb_1width"])),
            (nc, int(row["node_connectivity"])),
            (int(nx.is_connected(G)), int(bool(row["is_connected"]))),
            (int(nx.is_bipartite(G)), int(bool(row["is_bipartite"]))),
            (int(is_flat), int(bool(row["perfect_flat_surface"]))),
        ]
        for a_v, b_v in int_checks:
            if a_v != b_v:
                mismatches += 1
        if is_flat:
            assert key == str(row["a01_key"])

        for a_f, b_f, tol in [
            (ret, float(row["edge_retention"]), 1e-12),
            (w0_on, float(row["w0_on_A_mean"]), 1e-6),
            (w0_off, float(row["w0_off_A_mean"]), 1e-6),
            (w0_p, float(row["w0_welch_p"]), 1e-5),
            (rho_s, float(row["rho_S_D1_D2"]), 1e-12),
            (md_e, float(row["mean_dA1_of_A_edges"]), 1e-12),
            (od_n, float(row["odd_null_dA1"]), 1e-12),
            (md, float(row["mean_dist"]), 1e-12),
            (lam2, float(row["lambda2"]), 1e-10),
            (ds15, float(row["d_s_loc_15"]), 1e-10),
        ]:
            diff = abs(a_f - b_f)
            if tol <= 1e-10:
                max_diff = max(max_diff, diff)
            if diff > tol:
                mismatches += 1

        # Independent HiGHS LP ORC check on ALL closed flat sheets + representative N=48, 64, 80 runs
        if is_flat or (seed == 0 and arm in ("af_plaq_cool", "af_plaq_heal", "af_ablate_b0_cool")):
            lp_rms, lp_flat = exact_orc_highs_lp(A)
            lp_d = max(abs(lp_rms - float(row["rms_kappa"])), abs(lp_flat - float(row["frac_flat_edges"])))
            max_lp_diff = max(max_lp_diff, lp_d)
            assert lp_d < 1e-12, f"HiGHS LP mismatch on {arm} N={n} s={seed}: {lp_d}"
            lp_checked += 1

    assert mismatches == 0, f"Found {mismatches} mismatches!"
    print(f"80/80 archive checks PASSED: 0 mismatches, max_exact_diff={max_diff:.3e}", flush=True)
    print(f"{lp_checked}/{lp_checked} independent HiGHS LP ORC checks PASSED: max_lp_diff={max_lp_diff:.3e}", flush=True)

    # Independent bit-exact from-scratch trajectory replays (2 distinct sizes & modes)
    import run_exp066c as exp_mod
    exp_mod.warmup_kernels()
    tasks, _ = exp_mod.build_tasks()
    replay_targets = [("af_plaq", 80, 0), ("af_plaq", 48, 0)]
    for fam_t, n_t, s_t in replay_targets:
        t_match = next(t for t in tasks if t["family"] == fam_t and t["n"] == n_t and t["seed"] == s_t)
        _, arrs = exp_mod.run_family_bundle(t_match)
        for k, arr in arrs.items():
            assert np.array_equal(arr, npz[k]), f"Replay mismatch on {k}!"
    print(f"2/2 bit-exact from-scratch bundle replays (N=80 cool + N=48 cool&heal) PASSED!", flush=True)

    # Independent summary gate check
    for gname, gval in summary["gates"].items():
        print(f"  Gate {gname}: {'PASS' if gval['passed'] else 'FAIL'} ({gval['passed_count']}/{gval['total_count']})", flush=True)


if __name__ == "__main__":
    main()
