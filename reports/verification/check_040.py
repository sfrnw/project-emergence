"""Standalone independent verifier for EXP-040 (zero imports from run_exp040.py).

Verifies all 48 graphs in results/EXP-040/final_graphs.npz against runs.csv and
summary.json, including independent SciPy HiGHS LP Ollivier-Ricci curvature, Reeb 1-width,
and full 2-manifold link/Euler-characteristic verification on seeds 0 and 1 of every
(arm, N) cell PLUS every crystallized perfect_flat_surface.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[2]
RES_DIR = ROOT / "results" / "EXP-040"


def indep_orc_edge_lp(A: np.ndarray, A2: np.ndarray, deg: np.ndarray, u: int, v: int) -> float:
    n = A.shape[0]
    nu = [u] + [k for k in range(n) if A[u, k] != 0]
    nv = [v] + [k for k in range(n) if A[v, k] != 0]
    du, dv = int(deg[u]), int(deg[v])
    mu_u = np.array([0.5] + [0.5 / du] * du, dtype=np.float64)
    mu_v = np.array([0.5] + [0.5 / dv] * dv, dtype=np.float64)
    lu, lv = len(nu), len(nv)
    C = np.zeros((lu, lv), dtype=np.float64)
    for a, xa in enumerate(nu):
        for b, yb in enumerate(nv):
            if xa == yb:
                C[a, b] = 0.0
            elif A[xa, yb] != 0:
                C[a, b] = 1.0
            elif A2[xa, yb] > 0:
                C[a, b] = 2.0
            else:
                C[a, b] = 3.0
    A_eq = np.zeros((lu + lv, lu * lv), dtype=np.float64)
    for a in range(lu):
        A_eq[a, a * lv : (a + 1) * lv] = 1.0
    for b in range(lv):
        A_eq[lu + b, b::lv] = 1.0
    res = linprog(C.ravel(), A_eq=A_eq, b_eq=np.concatenate([mu_u, mu_v]), bounds=(0.0, None), method="highs")
    assert res.success
    return 1.0 - float(res.fun)


def indep_reeb_1width(G: nx.Graph) -> int:
    dist = dict(nx.all_pairs_shortest_path_length(G))
    best = 10**9
    for s in G.nodes():
        layers: dict[int, list[int]] = {}
        for v, d in dist[s].items():
            layers.setdefault(d, []).append(v)
        w_s = 0
        for lv in layers.values():
            H = nx.Graph()
            H.add_nodes_from(lv)
            for i in range(len(lv)):
                du = dist[lv[i]]
                for j in range(i + 1, len(lv)):
                    if du[lv[j]] <= 2:
                        H.add_edge(lv[i], lv[j])
            for comp in nx.connected_components(H):
                cl = list(comp)
                cd = 0
                for i in range(len(cl)):
                    du = dist[cl[i]]
                    for j in range(i + 1, len(cl)):
                        if du[cl[j]] > cd:
                            cd = du[cl[j]]
                if cd > w_s:
                    w_s = cd
        if w_s < best:
            best = w_s
    return int(best)


def indep_verify_flat_2manifold(A: np.ndarray) -> tuple[bool, int, str]:
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    if not nx.is_connected(G) or not nx.is_bipartite(G):
        return False, 0, ""
    if any(d != 4 for _, d in G.degree()):
        return False, 0, ""
    adj = [set(G.neighbors(i)) for i in range(n)]
    faces_set: dict[tuple[int, int, int, int], tuple[int, int, int, int]] = {}
    for a in range(n):
        for b in adj[a]:
            if b <= a:
                continue
            for c in adj[b]:
                if c <= a:
                    continue
                for d in adj[c]:
                    if d <= a or d == b or d not in adj[a]:
                        continue
                    cyc = (a, b, c, d) if b < d else (a, d, c, b)
                    faces_set[cyc] = cyc
    faces = list(faces_set.values())
    chi = n - G.number_of_edges() + len(faces)
    if chi != 0 or len(faces) != n:
        return False, chi, ""
    edge_inc: dict[tuple[int, int], list[tuple[int, int]]] = {}
    vert_links = [nx.Graph() for _ in range(n)]
    for fi, cyc in enumerate(faces):
        for k in range(4):
            u, v = cyc[k], cyc[(k + 1) % 4]
            if u < v:
                edge_inc.setdefault((u, v), []).append((fi, +1))
            else:
                edge_inc.setdefault((v, u), []).append((fi, -1))
            prev_v = cyc[(k - 1) % 4]
            next_v = cyc[(k + 1) % 4]
            vert_links[u].add_edge(prev_v, next_v)
    if len(edge_inc) != G.number_of_edges() or any(len(lst) != 2 for lst in edge_inc.values()):
        return False, chi, ""
    for i in range(n):
        lk = vert_links[i]
        if lk.number_of_nodes() != 4 or lk.number_of_edges() != 4 or not nx.is_connected(lk):
            return False, chi, ""
        if any(d != 2 for _, d in lk.degree()):
            return False, chi, ""
    f_adj: list[list[tuple[int, int]]] = [[] for _ in range(len(faces))]
    for lst in edge_inc.values():
        (f1, s1), (f2, s2) = lst
        rel = -1 if s1 == s2 else +1
        f_adj[f1].append((f2, rel))
        f_adj[f2].append((f1, rel))
    orient = [0] * len(faces)
    orientable = True
    for start in range(len(faces)):
        if orient[start] != 0:
            continue
        orient[start] = 1
        q = [start]
        while q and orientable:
            u = q.pop()
            for v, rel in f_adj[u]:
                want = orient[u] * rel
                if orient[v] == 0:
                    orient[v] = want
                    q.append(v)
                elif orient[v] != want:
                    orientable = False
                    break
    return True, chi, ("torus" if orientable else "klein")


def main() -> int:
    df = pd.read_csv(RES_DIR / "runs.csv")
    with open(RES_DIR / "summary.json", encoding="utf-8") as f:
        summary = json.load(f)
    npz = np.load(RES_DIR / "final_graphs.npz")

    max_diff = 0.0
    mismatches: list[str] = []
    lp_checked = 0
    perf_verified = 0

    for _, row in df.iterrows():
        key = f"{row['arm']}_N{int(row['n'])}_s{int(row['seed'])}"
        A = npz[f"A_{key}"]
        S = npz[f"S_{key}"]
        n = A.shape[0]
        assert n == int(row["n"]) and S.shape == (1, n)
        assert np.array_equal(A, A.T) and np.all(np.diag(A) == 0)

        G = nx.from_numpy_array(A)
        assert nx.is_connected(G)
        m = G.number_of_edges()
        A_i = A.astype(np.int64)
        A2 = A_i @ A_i
        deg = A_i.sum(axis=1)
        iu, iv = np.triu_indices(n, k=1)
        off_cn = A2[iu, iv]
        sum_cong = int(np.sum(np.maximum(0, off_cn - 2) ** 2))
        n_gt2_pairs = int(np.sum(off_cn > 2))
        is_bip = bool(nx.is_bipartite(G))
        nc = int(nx.node_connectivity(G))
        md = float(nx.average_shortest_path_length(G))
        diam = int(nx.diameter(G))

        inv_sqrt = 1.0 / np.sqrt(deg.astype(np.float64))
        M_rw = 0.5 * (np.eye(n) + (inv_sqrt[:, None] * A.astype(np.float64)) * inv_sqrt[None, :])
        evals = np.clip(np.linalg.eigvalsh(M_rw), 0.0, 1.0)
        P = {t: float(np.mean(evals ** t)) for t in (5, 6, 7, 14, 16)}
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

        if int(row["seed"]) in (0, 1) or bool(row["perfect_flat_surface"]):
            lp_checked += 1
            ks = np.array([indep_orc_edge_lp(A_i, A2, deg, u, v) for u, v in G.edges()], dtype=np.float64)
            mk = float(np.mean(ks))
            rmsk = math.sqrt(float(np.mean(ks ** 2)))
            ffe = float(np.mean(np.abs(ks) < 1e-9))
            e_spin = -0.5 * float(row["J"]) * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
            e_deg = float(row["lam"]) * float(np.sum((deg - 4) ** 2))
            e_cong = float(row["eta"]) * float(sum_cong)
            en = e_spin + float(row["gamma"]) * float(np.sum(ks ** 2)) + e_deg + e_cong
            rw = indep_reeb_1width(G)
            if rw != int(row["reeb_1width"]):
                mismatches.append(f"{key} reeb_1width: {rw} != {int(row['reeb_1width'])}")
            for name, av, bv in [
                ("mean_kappa", mk, float(row["mean_kappa"])),
                ("rms_kappa", rmsk, float(row["rms_kappa"])),
                ("frac_flat_edges", ffe, float(row["frac_flat_edges"])),
                ("final_energy", en, float(row["final_energy"])),
            ]:
                d = abs(av - bv)
                max_diff = max(max_diff, d)
                if d > 1e-9:
                    mismatches.append(f"{key} {name}: diff={d:.3e}")

            if bool(row["perfect_flat_surface"]):
                ok_m, chi_m, topo_m = indep_verify_flat_2manifold(A)
                h_ref = -2.0 * abs(float(row["J"])) * float(n)
                if not ok_m or chi_m != 0 or rmsk > 1e-9 or n_gt2_pairs != 0 or abs(en - h_ref) > 1e-9:
                    mismatches.append(f"{key} invalid perfect_flat_surface (ok={ok_m}, chi={chi_m}, rms={rmsk}, en={en})")
                elif topo_m != str(row["surface_orientable"]):
                    mismatches.append(f"{key} topology mismatch: {topo_m} != {row['surface_orientable']}")
                else:
                    perf_verified += 1

        for name, av, bv in [
            ("sum_cong", sum_cong, int(row["sum_cong"])),
            ("n_cn_gt2_pairs", n_gt2_pairs, int(row["n_cn_gt2_pairs"])),
            ("n_edges", m, int(row["n_edges"])),
            ("odd_cycle_free", int(is_bip), int(bool(row["odd_cycle_free"]))),
            ("node_connectivity", nc, int(row["node_connectivity"])),
            ("diam", diam, int(row["diam"])),
        ]:
            if av != bv:
                mismatches.append(f"{key} {name}: {av} != {bv}")

        for name, av, bv in [
            ("frac_edges_in_2sq", n_eq2 / float(m), float(row["frac_edges_in_2sq"])),
            ("frac_edges_in_gt2_sq", n_gt2 / float(m), float(row["frac_edges_in_gt2_sq"])),
            ("mean_dist", md, float(row["mean_dist"])),
            ("d_s_loc_15", ds15, float(row["d_s_loc_15"])),
            ("p6_over_inv_n", P[6] * n, float(row["p6_over_inv_n"])),
        ]:
            d = abs(av - bv)
            max_diff = max(max_diff, d)
            if d > 1e-10:
                mismatches.append(f"{key} {name}: diff={d:.3e}")

    max_reagg = 0.0
    for arm_name, cells in summary["arms"].items():
        for n_str, cell in cells.items():
            sub = df[(df["arm"] == arm_name) & (df["n"] == int(n_str))]
            if int(sub["perfect_flat_surface"].sum()) != int(cell["perfect_flat_surface_count"]):
                mismatches.append(f"summary perf mismatch {arm_name} N={n_str}")
            for col in ("rms_kappa", "frac_flat_edges", "frac_edges_in_2sq", "frac_edges_in_gt2_sq", "mean_dist", "d_s_loc_15"):
                d = abs(float(sub[col].mean()) - float(cell[col]["mean"]))
                max_reagg = max(max_reagg, d)
                if d > 1e-12:
                    mismatches.append(f"summary {arm_name} N={n_str} {col}: diff={d:.3e}")

    print(
        f"EXP-040 standalone check: {len(df)} graphs verified ({lp_checked} full SciPy HiGHS LP + Reeb 1-width, "
        f"{perf_verified} exact 2-manifolds link/Euler verified) | max_raw_diff={max_diff:.3e} | "
        f"max_reagg={max_reagg:.3e} | mismatches={len(mismatches)}"
    )
    if mismatches:
        for msg in mismatches[:20]:
            print("  MISMATCH:", msg)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
