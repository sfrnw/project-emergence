"""EXP-066c: Beyond-N=64 Self-Wiring Scaling (N = 48, 64, 80), Strictly-Local Exact Flat 2D
Sheet Closure, and the Defect-Healing Memory-Erasure Wall (80 Paired Runs).

Pre-registered in experiments/EXP-066c/SPECIFICATION.md (frozen before code and data).
Companion Lean 4.37.1 machine-verified theorem:
  mathematics/lean/EmergenceProofs/FlatSheetLocalBarrier.lean (7 kernel-verified theorems)
Fresh disjoint seed stream: np.random.SeedSequence([660663, 149]).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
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
os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(os.environ.get("TEMP", "C:/Temp")) / "numba_cache_exp066"))

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit
from scipy.stats import binomtest, spearmanr, ttest_ind

import run_exp066 as base
from run_exp066 import (
    _compute_full_state_fast,
    _exact_orc_edge_fast,
    _rng_next,
    _rng_u01,
    _toggle_fast,
)
import surface as a01_surface

OUT_DIR = ROOT / "results" / "EXP-066c"
SEED_STREAM = (660663, 149)
N_LIST_COOL = (48, 64, 80)
N_LIST_HEAL = (48, 64)
N_SEEDS = 8
MAX_WORKERS = 4
SHUF_REPS = 10

# Frozen Phase-1 parameters (identical to EXP-066b interior band)
P1_ALPHA = 14.0
P1_ETA = 4.0
FAMILIES: list[tuple[str, float, float]] = [
    ("af_plaq", -108.0, 45.0),
    ("af_ablate_b0", -98.0, 0.0),
]

# Frozen Phase-2 zero-target-4 strictly-local parameters (unique symmetric midpoint r = |J2|/alpha = 7)
P2_J2 = -28.0
P2_ALPHA = 4.0
P2_GAMMA = 10.0
P2_ETA = 2.0

# Frozen constant-T healing parameters
HEAL_CONFIG: dict[int, tuple[float, int]] = {
    48: (0.32, 6_000_000),
    64: (0.38, 10_000_000),
}
HEAL_SPIN_PICKS = 1
HEAL_P2HOP = 0.002
HEAL_P3HOP = 0.020
HEAL_CHUNK = 500_000


def build_cool_schedule(n: int) -> list[tuple[str, float, int, float, float]]:
    """Linearly scaled EXP-066b cool strictly-local Phase-2 schedule for N in {48, 64, 80}."""
    scale = float(n) / 48.0
    return [
        ("p2_s1", 0.14, int(round(3500.0 * scale)), 0.12, 0.28),
        ("p2_s2", 0.09, int(round(4000.0 * scale)), 0.08, 0.22),
        ("p2_final", 0.04, int(round(3500.0 * scale)), 0.04, 0.12),
    ]


@njit(cache=True)
def _eval_local_orc_early_abort(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray,
    kmat: np.ndarray, u_list: np.ndarray, n_u: int, seen_e: np.ndarray,
    stamp: int, rem_u: np.ndarray, rem_v: np.ndarray, n_rem: int,
    aff_u: np.ndarray, aff_v: np.ndarray, aff_k: np.ndarray,
    max_dk2: float,
) -> tuple[float, int, bool]:
    """Exact local ORC delta with sound early abort (nk^2 >= 0 on every remaining edge)."""
    n_aff = 0
    rem_old_k2 = 0.0
    d_k2 = 0.0
    for r in range(n_rem):
        ok = kmat[rem_u[r], rem_v[r]]
        d_k2 -= ok * ok
    for idx in range(n_u):
        x = u_list[idx]
        dx = deg[x]
        for j in range(dx):
            y = adj[x, j]
            a = x if x < y else y
            b = y if x < y else x
            if seen_e[a, b] != stamp:
                seen_e[a, b] = stamp
                aff_u[n_aff] = a
                aff_v[n_aff] = b
                ok = kmat[a, b]
                rem_old_k2 += ok * ok
                n_aff += 1
    if d_k2 - rem_old_k2 > max_dk2:
        return 0.0, n_aff, False
    for i in range(n_aff):
        a = aff_u[i]
        b = aff_v[i]
        ok = kmat[a, b]
        ok2 = ok * ok
        nk = _exact_orc_edge_fast(A, A2, adj, deg, a, b)
        aff_k[i] = nk
        d_k2 += nk * nk - ok2
        rem_old_k2 -= ok2
        if d_k2 - rem_old_k2 > max_dk2:
            return 0.0, n_aff, False
    return d_k2, n_aff, True


@njit(cache=True)
def run_strictly_local_fast(
    S: np.ndarray, A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray,
    kmat: np.ndarray, sum_k2: float, sum_cong: int,
    J: float, alpha_w: float, gamma: float, eta: float, T: float,
    n_steps: int, spin_picks: int, p_2hop: float, p_3hop: float,
    seed_u64: np.uint64, stop_on_flat: bool,
) -> tuple[float, int, int, int, int, int, int, np.uint64]:
    """100% strictly local radius-<=3 MCMC (L2 + L3 + LS + radius-1 single-spin heat-bath)
    with exact early-abort curvature evaluation.
    ZERO global moves, ZERO Tarjan/BFS, ZERO Wolff clusters, ZERO target-degree integer.
    Returns (sum_k2, sum_cong, acc_add, acc_del, acc_ls, steps_done, hit_flat, next_seed).
    """
    q = S.shape[0]
    n = A.shape[0]
    m_max = n * (n - 1) // 2
    inv_T = 1.0 / T
    inv_gamma = 1.0 / gamma if gamma > 0.0 else 0.0
    state = np.uint64(seed_u64)
    in_U = np.zeros(n, dtype=np.int32)
    u_list = np.empty(n, dtype=np.int32)
    seen_e = np.zeros((n, n), dtype=np.int32)
    stamp = 0
    rem_u = np.empty(2, dtype=np.int32)
    rem_v = np.empty(2, dtype=np.int32)
    aff_u = np.empty(m_max, dtype=np.int32)
    aff_v = np.empty(m_max, dtype=np.int32)
    aff_k = np.empty(m_max, dtype=np.float64)
    acc_add = 0
    acc_del = 0
    acc_ls = 0
    p_cut_3hop = p_2hop + p_3hop
    slack = 1e-11

    for step_idx in range(n_steps):
        if J != 0.0 and spin_picks > 0:
            for _sp in range(spin_picks):
                state, rv = _rng_next(state)
                vi = int(np.int64(rv % np.uint64(n)))
                dvi = deg[vi]
                for al in range(q):
                    h = 0
                    for k in range(dvi):
                        h += S[al, adj[vi, k]]
                    x = 2.0 * J * float(h) * inv_T
                    if x >= 40.0:
                        p_plus = 1.0
                    elif x <= -40.0:
                        p_plus = 0.0
                    elif x >= 0.0:
                        p_plus = 1.0 / (1.0 + math.exp(-x))
                    else:
                        ex = math.exp(x)
                        p_plus = ex / (1.0 + ex)
                    state, u01 = _rng_u01(state)
                    S[al, vi] = 1 if u01 < p_plus else -1

        state, u_move = _rng_u01(state)
        if u_move < p_cut_3hop:
            if u_move < p_2hop:
                state, rz = _rng_next(state)
                z = int(np.int64(rz % np.uint64(n)))
                dz = deg[z]
                if dz < 2:
                    continue
                state, ra = _rng_next(state)
                ia = int(np.int64(ra % np.uint64(dz)))
                state, rb = _rng_next(state)
                ib = int(np.int64(rb % np.uint64(dz - 1)))
                if ib >= ia:
                    ib += 1
                u = adj[z, ia]
                v = adj[z, ib]
            else:
                state, rz1 = _rng_next(state)
                z1 = int(np.int64(rz1 % np.uint64(n)))
                dz1 = deg[z1]
                if dz1 < 2:
                    continue
                state, ra = _rng_next(state)
                ia = int(np.int64(ra % np.uint64(dz1)))
                state, rz2 = _rng_next(state)
                iz2 = int(np.int64(rz2 % np.uint64(dz1 - 1)))
                if iz2 >= ia:
                    iz2 += 1
                u = adj[z1, ia]
                z2 = adj[z1, iz2]
                dz2 = deg[z2]
                if dz2 < 2:
                    continue
                state, rb = _rng_next(state)
                ib = int(np.int64(rb % np.uint64(dz2 - 1)))
                v = adj[z2, ib]
                if v == z1:
                    v = adj[z2, dz2 - 1]
                if v == u:
                    continue
            if u > v:
                u, v = v, u
            state, u_acc = _rng_u01(state)
            dH_lim = -T * math.log(u_acc) if u_acc > 1e-300 else 1e30

            dot = 0
            if J != 0.0:
                for al in range(q):
                    dot += S[al, u] * S[al, v]
            du0 = deg[u]
            dv0 = deg[v]
            if A[u, v] == 0:
                d_base = -J * float(dot) + alpha_w * float(du0 + dv0)
                if gamma > 0.0 and (d_base - gamma * sum_k2 > dH_lim + slack):
                    continue
                d_cong = _toggle_fast(A, A2, adj, deg, u, v, 1)
                d_nonk = d_base + eta * float(d_cong)
                if gamma > 0.0:
                    max_dk2 = (dH_lim - d_nonk) * inv_gamma + slack
                    stamp += 1
                    n_u = 0
                    in_U[u] = stamp; u_list[n_u] = u; n_u += 1
                    in_U[v] = stamp; u_list[n_u] = v; n_u += 1
                    for k in range(deg[u]):
                        w = adj[u, k]
                        if in_U[w] != stamp:
                            in_U[w] = stamp; u_list[n_u] = w; n_u += 1
                    for k in range(deg[v]):
                        w = adj[v, k]
                        if in_U[w] != stamp:
                            in_U[w] = stamp; u_list[n_u] = w; n_u += 1
                    d_k2, n_aff, ok = _eval_local_orc_early_abort(
                        A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 0,
                        aff_u, aff_v, aff_k, max_dk2,
                    )
                else:
                    d_k2 = 0.0; n_aff = 0; ok = True
                if ok and (d_nonk + gamma * d_k2 <= dH_lim):
                    sum_cong += d_cong
                    if gamma > 0.0:
                        sum_k2 += d_k2
                        for idx in range(n_aff):
                            ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                            kmat[ai, bi] = ki; kmat[bi, ai] = ki
                    acc_add += 1
                    if stop_on_flat and sum_cong == 0 and sum_k2 < 1e-8:
                        return sum_k2, sum_cong, acc_add, acc_del, acc_ls, step_idx + 1, 1, state
                else:
                    _toggle_fast(A, A2, adj, deg, u, v, -1)
            else:
                d_base = J * float(dot) - alpha_w * float((du0 - 1) + (dv0 - 1))
                if gamma > 0.0 and (d_base - gamma * sum_k2 > dH_lim + slack):
                    continue
                d_cong = _toggle_fast(A, A2, adj, deg, u, v, -1)
                d_nonk = d_base + eta * float(d_cong)
                if gamma > 0.0:
                    max_dk2 = (dH_lim - d_nonk) * inv_gamma + slack
                    stamp += 1
                    n_u = 0
                    in_U[u] = stamp; u_list[n_u] = u; n_u += 1
                    in_U[v] = stamp; u_list[n_u] = v; n_u += 1
                    for k in range(deg[u]):
                        w = adj[u, k]
                        if in_U[w] != stamp:
                            in_U[w] = stamp; u_list[n_u] = w; n_u += 1
                    for k in range(deg[v]):
                        w = adj[v, k]
                        if in_U[w] != stamp:
                            in_U[w] = stamp; u_list[n_u] = w; n_u += 1
                    rem_u[0] = u; rem_v[0] = v
                    d_k2, n_aff, ok = _eval_local_orc_early_abort(
                        A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 1,
                        aff_u, aff_v, aff_k, max_dk2,
                    )
                else:
                    d_k2 = 0.0; n_aff = 0; ok = True
                if ok and (d_nonk + gamma * d_k2 <= dH_lim):
                    sum_cong += d_cong
                    if gamma > 0.0:
                        sum_k2 += d_k2
                        kmat[u, v] = 0.0; kmat[v, u] = 0.0
                        for idx in range(n_aff):
                            ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                            kmat[ai, bi] = ki; kmat[bi, ai] = ki
                    acc_del += 1
                    if stop_on_flat and sum_cong == 0 and sum_k2 < 1e-8:
                        return sum_k2, sum_cong, acc_add, acc_del, acc_ls, step_idx + 1, 1, state
                else:
                    _toggle_fast(A, A2, adj, deg, u, v, 1)
        else:
            state, rz = _rng_next(state)
            z = int(np.int64(rz % np.uint64(n)))
            dz = deg[z]
            if dz < 2:
                continue
            state, ra = _rng_next(state)
            ia = int(np.int64(ra % np.uint64(dz)))
            state, rb = _rng_next(state)
            ib = int(np.int64(rb % np.uint64(dz - 1)))
            if ib >= ia:
                ib += 1
            a = adj[z, ia]; b = adj[z, ib]
            da = deg[a]; db = deg[b]
            if da < 2 or db < 2:
                continue
            state, rc = _rng_next(state)
            ic = int(np.int64(rc % np.uint64(da - 1)))
            c = adj[a, ic]
            if c == z:
                c = adj[a, da - 1]
            state, rd = _rng_next(state)
            id_ = int(np.int64(rd % np.uint64(db - 1)))
            d = adj[b, id_]
            if d == z:
                d = adj[b, db - 1]
            if c == b or d == a or c == d or A[a, d] != 0 or A[b, c] != 0:
                continue
            u, v, x, y = a, c, d, b
            state, u_acc = _rng_u01(state)
            dH_lim = -T * math.log(u_acc) if u_acc > 1e-300 else 1e30

            d_spin = 0.0
            if J != 0.0:
                dd = 0
                for al in range(q):
                    dd += (
                        S[al, u] * S[al, x] + S[al, v] * S[al, y]
                        - S[al, u] * S[al, v] - S[al, x] * S[al, y]
                    )
                d_spin = -J * float(dd)
            if gamma > 0.0 and (d_spin - gamma * sum_k2 > dH_lim + slack):
                continue
            d_cong = (
                _toggle_fast(A, A2, adj, deg, u, v, -1)
                + _toggle_fast(A, A2, adj, deg, x, y, -1)
                + _toggle_fast(A, A2, adj, deg, u, x, 1)
                + _toggle_fast(A, A2, adj, deg, v, y, 1)
            )
            d_nonk = d_spin + eta * float(d_cong)
            if gamma > 0.0:
                max_dk2 = (dH_lim - d_nonk) * inv_gamma + slack
                stamp += 1
                n_u = 0
                for base_v in (u, v, x, y):
                    if in_U[base_v] != stamp:
                        in_U[base_v] = stamp; u_list[n_u] = base_v; n_u += 1
                    dbv = deg[base_v]
                    for k in range(dbv):
                        w = adj[base_v, k]
                        if in_U[w] != stamp:
                            in_U[w] = stamp; u_list[n_u] = w; n_u += 1
                rem_u[0] = u; rem_v[0] = v; rem_u[1] = x; rem_v[1] = y
                d_k2, n_aff, ok = _eval_local_orc_early_abort(
                    A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 2,
                    aff_u, aff_v, aff_k, max_dk2,
                )
            else:
                d_k2 = 0.0; n_aff = 0; ok = True
            if ok and (d_nonk + gamma * d_k2 <= dH_lim):
                sum_cong += d_cong
                if gamma > 0.0:
                    sum_k2 += d_k2
                    kmat[u, v] = 0.0; kmat[v, u] = 0.0; kmat[x, y] = 0.0; kmat[y, x] = 0.0
                    for idx in range(n_aff):
                        ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                        kmat[ai, bi] = ki; kmat[bi, ai] = ki
                acc_ls += 1
                if stop_on_flat and sum_cong == 0 and sum_k2 < 1e-8:
                    return sum_k2, sum_cong, acc_add, acc_del, acc_ls, step_idx + 1, 1, state
            else:
                _toggle_fast(A, A2, adj, deg, v, y, -1)
                _toggle_fast(A, A2, adj, deg, u, x, -1)
                _toggle_fast(A, A2, adj, deg, x, y, 1)
                _toggle_fast(A, A2, adj, deg, u, v, 1)

    return sum_k2, sum_cong, acc_add, acc_del, acc_ls, n_steps, 0, state


def warmup_kernels() -> None:
    """Compile and warm up Numba kernels once before launching worker processes."""
    base.warmup_numba()
    A_w = np.zeros((6, 6), dtype=np.int8)
    for i in range(6):
        A_w[i, (i + 1) % 6] = 1
        A_w[(i + 1) % 6, i] = 1
    S_w = np.array([[1, -1, 1, -1, 1, -1]], dtype=np.int8)
    A2_w, adj_w, deg_w, kmat_w, sk2_w, sc_w, _ = _compute_full_state_fast(A_w)
    run_strictly_local_fast(
        S_w, A_w, A2_w, adj_w, deg_w, kmat_w, float(sk2_w), int(sc_w),
        P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA, 0.32, 10, 1, 0.002, 0.020, np.uint64(12345), True,
    )


def compute_geometric_memory(
    A1: np.ndarray, S1: np.ndarray, A: np.ndarray
) -> tuple[float, float, float, float]:
    """Compute mesoscopic metric correlation rho_S(D_A1, D_A), p-value,
    mean_dA1_of_A_edges, and odd_null_dA1.
    """
    n = A1.shape[0]
    G1 = nx.from_numpy_array(A1)
    G2 = nx.from_numpy_array(A)
    if not (nx.is_connected(G1) and nx.is_connected(G2)):
        return float("nan"), float("nan"), float("nan"), float("nan")
    D1 = dict(nx.all_pairs_shortest_path_length(G1))
    D2 = dict(nx.all_pairs_shortest_path_length(G2))
    d1_vec: list[int] = []
    d2_vec: list[int] = []
    edge_d1: list[int] = []
    odd_d1: list[int] = []
    s1 = S1[0]
    for u in range(n):
        du1 = D1[u]
        du2 = D2[u]
        su = int(s1[u])
        for v in range(u + 1, n):
            dv1 = int(du1[v])
            d1_vec.append(dv1)
            d2_vec.append(int(du2[v]))
            if su != int(s1[v]):
                odd_d1.append(dv1)
            if A[u, v] != 0:
                edge_d1.append(dv1)
    sp = spearmanr(d1_vec, d2_vec)
    rho = float(sp.statistic)
    pval = float(sp.pvalue)
    mean_edge_d1 = float(np.mean(edge_d1)) if edge_d1 else float("nan")
    mean_odd_d1 = float(np.mean(odd_d1)) if odd_d1 else float("nan")
    return rho, pval, mean_edge_d1, mean_odd_d1


def evaluate_terminal_graph(
    arm: str, family: str, mode: str, n: int, seed: int,
    W0: np.ndarray, A1: np.ndarray, S1: np.ndarray, p1_stats: dict,
    A: np.ndarray, S: np.ndarray,
    tot_add: int, tot_del: int, tot_ls: int,
    steps_done: int, closed_step: int, p2_seconds: float,
    sh2_bip_ss: np.random.SeedSequence, sh2_gen_ss: np.random.SeedSequence,
) -> dict:
    """Compute exact terminal metrics, shuffled nulls, and microscopic + mesoscopic memory."""
    iu, iv = np.triu_indices(n, k=1)
    H_fin, true_k2, true_sc, true_m = base.total_discrete_energy(A, S, P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA)
    G = nx.from_numpy_array(A)
    is_conn = bool(nx.is_connected(G))
    is_bip = bool(nx.is_bipartite(G))
    degs = A.sum(axis=1)
    mean_deg = float(np.mean(degs))
    frac_d4 = float(np.mean(degs == 4))
    tri, sq = base.count_triangles_and_squares(A)
    rms_k = float(math.sqrt(max(0.0, true_k2) / max(1, true_m)))
    _, _, _, kmat_ex, _, _, _ = _compute_full_state_fast(A)
    em = A[iu, iv] != 0
    ks = kmat_ex[iu[em], iv[em]]
    frac_flat = float(np.mean(np.abs(ks) < 1e-9)) if len(ks) > 0 else 0.0

    # Microscopic retention + Lean Theorem #26 algebraic step-bound check
    inter_edges = int(np.sum((A1[iu, iv] > 0) & (A[iu, iv] > 0)))
    edge_retention = float(inter_edges / max(1, true_m))
    assert inter_edges >= int(p1_stats["p1_m_edges"]) - tot_del - 2 * tot_ls

    w_on = W0[iu, iv][A[iu, iv] > 0]
    w_off = W0[iu, iv][A[iu, iv] == 0]
    w0_on_A = float(np.mean(w_on)) if len(w_on) > 0 else float("nan")
    w0_off_A = float(np.mean(w_off)) if len(w_off) > 0 else float("nan")
    w0_welch_p = float(ttest_ind(w_on, w_off, equal_var=False, alternative="greater").pvalue) if (len(w_on) > 1 and len(w_off) > 1) else 1.0

    # Mesoscopic geometric memory
    rho_s, rho_p, mean_edge_d1, odd_null_d1 = compute_geometric_memory(A1, S1, A)

    # Exact 2-manifold & A01 classification
    spin_blind_flat, ori = base.classify_flat_surface_strict(A)
    a01_key = ""
    ori_label = ""
    perf_flat = False
    if spin_blind_flat:
        try:
            a01_key = str(a01_surface.classify(G).key)
        except Exception:
            a01_key = ""
        ori_label = "T2" if ori else "K2"
        perf_flat = bool(is_conn and is_bip and frac_d4 == 1.0 and rms_k < 1e-9 and true_sc == 0 and a01_key != "")

    diam = int(nx.diameter(G)) if is_conn else -1
    mean_dist = float(nx.average_shortest_path_length(G)) if is_conn else float("nan")
    reeb_1w = int(base.compute_reeb_1width(G)) if is_conn else 0
    spec = base.exact_local_spectral_dims(A) if true_m > 0 else {"d_s_loc_15": 0.0}
    n_conn = int(nx.node_connectivity(G)) if is_conn else 0
    L_mat = nx.laplacian_matrix(G).toarray().astype(np.float64)
    lam2 = float(np.linalg.eigvalsh(L_mat)[1]) if n > 1 else 0.0
    spec_cut_lb = int(math.ceil(lam2 * n / 4.0 - 1e-9)) if is_conn else 0

    sh2_b, _ = base.generate_shuffled_webs(G, np.random.default_rng(sh2_bip_ss), bip_preserve=True, n_reps=SHUF_REPS)
    sh2_g, _ = base.generate_shuffled_webs(G, np.random.default_rng(sh2_gen_ss), bip_preserve=False, n_reps=SHUF_REPS)
    dr_bip = float(mean_dist / sh2_b["mean_dist"]) if (is_conn and sh2_b["mean_dist"] > 0) else float("nan")
    dr_gen = float(mean_dist / sh2_g["mean_dist"]) if (is_conn and sh2_g["mean_dist"] > 0) else float("nan")

    row = dict(p1_stats)
    row.update({
        "arm": arm,
        "family": family,
        "mode": mode,
        "n": int(n),
        "seed": int(seed),
        "p2_seconds": round(float(p2_seconds), 3),
        "p2_steps_done": int(steps_done),
        "closed_step": int(closed_step),
        "p2_acc_add": int(tot_add),
        "p2_acc_del": int(tot_del),
        "p2_acc_ls": int(tot_ls),
        "H_final": float(H_fin),
        "is_connected": bool(is_conn),
        "is_bipartite": bool(is_bip),
        "m_edges": int(true_m),
        "mean_deg": float(mean_deg),
        "frac_d4": float(frac_d4),
        "triangles": int(tri),
        "squares": int(sq),
        "sum_cong": int(true_sc),
        "rms_kappa": float(rms_k),
        "frac_flat_edges": float(frac_flat),
        "perfect_flat_surface": bool(perf_flat),
        "a01_key": str(a01_key),
        "orientability": str(ori_label),
        "inter_edges": int(inter_edges),
        "edge_retention": float(edge_retention),
        "chance_retention": float(8.0 / n),
        "w0_on_A_mean": float(w0_on_A),
        "w0_off_A_mean": float(w0_off_A),
        "w0_welch_p": float(w0_welch_p),
        "rho_S_D1_D2": float(rho_s),
        "rho_S_pval": float(rho_p),
        "mean_dA1_of_A_edges": float(mean_edge_d1),
        "odd_null_dA1": float(odd_null_d1),
        "diam": int(diam),
        "mean_dist": float(mean_dist),
        "lambda2": float(lam2),
        "spec_cut_lb": int(spec_cut_lb),
        "d_s_loc_15": float(spec["d_s_loc_15"]),
        "reeb_1width": int(reeb_1w),
        "node_connectivity": int(n_conn),
        "mean_dist_bip_shuf": float(sh2_b["mean_dist"]),
        "diam_bip_shuf": float(sh2_b["diam"]),
        "lambda2_bip_shuf": float(sh2_b["lambda2"]),
        "dist_ratio_bip": float(dr_bip),
        "mean_dist_gen_shuf": float(sh2_g["mean_dist"]),
        "diam_gen_shuf": float(sh2_g["diam"]),
        "lambda2_gen_shuf": float(sh2_g["lambda2"]),
        "dist_ratio_gen": float(dr_gen),
    })
    return row


def run_family_bundle(task: dict) -> tuple[list[dict], dict[str, np.ndarray]]:
    """Run Phase 1 ONCE for (family, N, seed), then run cool Phase 2 and (for N in {48, 64})
    constant-T healing Phase 2 from the IDENTICAL (A1, S1) binary graph.
    """
    family = str(task["family"])
    n = int(task["n"])
    seed = int(task["seed"])
    J1 = float(task["J1"])
    beta1 = float(task["beta1"])
    W0 = task["W0"]
    S0 = task["S0"]
    iu, iv = np.triu_indices(n, k=1)

    t0 = time.perf_counter()
    W1, S1, max_nonbin, _ = base.continuous_phase1(
        W0, S0, J1, P1_ALPHA, P1_ETA, beta1, np.random.default_rng(task["p1_ss"]),
    )
    p1_seconds = time.perf_counter() - t0
    A1 = (W1 >= 0.5).astype(np.int8)
    G1 = nx.from_numpy_array(A1)
    p1_conn = bool(nx.is_connected(G1))
    p1_bip = bool(nx.is_bipartite(G1))
    p1_abs_mag = int(abs(int(S1[0].sum())))
    _, p1_k2, p1_sc, p1_me = base.total_discrete_energy(A1, S1, P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA)
    p1_tri, p1_sq = base.count_triangles_and_squares(A1)
    p1_rms = float(math.sqrt(max(0.0, p1_k2) / max(1, p1_me)))
    p1_md = float(nx.average_shortest_path_length(G1)) if p1_conn else float("nan")
    sh1_b, _ = base.generate_shuffled_webs(G1, np.random.default_rng(task["sh1_bip_ss"]), bip_preserve=True, n_reps=SHUF_REPS)
    p1_dr_bip = float(p1_md / sh1_b["mean_dist"]) if (p1_conn and sh1_b["mean_dist"] > 0) else float("nan")
    w0_on_A1 = float(np.mean(W0[iu, iv][A1[iu, iv] > 0])) if p1_me > 0 else float("nan")

    p1_stats = {
        "p1_seconds": round(float(p1_seconds), 3),
        "p1_max_nonbin": float(max_nonbin),
        "p1_is_connected": bool(p1_conn),
        "p1_is_bipartite": bool(p1_bip),
        "p1_abs_mag": int(p1_abs_mag),
        "p1_m_edges": int(p1_me),
        "p1_mean_deg": float(np.mean(A1.sum(axis=1))),
        "p1_triangles": int(p1_tri),
        "p1_squares": int(p1_sq),
        "p1_sum_cong": int(p1_sc),
        "p1_rms_kappa": float(p1_rms),
        "p1_mean_dist": float(p1_md),
        "p1_mean_dist_bip_shuf": float(sh1_b["mean_dist"]),
        "p1_sq_bip_shuf": float(sh1_b["squares"]),
        "p1_dist_ratio_bip": float(p1_dr_bip),
        "w0_on_A1_mean": float(w0_on_A1),
    }

    arrays: dict[str, np.ndarray] = {
        f"A1_{family}_N{n}_s{seed}": A1.astype(np.int8),
        f"S1_{family}_N{n}_s{seed}": S1.astype(np.int8),
    }
    rows: list[dict] = []

    # 1. Cool strictly-local Phase 2
    A_c = A1.copy()
    S_c = S1.copy()
    A2_c, adj_c, deg_c, kmat_c, sk2_c, sc_c, _ = _compute_full_state_fast(A_c)
    rng_c = np.random.default_rng(task["p2_cool_ss"])
    st_c = np.uint64(int(rng_c.integers(1, (1 << 63) - 1, dtype=np.uint64)))
    tc0 = time.perf_counter()
    c_add = c_del = c_ls = c_steps = 0
    for _lbl, T_st, n_st, p2_p, p3_p in build_cool_schedule(n):
        sk2_c, sc_c, aa, ad, als, sd, _hit, st_c = run_strictly_local_fast(
            S_c, A_c, A2_c, adj_c, deg_c, kmat_c, float(sk2_c), int(sc_c),
            P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA, float(T_st), int(n_st),
            4, float(p2_p), float(p3_p), np.uint64(st_c), False,
        )
        c_add += int(aa); c_del += int(ad); c_ls += int(als); c_steps += int(sd)
    tc = time.perf_counter() - tc0
    _, tk2_c, tsc_c, _ = base.total_discrete_energy(A_c, S_c, P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA)
    assert tsc_c == sc_c and abs(sk2_c - tk2_c) < 1e-8

    arm_cool = f"{family}_cool"
    row_c = evaluate_terminal_graph(
        arm_cool, family, "cool", n, seed, W0, A1, S1, p1_stats,
        A_c, S_c, c_add, c_del, c_ls, c_steps, -1, tc,
        task["sh2_cool_bip_ss"], task["sh2_cool_gen_ss"],
    )
    rows.append(row_c)
    arrays[f"A_{arm_cool}_N{n}_s{seed}"] = A_c.astype(np.int8)
    arrays[f"S_{arm_cool}_N{n}_s{seed}"] = S_c.astype(np.int8)

    # 2. Constant-T strictly-local healing Phase 2 (for N in {48, 64})
    if n in HEAL_CONFIG:
        T_hold, max_steps = HEAL_CONFIG[n]
        A_h = A1.copy()
        S_h = S1.copy()
        A2_h, adj_h, deg_h, kmat_h, sk2_h, sc_h, _ = _compute_full_state_fast(A_h)
        rng_h = np.random.default_rng(task["p2_heal_ss"])
        st_h = np.uint64(int(rng_h.integers(1, (1 << 63) - 1, dtype=np.uint64)))
        th0 = time.perf_counter()
        h_add = h_del = h_ls = h_steps = 0
        closed_step = -1
        while h_steps < max_steps:
            take = min(HEAL_CHUNK, max_steps - h_steps)
            sk2_h, sc_h, aa, ad, als, sd, hit, st_h = run_strictly_local_fast(
                S_h, A_h, A2_h, adj_h, deg_h, kmat_h, float(sk2_h), int(sc_h),
                P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA, float(T_hold), int(take),
                HEAL_SPIN_PICKS, HEAL_P2HOP, HEAL_P3HOP, np.uint64(st_h), True,
            )
            h_add += int(aa); h_del += int(ad); h_ls += int(als); h_steps += int(sd)
            if hit == 1:
                _, tk2_chk, tsc_chk, _ = base.total_discrete_energy(A_h, S_h, P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA)
                sk2_h = tk2_chk
                sc_h = tsc_chk
                if tk2_chk < 1e-10 and tsc_chk == 0:
                    is_flat, _ = base.classify_flat_surface_strict(A_h)
                    if is_flat:
                        closed_step = h_steps
                        break
        th = time.perf_counter() - th0
        _, tk2_h, tsc_h, _ = base.total_discrete_energy(A_h, S_h, P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA)
        assert tsc_h == sc_h and abs(sk2_h - tk2_h) < 1e-8

        arm_heal = f"{family}_heal"
        row_h = evaluate_terminal_graph(
            arm_heal, family, "heal", n, seed, W0, A1, S1, p1_stats,
            A_h, S_h, h_add, h_del, h_ls, h_steps, closed_step, th,
            task["sh2_heal_bip_ss"], task["sh2_heal_gen_ss"],
        )
        rows.append(row_h)
        arrays[f"A_{arm_heal}_N{n}_s{seed}"] = A_h.astype(np.int8)
        arrays[f"S_{arm_heal}_N{n}_s{seed}"] = S_h.astype(np.int8)

    return rows, arrays


def build_tasks() -> tuple[list[dict], dict[str, np.ndarray]]:
    """Deterministically build all 48 family bundles (= 80 runs) from SeedSequence([660663, 149])."""
    master_ss = np.random.SeedSequence(list(SEED_STREAM))
    pair_streams = master_ss.spawn(len(N_LIST_COOL) * N_SEEDS)
    tasks: list[dict] = []
    init_arrays: dict[str, np.ndarray] = {}
    p_idx = 0
    for n in N_LIST_COOL:
        for seed in range(N_SEEDS):
            p_ss = pair_streams[p_idx]
            p_idx += 1
            init_ss, *fam_streams = p_ss.spawn(1 + 8 * len(FAMILIES))
            W0, S0 = base.make_all_to_all_start(n, np.random.default_rng(init_ss))
            init_arrays[f"W0_N{n}_s{seed}"] = W0.astype(np.float32)
            init_arrays[f"S0_N{n}_s{seed}"] = S0.astype(np.int8)
            for f_i, (family, J1, beta1) in enumerate(FAMILIES):
                b = 8 * f_i
                tasks.append({
                    "family": family, "n": n, "seed": seed,
                    "J1": J1, "beta1": beta1,
                    "W0": W0, "S0": S0,
                    "p1_ss": fam_streams[b + 0],
                    "sh1_bip_ss": fam_streams[b + 1],
                    "p2_cool_ss": fam_streams[b + 2],
                    "sh2_cool_bip_ss": fam_streams[b + 3],
                    "sh2_cool_gen_ss": fam_streams[b + 4],
                    "p2_heal_ss": fam_streams[b + 5],
                    "sh2_heal_bip_ss": fam_streams[b + 6],
                    "sh2_heal_gen_ss": fam_streams[b + 7],
                })
    return tasks, init_arrays


def _sign_test_greater(x: np.ndarray, y: np.ndarray) -> dict:
    wins = int(np.sum(x > y))
    losses = int(np.sum(x < y))
    ties = int(np.sum(x == y))
    n_eff = wins + losses
    p = float(binomtest(wins, n_eff, 0.5, alternative="greater").pvalue) if n_eff > 0 else 1.0
    return {"wins": wins, "losses": losses, "ties": ties, "p_one_sided": p}


def evaluate_gates(df: pd.DataFrame) -> tuple[dict, dict, dict]:
    """Evaluate all 16 pre-registered sub-checks across H100d, H100e, and H100f."""
    aggs: dict[str, dict] = {}
    for (arm, n), sub in df.groupby(["arm", "n"]):
        key = f"{arm}_N{int(n)}"
        closed_sub = sub[sub["perfect_flat_surface"]]
        aggs[key] = {
            "count": int(len(sub)),
            "p1_dist_ratio_bip": float(sub["p1_dist_ratio_bip"].mean()),
            "p1_squares": float(sub["p1_squares"].mean()),
            "p1_rms_kappa": float(sub["p1_rms_kappa"].mean()),
            "dist_ratio_bip": float(sub["dist_ratio_bip"].mean()),
            "dist_ratio_gen": float(sub["dist_ratio_gen"].mean()),
            "mean_dist": float(sub["mean_dist"].mean()),
            "lambda2": float(sub["lambda2"].mean()),
            "d_s_loc_15": float(sub["d_s_loc_15"].mean()),
            "reeb_1width": float(sub["reeb_1width"].mean()),
            "frac_d4": float(sub["frac_d4"].mean()),
            "rms_kappa": float(sub["rms_kappa"].mean()),
            "edge_retention_mean": float(sub["edge_retention"].mean()),
            "edge_retention_min": float(sub["edge_retention"].min()),
            "w0_on_A_mean": float(sub["w0_on_A_mean"].mean()),
            "w0_welch_pass_count": int((sub["w0_welch_p"] < 0.05).sum()),
            "rho_S_mean": float(sub["rho_S_D1_D2"].mean()),
            "mean_dA1_of_A_edges": float(sub["mean_dA1_of_A_edges"].mean()),
            "odd_null_dA1": float(sub["odd_null_dA1"].mean()),
            "perfect_flat_count": int(len(closed_sub)),
            "closed_ret_mean": float(closed_sub["edge_retention"].mean()) if len(closed_sub) > 0 else float("nan"),
            "closed_rho_S_mean": float(closed_sub["rho_S_D1_D2"].mean()) if len(closed_sub) > 0 else float("nan"),
            "closed_ls_mean": float(closed_sub["p2_acc_ls"].mean()) if len(closed_sub) > 0 else float("nan"),
            "mean_acc_ls": float(sub["p2_acc_ls"].mean()),
        }

    pc = df[df["arm"] == "af_plaq_cool"].sort_values(["n", "seed"]).reset_index(drop=True)
    bc = df[df["arm"] == "af_ablate_b0_cool"].sort_values(["n", "seed"]).reset_index(drop=True)
    ph = df[df["arm"] == "af_plaq_heal"].sort_values(["n", "seed"]).reset_index(drop=True)
    bh = df[df["arm"] == "af_ablate_b0_heal"].sort_values(["n", "seed"]).reset_index(drop=True)
    pc_48_64 = pc[pc["n"].isin([48, 64])].sort_values(["n", "seed"]).reset_index(drop=True)

    paired = {
        "cool_plaq_vs_b0_p1_drB": _sign_test_greater(pc["p1_dist_ratio_bip"].to_numpy(), bc["p1_dist_ratio_bip"].to_numpy()),
        "cool_plaq_vs_b0_p1_sq": _sign_test_greater(pc["p1_squares"].to_numpy(), bc["p1_squares"].to_numpy()),
        "cool_plaq_vs_b0_p1_rms": _sign_test_greater(bc["p1_rms_kappa"].to_numpy(), pc["p1_rms_kappa"].to_numpy()),
        "cool_plaq_vs_b0_ret": _sign_test_greater(pc["edge_retention"].to_numpy(), bc["edge_retention"].to_numpy()),
        "cool_plaq_vs_b0_rhoS": _sign_test_greater(pc["rho_S_D1_D2"].to_numpy(), bc["rho_S_D1_D2"].to_numpy()),
        "cool_vs_heal_ret_drop": _sign_test_greater(pc_48_64["edge_retention"].to_numpy(), ph["edge_retention"].to_numpy()),
        "cool_vs_heal_rhoS_drop": _sign_test_greater(pc_48_64["rho_S_D1_D2"].to_numpy(), ph["rho_S_D1_D2"].to_numpy()),
        "cool_vs_heal_w0_drop": _sign_test_greater(pc_48_64["w0_on_A_mean"].to_numpy(), ph["w0_on_A_mean"].to_numpy()),
        "secondary_heal_plaq_vs_b0_closure": {
            "plaq_closed_N48": int(ph[ph["n"] == 48]["perfect_flat_surface"].sum()),
            "b0_closed_N48": int(bh[bh["n"] == 48]["perfect_flat_surface"].sum()),
            "plaq_closed_N64": int(ph[ph["n"] == 64]["perfect_flat_surface"].sum()),
            "b0_closed_N64": int(bh[bh["n"] == 64]["perfect_flat_surface"].sum()),
            "paired_closure_advantage": _sign_test_greater(
                ph["perfect_flat_surface"].astype(int).to_numpy(),
                bh["perfect_flat_surface"].astype(int).to_numpy(),
            ),
        },
    }

    # --- H100d (8 sub-checks) ---
    c48 = aggs["af_plaq_cool_N48"]; c64 = aggs["af_plaq_cool_N64"]; c80 = aggs["af_plaq_cool_N80"]
    pc80 = pc[pc["n"] == 80]
    h100d_checks = {
        "c1_p1_binary_scaling_and_vs_b0": bool(
            (pc["p1_max_nonbin"] <= 1e-9).all()
            and pc["p1_is_connected"].all()
            and pc["p1_is_bipartite"].all()
            and (pc["p1_triangles"] == 0).all()
            and (pc["p1_abs_mag"] == 0).all()
            and c48["p1_dist_ratio_bip"] < c64["p1_dist_ratio_bip"] < c80["p1_dist_ratio_bip"]
            and c80["p1_dist_ratio_bip"] >= 1.12
            and paired["cool_plaq_vs_b0_p1_drB"]["wins"] == 24
            and paired["cool_plaq_vs_b0_p1_sq"]["wins"] == 24
            and paired["cool_plaq_vs_b0_p1_rms"]["wins"] == 24
        ),
        "c2_p2_topology_preserved_24_24": bool(
            pc["is_connected"].all()
            and pc["is_bipartite"].all()
            and (pc["triangles"] == 0).all()
            and (pc["node_connectivity"] >= 3).all()
        ),
        "c3_strict_2d_scaling_and_shuf_wins": bool(
            c48["dist_ratio_bip"] < c64["dist_ratio_bip"] < c80["dist_ratio_bip"]
            and c80["dist_ratio_bip"] >= 1.16
            and c48["mean_dist"] < c64["mean_dist"] < c80["mean_dist"]
            and c48["lambda2"] > c64["lambda2"] > c80["lambda2"]
            and (pc["mean_dist"] > pc["mean_dist_bip_shuf"]).all()
            and (pc["mean_dist"] > pc["mean_dist_gen_shuf"]).all()
            and (pc["diam"] > pc["diam_bip_shuf"]).all()
            and (pc["diam"] > pc["diam_gen_shuf"]).all()
            and (pc["lambda2"] < pc["lambda2_bip_shuf"]).all()
            and (pc["lambda2"] < pc["lambda2_gen_shuf"]).all()
        ),
        "c4_intrinsic_2d_geometry_N80": bool(
            c80["d_s_loc_15"] >= 1.88
            and c80["reeb_1width"] >= 5.75
            and c80["frac_d4"] >= 0.85
            and c80["rms_kappa"] <= 0.16
        ),
        "c5_microscopic_retention_N80": bool(
            c80["edge_retention_mean"] >= 0.42
            and (pc80["edge_retention"] >= 0.30).all()
        ),
        "c6_w0_memory_24_24": bool(
            (pc["w0_welch_p"] < 0.05).all()
            and c48["w0_on_A_mean"] >= 0.520
            and c64["w0_on_A_mean"] >= 0.520
            and c80["w0_on_A_mean"] >= 0.520
        ),
        "c7_mesoscopic_rhoS_and_proximity": bool(
            c48["rho_S_mean"] >= 0.30
            and c64["rho_S_mean"] >= 0.30
            and c80["rho_S_mean"] >= 0.30
            and (pc["mean_dA1_of_A_edges"] < pc["odd_null_dA1"]).all()
        ),
        "c8_causal_p3_over_b0_ret_and_rhoS": bool(
            paired["cool_plaq_vs_b0_ret"]["wins"] >= 20
            and paired["cool_plaq_vs_b0_ret"]["p_one_sided"] < 0.01
            and paired["cool_plaq_vs_b0_rhoS"]["wins"] >= 20
            and paired["cool_plaq_vs_b0_rhoS"]["p_one_sided"] < 0.01
        ),
    }

    # --- H100e (4 sub-checks) ---
    ph48 = ph[ph["n"] == 48]; ph64 = ph[ph["n"] == 64]
    ph_closed = ph[ph["perfect_flat_surface"]]
    h100e_checks = {
        "c1_heal_topology_16_16": bool(
            ph["is_connected"].all() and ph["is_bipartite"].all() and (ph["triangles"] == 0).all()
        ),
        "c2_N48_closures_ge_4_of_8": bool(int(ph48["perfect_flat_surface"].sum()) >= 4),
        "c3_N64_closures_ge_1_of_8": bool(int(ph64["perfect_flat_surface"].sum()) >= 1),
        "c4_all_closed_exact_flat_a01": bool(
            len(ph_closed) > 0
            and (ph_closed["frac_d4"] == 1.0).all()
            and (ph_closed["rms_kappa"] < 1e-9).all()
            and (ph_closed["sum_cong"] == 0).all()
            and (ph_closed["triangles"] == 0).all()
            and (ph_closed["squares"] == ph_closed["n"]).all()
            and (ph_closed["node_connectivity"] == 4).all()
            and (ph_closed["a01_key"] != "").all()
        ),
    }

    # --- H100f (4 sub-checks) ---
    h48 = aggs["af_plaq_heal_N48"]; h64 = aggs["af_plaq_heal_N64"]
    closed_floor_ok = True
    if h48["perfect_flat_count"] >= 1:
        closed_floor_ok = closed_floor_ok and (h48["closed_ret_mean"] <= 1.5 * (8.0 / 48.0)) and (h48["closed_rho_S_mean"] <= 0.15)
    if h64["perfect_flat_count"] >= 1:
        closed_floor_ok = closed_floor_ok and (h64["closed_ret_mean"] <= 1.5 * (8.0 / 64.0)) and (h64["closed_rho_S_mean"] <= 0.15)
    if h48["perfect_flat_count"] + h64["perfect_flat_count"] == 0:
        closed_floor_ok = False

    h100f_checks = {
        "c1_microscopic_ret_collapse": bool(
            paired["cool_vs_heal_ret_drop"]["wins"] >= 15
            and paired["cool_vs_heal_ret_drop"]["p_one_sided"] < 0.001
            and (c48["edge_retention_mean"] - h48["edge_retention_mean"]) >= 0.20
            and (c64["edge_retention_mean"] - h64["edge_retention_mean"]) >= 0.20
        ),
        "c2_mesoscopic_rhoS_collapse": bool(
            paired["cool_vs_heal_rhoS_drop"]["wins"] >= 15
            and paired["cool_vs_heal_rhoS_drop"]["p_one_sided"] < 0.001
            and (c48["rho_S_mean"] - h48["rho_S_mean"]) >= 0.20
            and (c64["rho_S_mean"] - h64["rho_S_mean"]) >= 0.20
        ),
        "c3_w0_memory_erosion": bool(
            paired["cool_vs_heal_w0_drop"]["wins"] >= 14
            and paired["cool_vs_heal_w0_drop"]["p_one_sided"] < 0.003
        ),
        "c4_closed_sheet_erasure_floor": bool(closed_floor_ok),
    }

    gates = {
        "H100d_beyond_n64_scaling_and_mesoscopic_memory": {
            "passed": all(h100d_checks.values()),
            "passed_count": sum(h100d_checks.values()),
            "total_count": len(h100d_checks),
            "checks": h100d_checks,
        },
        "H100e_strictly_local_zero_target4_exact_flat_closure": {
            "passed": all(h100e_checks.values()),
            "passed_count": sum(h100e_checks.values()),
            "total_count": len(h100e_checks),
            "checks": h100e_checks,
        },
        "H100f_defect_healing_memory_erasure_wall": {
            "passed": all(h100f_checks.values()),
            "passed_count": sum(h100f_checks.values()),
            "total_count": len(h100f_checks),
            "checks": h100f_checks,
        },
    }
    return aggs, paired, gates


def main() -> None:
    t0 = time.perf_counter()
    warmup_kernels()
    t_jit = time.perf_counter() - t0
    print(f"EXP-066c kernels ready in {t_jit:.1f}s. Launching 48 bundles (80 runs) on {MAX_WORKERS} workers...", flush=True)

    tasks, init_arrays = build_tasks()
    all_rows: list[dict] = []
    npz_data: dict[str, np.ndarray] = dict(init_arrays)

    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        for bundle_rows, bundle_arrays in ex.map(run_family_bundle, tasks):
            all_rows.extend(bundle_rows)
            npz_data.update(bundle_arrays)
            for r in bundle_rows:
                cl_str = f"CLOSED@{r['closed_step']}({r['orientability']}:{r['a01_key']})" if r["perfect_flat_surface"] else f"rms={r['rms_kappa']:.3f}"
                print(
                    f"  {r['arm']:17s} N={r['n']:2d} s={r['seed']} | p1={r['p1_seconds']:4.1f}s dr1={r['p1_dist_ratio_bip']:.3f} | "
                    f"p2={r['p2_seconds']:5.1f}s ls={r['p2_acc_ls']:6d} {cl_str:30s} | "
                    f"ret={100*r['edge_retention']:4.1f}% rhoS={r['rho_S_D1_D2']:+.3f} W0={r['w0_on_A_mean']:.3f} "
                    f"drB={r['dist_ratio_bip']:.3f} lam2={r['lambda2']:.3f} ds={r['d_s_loc_15']:.2f} rw={r['reeb_1width']}",
                    flush=True,
                )

    runtime_s = time.perf_counter() - t0
    df = pd.DataFrame(all_rows)
    aggs, paired, gates = evaluate_gates(df)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_data)

    summary = {
        "experiment": "EXP-066c",
        "seed_stream": list(SEED_STREAM),
        "runtime_seconds": round(runtime_s, 2),
        "jit_seconds": round(t_jit, 2),
        "max_workers": MAX_WORKERS,
        "n_runs": len(all_rows),
        "aggregates": aggs,
        "paired_tests": paired,
        "gates": gates,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\nEXP-066c completed in {runtime_s:.1f}s ({len(all_rows)} runs).", flush=True)
    for gname, gval in gates.items():
        print(f"  {gname}: {'PASS' if gval['passed'] else 'FAIL'} ({gval['passed_count']}/{gval['total_count']}) -> {gval['checks']}", flush=True)


if __name__ == "__main__":
    main()
