"""EXP-056: Strictly Local Radius-3 Topological Conservation and Single-Universe
2D Manifold Crystallization (Zero Tarjan, Zero Wolff, Zero Global Moves).

100% strictly local Markov kernel K_loc(p_2, p_3, p_s) on simple graphs G in G_N
and Ising spins S in {-1, +1}^N:
  - Radius-1 single-spin heat-bath (inspects only N_G(v))
  - L2: Local 2-hop triadic edge toggle (z -> distinct u, v in N(z))
  - L3: Local 3-hop cycle edge toggle (z1 -> u, z2 in N(z1) -> v in N(z2)\\{z1, u})
  - LS: Local z-bridged 2-edge switch (z -> a, b in N(z) -> c in N(a)\\{z}, d in N(b)\\{z})

Zero global pair sampling, zero global 2-switches, zero global |E| Hastings ratio,
zero Tarjan/BFS connectivity checks, and wolff_every = 0 on all strictly local arms.

Pre-registered in experiments/EXP-056/SPECIFICATION.md (commit cb303bf).
Companion Proposed Theorem #20:
  mathematics/proofs/strictly_local_topological_conservation_theorem.md.
Fresh disjoint seed stream: np.random.SeedSequence([56056, 117]).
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
)

OUT_DIR = ROOT / "results" / "EXP-056"
SEED_STREAM = (56056, 117)
SPIN_PICKS_PER_STEP = 4
LAM4 = 7.5
GAMMA = 10.0
ETA = 2.0

ARM_SPECS: list[dict] = [
    {"arm": "strictly_local_j65", "n": 36, "seeds": list(range(10)), "J": -6.5, "mu": 0.0, "wolff": 0},
    {"arm": "strictly_local_j65", "n": 48, "seeds": list(range(6)), "J": -6.5, "mu": 0.0, "wolff": 0},
    {"arm": "strictly_local_edge_ctrl", "n": 36, "seeds": list(range(10)), "J": 0.0, "mu": 6.5, "wolff": 0},
    {"arm": "strictly_local_edge_ctrl", "n": 48, "seeds": list(range(6)), "J": 0.0, "mu": 6.5, "wolff": 0},
    {"arm": "strictly_local_j3_barrier", "n": 36, "seeds": list(range(10)), "J": -3.0, "mu": 0.0, "wolff": 0},
    {"arm": "local_plus_wolff_j65", "n": 36, "seeds": list(range(8)), "J": -6.5, "mu": 0.0, "wolff": 80},
]


def build_schedule(n: int) -> list[tuple[str, float, int, float, float]]:
    """Exact pre-registered schedule from SPECIFICATION.md (cb303bf)."""
    sched: list[tuple[str, float, int, float, float]] = [
        ("p0_1", 3.20, 6000, 0.25, 0.35),
        ("p0_2", 2.20, 8000, 0.25, 0.35),
        ("p0_3", 1.50, 10000, 0.20, 0.40),
        ("p0_4", 1.05, 14000, 0.15, 0.40),
        ("p0_5", 0.80, 14000, 0.10, 0.35),
        ("p0_6", 0.65, 12000, 0.05, 0.25),
    ]
    if n == 36:
        his = [0.64, 0.595, 0.55, 0.505, 0.46]
    elif n == 48:
        his = [0.66, 0.62, 0.58, 0.54, 0.50, 0.46]
    else:
        raise ValueError(f"Unsupported N={n}")
    for wi, hi in enumerate(his, start=1):
        sched.append((f"w{wi}_hi", float(hi), 12000, 0.01, 0.04))
        for gi, tg in enumerate([0.46, 0.38, 0.30, 0.24], start=1):
            sched.append((f"w{wi}_g{gi}", float(tg), 18000, 0.002, 0.010))
    sched.extend([("q_1", 0.12, 14000, 0.001, 0.005), ("q_2", 0.04, 12000, 0.001, 0.005)])
    return sched


@njit(cache=True)
def _run_stage_strictly_local_numba(
    S: np.ndarray,
    A: np.ndarray,
    A2: np.ndarray,
    adj: np.ndarray,
    deg: np.ndarray,
    kmat: np.ndarray,
    sum_k2: float,
    sum_cong: int,
    J: float,
    mu: float,
    lam4: float,
    gamma: float,
    eta: float,
    T: float,
    n_steps: int,
    spin_picks: int,
    wolff_every: int,
    p_2hop: float,
    p_3hop: float,
    seed_u64: np.uint64,
) -> tuple[float, int, int, int, np.uint64]:
    """100% strictly local radius<=3 kernel (L2 + L3 + LS + radius-1 single-spin heat-bath).
    Zero Tarjan/BFS, zero global pair sampling, zero global 2-switch, zero global edge counter,
    exact symmetric Hastings ratio = 1 on all three graph moves (Theorem 20 Part 1).
    """
    q = S.shape[0]
    n = A.shape[0]
    inv_T = 1.0 / T
    state = seed_u64
    in_U = np.zeros(n, dtype=np.int32)
    u_list = np.empty(n, dtype=np.int32)
    seen_e = np.zeros((n, n), dtype=np.int32)
    stamp = 0
    rem_u = np.empty(2, dtype=np.int32)
    rem_v = np.empty(2, dtype=np.int32)
    acc_count = 0
    prop_count = 0
    p_cut_3hop = p_2hop + p_3hop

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
        if u_move < p_cut_3hop:
            if u_move < p_2hop:
                # L2: local 2-hop triadic edge toggle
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
                # L3: local 3-hop cycle edge toggle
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
            prop_count += 1
            stamp += 1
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
            du0 = deg[u]
            dv0 = deg[v]
            if A[u, v] == 0:
                d_spin = -J * float(dot) - mu
                d_deg = lam4 * float(
                    (du0 - 3) * (du0 - 3)
                    - (du0 - 4) * (du0 - 4)
                    + (dv0 - 3) * (dv0 - 3)
                    - (dv0 - 4) * (dv0 - 4)
                )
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
                dH = d_spin + d_deg + gamma * d_k2 + eta * float(d_cong)
                accept = dH <= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(-dH * inv_T)
                if accept:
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
                d_spin = J * float(dot) + mu
                d_deg = lam4 * float(
                    (du0 - 5) * (du0 - 5)
                    - (du0 - 4) * (du0 - 4)
                    + (dv0 - 5) * (dv0 - 5)
                    - (dv0 - 4) * (dv0 - 4)
                )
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
                dH = d_spin + d_deg + gamma * d_k2 + eta * float(d_cong)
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
            # LS: local z-bridged 2-edge switch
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
                dd = 0
                for alpha in range(q):
                    dd += (
                        S[alpha, u] * S[alpha, x]
                        + S[alpha, v] * S[alpha, y]
                        - S[alpha, u] * S[alpha, v]
                        - S[alpha, x] * S[alpha, y]
                    )
                d_spin = -J * float(dd)
            d_cong = (
                _toggle_fast(A, A2, adj, deg, u, v, -1)
                + _toggle_fast(A, A2, adj, deg, x, y, -1)
                + _toggle_fast(A, A2, adj, deg, u, x, 1)
                + _toggle_fast(A, A2, adj, deg, v, y, 1)
            )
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
    return sum_k2, sum_cong, prop_count, acc_count, state


def total_t1_energy(
    A: np.ndarray, S: np.ndarray, J: float, mu: float, lam4: float, gamma: float, eta: float
) -> tuple[float, float, int, int]:
    """Exact from-scratch Theorem 1 Hamiltonian evaluation."""
    _, _, _, _, sk2, sc, m_e = _compute_full_state(A)
    degs = np.sum(A, axis=1, dtype=np.float64)
    e_spin = (
        -0.5 * J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
        if J != 0.0
        else 0.0
    )
    e_deg = lam4 * float(np.sum((degs - 4.0) ** 2))
    H = e_spin - mu * float(m_e) + e_deg + gamma * float(sk2) + eta * float(sc)
    return float(H), float(sk2), int(sc), int(m_e)


def make_paired_connected_er(n: int, seed_idx: int) -> tuple[np.ndarray, np.ndarray]:
    """Deterministic paired connected ER(N, 4.5/(N-1)) initial graph + random spin vector."""
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], n, seed_idx])
    rng = np.random.default_rng(ss)
    p = 4.5 / (n - 1)
    while True:
        R = rng.random((n, n))
        A = np.triu((R < p).astype(np.int8), k=1)
        A = (A + A.T).astype(np.int8)
        if nx.is_connected(nx.from_numpy_array(A)):
            break
    S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n))
    return A, S


def _mcmc_seed_u64(arm: str, n: int, seed_idx: int) -> np.uint64:
    arm_id = {
        "strictly_local_j65": 1,
        "strictly_local_edge_ctrl": 2,
        "strictly_local_j3_barrier": 3,
        "local_plus_wolff_j65": 4,
    }[arm]
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 9000 + arm_id, n, seed_idx])
    val = int(ss.generate_state(1, dtype=np.uint64)[0])
    return np.uint64(val if val != 0 else 1)


def _snapshot_frame(
    A: np.ndarray, S: np.ndarray, kmat: np.ndarray, label: str, T: float, prev_pts: np.ndarray | None = None
) -> tuple[dict, np.ndarray]:
    G = nx.from_numpy_array(A)
    n = A.shape[0]
    raw_pts = positions(G, before=prev_pts)
    pts = raw_pts - raw_pts.mean(axis=0, keepdims=True)
    r_max = float(np.max(np.linalg.norm(pts, axis=1)))
    if r_max > 1e-12:
        pts = pts / r_max
    edges = []
    for u, v in G.edges():
        edges.append([int(u), int(v), round(float(kmat[u, v]), 5)])
    degs = np.sum(A, axis=1)
    sk2 = float(np.sum(kmat[np.triu_indices(n, k=1)] ** 2))
    m_e = max(1, G.number_of_edges())
    frame = {
        "label": label,
        "T": round(float(T), 4),
        "pts": np.round(pts, 4).tolist(),
        "spins": S[0].astype(int).tolist(),
        "edges": edges,
        "rms_kappa": round(math.sqrt(sk2 / m_e), 5),
        "frac_d4": round(float(np.mean(degs == 4)), 4),
        "bipartite": bool(nx.is_bipartite(G)),
        "connected": bool(nx.is_connected(G)),
    }
    return frame, raw_pts


def run_single(job: dict) -> tuple[dict, np.ndarray, np.ndarray, list[dict]]:
    arm = str(job["arm"])
    n = int(job["n"])
    seed_idx = int(job["seed"])
    J = float(job["J"])
    mu = float(job["mu"])
    wolff = int(job["wolff"])
    record_movie = bool(job.get("record_movie", False))

    A, S = make_paired_connected_er(n, seed_idx)
    A = A.copy()
    S = S.copy()
    A2, adj, deg, kmat, sum_k2, sum_cong, _ = _compute_full_state(A)
    rs = _mcmc_seed_u64(arm, n, seed_idx)
    sched = build_schedule(n)

    snap_indices: set[int] = set()
    if record_movie:
        L = len(sched)
        snap_indices = {0, 2, 5, L // 3, (2 * L) // 3, L - 1}
    movie_frames: list[dict] = []
    prev_pts: np.ndarray | None = None
    if record_movie:
        fr0, prev_pts = _snapshot_frame(A, S, kmat, "init", sched[0][1], prev_pts)
        movie_frames.append(fr0)

    t0 = time.perf_counter()
    tot_prop = 0
    tot_acc = 0
    for si, (st_lbl, T, n_st, p2, p3) in enumerate(sched):
        sum_k2, sum_cong, pr, ac, rs = _run_stage_strictly_local_numba(
            S, A, A2, adj, deg, kmat, float(sum_k2), int(sum_cong),
            J, mu, LAM4, GAMMA, ETA, float(T), int(n_st),
            SPIN_PICKS_PER_STEP, wolff, float(p2), float(p3), np.uint64(rs),
        )
        tot_prop += int(pr)
        tot_acc += int(ac)
        if record_movie and si in snap_indices:
            _, _, _, kmat_clean, _, _, _ = _compute_full_state(A)
            fr_i, prev_pts = _snapshot_frame(A, S, kmat_clean, st_lbl, T, prev_pts)
            movie_frames.append(fr_i)
    runtime_s = time.perf_counter() - t0

    H_fin, true_k2, true_sc, true_m = total_t1_energy(A, S, J, mu, LAM4, GAMMA, ETA)
    _, _, _, kmat_true, _, _, _ = _compute_full_state(A)
    degs = np.sum(A, axis=1)
    G = nx.from_numpy_array(A)
    n_comps = int(nx.number_connected_components(G))
    is_conn = n_comps == 1
    lcc_frac = max((len(c) for c in nx.connected_components(G)), default=0) / float(n)
    is_bip = bool(nx.is_bipartite(G))
    rms_k = float(math.sqrt(max(0.0, true_k2) / max(1, true_m)))
    iu, iv = np.triu_indices(n, k=1)
    edge_mask = A[iu, iv] > 0
    edge_k = kmat_true[iu, iv][edge_mask]
    frac_flat = float(np.mean(np.abs(edge_k) < 1e-9)) if len(edge_k) > 0 else 0.0
    frac_d4 = float(np.mean(degs == 4))
    mean_deg = float(np.mean(degs))
    frust = int(np.sum((S[0][:, None] * S[0][None, :] > 0) & (A > 0)) // 2) if J != 0.0 else -1
    abs_mag = abs(int(np.sum(S[0]))) if J != 0.0 else -1

    perf_2d = False
    non_thin_2d = False
    a01_key = ""
    a01_shape = ""
    a01_systole = 0
    if is_conn and is_bip and frac_d4 == 1.0 and rms_k < 1e-9 and true_sc == 0:
        is_surf, _ = classify_flat_surface_strict(A)
        if is_surf:
            try:
                deck = a01_surface.classify(G)
                a01_key = str(deck.key)
                a01_systole = int(deck.systole)
                if a01_systole * a01_systole >= n:
                    a01_shape = "compact"
                elif 16 * a01_systole * a01_systole <= 9 * n:
                    a01_shape = "thin"
                else:
                    a01_shape = "intermediate"
                perf_2d = True
                non_thin_2d = a01_systole >= 6
            except Exception:
                perf_2d = False

    spec = exact_local_spectral_dims(A) if true_m > 0 else {"d_s_loc_15": 0.0}
    d_s_loc_15 = float(spec["d_s_loc_15"])
    reeb_w = int(compute_reeb_1width(G)) if is_conn else 0

    primal_ub, dual_lb, cert_cut = -1, -1, False
    if is_conn and n == 48 and arm == "strictly_local_j65":
        primal_ub, dual_lb, cert_cut = exact_min_bisection_milp(A, threshold=10, time_limit=15.0)

    row = {
        "arm": arm,
        "n": n,
        "seed": seed_idx,
        "J": J,
        "mu": mu,
        "lam4": LAM4,
        "gamma": GAMMA,
        "eta": ETA,
        "wolff_every": wolff,
        "n_components": n_comps,
        "lcc_frac": lcc_frac,
        "bipartite": is_bip,
        "frustrated_edges": frust,
        "abs_magnetization": abs_mag,
        "m_edges": true_m,
        "mean_deg": mean_deg,
        "frac_d4": frac_d4,
        "sum_k2": true_k2,
        "rms_kappa": rms_k,
        "frac_flat": frac_flat,
        "sum_cong": true_sc,
        "final_energy": H_fin,
        "perfect_flat_2d": perf_2d,
        "non_thin_flat_2d": non_thin_2d,
        "a01_key": a01_key,
        "a01_shape": a01_shape,
        "a01_systole": a01_systole,
        "d_s_loc_15": d_s_loc_15,
        "reeb_1width": reeb_w,
        "bal_cut_primal_ub": int(primal_ub),
        "bal_cut_dual_lb": int(dual_lb),
        "cert_2d_cut": bool(cert_cut),
        "proposals": tot_prop,
        "accepts": tot_acc,
        "runtime_s": runtime_s,
    }
    return row, A, S, movie_frames


def evaluate_gates(df: pd.DataFrame) -> dict:
    # H090a
    all_conn = bool((df["n_components"] == 1).all())
    j65_36 = df[(df["arm"] == "strictly_local_j65") & (df["n"] == 36)].sort_values("seed")
    j65_48 = df[(df["arm"] == "strictly_local_j65") & (df["n"] == 48)].sort_values("seed")
    ctrl_36 = df[(df["arm"] == "strictly_local_edge_ctrl") & (df["n"] == 36)].sort_values("seed")
    ctrl_48 = df[(df["arm"] == "strictly_local_edge_ctrl") & (df["n"] == 48)].sort_values("seed")
    j3_36 = df[(df["arm"] == "strictly_local_j3_barrier") & (df["n"] == 36)].sort_values("seed")
    wolff_36 = df[(df["arm"] == "local_plus_wolff_j65") & (df["n"] == 36)].sort_values("seed")

    cryst_36 = int(j65_36["non_thin_flat_2d"].sum())
    bip_36 = int(j65_36["bipartite"].sum())
    cryst_rows_36 = j65_36[j65_36["non_thin_flat_2d"]]
    mag0_on_cryst = bool((cryst_rows_36["abs_magnetization"] == 0).all()) if len(cryst_rows_36) > 0 else False
    h090a_2 = (cryst_36 >= 5) and (bip_36 >= 9) and mag0_on_cryst

    bip_48 = int(((j65_48["bipartite"]) & (j65_48["frustrated_edges"] == 0) & (j65_48["abs_magnetization"] == 0)).sum())
    d4_48 = float(j65_48["frac_d4"].mean())
    rms_48 = float(j65_48["rms_kappa"].mean())
    flat_48 = float(j65_48["frac_flat"].mean())
    ds_48 = float(j65_48["d_s_loc_15"].mean())
    reeb_48 = float(j65_48["reeb_1width"].mean())
    milp_48 = int((j65_48["bal_cut_dual_lb"] >= 10).sum())
    h090a_3 = (
        (bip_48 >= 5)
        and (d4_48 >= 0.90)
        and (rms_48 <= 0.12)
        and (flat_48 >= 0.70)
        and (ds_48 >= 1.65)
        and (reeb_48 >= 5.20)
        and (milp_48 == 6)
    )
    h090a_pass = all_conn and h090a_2 and h090a_3

    # H090b
    ctrl_all = df[df["arm"] == "strictly_local_edge_ctrl"]
    ctrl_cryst = int(ctrl_all["perfect_flat_2d"].sum())
    ctrl_bip = int(ctrl_all["bipartite"].sum())
    h090b_1 = (ctrl_cryst == 0) and (ctrl_bip == 0)
    wins_36 = int((j65_36["non_thin_flat_2d"].values.astype(int) > ctrl_36["non_thin_flat_2d"].values.astype(int)).sum())
    losses_36 = int((j65_36["non_thin_flat_2d"].values.astype(int) < ctrl_36["non_thin_flat_2d"].values.astype(int)).sum())
    p_36 = float(binomtest(wins_36, wins_36 + losses_36, 0.5, alternative="greater").pvalue) if (wins_36 + losses_36) > 0 else 1.0
    wins_rms_48 = int((j65_48["rms_kappa"].values < ctrl_48["rms_kappa"].values).sum())
    p_rms_48 = float(binomtest(wins_rms_48, 6, 0.5, alternative="greater").pvalue)
    h090b_2 = (p_36 < 0.01) and (wins_rms_48 == 6) and (p_rms_48 < 0.02)
    h090b_pass = h090b_1 and h090b_2

    # H090c
    bip_wins_bar = int((j65_36["bipartite"].values.astype(int) > j3_36["bipartite"].values.astype(int)).sum())
    bip_losses_bar = int((j65_36["bipartite"].values.astype(int) < j3_36["bipartite"].values.astype(int)).sum())
    p_bar_bip = (
        float(binomtest(bip_wins_bar, bip_wins_bar + bip_losses_bar, 0.5, alternative="greater").pvalue)
        if (bip_wins_bar + bip_losses_bar) > 0
        else 1.0
    )
    cryst_j3 = int(j3_36["non_thin_flat_2d"].sum())
    cryst_delta_bar = cryst_36 - cryst_j3
    h090c_1 = (p_bar_bip < 0.02) and (cryst_delta_bar >= 4)

    j65_36_8 = j65_36[j65_36["seed"] < 8].sort_values("seed")
    cryst_j65_8 = int(j65_36_8["non_thin_flat_2d"].sum())
    cryst_wolff_8 = int(wolff_36["non_thin_flat_2d"].sum())
    mean_mag_8 = float(j65_36_8["abs_magnetization"].mean())
    h090c_2 = (cryst_j65_8 >= cryst_wolff_8) and (mean_mag_8 <= 2.0)
    h090c_pass = h090c_1 and h090c_2

    return {
        "H090a": {
            "pass": h090a_pass,
            "all_connected_50_50": all_conn,
            "n36_non_thin_crystals": cryst_36,
            "n36_bipartite": bip_36,
            "n36_mag0_on_all_crystals": mag0_on_cryst,
            "gate_2_pass": h090a_2,
            "n48_bip_frust0_mag0": bip_48,
            "n48_mean_frac_d4": d4_48,
            "n48_mean_rms_kappa": rms_48,
            "n48_mean_frac_flat": flat_48,
            "n48_mean_d_s_loc_15": ds_48,
            "n48_mean_reeb_1width": reeb_48,
            "n48_milp_ge_10": milp_48,
            "gate_3_pass": h090a_3,
        },
        "H090b": {
            "pass": h090b_pass,
            "ctrl_crystals_of_16": ctrl_cryst,
            "ctrl_bipartite_of_16": ctrl_bip,
            "n36_paired_crystal_wins": wins_36,
            "n36_paired_p": p_36,
            "n48_paired_rms_wins": wins_rms_48,
            "n48_paired_rms_p": p_rms_48,
        },
        "H090c": {
            "pass": h090c_pass,
            "barrier_bip_wins": bip_wins_bar,
            "barrier_bip_losses": bip_losses_bar,
            "barrier_bip_p": p_bar_bip,
            "j3_n36_crystals": cryst_j3,
            "cryst_delta_j65_minus_j3": cryst_delta_bar,
            "gate_1_pass": h090c_1,
            "paired8_j65_crystals": cryst_j65_8,
            "paired8_wolff_crystals": cryst_wolff_8,
            "paired8_j65_mean_abs_mag": mean_mag_8,
            "gate_2_pass": h090c_2,
        },
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs: list[dict] = []
    for sp in ARM_SPECS:
        for s in sp["seeds"]:
            jobs.append(
                {
                    "arm": sp["arm"],
                    "n": sp["n"],
                    "seed": s,
                    "J": sp["J"],
                    "mu": sp["mu"],
                    "wolff": sp["wolff"],
                    "record_movie": (sp["n"] == 36 and s == 0),
                }
            )

    # Pre-warm Numba cache in parent before spawning workers
    A0, S0 = make_paired_connected_er(8, 0)
    A20, adj0, deg0, km0, sk20, sc0, _ = _compute_full_state(A0)
    _run_stage_strictly_local_numba(
        S0, A0, A20, adj0, deg0, km0, sk20, sc0, -6.5, 0.0, LAM4, GAMMA, ETA, 1.0, 10, 4, 0, 0.3, 0.3, np.uint64(12345)
    )

    n_workers = min(12, os.cpu_count() or 8)
    print(f"EXP-056 launching {len(jobs)} runs on {n_workers} workers...", flush=True)
    t0 = time.perf_counter()
    rows: list[dict] = []
    npz_data: dict[str, np.ndarray] = {}
    movie_data: dict[str, list[dict]] = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for row, A, S, frames in ex.map(run_single, jobs):
            key = f"{row['arm']}_N{row['n']}_s{row['seed']}"
            rows.append(row)
            npz_data[f"{key}_A"] = A
            npz_data[f"{key}_S"] = S
            if frames:
                movie_data[key] = frames
            print(
                f"  {key:34s} dt={row['runtime_s']:5.1f}s conn={int(row['n_components']==1)} "
                f"bip={int(row['bipartite'])} frust={row['frustrated_edges']:2d} |M|={row['abs_magnetization']:2d} "
                f"d4={row['frac_d4']:.2f} rms={row['rms_kappa']:.4f} surf={row['a01_key'] or '-'}",
                flush=True,
            )

    wall_s = time.perf_counter() - t0
    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_data)
    (OUT_DIR / "movie_trajectories.json").write_text(json.dumps(movie_data), encoding="utf-8")

    gates = evaluate_gates(df)
    summary = {
        "experiment": "EXP-056",
        "seed_stream": list(SEED_STREAM),
        "n_runs": len(df),
        "n_workers": n_workers,
        "wall_time_s": wall_s,
        "gates": gates,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nEXP-056 COMPLETE in {wall_s:.2f}s ({len(df)} runs)")
    print(json.dumps(gates, indent=2), flush=True)


if __name__ == "__main__":
    main()
