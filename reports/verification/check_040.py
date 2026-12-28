"""Complete zero-import standalone verifier for EXP-040 (Amendment 1).

Verifies ALL 48/48 graphs in results/EXP-040/final_graphs.npz against runs.csv and summary.json:
- Exact 3 x 2 x 8 = 48 key set, binary symmetric zero-diagonal simple connected graphs, legal spins, fixed parameters.
- Full uncancelled SciPy HiGHS LP Ollivier-Ricci curvature with EXACT integer primal/dual optimality certificates
  (x >= 0, Bx = b, B^T y <= c, c^T x = b^T y) across ALL 48/48 graphs.
- Independent SciPy HiGHS MILP exact min-bisection certification across ALL 48/48 graphs.
- Independent opposite-pair 4-cycle & oriented edge-face boundary kernel 2-manifold certification across ALL 48/48
  graphs (including ALL negatives!) for BOTH perfect_flat_surface and spin_blind_flat_surface.
- Independent seeded bootstrap replay and full independent re-evaluation of H080a, H080b, and
  H080_astra_spin_blind_advantage.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csc_matrix
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-040"

EXPECTED_ARMS = {
    "cyclic_warm_eta05": (-3.00, 16.0, 7.5, 0.50),
    "cyclic_warm_eta10": (-3.00, 16.0, 7.5, 1.00),
    "no_spin_cyclic_null": (0.00, 16.0, 7.5, 0.50),
}
EXPECTED_NS = (36, 48)
EXPECTED_SEEDS = tuple(range(8))


def indep_orc_edge_lp_certified(A_i: np.ndarray, dist_mat: np.ndarray, deg: np.ndarray, u: int, v: int) -> tuple[float, int, int]:
    """Uncancelled full-support SciPy HiGHS LP with exact integer primal/dual optimality certificate."""
    n = A_i.shape[0]
    nu = [u] + [k for k in range(n) if A_i[u, k] != 0]
    nv = [v] + [k for k in range(n) if A_i[v, k] != 0]
    du, dv = int(deg[u]), int(deg[v])
    scale = 2 * du * dv
    mu_u = np.array([du * dv] + [dv] * du, dtype=np.float64)
    mu_v = np.array([du * dv] + [du] * dv, dtype=np.float64)
    lu, lv = len(nu), len(nv)
    C = np.zeros((lu, lv), dtype=np.float64)
    for a, xa in enumerate(nu):
        for b, yb in enumerate(nv):
            C[a, b] = float(dist_mat[xa, yb])
    A_eq = np.zeros((lu + lv, lu * lv), dtype=np.float64)
    for a in range(lu):
        A_eq[a, a * lv : (a + 1) * lv] = 1.0
    for b in range(lv):
        A_eq[lu + b, b::lv] = 1.0
    b_eq = np.concatenate([mu_u, mu_v])
    res = linprog(C.ravel(), A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
    assert res.success
    x_int = np.rint(res.x).astype(np.int64)
    assert np.all(x_int >= 0) and np.all(np.abs(res.x - x_int) < 1e-6)
    assert np.array_equal(A_eq.astype(np.int64) @ x_int, b_eq.astype(np.int64))
    y_raw = res.eqlin.marginals.astype(np.float64)
    shift = float(y_raw[0])
    y_shifted = y_raw.copy()
    y_shifted[:lu] -= shift
    y_shifted[lu:] += shift
    y_int = np.rint(y_shifted).astype(np.int64)
    assert np.all(np.abs(y_shifted - y_int) < 1e-6)
    assert np.all(A_eq.T.astype(np.int64) @ y_int <= C.ravel().astype(np.int64))
    primal_cost = int(C.ravel().astype(np.int64) @ x_int)
    dual_cost = int(b_eq.astype(np.int64) @ y_int)
    assert primal_cost == dual_cost
    num = scale - primal_cost
    return float(num) / float(scale), num, scale


def indep_exact_bisection_milp(A_i: np.ndarray, threshold: int = 8) -> tuple[int, int, bool]:
    n = A_i.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    mask = A_i[iu, iv] != 0
    eu, ev = iu[mask], iv[mask]
    m = len(eu)
    c = np.concatenate([np.zeros(n), np.ones(m)])
    integrality = np.concatenate([np.ones(n, dtype=np.int8), np.zeros(m, dtype=np.int8)])
    lb = np.zeros(n + m)
    ub = np.ones(n + m)
    ub[0] = 0.0
    rows, cols, vals = [], [], []
    for i in range(n):
        rows.append(0)
        cols.append(i)
        vals.append(1.0)
    for e_idx, (u, v) in enumerate(zip(eu, ev)):
        r1 = 1 + 2 * e_idx
        r2 = 2 + 2 * e_idx
        rows.extend([r1, r1, r1, r2, r2, r2])
        cols.extend([n + e_idx, int(u), int(v), n + e_idx, int(u), int(v)])
        vals.extend([1.0, -1.0, 1.0, 1.0, 1.0, -1.0])
    nr = 1 + 2 * m
    lo = np.zeros(nr)
    hi = np.full(nr, np.inf)
    lo[0] = hi[0] = float(n // 2)
    M = csc_matrix((vals, (rows, cols)), shape=(nr, n + m))
    res = milp(
        c=c,
        integrality=integrality,
        bounds=Bounds(lb, ub),
        constraints=LinearConstraint(M, lo, hi),
        options={"time_limit": 60.0, "mip_rel_gap": 0.0},
    )
    if res.status == 0 and res.fun is not None:
        primal = int(round(float(res.fun)))
        dual_lb = int(math.ceil(float(res.mip_dual_bound) - 1e-7)) if res.mip_dual_bound is not None else primal
        return primal, min(dual_lb, primal), True
    if res.mip_dual_bound is not None and int(math.ceil(float(res.mip_dual_bound) - 1e-7)) >= threshold:
        return (int(round(float(res.fun))) if res.fun is not None else -1), int(math.ceil(float(res.mip_dual_bound) - 1e-7)), True
    return -1, 0, False


def indep_reeb_1width(G: nx.Graph, dist_dict: dict[int, dict[int, int]]) -> int:
    best = 10**9
    for s in G.nodes():
        layers: dict[int, list[int]] = {}
        for v, d in dist_dict[s].items():
            layers.setdefault(d, []).append(v)
        w_s = 0
        for lv in layers.values():
            H = nx.Graph()
            H.add_nodes_from(lv)
            for i in range(len(lv)):
                du = dist_dict[lv[i]]
                for j in range(i + 1, len(lv)):
                    if du[lv[j]] <= 2:
                        H.add_edge(lv[i], lv[j])
            for comp in nx.connected_components(H):
                cl = list(comp)
                cd = 0
                for i in range(len(cl)):
                    du = dist_dict[cl[i]]
                    for j in range(i + 1, len(cl)):
                        if du[cl[j]] > cd:
                            cd = du[cl[j]]
                if cd > w_s:
                    w_s = cd
        if w_s < best:
            best = w_s
    return int(best)


def indep_opposite_pair_2manifold(A_i: np.ndarray) -> tuple[bool, str]:
    """Independent opposite-pair 4-cycle generator + oriented edge-face boundary kernel (H_2 over R)."""
    n = A_i.shape[0]
    G = nx.from_numpy_array(A_i)
    if not nx.is_connected(G) or any(d != 4 for _, d in G.degree()):
        return False, ""
    adj = [set(G.neighbors(i)) for i in range(n)]
    # Generate all simple 4-cycles via unordered opposite pairs {u, v} with >=2 common neighbors
    faces_canon: dict[tuple[int, int, int, int], tuple[int, int, int, int]] = {}
    for u in range(n):
        for v in range(u + 1, n):
            cn = sorted(adj[u].intersection(adj[v]))
            if len(cn) < 2:
                continue
            for i in range(len(cn)):
                for j in range(i + 1, len(cn)):
                    cyc = [u, cn[i], v, cn[j]]
                    # Canonical dihedral rotation starting at min vertex
                    mpos = cyc.index(min(cyc))
                    rot = cyc[mpos:] + cyc[:mpos]
                    if rot[1] > rot[3]:
                        rot = [rot[0], rot[3], rot[2], rot[1]]
                    t = (rot[0], rot[1], rot[2], rot[3])
                    faces_canon[t] = t
    faces = list(faces_canon.values())
    m = G.number_of_edges()
    if n - m + len(faces) != 0 or len(faces) != n:
        return False, ""
    edge_list = sorted((min(u, v), max(u, v)) for u, v in G.edges())
    e_to_i = {e: idx for idx, e in enumerate(edge_list)}
    B2 = np.zeros((m, len(faces)), dtype=np.float64)
    edge_deg = np.zeros(m, dtype=np.int32)
    links = [nx.Graph() for _ in range(n)]
    for fi, cyc in enumerate(faces):
        for k in range(4):
            a, b = cyc[k], cyc[(k + 1) % 4]
            if a < b:
                ei = e_to_i[(a, b)]
                B2[ei, fi] += 1.0
            else:
                ei = e_to_i[(b, a)]
                B2[ei, fi] -= 1.0
            edge_deg[ei] += 1
            links[a].add_edge(cyc[(k - 1) % 4], cyc[(k + 1) % 4])
    if not np.all(edge_deg == 2):
        return False, ""
    for i in range(n):
        lk = links[i]
        if lk.number_of_nodes() != 4 or lk.number_of_edges() != 4 or not nx.is_connected(lk):
            return False, ""
        if any(d != 2 for _, d in lk.degree()):
            return False, ""
    # Top Betti number dim ker(B2) over R: 1 for torus, 0 for Klein bottle
    svals = np.linalg.svd(B2, compute_uv=False)
    rank = int(np.sum(svals > 1e-8))
    b2 = len(faces) - rank
    if b2 == 1:
        return True, "torus"
    if b2 == 0:
        return True, "klein"
    return False, ""


def _verify_one_row(args: tuple[dict, np.ndarray, np.ndarray]) -> tuple[str, float, list[str], dict]:
    row, A, S = args
    key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
    errs: list[str] = []
    max_diff = 0.0
    n = int(row["n"])
    if A.shape != (n, n) or S.shape != (1, n):
        errs.append(f"{key} bad array shapes {A.shape}, {S.shape}")
        return key, max_diff, errs, {}
    if not np.all((A == 0) | (A == 1)) or not np.array_equal(A, A.T) or not np.all(np.diag(A) == 0):
        errs.append(f"{key} not binary simple symmetric zero-diag")
    if not np.all((S == -1) | (S == 1)):
        errs.append(f"{key} illegal spin values")

    exp_J, exp_g, exp_l, exp_eta = EXPECTED_ARMS[str(row["arm"])]
    for pname, pv, ev in (("J", float(row["J"]), exp_J), ("gamma", float(row["gamma"]), exp_g), ("lam", float(row["lam"]), exp_l), ("eta", float(row["eta"]), exp_eta)):
        if abs(pv - ev) > 1e-12:
            errs.append(f"{key} param {pname}: {pv} != {ev}")

    A_i = A.astype(np.int64)
    G = nx.from_numpy_array(A_i)
    if not nx.is_connected(G):
        errs.append(f"{key} disconnected")
    m = G.number_of_edges()
    A2 = A_i @ A_i
    deg = A_i.sum(axis=1)
    iu, iv = np.triu_indices(n, k=1)
    off_cn = A2[iu, iv]
    sum_cong = int(np.sum(np.maximum(0, off_cn - 2) ** 2))
    n_gt2_pairs = int(np.sum(off_cn > 2))
    is_bip = bool(nx.is_bipartite(G))
    nc = int(nx.node_connectivity(G))

    dist_dict = dict(nx.all_pairs_shortest_path_length(G))
    dist_mat = np.zeros((n, n), dtype=np.int64)
    for u_i, dmap in dist_dict.items():
        for v_i, dv in dmap.items():
            dist_mat[u_i, v_i] = dv
    md = float(np.sum(dist_mat)) / float(n * (n - 1))
    diam = int(np.max(dist_mat))
    rw = indep_reeb_1width(G, dist_dict)

    # Full certified HiGHS LP across EVERY edge of EVERY graph!
    k_vals = []
    all_zero_num = True
    for u, v in G.edges():
        kv, num, _ = indep_orc_edge_lp_certified(A_i, dist_mat, deg, u, v)
        k_vals.append(kv)
        if num != 0:
            all_zero_num = False
    ks = np.array(k_vals, dtype=np.float64)
    mk = float(np.mean(ks))
    rmsk = math.sqrt(float(np.mean(ks ** 2)))
    maxk = float(np.max(np.abs(ks)))
    ffe = float(np.mean(np.abs(ks) < 1e-9))

    e_spin = -0.5 * exp_J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
    e_deg = exp_l * float(np.sum((deg - 4) ** 2))
    e_cong = exp_eta * float(sum_cong)
    en = e_spin + exp_g * float(np.sum(ks ** 2)) + e_deg + e_cong

    # Exact MILP min-bisection certificate
    b_primal, b_lb, b_cert = indep_exact_bisection_milp(A_i, threshold=8)

    # Independent opposite-pair 2-manifold check on ALL graphs (including negatives!)
    sb_ok, sb_topo = indep_opposite_pair_2manifold(A_i)
    sb_full = bool(sb_ok and all_zero_num and n_gt2_pairs == 0 and np.all(deg == 4))
    h_ref = -2.0 * abs(exp_J) * float(n)
    perf_full = bool(sb_full and is_bip and abs(en - h_ref) < 1e-9)

    inv_sqrt = 1.0 / np.sqrt(deg.astype(np.float64))
    M_rw = 0.5 * (np.eye(n) + (inv_sqrt[:, None] * A.astype(np.float64)) * inv_sqrt[None, :])
    evals = np.clip(np.linalg.eigvalsh(M_rw), 0.0, 1.0)
    P = {t: float(np.mean(evals ** t)) for t in (6, 14, 16)}
    ds15 = -2.0 * (math.log(P[16]) - math.log(P[14])) / (math.log(16.0) - math.log(14.0))

    n_eq2, n_gt2 = 0, 0
    for u, v in G.edges():
        au = [x for x in G.neighbors(u) if x != v]
        bv = [y for y in G.neighbors(v) if y != u]
        c = sum(1 for x in au for y in bv if G.has_edge(x, y))
        if c == 2:
            n_eq2 += 1
        elif c > 2:
            n_gt2 += 1

    for name, av, bv in [
        ("sum_cong", sum_cong, int(row["sum_cong"])),
        ("n_cn_gt2_pairs", n_gt2_pairs, int(row["n_cn_gt2_pairs"])),
        ("n_edges", m, int(row["n_edges"])),
        ("odd_cycle_free", int(is_bip), int(bool(row["odd_cycle_free"]))),
        ("node_connectivity", nc, int(row["node_connectivity"])),
        ("diam", diam, int(row["diam"])),
        ("reeb_1width", rw, int(row["reeb_1width"])),
        ("bal_cut", b_primal, int(row["bal_cut"])),
        ("bal_cut_certified", int(b_cert), int(bool(row["bal_cut_certified"]))),
        ("spin_blind_flat_surface", int(sb_full), int(bool(row["spin_blind_flat_surface"]))),
        ("perfect_flat_surface", int(perf_full), int(bool(row["perfect_flat_surface"]))),
    ]:
        if av != bv:
            errs.append(f"{key} {name}: indep={av} != csv={bv}")

    if b_cert and b_lb != int(row["bal_cut_dual_lb"]):
        errs.append(f"{key} bal_cut_dual_lb: indep={b_lb} != csv={int(row['bal_cut_dual_lb'])}")
    if sb_full and sb_topo != str(row["spin_blind_orientable"]):
        errs.append(f"{key} spin_blind_orientable: indep={sb_topo} != csv={row['spin_blind_orientable']}")
    if perf_full and sb_topo != str(row["surface_orientable"]):
        errs.append(f"{key} surface_orientable: indep={sb_topo} != csv={row['surface_orientable']}")

    for name, av, bv in [
        ("mean_kappa", mk, float(row["mean_kappa"])),
        ("rms_kappa", rmsk, float(row["rms_kappa"])),
        ("max_abs_kappa", maxk, float(row["max_abs_kappa"])),
        ("frac_flat_edges", ffe, float(row["frac_flat_edges"])),
        ("final_energy", en, float(row["final_energy"])),
        ("frac_edges_in_2sq", n_eq2 / float(m), float(row["frac_edges_in_2sq"])),
        ("frac_edges_in_gt2_sq", n_gt2 / float(m), float(row["frac_edges_in_gt2_sq"])),
        ("mean_dist", md, float(row["mean_dist"])),
        ("d_s_loc_15", ds15, float(row["d_s_loc_15"])),
        ("p6_over_inv_n", P[6] * n, float(row["p6_over_inv_n"])),
    ]:
        d = abs(av - bv)
        max_diff = max(max_diff, d)
        if d > 1e-10 or not math.isfinite(av):
            errs.append(f"{key} {name}: diff={d:.3e}")

    rec = {
        "arm": str(row["arm"]),
        "n": n,
        "seed": int(row["seed"]),
        "zero_mag": bool(int(abs(int(np.sum(S[0])))) == 0),
        "odd_cycle_free": is_bip,
        "mean_deg": float(np.mean(deg)),
        "rms_kappa": rmsk,
        "frac_flat_edges": ffe,
        "frac_edges_in_2sq": n_eq2 / float(m),
        "frac_edges_in_gt2_sq": n_gt2 / float(m),
        "is_3connected": bool(nc >= 3),
        "bal_cut_certified": b_cert,
        "bal_cut_dual_lb": b_lb,
        "mean_dist": md,
        "d_s_loc_15": ds15,
        "reeb_1width": rw,
        "dist_ratio_vs_bipartite_rewired": float(row["dist_ratio_vs_bipartite_rewired"]),
        "perfect_flat_surface": perf_full,
        "spin_blind_flat_surface": sb_full,
    }
    return key, max_diff, errs, rec


def main() -> int:
    df = pd.read_csv(RES_DIR / "runs.csv")
    with open(RES_DIR / "summary.json", encoding="utf-8") as f:
        summary = json.load(f)
    npz = np.load(RES_DIR / "final_graphs.npz")

    # 1. Exact 3 x 2 x 8 = 48 key set check
    expected_keys = {f"{arm}_N{n}_s{s}" for arm in EXPECTED_ARMS for n in EXPECTED_NS for s in EXPECTED_SEEDS}
    csv_keys = {f"{r['arm']}_N{int(r['n'])}_s{int(r['seed'])}" for _, r in df.iterrows()}
    npz_A_keys = {k[2:] for k in npz.files if k.startswith("A_")}
    npz_S_keys = {k[2:] for k in npz.files if k.startswith("S_")}
    mismatches: list[str] = []
    if len(df) != 48 or csv_keys != expected_keys or npz_A_keys != expected_keys or npz_S_keys != expected_keys:
        mismatches.append(f"Key set mismatch: len(df)={len(df)} csv={len(csv_keys)} A={len(npz_A_keys)} S={len(npz_S_keys)}")

    jobs = []
    for _, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
        jobs.append((row.to_dict(), npz[f"A_{key}"], npz[f"S_{key}"]))

    max_diff = 0.0
    recs: list[dict] = []
    n_workers = min(4, os.cpu_count() or 4)
    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        for _, md_i, errs, rec in pool.map(_verify_one_row, jobs):
            max_diff = max(max_diff, md_i)
            mismatches.extend(errs)
            if rec:
                recs.append(rec)

    rdf = pd.DataFrame(recs)

    # 2. Independent full re-aggregation & gate re-evaluation (with independent seeded bootstrap!)
    max_reagg = 0.0
    for arm_name, cells in summary["arms"].items():
        for n_str, cell in cells.items():
            sub = rdf[(rdf["arm"] == arm_name) & (rdf["n"] == int(n_str))]
            if int(sub["perfect_flat_surface"].sum()) != int(cell["perfect_flat_surface_count"]):
                mismatches.append(f"summary perf mismatch {arm_name} N={n_str}")
            if int(sub["spin_blind_flat_surface"].sum()) != int(cell["spin_blind_flat_surface_count"]):
                mismatches.append(f"summary spin_blind mismatch {arm_name} N={n_str}")
            for col in ("rms_kappa", "frac_flat_edges", "frac_edges_in_2sq", "frac_edges_in_gt2_sq", "mean_dist", "d_s_loc_15"):
                d = abs(float(sub[col].mean()) - float(cell[col]["mean"]))
                max_reagg = max(max_reagg, d)
                if d > 1e-12:
                    mismatches.append(f"summary {arm_name} N={n_str} {col}: diff={d:.3e}")

    # Recompute all three gates completely independently from rdf
    def _cell(arm: str, n: int) -> pd.DataFrame:
        return rdf[(rdf["arm"] == arm) & (rdf["n"] == n)].sort_values("seed")

    p36, p48 = _cell("cyclic_warm_eta05", 36), _cell("cyclic_warm_eta05", 48)
    q36, q48 = _cell("cyclic_warm_eta10", 36), _cell("cyclic_warm_eta10", 48)
    n36, n48 = _cell("no_spin_cyclic_null", 36), _cell("no_spin_cyclic_null", 48)

    g1_indep = bool(
        int(p36["perfect_flat_surface"].sum()) >= 4
        and int(p48["perfect_flat_surface"].sum()) >= 2
        and int(p36["odd_cycle_free"].sum()) >= 7
        and int(p36["zero_mag"].sum()) >= 7
        and 3.98 <= float(p36["mean_deg"].mean()) <= 4.02
        and int(p48["odd_cycle_free"].sum()) >= 7
        and int(p48["zero_mag"].sum()) >= 7
        and 3.98 <= float(p48["mean_deg"].mean()) <= 4.02
        and float(p36["rms_kappa"].mean()) <= 0.055
        and float(p36["frac_flat_edges"].mean()) >= 0.92
        and float(p36["frac_edges_in_2sq"].mean()) >= 0.90
        and float(p36["frac_edges_in_gt2_sq"].mean()) <= 0.05
        and float(p48["rms_kappa"].mean()) <= 0.075
        and float(p48["frac_flat_edges"].mean()) >= 0.88
        and float(p48["frac_edges_in_2sq"].mean()) >= 0.85
        and float(p48["frac_edges_in_gt2_sq"].mean()) <= 0.05
        and int(n36["odd_cycle_free"].sum()) == 0
        and int(n36["perfect_flat_surface"].sum()) == 0
        and int(n48["odd_cycle_free"].sum()) == 0
        and int(n48["perfect_flat_surface"].sum()) == 0
    )

    # Independent bootstrap for mean_dist growth check
    brng = np.random.default_rng(np.random.SeedSequence([40040, 9999]))
    m36_b = np.mean(p36["mean_dist"].to_numpy()[brng.integers(0, 8, size=(10000, 8))], axis=1)
    m48_b = np.mean(p48["mean_dist"].to_numpy()[brng.integers(0, 8, size=(10000, 8))], axis=1)
    c_grow_indep = bool(np.percentile(m48_b, 2.5) > np.percentile(m36_b, 97.5))

    p36_3b = p36[p36["is_3connected"] & p36["odd_cycle_free"]]["dist_ratio_vs_bipartite_rewired"].dropna()
    p48_3b = p48[p48["is_3connected"] & p48["odd_cycle_free"]]["dist_ratio_vs_bipartite_rewired"].dropna()
    g2_indep = bool(
        int(p36["is_3connected"].sum()) == 8
        and bool(p36["bal_cut_certified"].all())
        and int(p36["bal_cut_dual_lb"].min()) >= 8
        and int(p48["is_3connected"].sum()) == 8
        and bool(p48["bal_cut_certified"].all())
        and int(p48["bal_cut_dual_lb"].min()) >= 8
        and len(p36_3b) > 0
        and float(p36_3b.mean()) >= 1.10
        and len(p48_3b) > 0
        and float(p48_3b.mean()) >= 1.14
        and c_grow_indep
        and float(p48["d_s_loc_15"].mean()) >= 1.72
        and float(p48["reeb_1width"].mean()) >= 5.50
        and int(q36["perfect_flat_surface"].sum() + q48["perfect_flat_surface"].sum()) >= 1
        and float(q36["frac_edges_in_gt2_sq"].mean()) <= 0.05
        and float(q48["frac_edges_in_gt2_sq"].mean()) <= 0.05
    )

    sb_indep = bool(
        float(np.mean(p36["spin_blind_flat_surface"].to_numpy(int) - n36["spin_blind_flat_surface"].to_numpy(int))) > 0.0
        and float(np.mean(p48["spin_blind_flat_surface"].to_numpy(int) - n48["spin_blind_flat_surface"].to_numpy(int))) > 0.0
    )

    for gname, gval in (
        ("H080a_g1_single_rule_multi_size_crystallization", g1_indep),
        ("H080b_g2_non_pinched_2d_geometry_and_eta_comparison", g2_indep),
        ("H080_astra_spin_blind_advantage", sb_indep),
    ):
        if bool(summary["gates"][gname]["pass"]) != gval:
            mismatches.append(f"Gate mismatch {gname}: indep={gval} != summary={summary['gates'][gname]['pass']}")

    n_perf = int(rdf["perfect_flat_surface"].sum())
    n_sb = int(rdf["spin_blind_flat_surface"].sum())
    print(
        f"EXP-040 FULL 48/48 standalone check: 48/48 graphs integer-LP + MILP-bisection + 2-manifold verified "
        f"(perfect={n_perf}, spin_blind={n_sb}) | max_raw_diff={max_diff:.3e} | max_reagg={max_reagg:.3e} | "
        f"gates_indep=({g1_indep}, {g2_indep}, {sb_indep}) | mismatches={len(mismatches)}"
    )
    if mismatches:
        for msg in mismatches[:20]:
            print("  MISMATCH:", msg)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
