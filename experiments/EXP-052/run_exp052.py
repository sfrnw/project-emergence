"""EXP-052: Unconstrained-Topology Parallel Tempering — Macro-Component Fusion vs First-Order
Two-Universe Hysteresis & Exact Equilibrium Topological Fission (N = 48, 64; R = 12 Replicas).

Evaluates the frozen constant Theorem 1 Hamiltonian on ALL simple graphs G in G_N
(connected or disconnected — ZERO Tarjan/BFS connectivity checks):

    H(S, G) = 3.0 sum_{i<j} A_ij S_i S_j + 10.0 sum_{e in E} kappa_OR(e)^2
              + 7.5 sum_i (d_i - 4)^2 + 2.0 sum_{u<v} max(0, (A^2)_uv - 2)^2.

Three start arms x 2 sizes (N=48, 64) x 6 paired seeds = 36 PT ladders:
  1. pt_from_er:          Unconstrained ER starts G(N, 4/(N-1))
  2. pt_from_two_lobe_er: Balanced two-component ER starts G(N/2) U G(N/2)
  3. pt_from_two_tori:    Exact H=-6N two-universe ground state T_{N/2} U T_{N/2}

Plus exact Theorem 18 exponential-formula equilibrium table across all even N in [18, 120].
Pre-registered in experiments/EXP-052/SPECIFICATION.md (commit 58e4d43).
Fresh disjoint seed stream: np.random.SeedSequence([52052, 109]).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import json
import math
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import census as a01_census
import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import binomtest
import surface as a01_surface

from emergence.compute import full_speed
from emergence.layout3d import packed, positions
from run_exp050 import (
    _compute_full_state,
    _run_stage_free_numba,
    classify_flat_surface_strict,
    compute_reeb_1width,
    count_edge_square_multiplicities,
    count_triangles_and_squares,
    exact_local_spectral_dims,
    exact_min_bisection_milp,
)

OUT_DIR = ROOT / "results" / "EXP-052"

N_LIST = (48, 64)
N_SEEDS = 6
ARMS = ("pt_from_er", "pt_from_two_lobe_er", "pt_from_two_tori")
TEMPS = [0.28, 0.36, 0.44, 0.52, 0.60, 0.68, 0.76, 0.85, 0.95, 1.07, 1.20, 1.35]
N_ROUNDS = 240
STEPS_PER_ROUND = 1200
QUENCH_STEPS = 10000
J_VAL, MU_VAL, GAMMA_VAL, LAM_VAL, ETA_VAL = -3.0, 0.0, 10.0, 7.5, 2.0
SPIN_PICKS = 4
WOLFF_EVERY = 80
BOOT_REPS = 2000


def make_unconstrained_er(n: int, rng: np.random.Generator) -> np.ndarray:
    p = 4.0 / float(n - 1)
    R = rng.random((n, n))
    A = np.triu((R < p).astype(np.int8), k=1)
    return (A + A.T).astype(np.int8)


def make_two_lobe_er(n: int, rng: np.random.Generator) -> np.ndarray:
    """Balanced two-component disjoint ER graph G(n/2, p) U G(n/2, p)."""
    h = n // 2
    p = 4.0 / float(h - 1)
    A = np.zeros((n, n), dtype=np.int8)
    for off in (0, h):
        R = rng.random((h, h))
        B = np.triu((R < p).astype(np.int8), k=1)
        A[off : off + h, off : off + h] = (B + B.T).astype(np.int8)
    return A


def make_two_tori(n: int) -> tuple[np.ndarray, np.ndarray]:
    """Exact H = -6N two-universe ground state T_{n/2} U T_{n/2} with exact AF coloring."""
    h = n // 2
    if h == 24:
        d = a01_surface.Deck("torus", (6, 2, 4))
    elif h == 32:
        d = a01_surface.Deck("torus", (8, 2, 4))
    else:
        raise ValueError(f"Unsupported two-tori size {n}")
    G1 = a01_census.quotient(d)
    A1 = nx.to_numpy_array(G1, nodelist=list(range(h)), dtype=np.int8)
    col = nx.bipartite.color(G1)
    S1 = np.array([1 if col[i] == 0 else -1 for i in range(h)], dtype=np.int8)
    A = np.zeros((n, n), dtype=np.int8)
    A[:h, :h] = A1
    A[h:, h:] = A1
    S = np.zeros((1, n), dtype=np.int8)
    S[0, :h] = S1
    S[0, h:] = S1
    return A, S


def exact_energy(S: np.ndarray, A: np.ndarray, deg: np.ndarray, sum_k2: float, sum_cong: int) -> float:
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    m = A[iu, iv] != 0
    e_sp = float(-J_VAL * np.sum(S[0, iu[m]].astype(np.int64) * S[0, iv[m]].astype(np.int64)))
    e_deg = float(LAM_VAL * np.sum((deg.astype(np.int64) - 4) ** 2))
    return e_sp + GAMMA_VAL * float(sum_k2) + e_deg + ETA_VAL * float(sum_cong)


def compute_theorem18_egf_table(max_n: int = 120) -> tuple[list[dict], bool]:
    """Compute exact reduced connected weight a_N = Z_conn/N! and total exponential-formula
    weight z_N = [x^N] exp(sum_{k>=18} a_k x^k) across all even N in [18, max_n], plus
    verify diagonal-6-q-0 for q=3..20 and universal upper bound a_N <= (5/2) sigma_1(N)/N.
    """
    m1: dict[int, Fraction] = {}
    t1_counts: dict[int, int] = {}
    diag6_all_ok = True
    ub_all_ok = True

    for n in range(16, max_n + 1, 2):
        seen: set[tuple] = set()
        tot = Fraction(0)
        cnt = 0
        for d in a01_census.candidates(n):
            if not d.bipartite or not d.admissible:
                continue
            G = a01_census.quotient(d)
            if len(G) != n or any(deg != 4 for _, deg in G.degree()):
                continue
            A = nx.to_numpy_array(G, nodelist=list(range(n)), dtype=np.int8)
            A_i = A.astype(np.int64)
            A2 = A_i @ A_i
            np.fill_diagonal(A2, 0)
            if int(np.max(A2)) > 2 or int(np.trace(A2 @ A_i)) != 0:
                continue
            iu, iv = np.triu_indices(n, k=1)
            cn = A2[iu, iv]
            if int(np.sum(cn * (cn - 1) // 2) // 2) != n:
                continue
            key, aut = a01_census.bliss(G)
            if key in seen:
                continue
            seen.add(key)
            tot += Fraction(1, int(aut))
            cnt += 1
        m1[n] = tot
        t1_counts[n] = cnt
        if n >= 18:
            sig_over_n = sum(Fraction(1, dv) for dv in range(1, n + 1) if n % dv == 0)
            if 2 * tot > Fraction(5, 2) * sig_over_n:
                ub_all_ok = False

    # Verify explicit diagonal-6-q-0 family for q = 3..20
    for q in range(3, 21):
        d = a01_surface.Deck("diagonal", (6, q, 0))
        G = a01_census.quotient(d)
        A = nx.to_numpy_array(G, nodelist=list(range(6 * q)), dtype=np.int8)
        _, _, _, _, sk2, sc, _ = _compute_full_state(A)
        _, aut = a01_census.bliss(G)
        if not (d.bipartite and int(aut) == 24 and sk2 < 1e-12 and sc == 0):
            diag6_all_ok = False

    # Exact EGF recursion: N * Z[N] = sum_{k=18..N} k * (2*m1[k]) * Z[N-k]
    Z = [Fraction(0)] * (max_n + 1)
    Z[0] = Fraction(1)
    for N in range(1, max_n + 1):
        s_acc = Fraction(0)
        for k in range(18, N + 1, 2):
            if m1.get(k, 0):
                s_acc += k * (2 * m1[k]) * Z[N - k]
        Z[N] = s_acc / N

    rows: list[dict] = []
    for N in range(18, max_n + 1, 2):
        a_n = 2 * m1[N]
        z_n = Z[N]
        p_conn = float(a_n / z_n) if z_n > 0 else 0.0
        sig_over_n = float(sum(Fraction(1, dv) for dv in range(1, N + 1) if N % dv == 0))
        rows.append(
            {
                "n": N,
                "t1_bip_classes": t1_counts[N],
                "a_n_frac": str(a_n),
                "a_n": float(a_n),
                "z_n": float(z_n),
                "p_eq_conn": p_conn,
                "p_eq_disc": 1.0 - p_conn,
                "ub_5half_sigma": 2.5 * sig_over_n,
            }
        )
    return rows, bool(diag6_all_ok and ub_all_ok)


def _snap_frame(stage: str, rd: int, T_val: float, A_cur: np.ndarray, S_cur: np.ndarray) -> dict:
    n = A_cur.shape[0]
    G = nx.from_numpy_array(A_cur)
    _, _, deg, kmat, _, sc, _ = _compute_full_state(A_cur)
    iu, iv = np.triu_indices(n, k=1)
    m = A_cur[iu, iv] != 0
    eu, ev = iu[m], iv[m]
    ks = kmat[eu, ev]
    comps = sorted(nx.connected_components(G), key=len, reverse=True)
    n_c = len(comps)
    lcc_sz = len(comps[0])
    # Clean 3D layout handling 1 or 2+ components side-by-side without blowing up scale
    if n_c == 1:
        pos = packed(positions(G))
    else:
        coords = np.zeros((n, 3), dtype=np.float64)
        for ci, comp in enumerate(comps):
            nodes = sorted(comp)
            sub_g = nx.convert_node_labels_to_integers(G.subgraph(nodes), ordering="sorted")
            sp = positions(sub_g) if len(nodes) > 1 else np.zeros((1, 3))
            offset_x = -0.82 if ci == 0 else (0.82 if ci == 1 else 0.0)
            offset_y = 0.0 if ci < 2 else 0.95
            for k_i, u in enumerate(nodes):
                coords[u] = sp[k_i] * 0.52 + np.array([offset_x, offset_y, 0.0])
        pos = packed(coords)
    e_gap = exact_energy(S_cur, A_cur, deg, float(np.sum(ks ** 2)), int(sc)) + 6.0 * n
    return {
        "stage": stage,
        "round": int(rd),
        "T": float(T_val),
        "positions": pos,
        "edges": [[int(u), int(v)] for u, v in zip(eu, ev)],
        "edge_flat": [bool(abs(kv) < 1e-9) for kv in ks],
        "spin0": [int(x) for x in S_cur[0]],
        "rms_kappa": float(np.sqrt(np.mean(ks ** 2))) if len(ks) else 0.0,
        "frac_flat": float(np.mean(np.abs(ks) < 1e-9)) if len(ks) else 0.0,
        "n_components": int(n_c),
        "lcc_size": int(lcc_sz),
        "is_bipartite": bool(nx.is_bipartite(G)),
        "energy_gap": round(float(e_gap), 3),
    }


def _run_pt_ladder(args: tuple[str, int, int, int, bool]) -> tuple[dict, np.ndarray, np.ndarray, dict | None]:
    full_speed()
    arm, n, seed, seed_int, rec_movie = args
    rng = np.random.default_rng(seed_int)
    R = len(TEMPS)

    As, Ss, A2s, adjs, degs, kmats, sk2s, scs, mes, sts = [], [], [], [], [], [], [], [], [], []
    if arm == "pt_from_two_tori":
        A_tori, S_tori = make_two_tori(n)
    else:
        A_tori, S_tori = None, None

    for r in range(R):
        if arm == "pt_from_er":
            A0 = make_unconstrained_er(n, rng)
            S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n))
        elif arm == "pt_from_two_lobe_er":
            A0 = make_two_lobe_er(n, rng)
            S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n))
        elif arm == "pt_from_two_tori":
            assert A_tori is not None and S_tori is not None
            A0 = A_tori.copy()
            S0 = S_tori.copy()
        else:
            raise ValueError(arm)
        A2, adj, deg, kmat, sk2, sc, me = _compute_full_state(A0)
        As.append(A0); Ss.append(S0); A2s.append(A2); adjs.append(adj); degs.append(deg)
        kmats.append(kmat); sk2s.append(float(sk2)); scs.append(int(sc)); mes.append(int(me))
        sts.append(np.uint64(rng.integers(1, 2**63 - 1, dtype=np.uint64)))

    init_G = nx.from_numpy_array(As[0])
    init_n_components = int(nx.number_connected_components(init_G))
    init_lcc_frac = float(max(len(c) for c in nx.connected_components(init_G)) / n)
    init_energy_gap = float(exact_energy(Ss[0], As[0], degs[0], sk2s[0], scs[0]) + 6.0 * n)

    movie_frames: list[dict] = []
    snap_rounds = {0, 10, 25, 50, 80, 120, 160, 200, 239}
    if rec_movie:
        movie_frames.append(_snap_frame("init", 0, TEMPS[0], As[0], Ss[0]))

    rep_id = list(range(R))
    rep_dir = [0] * R
    rep_dir[0] = 1
    rep_dir[-1] = -1
    round_trips = 0
    swap_prop = np.zeros(R - 1, dtype=np.int64)
    swap_acc = np.zeros(R - 1, dtype=np.int64)
    cold_conn_samples: list[int] = []
    t052_conn_samples: list[int] = []
    cold_gap_samples: list[float] = []

    for rd in range(N_ROUNDS):
        for r in range(R):
            T = TEMPS[r]
            if T >= 0.90:
                p_ad, p_loc = 0.35, 0.50
            elif T >= 0.60:
                p_ad, p_loc = 0.06, 0.84
            else:
                p_ad, p_loc = 0.01, 0.94
            sk2, sc, me, _, _, st = _run_stage_free_numba(
                Ss[r], As[r], A2s[r], adjs[r], degs[r], kmats[r],
                sk2s[r], scs[r], mes[r],
                J_VAL, MU_VAL, GAMMA_VAL, LAM_VAL, ETA_VAL, T,
                STEPS_PER_ROUND, SPIN_PICKS, WOLFF_EVERY, p_ad, p_loc, sts[r],
            )
            sk2s[r], scs[r], mes[r], sts[r] = float(sk2), int(sc), int(me), np.uint64(st)

        Es = [exact_energy(Ss[r], As[r], degs[r], sk2s[r], scs[r]) for r in range(R)]
        parity = rd & 1
        for r in range(parity, R - 1, 2):
            swap_prop[r] += 1
            log_a = ((1.0 / TEMPS[r]) - (1.0 / TEMPS[r + 1])) * (Es[r] - Es[r + 1])
            if log_a >= 0.0 or rng.random() < math.exp(log_a):
                swap_acc[r] += 1
                for lst in (As, Ss, A2s, adjs, degs, kmats, sk2s, scs, mes, Es, rep_id):
                    lst[r], lst[r + 1] = lst[r + 1], lst[r]

        if rep_dir[rep_id[0]] == -1:
            round_trips += 1
            rep_dir[rep_id[0]] = 1
        elif rep_dir[rep_id[0]] == 0:
            rep_dir[rep_id[0]] = 1
        if rep_dir[rep_id[-1]] == 1:
            rep_dir[rep_id[-1]] = -1
        elif rep_dir[rep_id[-1]] == 0:
            rep_dir[rep_id[-1]] = -1

        if rd >= N_ROUNDS // 2 and (rd % 10 == 0):
            cold_conn_samples.append(int(nx.is_connected(nx.from_numpy_array(As[0]))))
            t052_conn_samples.append(int(nx.is_connected(nx.from_numpy_array(As[3]))))
            cold_gap_samples.append(float(Es[0] + 6.0 * n))

        if rec_movie and (rd in snap_rounds) and rd > 0:
            movie_frames.append(_snap_frame(f"rd_{rd}", rd, TEMPS[0], As[0], Ss[0]))

    # Short terminal quench on coldest replica
    for tq in (0.12, 0.04):
        sk2, sc, me, _, _, st = _run_stage_free_numba(
            Ss[0], As[0], A2s[0], adjs[0], degs[0], kmats[0],
            sk2s[0], scs[0], mes[0],
            J_VAL, MU_VAL, GAMMA_VAL, LAM_VAL, ETA_VAL, tq,
            QUENCH_STEPS, SPIN_PICKS, WOLFF_EVERY, 0.002, 0.968, sts[0],
        )
        sk2s[0], scs[0], mes[0], sts[0] = float(sk2), int(sc), int(me), np.uint64(st)

    A_fin = As[0]
    S_fin = Ss[0]
    if rec_movie:
        movie_frames.append(_snap_frame("quench", N_ROUNDS, 0.04, A_fin, S_fin))

    # Full exact terminal observables
    _, _, deg_ex, kmat_ex, sk2_ex, sc_ex, m_ex = _compute_full_state(A_fin)
    G_fin = nx.from_numpy_array(A_fin)
    comps = list(nx.connected_components(G_fin))
    n_comps = len(comps)
    lcc_size = max(len(c) for c in comps)
    lcc_frac = float(lcc_size / n)
    is_conn = (n_comps == 1)
    iu, iv = np.triu_indices(n, k=1)
    emask = A_fin[iu, iv] != 0
    ks = kmat_ex[iu[emask], iv[emask]]
    e_fin = exact_energy(S_fin, A_fin, deg_ex, float(sk2_ex), int(sc_ex))
    e_gap = float(e_fin + 6.0 * n)
    rms_k = float(np.sqrt(np.mean(ks ** 2))) if len(ks) else 0.0
    frac_flat = float(np.mean(np.abs(ks) < 1e-9)) if len(ks) else 0.0
    tri, sq = count_triangles_and_squares(A_fin)
    f2sq, fgt2 = count_edge_square_multiplicities(A_fin)
    bip = bool(nx.is_bipartite(G_fin))
    nc = int(nx.node_connectivity(G_fin)) if is_conn else 0
    mean_d = float(nx.average_shortest_path_length(G_fin)) if is_conn else float("nan")
    rw = compute_reeb_1width(G_fin)
    spec = exact_local_spectral_dims(A_fin)
    thr = 8 if n == 48 else 10
    if is_conn:
        bal_cut, bal_lb, bal_cert = exact_min_bisection_milp(A_fin, threshold=thr)
    else:
        bal_cut, bal_lb, bal_cert = 0, 0, True

    sb_surf, sb_ori = classify_flat_surface_strict(A_fin)
    perf_surf = bool(sb_surf and bip and abs(e_gap) < 1e-9)
    a01_key, a01_shape = "", ""
    if sb_surf:
        deck = a01_surface.classify(G_fin)
        a01_key = deck.key
        a01_shape = str(a01_surface.shape(deck.n, deck.systole))

    swap_rates = swap_acc / np.maximum(1, swap_prop)
    row = {
        "arm": arm,
        "n": int(n),
        "seed": int(seed),
        "init_n_components": init_n_components,
        "init_lcc_frac": init_lcc_frac,
        "init_energy_gap": init_energy_gap,
        "cold_conn_frac": float(np.mean(cold_conn_samples)),
        "t052_conn_frac": float(np.mean(t052_conn_samples)),
        "cold_mean_gap": float(np.mean(cold_gap_samples)),
        "round_trips": int(round_trips),
        "min_swap_acc": float(np.min(swap_rates)),
        "med_swap_acc": float(np.median(swap_rates)),
        "n_components": int(n_comps),
        "lcc_size": int(lcc_size),
        "lcc_frac": lcc_frac,
        "is_connected": bool(is_conn),
        "n_edges": int(m_ex),
        "mean_deg": float(np.mean(deg_ex)),
        "frac_deg4": float(np.mean(deg_ex == 4)),
        "final_energy": e_fin,
        "energy_gap_to_min": e_gap,
        "sum_cong": int(sc_ex),
        "rms_kappa": rms_k,
        "frac_flat_edges": frac_flat,
        "triangles": int(tri),
        "squares": int(sq),
        "frac_edges_in_2sq": f2sq,
        "frac_edges_in_gt2_sq": fgt2,
        "odd_cycle_free": bip,
        "node_connectivity": nc,
        "bal_cut": int(bal_cut),
        "bal_cut_dual_lb": int(bal_lb),
        "bal_cut_certified": bool(bal_cert),
        "mean_dist": mean_d,
        "reeb_1width": int(rw),
        "spin_blind_flat_surface": bool(sb_surf),
        "perfect_flat_surface": perf_surf,
        "a01_key": a01_key,
        "a01_shape": a01_shape,
        **spec,
    }
    movie_obj = {"arm": arm, "n": n, "seed": seed, "frames": movie_frames} if rec_movie else None
    return row, A_fin, S_fin, movie_obj


def main() -> None:
    full_speed()
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Exact Theorem 18 EGF table (N = 18..120)
    egf_rows, theorem18_checks_ok = compute_theorem18_egf_table(120)
    pd.DataFrame(egf_rows).to_csv(OUT_DIR / "theorem18_egf_table.csv", index=False)

    # 2. 36 unconstrained PT ladders (longest-job-first: N=64 before N=48)
    master_ss = np.random.SeedSequence([52052, 109])
    children = master_ss.spawn(len(ARMS) * len(N_LIST) * N_SEEDS)
    jobs = []
    idx = 0
    for arm in ARMS:
        for n in N_LIST:
            for seed in range(N_SEEDS):
                s_int = int(children[idx].generate_state(1, dtype=np.uint64)[0])
                idx += 1
                rec = bool(n == 48 and seed == 0 and arm in ("pt_from_two_lobe_er", "pt_from_two_tori"))
                jobs.append((arm, n, seed, s_int, rec))
    # Sort N=64 first for optimal parallel load balance
    jobs_exec = sorted(jobs, key=lambda x: -x[1])

    max_workers = min(18, os.cpu_count() or 12)
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        results = list(ex.map(_run_pt_ladder, jobs_exec))

    rows: list[dict] = []
    npz_dict: dict[str, np.ndarray] = {}
    movie_data: dict = {"experiment": "EXP-052", "n": 48, "seed": 0, "arms": {}}
    for row, A, S, m_obj in results:
        rows.append(row)
        tag = f"{row['arm']}_N{row['n']}_s{row['seed']}"
        npz_dict[f"A_{tag}"] = A
        npz_dict[f"S_{tag}"] = S
        if m_obj is not None:
            movie_data["arms"][row["arm"]] = m_obj

    df = pd.DataFrame(rows).sort_values(["arm", "n", "seed"]).reset_index(drop=True)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_dict)
    (OUT_DIR / "pt_fusion_movie_data.json").write_text(json.dumps(movie_data, indent=2), encoding="utf-8")

    # Aggregates
    agg: dict[str, dict] = {}
    for arm in ARMS:
        for n in N_LIST:
            sub = df[(df["arm"] == arm) & (df["n"] == n)]
            key = f"{arm}_N{n}"
            agg[key] = {
                "arm": arm,
                "n": int(n),
                "n_seeds": N_SEEDS,
                "final_single_comp_count": int(sub["is_connected"].sum()),
                "final_two_comp_count": int((sub["n_components"] == 2).sum()),
                "bipartite_count": int(sub["odd_cycle_free"].sum()),
                "perfect_flat_surface_count": int(sub["perfect_flat_surface"].sum()),
                "cold_conn_frac_mean": float(sub["cold_conn_frac"].mean()),
                "t052_conn_frac_mean": float(sub["t052_conn_frac"].mean()),
                "cold_mean_gap_mean": float(sub["cold_mean_gap"].mean()),
                "round_trips_mean": float(sub["round_trips"].mean()),
                "min_swap_acc_mean": float(sub["min_swap_acc"].mean()),
                "med_swap_acc_mean": float(sub["med_swap_acc"].mean()),
                "frac_flat_edges_mean": float(sub["frac_flat_edges"].mean()),
                "d_s_loc_15_mean": float(sub["d_s_loc_15"].mean()),
                "reeb_1width_mean": float(sub["reeb_1width"].mean()),
                "min_bal_cut_dual_lb": int(sub["bal_cut_dual_lb"].min()),
            }

    # Gate H088a: exact Theorem 18 EGF table
    egf_map = {r["n"]: r for r in egf_rows}
    g1_checks = {
        "n18_24_32_100pct": all(abs(egf_map[k]["p_eq_conn"] - 1.0) < 1e-12 for k in (18, 24, 32)),
        "n48_band": 0.85 <= egf_map[48]["p_eq_conn"] <= 0.86,
        "n64_band": 0.62 <= egf_map[64]["p_eq_conn"] <= 0.63,
        "n96_lt_040": egf_map[96]["p_eq_conn"] < 0.40,
        "n120_lt_030": egf_map[120]["p_eq_conn"] < 0.30,
        "theorem18_diag6_and_ub_all_ok": theorem18_checks_ok,
    }
    h088a_pass = all(g1_checks.values())

    # Gate H088b: spontaneous macro-fusion & PT mixing
    g2_checks: dict[str, bool] = {}
    for n in N_LIST:
        er = agg[f"pt_from_er_N{n}"]
        tl = agg[f"pt_from_two_lobe_er_N{n}"]
        g2_checks[f"n{n}_tl_conn_ge95"] = tl["cold_conn_frac_mean"] >= 0.95
        g2_checks[f"n{n}_tl_fin_single_6"] = tl["final_single_comp_count"] == 6
        g2_checks[f"n{n}_er_mix_ok"] = er["min_swap_acc_mean"] >= 0.20 and er["med_swap_acc_mean"] >= 0.40 and er["round_trips_mean"] >= 3.0
        g2_checks[f"n{n}_tl_mix_ok"] = tl["min_swap_acc_mean"] >= 0.20 and tl["med_swap_acc_mean"] >= 0.40 and tl["round_trips_mean"] >= 3.0
        g2_checks[f"n{n}_conv_conn"] = abs(tl["cold_conn_frac_mean"] - er["cold_conn_frac_mean"]) <= 0.05
        g2_checks[f"n{n}_conv_gap"] = abs(tl["cold_mean_gap_mean"] - er["cold_mean_gap_mean"]) <= 3.0
        g2_checks[f"n{n}_tl_geom_ok"] = (
            tl["bipartite_count"] == 6
            and tl["frac_flat_edges_mean"] >= 0.85
            and tl["d_s_loc_15_mean"] >= 1.70
            and tl["reeb_1width_mean"] >= 5.50
        )
    h088b_pass = all(g2_checks.values())

    # Gate H088c: first-order two-universe hysteresis
    g3_checks: dict[str, bool] = {}
    pool_n10, pool_n01 = 0, 0
    for n in N_LIST:
        tl = agg[f"pt_from_two_lobe_er_N{n}"]
        tt = agg[f"pt_from_two_tori_N{n}"]
        g3_checks[f"n{n}_tt_conn_le15"] = tt["cold_conn_frac_mean"] <= 0.15
        g3_checks[f"n{n}_tt_two_comp_ge5"] = tt["final_two_comp_count"] >= 5
        g3_checks[f"n{n}_tt_gap_le1"] = tt["cold_mean_gap_mean"] <= 1.0
        g3_checks[f"n{n}_tt_rt_collapse"] = tt["round_trips_mean"] < 0.5 * tl["round_trips_mean"]
        s_tl = df[(df["arm"] == "pt_from_two_lobe_er") & (df["n"] == n)].sort_values("seed")["cold_conn_frac"].to_numpy()
        s_tt = df[(df["arm"] == "pt_from_two_tori") & (df["n"] == n)].sort_values("seed")["cold_conn_frac"].to_numpy()
        pool_n10 += int(np.sum((s_tl > 0.5) & (s_tt < 0.5)))
        pool_n01 += int(np.sum((s_tl < 0.5) & (s_tt > 0.5)))
    pool_p = float(binomtest(pool_n10, pool_n10 + pool_n01, 0.5, alternative="greater").pvalue) if (pool_n10 + pool_n01) > 0 else 1.0
    g3_checks["pooled_hysteresis_p_lt_0001"] = pool_p < 0.001
    h088c_pass = all(g3_checks.values())

    runtime = round(time.perf_counter() - t0, 2)
    summary = {
        "experiment": "EXP-052",
        "seed_stream": [52052, 109],
        "runtime_seconds": runtime,
        "config": {
            "n_list": list(N_LIST),
            "n_seeds": N_SEEDS,
            "arms": list(ARMS),
            "temps": TEMPS,
            "n_rounds": N_ROUNDS,
            "steps_per_round": STEPS_PER_ROUND,
            "quench_steps_per_stage": QUENCH_STEPS,
            "unconstrained_connectivity": True,
        },
        "theorem18_highlights": {
            f"N{k}": {"p_eq_conn": egf_map[k]["p_eq_conn"], "p_eq_disc": egf_map[k]["p_eq_disc"]}
            for k in (18, 24, 32, 36, 48, 64, 72, 80, 96, 120)
        },
        "aggregates": agg,
        "hysteresis_paired": {"n10": pool_n10, "n01": pool_n01, "exact_sign_test_p": pool_p},
        "gates": {
            "H088a_exact_equilibrium_fission_theorem18_table": {"passed": h088a_pass, "checks": g1_checks},
            "H088b_spontaneous_macro_fusion_and_pt_mixing_from_two_lobe_er": {"passed": h088b_pass, "checks": g2_checks},
            "H088c_first_order_two_universe_hysteresis_vs_disordered_fusion": {"passed": h088c_pass, "checks": g3_checks},
        },
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"EXP-052 complete in {runtime:.2f}s | "
        f"N48 conn(er/tl/tt)=({agg['pt_from_er_N48']['cold_conn_frac_mean']:.2f}/{agg['pt_from_two_lobe_er_N48']['cold_conn_frac_mean']:.2f}/{agg['pt_from_two_tori_N48']['cold_conn_frac_mean']:.2f}) "
        f"rt=({agg['pt_from_er_N48']['round_trips_mean']:.1f}/{agg['pt_from_two_lobe_er_N48']['round_trips_mean']:.1f}/{agg['pt_from_two_tori_N48']['round_trips_mean']:.1f}) | "
        f"N64 conn(er/tl/tt)=({agg['pt_from_er_N64']['cold_conn_frac_mean']:.2f}/{agg['pt_from_two_lobe_er_N64']['cold_conn_frac_mean']:.2f}/{agg['pt_from_two_tori_N64']['cold_conn_frac_mean']:.2f}) "
        f"rt=({agg['pt_from_er_N64']['round_trips_mean']:.1f}/{agg['pt_from_two_lobe_er_N64']['round_trips_mean']:.1f}/{agg['pt_from_two_tori_N64']['round_trips_mean']:.1f}) | "
        f"hysteresis_p={pool_p:.2e} | gates=({h088a_pass}, {h088b_pass}, {h088c_pass})"
    )


if __name__ == "__main__":
    main()
