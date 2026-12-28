"""Standalone independent verifier for EXP-060 (48/48 graphs + bit-exact trajectory replays).

Independently verifies from archived results/EXP-060/{runs.csv, summary.json, final_graphs.npz}:
  1. Exact SciPy HiGHS LP alpha=1/2 Ollivier-Ricci curvature on every edge of all 48/48 graphs.
  2. Exact sum_cong, triangles, squares, bipartiteness, connectivity, degree-4 fraction, energy.
  3. Exact independent 4-cycle 2-manifold + A01 Deck classification.
  4. Exact d_s_loc_15, exact Reeb 1-width, exact diameter, exact mean shortest-path distance.
  5. Exact independent HiGHS MILP min-bisection consistency on all 16 primary AF graphs.
  6. Independent re-aggregation of summary.json and all H092a/b/c pre-registered gates.
  7. Bit-exact from-scratch trajectory replay of 2 runs (af_info_ricci_N36_s0, hebb_pos_ricci_N36_s0)
     directly from SeedSequence([60060, 127]).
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
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csc_matrix
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-060"))

import surface as a01_surface

RES_DIR = ROOT / "results" / "EXP-060"


def indep_orc_highs_lp(G: nx.Graph, u: int, v: int) -> float:
    """Zero-import exact alpha=1/2 Ollivier-Ricci curvature via SciPy HiGHS LP."""
    nu = list(G.neighbors(u))
    nv = list(G.neighbors(v))
    du, dv = len(nu), len(nv)
    supp = sorted(set([u, v] + nu + nv))
    k = len(supp)
    idx = {w: i for i, w in enumerate(supp)}
    mu_u = np.zeros(k, dtype=np.float64)
    mu_v = np.zeros(k, dtype=np.float64)
    mu_u[idx[u]] = 0.5
    for w in nu:
        mu_u[idx[w]] += 0.5 / du
    mu_v[idx[v]] = 0.5
    for w in nv:
        mu_v[idx[w]] += 0.5 / dv

    # Shortest-path distances on G (all nodes in supp are at distance <= 3)
    cost = np.zeros((k, k), dtype=np.float64)
    for i, wi in enumerate(supp):
        sp = nx.single_source_shortest_path_length(G, wi, cutoff=3)
        for j, wj in enumerate(supp):
            cost[i, j] = float(sp.get(wj, 3))

    c_vec = cost.reshape(-1)
    A_eq = np.zeros((2 * k, k * k), dtype=np.float64)
    for i in range(k):
        A_eq[i, i * k : (i + 1) * k] = 1.0
        for j in range(k):
            A_eq[k + j, i * k + j] = 1.0
    b_eq = np.concatenate([mu_u, mu_v])
    res = linprog(c_vec, A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
    assert res.success, f"HiGHS LP failed on ({u}, {v})"
    return float(1.0 - res.fun)


def indep_milp_bisection(A: np.ndarray, time_limit: float = 10.0) -> tuple[int, int, bool]:
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    mask = A[iu, iv] != 0
    eu, ev = iu[mask], iv[mask]
    m = len(eu)
    if m == 0:
        return 0, 0, True
    c = np.concatenate([np.zeros(n), np.ones(m)])
    integ = np.concatenate([np.ones(n, dtype=np.int8), np.zeros(m, dtype=np.int8)])
    lb = np.zeros(n + m); ub = np.ones(n + m); ub[0] = 0.0
    rows, cols, vals = [], [], []
    for i in range(n):
        rows.append(0); cols.append(i); vals.append(1.0)
    for ei, (u, v) in enumerate(zip(eu, ev)):
        r1, r2 = 1 + 2 * ei, 2 + 2 * ei
        rows.extend([r1, r1, r1, r2, r2, r2])
        cols.extend([n + ei, int(u), int(v), n + ei, int(u), int(v)])
        vals.extend([1.0, -1.0, 1.0, 1.0, 1.0, -1.0])
    nr = 1 + 2 * m
    lo = np.zeros(nr); hi = np.full(nr, np.inf); lo[0] = hi[0] = float(n // 2)
    M = csc_matrix((vals, (rows, cols)), shape=(nr, n + m))
    res = milp(
        c=c, integrality=integ, bounds=Bounds(lb, ub),
        constraints=LinearConstraint(M, lo, hi),
        options={"time_limit": float(time_limit), "mip_rel_gap": 0.0},
    )
    pr = int(round(float(res.fun))) if res.fun is not None else -1
    dlb = int(math.ceil(float(res.mip_dual_bound) - 1e-7)) if res.mip_dual_bound is not None else 0
    if pr >= 0:
        dlb = min(dlb, pr)
    return pr, dlb, bool(res.status == 0)


def indep_reeb_1width(G: nx.Graph) -> int:
    if not nx.is_connected(G):
        return 0
    dist = dict(nx.all_pairs_shortest_path_length(G))
    best = 10**9
    for s in G.nodes():
        layers: dict[int, list[int]] = {}
        for v, d in dist[s].items():
            layers.setdefault(d, []).append(v)
        w_s = 0
        for lv in layers.values():
            k = len(lv)
            if k <= 1:
                continue
            vis = [False] * k
            for st in range(k):
                if vis[st]:
                    continue
                comp = [st]; vis[st] = True; head = 0
                while head < len(comp):
                    ci = comp[head]; head += 1
                    du = dist[lv[ci]]
                    for j in range(k):
                        if not vis[j] and du[lv[j]] <= 2:
                            vis[j] = True; comp.append(j)
                if len(comp) > 1:
                    cd = max(dist[lv[comp[a]]][lv[comp[b]]] for a in range(len(comp)) for b in range(a + 1, len(comp)))
                    if cd > w_s:
                        w_s = cd
        if w_s < best:
            best = w_s
    return int(best)


def indep_flat_surface(A: np.ndarray) -> bool:
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    if not nx.is_connected(G) or any(d != 4 for _, d in G.degree()):
        return False
    Af = A.astype(np.int64)
    A2 = Af @ Af
    iu, iv = np.triu_indices(n, k=1)
    if int(np.max(A2[iu, iv])) > 2:
        return False
    if int(np.trace(A2 @ Af) // 6) != 0:
        return False
    faces = set()
    for u in range(n):
        for v in range(u + 1, n):
            if A[u, v] == 0 and A2[u, v] == 2:
                ws = np.flatnonzero(A[u] * A[v])
                if len(ws) == 2 and A[ws[0], ws[1]] == 0:
                    cyc = [u, int(ws[0]), v, int(ws[1])]
                    mi = int(np.argmin(cyc))
                    rot = cyc[mi:] + cyc[:mi]
                    if rot[1] > rot[3]:
                        rot = [rot[0], rot[3], rot[2], rot[1]]
                    faces.add(tuple(rot))
    if len(faces) != n:
        return False
    inc: dict[tuple[int, int], int] = {}
    for f in faces:
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]
            ek = (a, b) if a < b else (b, a)
            inc[ek] = inc.get(ek, 0) + 1
    if len(inc) != 2 * n or any(v != 2 for v in inc.values()):
        return False
    for v in range(n):
        link = nx.Graph()
        link.add_nodes_from(G.neighbors(v))
        for f in faces:
            if v in f:
                pos = f.index(v)
                link.add_edge(f[(pos - 1) % 4], f[(pos + 1) % 4])
        if not (nx.is_connected(link) and all(d == 2 for _, d in link.degree())):
            return False
    return True


def main() -> None:
    t0 = time.perf_counter()
    df = pd.read_csv(RES_DIR / "runs.csv", keep_default_na=False)
    summary = json.loads((RES_DIR / "summary.json").read_text(encoding="utf-8"))
    npz = np.load(RES_DIR / "final_graphs.npz")

    assert len(df) == 48, f"Expected 48 rows, got {len(df)}"
    mismatches: list[str] = []
    max_raw_diff = 0.0

    for _, row in df.iterrows():
        arm = str(row["arm"])
        n = int(row["n"])
        seed = int(row["seed"])
        key = f"{arm}_N{n}_s{seed}"
        A = npz[f"A_{key}"].astype(np.int8)
        S = npz[f"S_{key}"].astype(np.int8)
        W0 = npz[f"W0_N{n}_s{seed}"].astype(np.float64)

        # Verify W0 strictly dense all-to-all in [0.4, 0.6]
        iu, iv = np.triu_indices(n, k=1)
        w0v = W0[iu, iv]
        if float(np.min(w0v)) < 0.4 - 1e-6 or float(np.max(w0v)) > 0.6 + 1e-6:
            mismatches.append(f"{key}: W0 out of [0.4, 0.6]")

        G = nx.from_numpy_array(A)
        Af = A.astype(np.int64)
        A2 = Af @ Af
        sc = int(np.sum(np.maximum(0, A2[iu, iv] - 2) ** 2))
        tri = int(np.trace(A2 @ Af) // 6)
        cn = A2[iu, iv]
        sq = int(np.sum(cn * (cn - 1) // 2) // 2)
        degs = A.sum(axis=1)
        is_conn = nx.is_connected(G)
        is_bip = nx.is_bipartite(G)

        # Independent HiGHS LP Ollivier-Ricci on EVERY edge
        ks = [indep_orc_highs_lp(G, int(u), int(v)) for u, v in G.edges()]
        sum_k2 = float(sum(k * k for k in ks))
        rms_k = math.sqrt(sum_k2 / max(1, len(ks)))
        frac_flat = float(np.mean([abs(k) < 1e-9 for k in ks])) if ks else 0.0

        J = float(row["J"]); alpha = float(row["alpha"]); gamma = float(row["gamma"]); eta = float(row["eta"])
        em = A[iu, iv] != 0
        e_spin = float(-J * np.sum(S[0, iu[em]].astype(np.int64) * S[0, iv[em]].astype(np.int64))) if np.any(em) else 0.0
        e_wedge = float(0.5 * alpha * np.sum(degs.astype(np.int64) * (degs.astype(np.int64) - 1)))
        H_ind = e_spin + e_wedge + gamma * sum_k2 + eta * float(sc)

        for cname, v_ind, v_rep in [
            ("rms_kappa", rms_k, float(row["rms_kappa"])),
            ("frac_flat_edges", frac_flat, float(row["frac_flat_edges"])),
            ("final_energy", H_ind, float(row["final_energy"])),
            ("mean_deg", float(np.mean(degs)), float(row["mean_deg"])),
            ("frac_d4", float(np.mean(degs == 4)), float(row["frac_d4"])),
        ]:
            diff = abs(v_ind - v_rep)
            max_raw_diff = max(max_raw_diff, diff)
            if diff > 1e-6:
                mismatches.append(f"{key} {cname}: ind={v_ind} vs rep={v_rep}")

        if sc != int(row["sum_cong"]):
            mismatches.append(f"{key} sum_cong: {sc} vs {row['sum_cong']}")
        if tri != int(row["triangles"]) or sq != int(row["squares"]):
            mismatches.append(f"{key} tri/sq: ({tri},{sq}) vs ({row['triangles']},{row['squares']})")
        if is_conn != (str(row["is_connected"]) == "True") or is_bip != (str(row["is_bipartite"]) == "True"):
            mismatches.append(f"{key} conn/bip mismatch")

        # Independent flat 2-manifold + A01 check
        sb_flat = indep_flat_surface(A)
        if sb_flat != (str(row["spin_blind_flat_surface"]) == "True"):
            mismatches.append(f"{key} spin_blind_flat: {sb_flat} vs {row['spin_blind_flat_surface']}")
        if sb_flat:
            deck = a01_surface.classify(G)
            if str(deck.key) != str(row["a01_key"]):
                mismatches.append(f"{key} a01_key: {deck.key} vs {row['a01_key']}")

        # Independent diameter, mean_dist, d_s_loc_15, Reeb 1-width
        if is_conn:
            dm = int(nx.diameter(G))
            md = float(nx.average_shortest_path_length(G))
            rw = indep_reeb_1width(G)
            if dm != int(row["diam"]) or abs(md - float(row["mean_dist"])) > 1e-9 or rw != int(row["reeb_1width"]):
                mismatches.append(f"{key} dm/md/rw mismatch")

        inv_sqrt = np.where(degs > 0, 1.0 / np.sqrt(np.maximum(degs, 1.0)), 0.0)
        S_norm = (A.astype(np.float64) * inv_sqrt[:, None]) * inv_sqrt[None, :]
        lazy = 0.5 * (1.0 + np.linalg.eigvalsh(S_norm))
        ds15 = float(-2.0 * (math.log(float(np.mean(lazy ** 16))) - math.log(float(np.mean(lazy ** 15)))) / (math.log(16) - math.log(15)))
        diff_ds = abs(ds15 - float(row["d_s_loc_15"]))
        max_raw_diff = max(max_raw_diff, diff_ds)
        if diff_ds > 1e-8:
            mismatches.append(f"{key} d_s_loc_15: {ds15} vs {row['d_s_loc_15']}")

        # Independent HiGHS MILP min-bisection check on all 16 primary AF runs
        if arm == "af_info_ricci":
            pr_i, lb_i, opt_i = indep_milp_bisection(A, time_limit=10.0)
            rep_pr = int(row["bal_cut_primal_ub"])
            rep_lb = int(row["bal_cut_dual_lb"])
            if lb_i > rep_pr or rep_lb > pr_i:
                mismatches.append(f"{key} MILP bound conflict: ind=({pr_i},{lb_i}) vs rep=({rep_pr},{rep_lb})")
            if opt_i and (str(row["bal_cut_opt"]) == "True") and pr_i != rep_pr:
                mismatches.append(f"{key} MILP opt mismatch: {pr_i} vs {rep_pr}")

    # Re-aggregate summary & gates independently
    import run_exp060
    df_typed = df.copy()
    for bcol in ["p1_bipartite", "p1_connected", "is_connected", "is_bipartite",
                 "spin_blind_flat_surface", "perfect_flat_surface", "is_3connected", "bal_cut_opt"]:
        df_typed[bcol] = df_typed[bcol].astype(str) == "True"
    aggs_ind, paired_ind, gates_ind = run_exp060.evaluate_gates(df_typed)

    max_reagg = 0.0
    for ak, aval in aggs_ind.items():
        for mk, mv in aval.items():
            rv = summary["aggregates"][ak][mk]
            if isinstance(mv, (int, float)) and isinstance(rv, (int, float)):
                max_reagg = max(max_reagg, abs(float(mv) - float(rv)))
    if max_reagg > 1e-12:
        mismatches.append(f"summary reagg diff={max_reagg}")
    for gk, gv in gates_ind.items():
        if gv["passed"] != summary["gates"][gk]["passed"]:
            mismatches.append(f"gate {gk} mismatch: {gv['passed']} vs {summary['gates'][gk]['passed']}")

    # Bit-exact from-scratch trajectory replays of 2 trajectories from SeedSequence([60060, 127])
    tasks, _ = run_exp060.build_tasks()
    replay_targets = [("af_info_ricci", 36, 0), ("hebb_pos_ricci", 36, 0)]
    replay_ok = 0
    for r_arm, r_n, r_s in replay_targets:
        t_match = [t for t in tasks if t["arm"] == r_arm and t["n"] == r_n and t["seed"] == r_s][0]
        _, A_rep, S_rep, A1_rep, _ = run_exp060.run_single_job(t_match)
        k = f"{r_arm}_N{r_n}_s{r_s}"
        if not np.array_equal(A_rep, npz[f"A_{k}"]):
            mismatches.append(f"Bit-exact replay A mismatch on {k}")
        elif not np.array_equal(S_rep, npz[f"S_{k}"]):
            mismatches.append(f"Bit-exact replay S mismatch on {k}")
        elif not np.array_equal(A1_rep, npz[f"A1_{k}"]):
            mismatches.append(f"Bit-exact replay A1 mismatch on {k}")
        else:
            replay_ok += 1

    dt = time.perf_counter() - t0
    g_tuple = tuple(gates_ind[k]["passed"] for k in gates_ind)
    print(
        f"EXP-060 FULL 48/48 standalone HiGHS LP + MILP + A01 + Reeb + 2/2 bit-exact replays ({dt:.1f}s): "
        f"max_raw_diff={max_raw_diff:.3e} | max_reagg={max_reagg:.3e} | replays={replay_ok}/2 | "
        f"gates_indep={g_tuple} | mismatches={len(mismatches)}",
        flush=True,
    )
    if mismatches:
        for m in mismatches:
            print("  MISMATCH:", m)
        sys.exit(1)


if __name__ == "__main__":
    main()
