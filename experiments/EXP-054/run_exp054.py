"""EXP-054: Zero-Target-Degree Dimensional Staircase (1D / 2D / 3D) & Curvature-Forced
Valence Jump (d = 3 -> d = 4) Under Pure Wedge-Penalized Spin-Ricci Dynamics.

Single coordinate-free, connectivity-free, target-degree-free local Hamiltonian on ALL
simple undirected graphs G in G_N and Ising spins S in {-1, +1}^N:

    H(S, G) = -J sum_{i<j} A_ij S_i S_j - mu |E(G)|
              + alpha sum_i C(d_i, 2)
              + gamma sum_{e in E} kappa_OR^{(1/2)}(e)^2
              + eta sum_{u<v} max(0, (A^2)_uv - 2)^2.

Zero hardcoded target degree (no (d - 4)^2, no target 2/4/6), zero hard global connectivity,
zero square counting, zero coordinates.

Pre-registered in experiments/EXP-054/SPECIFICATION.md (commit 83c3bbb).
Companion Proposed Theorem #19: mathematics/proofs/dimension_free_wedge_ricci_quantization_theorem.md.
Fresh disjoint seed stream: np.random.SeedSequence([54054, 113]).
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

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit
from scipy.stats import binomtest

from emergence.compute import full_speed
from emergence.layout3d import positions
import surface as a01_surface
from run_exp050 import (
    _compute_full_state,
    _eval_local_orc_delta_ultra,
    _rng_next,
    _rng_u01,
    _toggle_fast,
    _wolff_fast,
    classify_flat_surface_strict,
    compute_reeb_1width,
    exact_local_spectral_dims,
    exact_min_bisection_milp,
    make_unconstrained_er,
)

OUT_DIR = ROOT / "results" / "EXP-054"

SEED_STREAM = (54054, 113)
SPIN_PICKS_PER_STEP = 4
WOLFF_EVERY = 80


def build_schedule(kind: str, J: float, mu: float) -> list[tuple[str, float, int, float, float]]:
    """Exact pre-registered annealing schedules from SPECIFICATION.md (83c3bbb)."""
    M = max(abs(J), abs(mu))
    sched: list[tuple[str, float, int, float, float]] = [
        ("melt_1", 1.20 * M, 5000, 0.55, 0.30),
        ("melt_2", 0.50 * M, 6000, 0.55, 0.30),
        ("melt_3", 0.20 * M, 8000, 0.55, 0.30),
        ("melt_4", 0.08 * M, 10000, 0.55, 0.30),
        ("melt_5", 1.40, 12000, 0.55, 0.30),
        ("melt_6", 0.95, 14000, 0.55, 0.30),
        ("melt_7", 0.70, 14000, 0.45, 0.40),
    ]
    if kind == "5waves":
        for wi, hi in enumerate([0.66, 0.62, 0.58, 0.54, 0.48], start=1):
            sched.append((f"w{wi}_hi", hi, 12000, 0.02, 0.88))
            for gi, tg in enumerate([0.46, 0.38, 0.30, 0.24], start=1):
                sched.append((f"w{wi}_g{gi}", tg, 20000, 0.005, 0.960))
        sched.extend([("q_1", 0.12, 10000, 0.002, 0.968), ("q_2", 0.04, 8000, 0.002, 0.968)])
    elif kind == "7waves":
        for wi, hi in enumerate([0.66, 0.64, 0.62, 0.59, 0.56, 0.53, 0.48], start=1):
            sched.append((f"w{wi}_hi", hi, 12000, 0.02, 0.88))
            for gi, tg in enumerate([0.46, 0.38, 0.30, 0.24], start=1):
                sched.append((f"w{wi}_g{gi}", tg, 20000, 0.005, 0.960))
        sched.extend([("q_1", 0.12, 10000, 0.002, 0.968), ("q_2", 0.04, 8000, 0.002, 0.968)])
    elif kind == "high_ad":
        for wi, hi in enumerate([0.65, 0.55, 0.45, 0.35], start=1):
            sched.append((f"w{wi}_hi", hi, 15000, 0.30, 0.55))
            sched.append((f"w{wi}_lo", 0.65 * hi, 18000, 0.20, 0.68))
        sched.extend([("q_1", 0.15, 20000, 0.15, 0.75), ("q_2", 0.05, 12000, 0.08, 0.85)])
    elif kind == "3d_waves":
        for wi, hi in enumerate([0.65, 0.52, 0.40], start=1):
            sched.append((f"w{wi}_hi", hi, 12000, 0.25, 0.60))
            for gi, tg in enumerate([0.38, 0.26], start=1):
                sched.append((f"w{wi}_g{gi}", tg, 16000, 0.08, 0.84))
        sched.extend([("q_1", 0.12, 10000, 0.03, 0.90), ("q_2", 0.04, 6000, 0.02, 0.92)])
    else:
        raise ValueError(f"Unknown schedule kind: {kind}")
    return sched


@njit(cache=False)
def _run_stage_wedge_numba(
    S: np.ndarray,
    A: np.ndarray,
    A2: np.ndarray,
    adj: np.ndarray,
    deg: np.ndarray,
    kmat: np.ndarray,
    sum_k2: float,
    sum_cong: int,
    m_edges: int,
    J: float,
    mu: float,
    alpha_w: float,
    gamma: float,
    eta: float,
    T: float,
    n_steps: int,
    spin_picks: int,
    wolff_every: int,
    p_add_del: float,
    p_local_sw: float,
    seed_u64: np.uint64,
) -> tuple[float, int, int, int, int, np.uint64]:
    """Exact-detailed-balance unconstrained 3-move kernel for the zero-target-degree
    wedge-penalized Hamiltonian:
      - Vertex wedge cost: alpha_w * sum_i C(d_i, 2) = alpha_w * sum_i d_i*(d_i - 1)/2
      - Delta on add(u, v): +alpha_w * (d_u + d_v)
      - Delta on del(u, v): -alpha_w * ((d_u - 1) + (d_v - 1))
      - Delta on 2-switch: 0.0 (exact degree preservation)
    ZERO hardcoded target degree, ZERO connectivity guards.
    """
    q = S.shape[0]
    n = A.shape[0]
    m_max = n * (n - 1) // 2
    inv_T = 1.0 / T
    state = seed_u64
    in_U = np.zeros(n, dtype=np.int32)
    u_list = np.empty(n, dtype=np.int32)
    seen_e = np.zeros((n, n), dtype=np.int32)
    stamp = 0
    rem_u = np.empty(2, dtype=np.int32)
    rem_v = np.empty(2, dtype=np.int32)
    cand_u = np.empty(m_max, dtype=np.int32)
    cand_v = np.empty(m_max, dtype=np.int32)
    acc_count = 0
    prop_count = 0
    p_cut_local = p_add_del + p_local_sw

    for step_idx in range(n_steps):
        if J != 0.0:
            for _sp in range(spin_picks):
                state, rv = _rng_next(state)
                vi = int(np.int64(rv % np.uint64(n)))
                dvi = deg[vi]
                for alpha in range(q):
                    h = 0
                    for k in range(dvi):
                        h += S[alpha, adj[vi, k]]
                    x = 2.0 * J * float(h) * inv_T
                    if x >= 0.0:
                        p_plus = 1.0 / (1.0 + math.exp(-x))
                    else:
                        ex = math.exp(x)
                        p_plus = ex / (1.0 + ex)
                    state, u01 = _rng_u01(state)
                    S[alpha, vi] = 1 if u01 < p_plus else -1
            if wolff_every > 0 and (step_idx % wolff_every) == 0:
                state = _wolff_fast(S, adj, deg, J, T, state)

        state, u_move = _rng_u01(state)
        if u_move < p_add_del:
            a_cnt = m_max - m_edges
            if m_edges == 0:
                p_add_cur = 1.0
                do_add = True
            elif a_cnt == 0:
                p_add_cur = 0.0
                do_add = False
            else:
                p_add_cur = 0.5
                state, u_ad = _rng_u01(state)
                do_add = u_ad < 0.5
            p_del_cur = 1.0 - p_add_cur
            prop_count += 1
            stamp += 1
            if do_add:
                if a_cnt * 4 >= m_max:
                    while True:
                        state, ru = _rng_next(state)
                        u = int(np.int64(ru % np.uint64(n)))
                        state, rv = _rng_next(state)
                        v = int(np.int64(rv % np.uint64(n - 1)))
                        if v >= u:
                            v += 1
                        if A[u, v] == 0:
                            if u > v:
                                u, v = v, u
                            break
                else:
                    ac = 0
                    for i in range(n):
                        for j in range(i + 1, n):
                            if A[i, j] == 0:
                                cand_u[ac] = i
                                cand_v[ac] = j
                                ac += 1
                    state, rp = _rng_next(state)
                    pk = int(np.int64(rp % np.uint64(ac)))
                    u = cand_u[pk]
                    v = cand_v[pk]
                n_u = 0
                in_U[u] = stamp
                u_list[n_u] = u
                n_u += 1
                in_U[v] = stamp
                u_list[n_u] = v
                n_u += 1
                for k in range(deg[u]):
                    w = adj[u, k]
                    if in_U[w] != stamp:
                        in_U[w] = stamp
                        u_list[n_u] = w
                        n_u += 1
                for k in range(deg[v]):
                    w = adj[v, k]
                    if in_U[w] != stamp:
                        in_U[w] = stamp
                        u_list[n_u] = w
                        n_u += 1
                dot = 0
                if J != 0.0:
                    for alpha in range(q):
                        dot += S[alpha, u] * S[alpha, v]
                d_spin_edge = -J * float(dot) - mu
                d_wedge = alpha_w * float(deg[u] + deg[v])
                d_cong = _toggle_fast(A, A2, adj, deg, u, v, 1)
                if gamma != 0.0:
                    d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta_ultra(
                        A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 0
                    )
                else:
                    d_k2 = 0.0
                    n_aff = 0
                    aff_u = rem_u
                    aff_v = rem_v
                    aff_k = np.empty(0, dtype=np.float64)
                m_new = m_edges + 1
                a_new = a_cnt - 1
                p_del_new = 1.0 if a_new == 0 else 0.5
                log_hast = math.log((p_del_new * float(a_cnt)) / (p_add_cur * float(m_new)))
                dH = d_spin_edge + d_wedge + gamma * d_k2 + eta * float(d_cong)
                log_acc = log_hast - dH * inv_T
                accept = log_acc >= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(log_acc)
                if accept:
                    m_edges = m_new
                    sum_cong += d_cong
                    if gamma != 0.0:
                        sum_k2 += d_k2
                        for idx in range(n_aff):
                            ai = aff_u[idx]
                            bi = aff_v[idx]
                            ki = aff_k[idx]
                            kmat[ai, bi] = ki
                            kmat[bi, ai] = ki
                    acc_count += 1
                else:
                    _toggle_fast(A, A2, adj, deg, u, v, -1)
            else:
                ec = 0
                for i in range(n):
                    di = deg[i]
                    for k in range(di):
                        j = adj[i, k]
                        if i < j:
                            cand_u[ec] = i
                            cand_v[ec] = j
                            ec += 1
                state, rp = _rng_next(state)
                pk = int(np.int64(rp % np.uint64(ec)))
                u = cand_u[pk]
                v = cand_v[pk]
                n_u = 0
                in_U[u] = stamp
                u_list[n_u] = u
                n_u += 1
                in_U[v] = stamp
                u_list[n_u] = v
                n_u += 1
                for k in range(deg[u]):
                    w = adj[u, k]
                    if in_U[w] != stamp:
                        in_U[w] = stamp
                        u_list[n_u] = w
                        n_u += 1
                for k in range(deg[v]):
                    w = adj[v, k]
                    if in_U[w] != stamp:
                        in_U[w] = stamp
                        u_list[n_u] = w
                        n_u += 1
                dot = 0
                if J != 0.0:
                    for alpha in range(q):
                        dot += S[alpha, u] * S[alpha, v]
                d_spin_edge = +J * float(dot) + mu
                d_wedge = -alpha_w * float((deg[u] - 1) + (deg[v] - 1))
                d_cong = _toggle_fast(A, A2, adj, deg, u, v, -1)
                rem_u[0] = u
                rem_v[0] = v
                if gamma != 0.0:
                    d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta_ultra(
                        A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 1
                    )
                else:
                    d_k2 = 0.0
                    n_aff = 0
                    aff_u = rem_u
                    aff_v = rem_v
                    aff_k = np.empty(0, dtype=np.float64)
                m_new = m_edges - 1
                a_new = a_cnt + 1
                p_add_new = 1.0 if m_new == 0 else 0.5
                log_hast = math.log((p_add_new * float(m_edges)) / (p_del_cur * float(a_new)))
                dH = d_spin_edge + d_wedge + gamma * d_k2 + eta * float(d_cong)
                log_acc = log_hast - dH * inv_T
                accept = log_acc >= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(log_acc)
                if accept:
                    m_edges = m_new
                    sum_cong += d_cong
                    if gamma != 0.0:
                        sum_k2 += d_k2
                        kmat[u, v] = 0.0
                        kmat[v, u] = 0.0
                        for idx in range(n_aff):
                            ai = aff_u[idx]
                            bi = aff_v[idx]
                            ki = aff_k[idx]
                            kmat[ai, bi] = ki
                            kmat[bi, ai] = ki
                    acc_count += 1
                else:
                    _toggle_fast(A, A2, adj, deg, u, v, 1)
        else:
            if u_move < p_cut_local:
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
                a = adj[z, ia]
                b = adj[z, ib]
                da = deg[a]
                db = deg[b]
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
                if c == b or d == a or c == d:
                    continue
                if A[a, d] != 0 or A[b, c] != 0:
                    continue
                u = a
                v = c
                x = d
                y = b
            else:
                m = 0
                for i in range(n):
                    di = deg[i]
                    for k in range(di):
                        j = adj[i, k]
                        if i < j:
                            cand_u[m] = i
                            cand_v[m] = j
                            m += 1
                if m < 2:
                    continue
                state, re1 = _rng_next(state)
                e1 = int(np.int64(re1 % np.uint64(m)))
                state, re2 = _rng_next(state)
                e2 = int(np.int64(re2 % np.uint64(m - 1)))
                if e2 >= e1:
                    e2 += 1
                u = cand_u[e1]
                v = cand_v[e1]
                x = cand_u[e2]
                y = cand_v[e2]
                if u == x or u == y or v == x or v == y:
                    continue
                state, ror = _rng_next(state)
                if (ror & np.uint64(1)) == np.uint64(1):
                    tmp = x
                    x = y
                    y = tmp
                if A[u, x] != 0 or A[v, y] != 0:
                    continue

            prop_count += 1
            stamp += 1
            n_u = 0
            for base_v in (u, v, x, y):
                if in_U[base_v] != stamp:
                    in_U[base_v] = stamp
                    u_list[n_u] = base_v
                    n_u += 1
                dbv = deg[base_v]
                for k in range(dbv):
                    w = adj[base_v, k]
                    if in_U[w] != stamp:
                        in_U[w] = stamp
                        u_list[n_u] = w
                        n_u += 1

            d_spin = 0.0
            if J != 0.0:
                delta_dot = 0
                for alpha in range(q):
                    delta_dot += (
                        S[alpha, u] * S[alpha, x]
                        + S[alpha, v] * S[alpha, y]
                        - S[alpha, u] * S[alpha, v]
                        - S[alpha, x] * S[alpha, y]
                    )
                d_spin = -J * float(delta_dot)

            dc1 = _toggle_fast(A, A2, adj, deg, u, v, -1)
            dc2 = _toggle_fast(A, A2, adj, deg, x, y, -1)
            dc3 = _toggle_fast(A, A2, adj, deg, u, x, 1)
            dc4 = _toggle_fast(A, A2, adj, deg, v, y, 1)
            d_cong = dc1 + dc2 + dc3 + dc4
            rem_u[0] = u
            rem_v[0] = v
            rem_u[1] = x
            rem_v[1] = y
            if gamma != 0.0:
                d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta_ultra(
                    A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 2
                )
            else:
                d_k2 = 0.0
                n_aff = 0
                aff_u = rem_u
                aff_v = rem_v
                aff_k = np.empty(0, dtype=np.float64)

            dH = d_spin + gamma * d_k2 + eta * float(d_cong)
            accept = dH <= 0.0
            if not accept:
                state, u01 = _rng_u01(state)
                accept = u01 < math.exp(-dH * inv_T)
            if accept:
                sum_cong += d_cong
                if gamma != 0.0:
                    sum_k2 += d_k2
                    kmat[u, v] = 0.0
                    kmat[v, u] = 0.0
                    kmat[x, y] = 0.0
                    kmat[y, x] = 0.0
                    for idx in range(n_aff):
                        ai = aff_u[idx]
                        bi = aff_v[idx]
                        ki = aff_k[idx]
                        kmat[ai, bi] = ki
                        kmat[bi, ai] = ki
                acc_count += 1
            else:
                _toggle_fast(A, A2, adj, deg, v, y, -1)
                _toggle_fast(A, A2, adj, deg, u, x, -1)
                _toggle_fast(A, A2, adj, deg, x, y, 1)
                _toggle_fast(A, A2, adj, deg, u, v, 1)

    return sum_k2, sum_cong, m_edges, prop_count, acc_count, state


def count_octahedral_links(A: np.ndarray, A2: np.ndarray) -> tuple[int, float]:
    """Count vertices of degree 6 whose 4-cycle link graph L(v) is isomorphic to the
    regular octahedron 1-skeleton K_{2,2,2} (unique 4-regular simple graph on 6 vertices,
    verified with max_cn <= 2 on L(v) pairs).
    """
    n = A.shape[0]
    degs = np.sum(A, axis=1)
    oct_cnt = 0
    for v in range(n):
        if int(degs[v]) != 6:
            continue
        nbrs = np.flatnonzero(A[v])
        ok = True
        for i in range(6):
            ldeg = 0
            ni = int(nbrs[i])
            for j in range(6):
                if i == j:
                    continue
                nj = int(nbrs[j])
                c = int(A2[ni, nj])
                if c > 2:
                    ok = False
                    break
                if c == 2:
                    ldeg += 1
            if not ok or ldeg != 4:
                ok = False
                break
        if ok:
            oct_cnt += 1
    return oct_cnt, float(oct_cnt) / float(n)


def total_wedge_energy(A: np.ndarray, S: np.ndarray, J: float, mu: float, alpha_w: float, gamma: float, eta: float) -> tuple[float, float, int, int]:
    """Exact from-scratch evaluation of the zero-target-degree wedge Hamiltonian."""
    _, _, deg, _, sum_k2, sum_cong, m_edges = _compute_full_state(A)
    e_spin = -0.5 * J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64))) if J != 0.0 else 0.0
    e_wedge = 0.5 * alpha_w * float(np.sum(deg.astype(np.float64) * (deg.astype(np.float64) - 1.0)))
    H = e_spin - mu * float(m_edges) + e_wedge + gamma * float(sum_k2) + eta * float(sum_cong)
    return H, float(sum_k2), int(sum_cong), int(m_edges)


def _snapshot_frame(A: np.ndarray, S: np.ndarray, kmat: np.ndarray, stage: str, T: float) -> dict:
    G = nx.from_numpy_array(A)
    coords = positions(G)
    edges = [(int(u), int(v)) for u, v in G.edges()]
    eflat = [1 if abs(float(kmat[u, v])) < 1e-9 else 0 for u, v in edges]
    degs = np.sum(A, axis=1)
    return {
        "stage": stage,
        "T": round(float(T), 4),
        "mean_deg": round(float(degs.mean()), 3),
        "frac_d2": round(float(np.mean(degs == 2)), 3),
        "frac_d3": round(float(np.mean(degs == 3)), 3),
        "frac_d4": round(float(np.mean(degs == 4)), 3),
        "frac_d6": round(float(np.mean(degs == 6)), 3),
        "n_components": int(nx.number_connected_components(G)),
        "frac_flat": round(float(np.mean(eflat)) if eflat else 0.0, 3),
        "positions": [[round(float(x), 4) for x in row] for row in coords],
        "edges": edges,
        "edge_flat": eflat,
        "spin0": [int(v) for v in S[0]],
    }


def _run_job(task: dict) -> dict:
    arm = task["arm"]
    n = int(task["n"])
    seed = int(task["seed"])
    J = float(task["J"])
    mu = float(task["mu"])
    alpha_w = float(task["alpha_w"])
    gamma = float(task["gamma"])
    eta = float(task["eta"])
    sched_kind = str(task["sched_kind"])
    record_movie = bool(task["record_movie"])

    init_rng = np.random.default_rng(task["init_ss"])
    A = make_unconstrained_er(n, init_rng)
    S = init_rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n))
    init_comps = int(nx.number_connected_components(nx.from_numpy_array(A)))

    A2, adj, deg, kmat, sum_k2, sum_cong, m_edges = _compute_full_state(A)
    mc_rng = np.random.default_rng(task["mc_ss"])
    rs = np.uint64(int(mc_rng.integers(1, (1 << 63) - 1, dtype=np.uint64)))
    wolff = WOLFF_EVERY if J != 0.0 else 0

    sched = build_schedule(sched_kind, J, mu)
    snap_indices = set()
    if record_movie:
        L = len(sched)
        snap_indices = {0, 3, 6, L // 3, (2 * L) // 3, L - 1}
    movie_frames: list[dict] = []
    if record_movie:
        movie_frames.append(_snapshot_frame(A, S, kmat, "init", sched[0][1]))

    t0 = time.perf_counter()
    for si, (st_lbl, T, n_st, pad, ploc) in enumerate(sched):
        sum_k2, sum_cong, m_edges, _, _, rs = _run_stage_wedge_numba(
            S, A, A2, adj, deg, kmat, sum_k2, sum_cong, m_edges,
            J, mu, alpha_w, gamma, eta, float(T), int(n_st),
            SPIN_PICKS_PER_STEP, wolff, float(pad), float(ploc), np.uint64(rs),
        )
        if record_movie and si in snap_indices:
            _, _, _, kmat_clean, _, _, _ = _compute_full_state(A)
            movie_frames.append(_snapshot_frame(A, S, kmat_clean, st_lbl, T))
    runtime_s = time.perf_counter() - t0

    # Exact from-scratch recomputation (zero drift)
    H_fin, true_k2, true_sc, true_m = total_wedge_energy(A, S, J, mu, alpha_w, gamma, eta)
    A2_true = (A.astype(np.int32) @ A.astype(np.int32))
    np.fill_diagonal(A2_true, 0)
    degs = np.sum(A, axis=1)
    G = nx.from_numpy_array(A)
    n_comps = int(nx.number_connected_components(G))
    is_conn = n_comps == 1
    is_bip = bool(nx.is_bipartite(G))
    rms_k = float(math.sqrt(max(0.0, true_k2) / max(1, true_m)))
    frac_d2 = float(np.mean(degs == 2))
    frac_d3 = float(np.mean(degs == 3))
    frac_d4 = float(np.mean(degs == 4))
    frac_d6 = float(np.mean(degs == 6))
    mean_deg = float(np.mean(degs))
    oct_cnt, oct_frac = count_octahedral_links(A, A2_true)

    # Surface classification (for exact deg-4 connected zero-curvature graphs)
    perf_2d = False
    a01_key = ""
    a01_shape = ""
    if is_conn and is_bip and frac_d4 == 1.0 and rms_k < 1e-9 and true_sc == 0:
        is_surf, _ = classify_flat_surface_strict(A)
        if is_surf:
            try:
                deck = a01_surface.classify(G)
                a01_key = str(deck.key)
                L_sys = int(deck.systole)
                if L_sys * L_sys >= n:
                    a01_shape = "compact"
                elif 16 * L_sys * L_sys <= 9 * n:
                    a01_shape = "thin"
                else:
                    a01_shape = "intermediate"
                perf_2d = True
            except Exception:
                perf_2d = False

    exact_1d = bool(is_bip and frac_d2 == 1.0 and rms_k < 1e-9 and true_sc == 0)

    # Spectral dimension & Reeb 1-width & MILP bisection
    spec = exact_local_spectral_dims(A) if true_m > 0 else {"d_s_loc_15": 0.0}
    d_s_loc_15 = float(spec["d_s_loc_15"])
    reeb_rw = int(compute_reeb_1width(G)) if is_conn else 0
    bal_lb, bal_ub, bal_opt = (0, 0, False)
    if is_conn and arm == "dim2_r7" and n == 48:
        bal_lb, bal_ub, bal_opt = exact_min_bisection_milp(A, time_limit=15.0)

    row = {
        "arm": arm,
        "n": n,
        "seed": seed,
        "J": J,
        "mu": mu,
        "alpha_w": alpha_w,
        "r_ratio": round(abs(J) / alpha_w, 4) if J != 0.0 else 0.0,
        "gamma": gamma,
        "eta": eta,
        "init_components": init_comps,
        "n_components": n_comps,
        "connected": is_conn,
        "bipartite": is_bip,
        "m_edges": true_m,
        "mean_deg": mean_deg,
        "frac_d2": frac_d2,
        "frac_d3": frac_d3,
        "frac_d4": frac_d4,
        "frac_d6": frac_d6,
        "rms_kappa": rms_k,
        "sum_k2": true_k2,
        "sum_cong": true_sc,
        "final_energy": H_fin,
        "exact_1d_flat": exact_1d,
        "perfect_flat_2d": perf_2d,
        "a01_key": a01_key,
        "a01_shape": a01_shape,
        "oct_link_count": oct_cnt,
        "oct_link_frac": oct_frac,
        "d_s_loc_15": d_s_loc_15,
        "reeb_1width": reeb_rw,
        "bal_cut_dual_lb": int(bal_lb),
        "bal_cut_ub": int(bal_ub),
        "bal_cut_opt": bool(bal_opt),
        "runtime_s": round(runtime_s, 3),
    }
    return {
        "row": row,
        "key": f"{arm}_N{n}_s{seed}",
        "A": A.astype(np.int8),
        "S": S.astype(np.int8),
        "movie_frames": movie_frames if record_movie else None,
    }


def main() -> None:
    t_start = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ss = np.random.SeedSequence(list(SEED_STREAM))
    ss_init_36, ss_init_48, ss_init_odd, ss_init_1d, ss_init_3d, ss_mc = ss.spawn(6)

    init_36 = ss_init_36.spawn(8)
    init_48 = ss_init_48.spawn(8)
    init_odd = ss_init_odd.spawn(8)
    init_1d = ss_init_1d.spawn(8)
    init_3d = ss_init_3d.spawn(4)

    specs: list[tuple[str, int, int, float, float, float, float, float, str, list, bool]] = [
        ("dim1_r3", 36, 8, -12.0, 0.0, 4.0, 10.0, 2.0, "5waves", init_1d, True),
        ("dim2_r7", 36, 8, -56.0, 0.0, 8.0, 10.0, 2.0, "5waves", init_36, True),
        ("dim2_r7", 48, 8, -56.0, 0.0, 8.0, 10.0, 2.0, "7waves", init_48, False),
        ("dim2_r7_edge_ctrl", 36, 8, 0.0, 56.0, 8.0, 10.0, 2.0, "5waves", init_36, False),
        ("dim2_r7_edge_ctrl", 48, 8, 0.0, 56.0, 8.0, 10.0, 2.0, "7waves", init_48, False),
        ("odd_r575_g0", 36, 8, -11.5, 0.0, 2.0, 0.0, 2.0, "high_ad", init_odd, False),
        ("odd_r575_g60", 36, 8, -11.5, 0.0, 2.0, 60.0, 2.0, "high_ad", init_odd, True),
        ("dim3_r11", 38, 4, -22.0, 0.0, 2.0, 15.0, 2.0, "3d_waves", init_3d, True),
    ]
    total_jobs = sum(s[2] for s in specs)
    mc_children = ss_mc.spawn(total_jobs)

    tasks: list[dict] = []
    mc_idx = 0
    for arm, n, n_seeds, J, mu, alpha_w, gamma, eta, sched_kind, init_list, has_movie in specs:
        for seed in range(n_seeds):
            tasks.append(
                {
                    "arm": arm,
                    "n": n,
                    "seed": seed,
                    "J": J,
                    "mu": mu,
                    "alpha_w": alpha_w,
                    "gamma": gamma,
                    "eta": eta,
                    "sched_kind": sched_kind,
                    "init_ss": init_list[seed],
                    "mc_ss": mc_children[mc_idx],
                    "record_movie": has_movie and (seed == 0),
                }
            )
            mc_idx += 1

    # Dispatch heavy jobs first (dim3_r11, dim2_r7 N=48) to maximize parallel load balance
    tasks_ordered = sorted(tasks, key=lambda t: (t["arm"] != "dim3_r11", t["n"] != 48, t["arm"] != "dim2_r7"))
    n_workers = min(12, max(4, full_speed()))
    print(f"EXP-054: launching {len(tasks_ordered)} unconstrained zero-target-degree runs on {n_workers} workers...", flush=True)

    results_map: dict[str, dict] = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for out in ex.map(_run_job, tasks_ordered):
            results_map[out["key"]] = out

    rows: list[dict] = []
    npz_dict: dict[str, np.ndarray] = {}
    movie_data: dict[str, dict] = {"experiment": "EXP-054", "arms": {}}
    for t in tasks:
        key = f"{t['arm']}_N{t['n']}_s{t['seed']}"
        out = results_map[key]
        rows.append(out["row"])
        npz_dict[f"A_{key}"] = out["A"]
        npz_dict[f"S_{key}"] = out["S"]
        if out["movie_frames"] is not None:
            movie_data["arms"][f"{t['arm']}_N{t['n']}"] = {
                "arm": t["arm"],
                "n": t["n"],
                "seed": t["seed"],
                "r_ratio": round(abs(t["J"]) / t["alpha_w"], 4),
                "gamma": t["gamma"],
                "frames": out["movie_frames"],
            }

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_dict)
    (OUT_DIR / "staircase_movie_data.json").write_text(json.dumps(movie_data), encoding="utf-8")

    # Aggregates & exact pre-registered H089a/b/c gate evaluations
    aggs: dict[str, dict] = {}
    for (arm, n), sub in df.groupby(["arm", "n"], sort=False):
        k = f"{arm}_N{int(n)}"
        aggs[k] = {
            "arm": str(arm),
            "n": int(n),
            "n_seeds": int(len(sub)),
            "connected_count": int(sub["connected"].sum()),
            "bipartite_count": int(sub["bipartite"].sum()),
            "zero_cong_count": int((sub["sum_cong"] == 0).sum()),
            "exact_1d_count": int(sub["exact_1d_flat"].sum()),
            "perfect_2d_count": int(sub["perfect_flat_2d"].sum()),
            "thin_2d_count": int((sub["a01_shape"] == "thin").sum()),
            "mean_deg": float(sub["mean_deg"].mean()),
            "min_mean_deg": float(sub["mean_deg"].min()),
            "max_mean_deg": float(sub["mean_deg"].max()),
            "frac_d2_mean": float(sub["frac_d2"].mean()),
            "frac_d3_mean": float(sub["frac_d3"].mean()),
            "frac_d4_mean": float(sub["frac_d4"].mean()),
            "frac_d6_mean": float(sub["frac_d6"].mean()),
            "rms_kappa_mean": float(sub["rms_kappa"].mean()),
            "oct_link_frac_mean": float(sub["oct_link_frac"].mean()),
            "oct_positive_runs": int((sub["oct_link_count"] > 0).sum()),
            "d_s_loc_15_mean": float(sub["d_s_loc_15"].mean()),
            "reeb_1width_mean": float(sub["reeb_1width"].mean()),
            "min_bal_cut_dual_lb": int(sub["bal_cut_dual_lb"].min()),
        }

    # Gate H089a
    d1 = df[df["arm"] == "dim1_r3"]
    d2_36 = df[(df["arm"] == "dim2_r7") & (df["n"] == 36)]
    d2_48 = df[(df["arm"] == "dim2_r7") & (df["n"] == 48)]
    d3 = df[df["arm"] == "dim3_r11"]
    h089a_checks = {
        "d1_all_deg2": bool((d1["frac_d2"] == 1.0).all()),
        "d1_all_bip_flat_sc0": bool(d1["exact_1d_flat"].all()),
        "d1_ds15_le_115": bool(float(d1["d_s_loc_15"].mean()) <= 1.15),
        "d2_36_all_conn_bip": bool(d2_36["connected"].all() and d2_36["bipartite"].all()),
        "d2_36_perf_ge6_zero_thin": bool(int(d2_36["perfect_flat_2d"].sum()) >= 6 and int((d2_36["a01_shape"] == "thin").sum()) == 0),
        "d2_48_all_conn_bip": bool(d2_48["connected"].all() and d2_48["bipartite"].all()),
        "d2_48_perf_ge3_zero_thin": bool(int(d2_48["perfect_flat_2d"].sum()) >= 3 and int((d2_48["a01_shape"] == "thin").sum()) == 0),
        "d2_48_ds15_ge_165": bool(float(d2_48["d_s_loc_15"].mean()) >= 1.65),
        "d2_48_reeb_ge_550": bool(float(d2_48["reeb_1width"].mean()) >= 5.50),
        "d2_48_milp_ge_10": bool(int(d2_48["bal_cut_dual_lb"].min()) >= 10),
        "d3_all_mean_deg_ge_520": bool((d3["mean_deg"] >= 5.20).all()),
        "d3_all_bip_sc0": bool(d3["bipartite"].all() and (d3["sum_cong"] == 0).all()),
        "d3_frac_d6_ge_045_rms_le_012": bool(float(d3["frac_d6"].mean()) >= 0.45 and float(d3["rms_kappa"].mean()) <= 0.12),
        "d3_oct_link_pos": bool(int((d3["oct_link_count"] > 0).sum()) >= 1),
    }

    # Gate H089b (paired sign test vs matched spinless edge-reward control)
    c_36 = df[(df["arm"] == "dim2_r7_edge_ctrl") & (df["n"] == 36)].sort_values("seed")
    c_48 = df[(df["arm"] == "dim2_r7_edge_ctrl") & (df["n"] == 48)].sort_values("seed")
    p_36 = d2_36.sort_values("seed")
    p_48 = d2_48.sort_values("seed")
    n10_36 = int(((p_36["perfect_flat_2d"].values) & (~c_36["perfect_flat_2d"].values)).sum())
    n01_36 = int(((~p_36["perfect_flat_2d"].values) & (c_36["perfect_flat_2d"].values)).sum())
    n10_48 = int(((p_48["perfect_flat_2d"].values) & (~c_48["perfect_flat_2d"].values)).sum())
    n01_48 = int(((~p_48["perfect_flat_2d"].values) & (c_48["perfect_flat_2d"].values)).sum())
    p_val_36 = float(binomtest(n10_36, n10_36 + n01_36, 0.5, alternative="greater").pvalue) if (n10_36 + n01_36) > 0 else 1.0
    p_val_pool = float(binomtest(n10_36 + n10_48, n10_36 + n01_36 + n10_48 + n01_48, 0.5, alternative="greater").pvalue) if (n10_36 + n01_36 + n10_48 + n01_48) > 0 else 1.0
    h089b_checks = {
        "ctrl_zero_flat_2d": bool(int(c_36["perfect_flat_2d"].sum()) == 0 and int(c_48["perfect_flat_2d"].sum()) == 0),
        "n36_paired_p_lt_002": bool(p_val_36 < 0.02),
        "pooled_paired_p_lt_0001": bool(p_val_pool < 0.001),
    }

    # Gate H089c (curvature-forced 3 -> 4 valence jump at r = 5.75)
    o0 = df[df["arm"] == "odd_r575_g0"].sort_values("seed")
    o60 = df[df["arm"] == "odd_r575_g60"].sort_values("seed")
    deg_diff = o60["mean_deg"].values - o0["mean_deg"].values
    d4_diff = o60["frac_d4"].values - o0["frac_d4"].values
    n_d4_up = int((d4_diff > 0).sum())
    p_d4_two = float(binomtest(n_d4_up, len(d4_diff), 0.5, alternative="two-sided").pvalue)
    h089c_checks = {
        "g0_all_deg_le_315_d3_ge_085": bool((o0["mean_deg"] <= 3.15).all() and (o0["frac_d3"] >= 0.85).all()),
        "g60_all_bip_sc0": bool(o60["bipartite"].all() and (o60["sum_cong"] == 0).all()),
        "g60_deg_jump_all_and_ge045": bool((deg_diff > 0).all() and float(o60["mean_deg"].mean()) >= 3.50 and float(deg_diff.mean()) >= 0.45),
        "g60_d4_jump_all_and_ge050": bool((d4_diff > 0).all() and p_d4_two < 0.01 and float(o60["frac_d4"].mean()) >= 0.50),
        "g60_rms_flattening_ge3x": bool(float(o60["rms_kappa"].mean()) <= 0.09 and float(o0["rms_kappa"].mean()) >= 0.25 and (float(o0["rms_kappa"].mean()) / max(1e-9, float(o60["rms_kappa"].mean()))) >= 3.0),
    }

    runtime_total = time.perf_counter() - t_start
    summary = {
        "experiment": "EXP-054",
        "seed_stream": list(SEED_STREAM),
        "runtime_seconds": round(runtime_total, 2),
        "n_runs": int(len(df)),
        "aggregates": aggs,
        "paired_tests": {
            "dim2_vs_ctrl_N36_n10": n10_36,
            "dim2_vs_ctrl_N36_p": p_val_36,
            "dim2_vs_ctrl_N48_n10": n10_48,
            "dim2_vs_ctrl_pooled_n10": n10_36 + n10_48,
            "dim2_vs_ctrl_pooled_p": p_val_pool,
            "odd_r575_deg_jump_mean": float(deg_diff.mean()),
            "odd_r575_d4_jump_count": n_d4_up,
            "odd_r575_d4_two_sided_p": p_d4_two,
            "odd_r575_rms_ratio": float(o0["rms_kappa"].mean()) / max(1e-9, float(o60["rms_kappa"].mean())),
        },
        "gates": {
            "H089a_zero_target_degree_dimensional_staircase": {
                "passed": all(h089a_checks.values()),
                "checks": h089a_checks,
            },
            "H089b_af_spin_causal_necessity_zero_target_degree": {
                "passed": all(h089b_checks.values()),
                "checks": h089b_checks,
            },
            "H089c_curvature_forced_valence_jump_3_to_4": {
                "passed": all(h089c_checks.values()),
                "checks": h089c_checks,
            },
        },
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nEXP-054 COMPLETE in {runtime_total:.2f}s ({len(df)} runs).")
    for gname, gval in summary["gates"].items():
        print(f"  {gname}: {'PASS' if gval['passed'] else 'FAIL'} -> {gval['checks']}")


if __name__ == "__main__":
    main()
