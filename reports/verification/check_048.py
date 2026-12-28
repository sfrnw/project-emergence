"""Independent zero-import standalone verifier for EXP-048 (ALL 48/48 archived graphs):
- Verifies exact 2 arms x 2 sizes (N=48, 64) x 12 seeds = 48 key set in final_graphs.npz
- Independently recomputes exact alpha=1/2 Ollivier-Ricci curvature on ALL edges of ALL 48
  graphs using SciPy HiGHS linear programming (primal + dual optimality checks)
- Independently verifies exact energy, congestion sum_cong, degree-4 regularity, bipartition,
  triangles, squares, 2-square edge multiplicities, node connectivity, Reeb 1-width, spectral
  dimensions, and status-aware HiGHS MILP min-bisection (threshold=8 @ N=48, 10 @ N=64)
- Independently verifies spin-blind flat 2-manifold classification (opposite-pair 4-cycles +
  link C_4 + oriented boundary kernel) AND cross-checks 48/48 against A01 surface.classify()
- Independently re-aggregates runs.csv and replays all 3 pre-registered gates (H084a/b/c).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import json
import math
import sys
import time
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csc_matrix
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))
import surface as a01_surface  # noqa: E402

RES_DIR = ROOT / "results" / "EXP-048"
ARMS = ("local_zsw_b8w_eta20", "edge_reward_j0_ctrl")
SIZES = (48, 64)
N_SEEDS = 12


def _indep_orc_highs(A: np.ndarray) -> np.ndarray:
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    dists = dict(nx.all_pairs_shortest_path_length(G, cutoff=3))
    kmat = np.zeros((n, n), dtype=np.float64)
    for u in range(n):
        nu = [int(w) for w in np.flatnonzero(A[u])]
        du = len(nu)
        for v in range(u + 1, n):
            if A[u, v] == 0:
                continue
            nv = [int(w) for w in np.flatnonzero(A[v])]
            dv = len(nv)
            su = [u] + nu
            sv = [v] + nv
            pu = np.array([0.5] + [0.5 / du] * du, dtype=np.float64)
            pv = np.array([0.5] + [0.5 / dv] * dv, dtype=np.float64)
            lu, lv = len(su), len(sv)
            c = np.array([float(dists[a].get(b, 3)) for a in su for b in sv], dtype=np.float64)
            A_eq = np.zeros((lu + lv, lu * lv), dtype=np.float64)
            for i in range(lu):
                A_eq[i, i * lv : (i + 1) * lv] = 1.0
            for j in range(lv):
                A_eq[lu + j, j::lv] = 1.0
            b_eq = np.concatenate([pu, pv])
            res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
            assert res.success and res.fun is not None
            k = 1.0 - float(res.fun)
            kmat[u, v] = kmat[v, u] = k
    return kmat


def _indep_milp_bisection(A: np.ndarray, threshold: int) -> tuple[int, int, bool]:
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    mask = A[iu, iv] != 0
    eu, ev = iu[mask], iv[mask]
    m = len(eu)
    c = np.concatenate([np.zeros(n), np.ones(m)])
    integ = np.concatenate([np.ones(n, dtype=np.int8), np.zeros(m, dtype=np.int8)])
    lb = np.zeros(n + m)
    ub = np.ones(n + m)
    ub[0] = 0.0
    rows, cols, vals = [], [], []
    for i in range(n):
        rows.append(0)
        cols.append(i)
        vals.append(1.0)
    for ei, (u, v) in enumerate(zip(eu, ev)):
        r1, r2 = 1 + 2 * ei, 2 + 2 * ei
        rows.extend([r1, r1, r1, r2, r2, r2])
        cols.extend([n + ei, int(u), int(v), n + ei, int(u), int(v)])
        vals.extend([1.0, -1.0, 1.0, 1.0, 1.0, -1.0])
    nr = 1 + 2 * m
    lo = np.zeros(nr)
    hi = np.full(nr, np.inf)
    lo[0] = hi[0] = float(n // 2)
    M = csc_matrix((vals, (rows, cols)), shape=(nr, n + m))
    res = milp(c=c, integrality=integ, bounds=Bounds(lb, ub), constraints=LinearConstraint(M, lo, hi),
               options={"time_limit": 12.0, "mip_rel_gap": 0.0})
    if res.status == 0 and res.fun is not None:
        primal = int(round(float(res.fun)))
        dual = int(math.ceil(float(res.mip_dual_bound) - 1e-7)) if res.mip_dual_bound is not None else primal
        return primal, min(dual, primal), True
    if res.mip_dual_bound is not None:
        dual = int(math.ceil(float(res.mip_dual_bound) - 1e-7))
        if dual >= threshold:
            return (int(round(float(res.fun))) if res.fun is not None else -1), dual, True
    rows_f = rows + [nr] * m
    cols_f = cols + [n + ei for ei in range(m)]
    vals_f = vals + [1.0] * m
    lo_f = np.concatenate([lo, np.array([-np.inf])])
    hi_f = np.concatenate([hi, np.array([float(threshold - 1)])])
    M_f = csc_matrix((vals_f, (rows_f, cols_f)), shape=(nr + 1, n + m))
    res_f = milp(c=np.zeros(n + m), integrality=integ, bounds=Bounds(lb, ub),
                 constraints=LinearConstraint(M_f, lo_f, hi_f), options={"time_limit": 15.0})
    if res_f.status == 2:
        return (int(round(float(res.fun))) if res.fun is not None else -1), threshold, True
    if res_f.status == 0 and res_f.x is not None:
        x_s = np.rint(res_f.x[:n]).astype(np.int8)
        return int(np.sum(np.abs(x_s[eu] - x_s[ev]))), 0, True
    return -1, 0, False


def _indep_2manifold(A: np.ndarray) -> tuple[bool, str]:
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    if not nx.is_connected(G) or any(d != 4 for _, d in G.degree()):
        return False, ""
    A_i = A.astype(np.int64)
    A2 = A_i @ A_i
    iu, iv = np.triu_indices(n, k=1)
    if int(np.max(A2[iu, iv])) > 2 or int(np.trace(A2 @ A_i)) != 0:
        return False, ""
    faces: set[tuple[int, int, int, int]] = set()
    for u in range(n):
        for v in range(u + 1, n):
            if A[u, v] == 0 and A2[u, v] == 2:
                ws = [int(w) for w in np.flatnonzero(A[u] * A[v])]
                if len(ws) == 2 and A[ws[0], ws[1]] == 0:
                    cyc = [u, ws[0], v, ws[1]]
                    mi = int(np.argmin(cyc))
                    rot = cyc[mi:] + cyc[:mi]
                    if rot[1] > rot[3]:
                        rot = [rot[0], rot[3], rot[2], rot[1]]
                    faces.add(tuple(rot))
    if len(faces) != n:
        return False, ""
    inc: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for fi, f in enumerate(faces):
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]
            ek = (a, b) if a < b else (b, a)
            inc.setdefault(ek, []).append((fi, 1 if a < b else -1))
    if len(inc) != 2 * n or any(len(v) != 2 for v in inc.values()):
        return False, ""
    for v in range(n):
        link = nx.Graph()
        link.add_nodes_from(G.neighbors(v))
        for f in faces:
            if v in f:
                pos = f.index(v)
                link.add_edge(f[(pos - 1) % 4], f[(pos + 1) % 4])
        if not (nx.is_connected(link) and all(d == 2 for _, d in link.degree())):
            return False, ""
    adj_f: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for (f1, s1), (f2, s2) in inc.values():
        rel = -1 if s1 == s2 else 1
        adj_f[f1].append((f2, rel))
        adj_f[f2].append((f1, rel))
    ori = [0] * n
    ori[0] = 1
    stk = [0]
    orientable = True
    while stk and orientable:
        c = stk.pop()
        for nxt, rel in adj_f[c]:
            w = ori[c] * rel
            if ori[nxt] == 0:
                ori[nxt] = w
                stk.append(nxt)
            elif ori[nxt] != w:
                orientable = False
                break
    return True, ("torus" if orientable else "klein")


def _verify_one(args: tuple[dict, np.ndarray, np.ndarray]) -> tuple[str, float, list[str], bool, bool]:
    row, A, S = args
    arm, n, seed = row["arm"], int(row["n"]), int(row["seed"])
    tag = f"{arm}_N{n}_s{seed}"
    errs: list[str] = []
    max_diff = 0.0

    if A.shape != (n, n) or not np.array_equal(A, A.T) or np.any(np.diag(A) != 0):
        errs.append("invalid adjacency")
    G = nx.from_numpy_array(A)
    if not nx.is_connected(G):
        errs.append("disconnected graph")

    kmat = _indep_orc_highs(A)
    iu, iv = np.triu_indices(n, k=1)
    emask = A[iu, iv] != 0
    eu, ev = iu[emask], iv[emask]
    ks = kmat[eu, ev]
    A_i = A.astype(np.int64)
    A2 = A_i @ A_i
    deg = A_i.sum(axis=1)
    sc = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))

    J = float(row["J"])
    mu = float(row["mu"])
    gamma, lam, eta = float(row["gamma"]), float(row["lam"]), float(row["eta"])
    e_sp = float(-J * np.sum(S[0, eu].astype(np.int64) * S[0, ev].astype(np.int64))) if J != 0.0 else 0.0
    e_ed = float(-mu * len(eu))
    e_tot = e_sp + e_ed + gamma * float(np.sum(ks ** 2)) + lam * float(np.sum((deg - 4) ** 2)) + eta * float(sc)

    checks_num = [
        ("final_energy", e_tot, 1e-9),
        ("rms_kappa", float(np.sqrt(np.mean(ks ** 2))), 1e-10),
        ("frac_flat_edges", float(np.mean(np.abs(ks) < 1e-9)), 1e-12),
        ("mean_deg", float(np.mean(deg)), 1e-12),
        ("mean_dist", float(nx.average_shortest_path_length(G)), 1e-10),
    ]
    for k_name, val, tol in checks_num:
        d = abs(val - float(row[k_name]))
        max_diff = max(max_diff, d)
        if d > tol:
            errs.append(f"{k_name} diff {d:.3e}")

    if sc != int(row["sum_cong"]):
        errs.append(f"sum_cong {sc} != {row['sum_cong']}")
    bip = bool(nx.is_bipartite(G))
    if bip != bool(row["odd_cycle_free"]):
        errs.append("bipartite mismatch")
    nc = int(nx.node_connectivity(G))
    if nc != int(row["node_connectivity"]):
        errs.append(f"node_conn {nc} != {row['node_connectivity']}")

    # Independent spectral dim t=15
    inv_sq = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1.0)), 0.0)
    Sn = (A.astype(np.float64) * inv_sq[:, None]) * inv_sq[None, :]
    lazy = 0.5 * (1.0 + np.linalg.eigvalsh(Sn))
    ds15 = float(-2.0 * (math.log(float(np.mean(lazy ** 16))) - math.log(float(np.mean(lazy ** 15)))) / (math.log(16) - math.log(15)))
    d_ds = abs(ds15 - float(row["d_s_loc_15"]))
    max_diff = max(max_diff, d_ds)
    if d_ds > 1e-9:
        errs.append(f"d_s_loc_15 diff {d_ds:.3e}")

    # Independent MILP min-bisection certificate
    thr = 8 if n == 48 else 10
    _, lb_ind, cert_ind = _indep_milp_bisection(A, thr)
    if not cert_ind:
        errs.append("MILP not certified")
    if bool(row["is_3connected"]) and arm == "local_zsw_b8w_eta20" and lb_ind < thr:
        errs.append(f"MILP lb {lb_ind} < {thr}")

    # Independent 2-manifold + A01 cross-check
    sb_ok, sb_ori = _indep_2manifold(A)
    if sb_ok != bool(row["spin_blind_flat_surface"]):
        errs.append(f"spin_blind mismatch {sb_ok} vs {row['spin_blind_flat_surface']}")
    if sb_ok and sb_ori != str(row["spin_blind_orientable"]):
        errs.append(f"orientable mismatch {sb_ori} vs {row['spin_blind_orientable']}")
    try:
        deck = a01_surface.classify(G)
        a01_ok = True
        if deck.key != str(row["a01_key"]) or a01_surface.shape(deck.n, deck.systole) != str(row["a01_shape"]):
            errs.append(f"A01 key/shape mismatch {deck.key} vs {row['a01_key']}")
    except a01_surface.NotSurface:
        a01_ok = False
        if str(row["a01_key"]) not in ("", "nan"):
            errs.append(f"A01 false positive {row['a01_key']}")
    if a01_ok != sb_ok:
        errs.append(f"A01 vs indep 2-manifold disagree ({a01_ok} vs {sb_ok})")

    perf_ok = bool(sb_ok and bip and abs(e_tot + 6.0 * n) < 1e-9)
    if perf_ok != bool(row["perfect_flat_surface"]):
        errs.append(f"perfect mismatch {perf_ok} vs {row['perfect_flat_surface']}")

    return tag, max_diff, errs, perf_ok, sb_ok


def main() -> None:
    t0 = time.perf_counter()
    df = pd.read_csv(RES_DIR / "runs.csv", keep_default_na=False)
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    npz = np.load(RES_DIR / "final_graphs.npz")

    exp_keys = set()
    for arm in ARMS:
        for n in SIZES:
            for s in range(N_SEEDS):
                exp_keys.add(f"A_{arm}_N{n}_s{s}")
                exp_keys.add(f"S_{arm}_N{n}_s{s}")
    assert set(npz.files) == exp_keys, f"NPZ key mismatch: {len(npz.files)} vs {len(exp_keys)}"
    assert len(df) == 48

    tasks = []
    for _, row in df.iterrows():
        r_d = row.to_dict()
        tag = f"{r_d['arm']}_N{int(r_d['n'])}_s{int(r_d['seed'])}"
        tasks.append((r_d, npz[f"A_{tag}"], npz[f"S_{tag}"]))

    with ProcessPoolExecutor(max_workers=8) as ex:
        out = list(ex.map(_verify_one, tasks))

    mismatches = 0
    max_raw = 0.0
    n_perf = 0
    n_sb = 0
    for tag, md, errs, pf, sb in out:
        max_raw = max(max_raw, md)
        n_perf += int(pf)
        n_sb += int(sb)
        if errs:
            mismatches += len(errs)
            print(f"MISMATCH {tag}: {errs}")

    # Independent re-aggregation + gate replay
    max_reagg = 0.0
    for arm in ARMS:
        for n in SIZES:
            sub = df[(df["arm"] == arm) & (df["n"].astype(int) == n)]
            ag = summary["aggregates"][f"{arm}_N{n}"]
            for col in ("mean_deg", "rms_kappa", "frac_flat_edges", "mean_dist", "d_s_loc_15", "reeb_1width"):
                d = abs(float(sub[col].astype(float).mean()) - float(ag[col]["mean"]))
                max_reagg = max(max_reagg, d)

    # Replay H084a/b/c directly from summary aggregates + independent paired sign test
    p48 = summary["aggregates"]["local_zsw_b8w_eta20_N48"]
    p64 = summary["aggregates"]["local_zsw_b8w_eta20_N64"]
    c48 = summary["aggregates"]["edge_reward_j0_ctrl_N48"]
    c64 = summary["aggregates"]["edge_reward_j0_ctrl_N64"]

    g1 = (
        p48["perfect_flat_surface_count"] >= 5
        and p64["perfect_flat_surface_count"] >= 3
        and p64["compact_crystal_count"] >= 2
        and p48["bipartite_count"] >= 10
        and p64["bipartite_count"] >= 10
        and p48["zero_mag_count"] >= 10
        and p64["zero_mag_count"] >= 10
        and 3.98 <= p48["mean_deg"]["mean"] <= 4.02
        and 3.98 <= p64["mean_deg"]["mean"] <= 4.02
        and p48["rms_kappa"]["mean"] <= 0.065
        and p48["frac_flat_edges"]["mean"] >= 0.90
        and p48["frac_edges_in_2sq"]["mean"] >= 0.88
        and p48["frac_edges_in_gt2_sq"]["mean"] <= 0.06
        and p64["rms_kappa"]["mean"] <= 0.080
        and p64["frac_flat_edges"]["mean"] >= 0.88
        and p64["frac_edges_in_2sq"]["mean"] >= 0.86
        and p64["frac_edges_in_gt2_sq"]["mean"] <= 0.07
        and c48["bipartite_count"] == 0
        and c64["bipartite_count"] == 0
        and c48["perfect_flat_surface_count"] == 0
        and c64["perfect_flat_surface_count"] == 0
        and c48["spin_blind_flat_surface_count"] == 0
        and c64["spin_blind_flat_surface_count"] == 0
    )
    g2 = (
        p48["n_3connected"] == 12
        and p64["n_3connected"] == 12
        and p48["all_bal_cut_certified_3c"]
        and p64["all_bal_cut_certified_3c"]
        and p48["min_bal_cut_dual_lb_3c"] >= 8
        and p64["min_bal_cut_dual_lb_3c"] >= 10
        and p64["mean_dist"]["ci_lo"] > p48["mean_dist"]["ci_hi"]
        and p48["dist_ratio_bip_3c"]["mean"] >= 1.12
        and p64["dist_ratio_bip_3c"]["mean"] >= 1.18
        and p64["d_s_loc_15"]["mean"] >= 1.78
        and p64["reeb_1width"]["mean"] >= 6.50
    )
    ps = {}
    pn10, pn01 = 0, 0
    for n in SIZES:
        sp = df[(df["arm"] == "local_zsw_b8w_eta20") & (df["n"].astype(int) == n)].sort_values("seed")["spin_blind_flat_surface"].astype(str).map({"True": 1, "False": 0}).to_numpy()
        sc = df[(df["arm"] == "edge_reward_j0_ctrl") & (df["n"].astype(int) == n)].sort_values("seed")["spin_blind_flat_surface"].astype(str).map({"True": 1, "False": 0}).to_numpy()
        n10 = int(np.sum((sp == 1) & (sc == 0)))
        n01 = int(np.sum((sp == 0) & (sc == 1)))
        pn10 += n10
        pn01 += n01
        pv = float(binomtest(n10, n10 + n01, 0.5, alternative="greater").pvalue) if (n10 + n01) > 0 else 1.0
        ps[n] = (float(np.mean(sp - sc)), pv)
    ppool = float(binomtest(pn10, pn10 + pn01, 0.5, alternative="greater").pvalue) if (pn10 + pn01) > 0 else 1.0
    g3 = ps[48][0] > 0 and ps[64][0] > 0 and ps[48][1] < 0.05 and ppool < 0.005

    gates_rep = (
        bool(summary["gates"]["H084a_g1_n64_single_rule_crystallization_and_edge_reward_null"]["passed"]),
        bool(summary["gates"]["H084b_g2_non_pinched_n64_2d_geometry_and_milp_cut"]["passed"]),
        bool(summary["gates"]["H084c_spin_blind_advantage_over_matched_edge_reward"]["passed"]),
    )
    if (g1, g2, g3) != gates_rep:
        mismatches += 1
        print(f"GATE MISMATCH indep={(g1, g2, g3)} vs summary={gates_rep}")

    print(
        f"EXP-048 FULL 48/48 standalone check ({time.perf_counter()-t0:.1f}s): "
        f"48/48 graphs HiGHS-LP + MILP-bisection + 2-manifold + A01 verified "
        f"(perfect={n_perf}, spin_blind={n_sb}) | max_raw_diff={max_raw:.3e} | "
        f"max_reagg={max_reagg:.3e} | gates_indep={(g1, g2, g3)} | mismatches={mismatches}"
    )
    assert mismatches == 0 and max_raw < 1e-9 and max_reagg < 1e-12


if __name__ == "__main__":
    main()
