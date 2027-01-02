"""EXP-066d: Breaking the Defect-Healing Memory-Erasure Wall via Coordinate-Free
Initial-Coupling Synaptic Inertia (LOCALITY 3/4 -> 4/4 Adjudication, 120 Paired Runs).

Pre-registered in experiments/EXP-066d/SPECIFICATION.md (frozen before code and data).
Companion Lean 4.37.1 machine-verified theorem:
  mathematics/lean/EmergenceProofs/SynapticInertiaFlatBarrier.lean (7 kernel-verified statements)
Fresh disjoint unseen seed stream: np.random.SeedSequence([660665, 443]).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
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
sys.path.insert(0, str(ROOT / "experiments" / "EXP-066c"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit
from scipy.stats import binomtest, fisher_exact, spearmanr, ttest_ind, wilcoxon

import run_exp066 as base
import run_exp066c as e66c
from run_exp066 import (
    _compute_full_state_fast,
    _rng_next,
    _rng_u01,
    _toggle_fast,
)
import surface as a01_surface

OUT_DIR = ROOT / "results" / "EXP-066d"
SEED_STREAM = (660665, 443)
N_LIST = (48, 64)
N_SEEDS = 12
MAX_WORKERS = 6
SHUF_REPS = 10

# Frozen Phase-1 parameters (identical to EXP-066b/c interior band)
P1_ALPHA = 14.0
P1_ETA = 4.0
P1_FAMILIES: dict[str, tuple[float, float]] = {
    "af_plaq": (-108.0, 45.0),
    "af_ablate_b0": (-98.0, 0.0),
}

# Frozen Phase-2 zero-target-4 strictly-local parameters (symmetric midpoint r = |J2|/alpha = 7)
P2_J2 = -28.0
P2_ALPHA = 4.0
P2_GAMMA = 10.0
P2_ETA = 2.0

# Exact Lean 4 sharp LS over-pinning ceiling for delta = 0.1: mu* = gamma / (8 * delta) = 12.5
MU_CEILING_LEAN = P2_GAMMA / (8.0 * 0.1)

# Frozen constant-T healing configurations
HEAL_CONFIG: dict[int, tuple[float, int]] = {
    48: (0.35, 12_000_000),
    64: (0.42, 18_000_000),
}
HEAL_SPIN_PICKS = 1
HEAL_P2HOP = 0.002
HEAL_P3HOP = 0.020
HEAL_CHUNK = 500_000

# Five pre-registered paired arms: (arm_name, p1_family, mu_mem, start_mode)
ARMS: list[tuple[str, str, float, str]] = [
    ("mem_int", "af_plaq", 6.5, "A1"),
    ("mem0", "af_plaq", 0.0, "A1"),
    ("mem_over", "af_plaq", 22.0, "A1"),
    ("shuf_mem_int", "af_plaq", 6.5, "A1_shuf"),
    ("ablate_b0_mem_int", "af_ablate_b0", 6.5, "A1"),
]


@njit(cache=True)
def run_strictly_local_mem(
    S: np.ndarray, A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray,
    kmat: np.ndarray, W0_centered: np.ndarray, sum_k2: float, sum_cong: int, sum_w0c: float,
    J: float, alpha_w: float, gamma: float, eta: float, mu_mem: float, T: float,
    n_steps: int, spin_picks: int, p_2hop: float, p_3hop: float,
    seed_u64: np.uint64, stop_on_flat: bool,
) -> tuple[float, int, float, int, int, int, int, int, np.uint64]:
    """100% strictly local radius-<=3 MCMC (L2 + L3 + LS + radius-1 single-spin heat-bath)
    with coordinate-free initial-coupling synaptic inertia -mu_mem * sum_{uv in E} (W0_uv - 0.5).
    ZERO global moves, ZERO Tarjan/BFS, ZERO Wolff clusters, ZERO target-degree integer,
    ZERO access to any Phase-1 binary graph.
    Returns (sum_k2, sum_cong, sum_w0c, acc_add, acc_del, acc_ls, steps_done, hit_flat, next_seed).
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
            w_uv = W0_centered[u, v]
            if A[u, v] == 0:
                d_base = -J * float(dot) + alpha_w * float(du0 + dv0) - mu_mem * w_uv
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
                    d_k2, n_aff, ok = e66c._eval_local_orc_early_abort(
                        A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 0,
                        aff_u, aff_v, aff_k, max_dk2,
                    )
                else:
                    d_k2 = 0.0; n_aff = 0; ok = True
                if ok and (d_nonk + gamma * d_k2 <= dH_lim):
                    sum_cong += d_cong
                    sum_w0c += w_uv
                    if gamma > 0.0:
                        sum_k2 += d_k2
                        for idx in range(n_aff):
                            ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                            kmat[ai, bi] = ki; kmat[bi, ai] = ki
                    acc_add += 1
                    if stop_on_flat and sum_cong == 0 and sum_k2 < 1e-8:
                        return sum_k2, sum_cong, sum_w0c, acc_add, acc_del, acc_ls, step_idx + 1, 1, state
                else:
                    _toggle_fast(A, A2, adj, deg, u, v, -1)
            else:
                d_base = J * float(dot) - alpha_w * float((du0 - 1) + (dv0 - 1)) + mu_mem * w_uv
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
                    d_k2, n_aff, ok = e66c._eval_local_orc_early_abort(
                        A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 1,
                        aff_u, aff_v, aff_k, max_dk2,
                    )
                else:
                    d_k2 = 0.0; n_aff = 0; ok = True
                if ok and (d_nonk + gamma * d_k2 <= dH_lim):
                    sum_cong += d_cong
                    sum_w0c -= w_uv
                    if gamma > 0.0:
                        sum_k2 += d_k2
                        kmat[u, v] = 0.0; kmat[v, u] = 0.0
                        for idx in range(n_aff):
                            ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                            kmat[ai, bi] = ki; kmat[bi, ai] = ki
                    acc_del += 1
                    if stop_on_flat and sum_cong == 0 and sum_k2 < 1e-8:
                        return sum_k2, sum_cong, sum_w0c, acc_add, acc_del, acc_ls, step_idx + 1, 1, state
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
            d_w0c = (W0_centered[u, x] + W0_centered[v, y]) - (W0_centered[u, v] + W0_centered[x, y])
            d_mem = -mu_mem * d_w0c
            if gamma > 0.0 and (d_spin + d_mem - gamma * sum_k2 > dH_lim + slack):
                continue
            d_cong = (
                _toggle_fast(A, A2, adj, deg, u, v, -1)
                + _toggle_fast(A, A2, adj, deg, x, y, -1)
                + _toggle_fast(A, A2, adj, deg, u, x, 1)
                + _toggle_fast(A, A2, adj, deg, v, y, 1)
            )
            d_nonk = d_spin + d_mem + eta * float(d_cong)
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
                d_k2, n_aff, ok = e66c._eval_local_orc_early_abort(
                    A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 2,
                    aff_u, aff_v, aff_k, max_dk2,
                )
            else:
                d_k2 = 0.0; n_aff = 0; ok = True
            if ok and (d_nonk + gamma * d_k2 <= dH_lim):
                sum_cong += d_cong
                sum_w0c += d_w0c
                if gamma > 0.0:
                    sum_k2 += d_k2
                    kmat[u, v] = 0.0; kmat[v, u] = 0.0; kmat[x, y] = 0.0; kmat[y, x] = 0.0
                    for idx in range(n_aff):
                        ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                        kmat[ai, bi] = ki; kmat[bi, ai] = ki
                acc_ls += 1
                if stop_on_flat and sum_cong == 0 and sum_k2 < 1e-8:
                    return sum_k2, sum_cong, sum_w0c, acc_add, acc_del, acc_ls, step_idx + 1, 1, state
            else:
                _toggle_fast(A, A2, adj, deg, v, y, -1)
                _toggle_fast(A, A2, adj, deg, u, x, -1)
                _toggle_fast(A, A2, adj, deg, x, y, 1)
                _toggle_fast(A, A2, adj, deg, u, v, 1)

    return sum_k2, sum_cong, sum_w0c, acc_add, acc_del, acc_ls, n_steps, 0, state


def total_mem_energy(
    A: np.ndarray, S: np.ndarray, W0_c: np.ndarray,
    J: float, alpha: float, gamma: float, eta: float, mu_mem: float,
) -> tuple[float, float, int, int, float]:
    """Exact discrete Hamiltonian H_mem(A, S) = H_base(A, S) - mu_mem * sum_{uv in E} (W0_uv - 0.5)."""
    H_base, k2, sc, m = base.total_discrete_energy(A, S, J, alpha, gamma, eta)
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    sum_w0c = float(np.sum(W0_c[iu, iv][A[iu, iv] > 0]))
    return float(H_base - mu_mem * sum_w0c), float(k2), int(sc), int(m), float(sum_w0c)


def make_bip_shuf(A: np.ndarray, s: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Connected degree- and spin-bipartition-preserving Maslov-Sneppen shuffle of A."""
    G = nx.from_numpy_array(A)
    was_conn = nx.is_connected(G)
    was_bip = nx.is_bipartite(G)
    deg_in = A.sum(axis=1).copy()
    edges = list(G.edges())
    m = len(edges)
    swaps = 0
    attempts = 0
    while swaps < 8 * m and attempts < 50 * m:
        attempts += 1
        i = int(rng.integers(0, m))
        j = int(rng.integers(0, m - 1))
        if j >= i:
            j += 1
        u, v = edges[i]
        x, y = edges[j]
        if len({u, v, x, y}) < 4:
            continue
        if s[u] == s[x]:
            x, y = y, x
        if s[u] == s[x] or s[v] == s[y]:
            continue
        if G.has_edge(u, x) or G.has_edge(v, y):
            continue
        G.remove_edge(u, v)
        G.remove_edge(x, y)
        G.add_edge(u, x)
        G.add_edge(v, y)
        if (not was_conn) or nx.is_connected(G):
            edges[i] = (u, x)
            edges[j] = (v, y)
            swaps += 1
        else:
            G.remove_edge(u, x)
            G.remove_edge(v, y)
            G.add_edge(u, v)
            G.add_edge(x, y)
    A_out = nx.to_numpy_array(G, dtype=np.int8)
    assert np.array_equal(A_out.sum(axis=1), deg_in)
    assert int(A_out.sum() // 2) == m
    assert nx.is_connected(G) == was_conn
    assert nx.is_bipartite(G) == was_bip
    return A_out


def warmup_kernels() -> None:
    """Compile and warm up Numba kernels once before launching worker processes."""
    e66c.warmup_kernels()
    A_w = np.zeros((6, 6), dtype=np.int8)
    for i in range(6):
        A_w[i, (i + 1) % 6] = 1
        A_w[(i + 1) % 6, i] = 1
    S_w = np.array([[1, -1, 1, -1, 1, -1]], dtype=np.int8)
    W0c_w = np.zeros((6, 6), dtype=np.float64)
    A2_w, adj_w, deg_w, kmat_w, sk2_w, sc_w, _ = _compute_full_state_fast(A_w)
    run_strictly_local_mem(
        S_w, A_w, A2_w, adj_w, deg_w, kmat_w, W0c_w, float(sk2_w), int(sc_w), 0.0,
        P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA, 6.5, 0.35, 10, 1, 0.002, 0.020, np.uint64(12345), True,
    )


def compute_within_bip_w0(W0: np.ndarray, A: np.ndarray, S: np.ndarray) -> tuple[float, float, float, float]:
    """Within-bipartition W0 memory restricted exclusively to opposite-spin pairs (s_u != s_v)."""
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    s = S[0]
    opp = s[iu] != s[iv]
    w_on = W0[iu, iv][opp & (A[iu, iv] > 0)]
    w_off = W0[iu, iv][opp & (A[iu, iv] == 0)]
    if len(w_on) < 2 or len(w_off) < 2:
        return float("nan"), float("nan"), float("nan"), 1.0
    m_on = float(np.mean(w_on))
    m_off = float(np.mean(w_off))
    pval = float(ttest_ind(w_on, w_off, equal_var=False, alternative="greater").pvalue)
    return m_on, m_off, float(m_on - m_off), pval


def build_pair_specs() -> list[dict]:
    """Deterministically spawn SeedSequences for all 24 (N, seed) pairs from [660665, 443]."""
    master_ss = np.random.SeedSequence(list(SEED_STREAM))
    pair_streams = master_ss.spawn(len(N_LIST) * N_SEEDS)
    specs: list[dict] = []
    idx = 0
    for n in N_LIST:
        for seed in range(N_SEEDS):
            p_ss = pair_streams[idx]
            idx += 1
            # 1 init + 2 Phase-1 + 1 shuf + 2*len(ARMS) Phase-2 & twin streams
            children = p_ss.spawn(4 + 2 * len(ARMS))
            init_ss = children[0]
            p1_plaq_ss = children[1]
            p1_b0_ss = children[2]
            shuf_ss = children[3]
            arm_ss: dict[str, dict] = {}
            for ai, (arm_name, fam, mu_mem, start_mode) in enumerate(ARMS):
                arm_ss[arm_name] = {
                    "arm": arm_name,
                    "family": fam,
                    "mu_mem": float(mu_mem),
                    "start_mode": start_mode,
                    "p2_ss": children[4 + 2 * ai],
                    "sh2_bip_ss": children[4 + 2 * ai + 1],
                }
            W0, S0 = base.make_all_to_all_start(n, np.random.default_rng(init_ss))
            specs.append({
                "n": int(n),
                "seed": int(seed),
                "W0": W0.astype(np.float64),
                "S0": S0.astype(np.int8),
                "p1_plaq_ss": p1_plaq_ss,
                "p1_b0_ss": p1_b0_ss,
                "shuf_ss": shuf_ss,
                "arms": arm_ss,
            })
    return specs


def prepare_phase1_pair(pair_spec: dict) -> dict:
    """Run Phase 1 (af_plaq and af_ablate_b0) and connected bipartition-preserving shuffle once per pair."""
    n = int(pair_spec["n"])
    seed = int(pair_spec["seed"])
    W0 = pair_spec["W0"]
    S0 = pair_spec["S0"]
    iu, iv = np.triu_indices(n, k=1)

    p1_out: dict[str, dict] = {}
    for fam, ss_key in (("af_plaq", "p1_plaq_ss"), ("af_ablate_b0", "p1_b0_ss")):
        J1, beta1 = P1_FAMILIES[fam]
        t0 = time.perf_counter()
        W1, S1, max_nonbin, _ = base.continuous_phase1(
            W0, S0, J1, P1_ALPHA, P1_ETA, beta1, np.random.default_rng(pair_spec[ss_key]),
        )
        p1_sec = time.perf_counter() - t0
        A1 = (W1 >= 0.5).astype(np.int8)
        np.fill_diagonal(A1, 0)
        G1 = nx.from_numpy_array(A1)
        p1_conn = bool(nx.is_connected(G1))
        p1_bip = bool(nx.is_bipartite(G1))
        _, p1_k2, p1_sc, p1_me = base.total_discrete_energy(A1, S1, P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA)
        p1_tri, p1_sq = base.count_triangles_and_squares(A1)
        p1_rms = float(math.sqrt(max(0.0, p1_k2) / max(1, p1_me)))
        p1_md = float(nx.average_shortest_path_length(G1)) if p1_conn else float("nan")
        p1_w0_on, p1_w0_off, p1_w0_diff, p1_w0_p = compute_within_bip_w0(W0, A1, S1)
        p1_out[fam] = {
            "A1": A1.astype(np.int8),
            "S1": S1.astype(np.int8),
            "stats": {
                "p1_seconds": round(float(p1_sec), 3),
                "p1_max_nonbin": float(max_nonbin),
                "p1_is_connected": bool(p1_conn),
                "p1_is_bipartite": bool(p1_bip),
                "p1_m_edges": int(p1_me),
                "p1_triangles": int(p1_tri),
                "p1_squares": int(p1_sq),
                "p1_sum_cong": int(p1_sc),
                "p1_rms_kappa": float(p1_rms),
                "p1_mean_dist": float(p1_md),
                "p1_w0_diff_bip": float(p1_w0_diff),
                "p1_w0_bip_p": float(p1_w0_p),
            },
        }

    A1_shuf = make_bip_shuf(
        p1_out["af_plaq"]["A1"],
        p1_out["af_plaq"]["S1"][0],
        np.random.default_rng(pair_spec["shuf_ss"]),
    )
    shuf_ov = int(np.sum((p1_out["af_plaq"]["A1"][iu, iv] > 0) & (A1_shuf[iu, iv] > 0)))
    return {
        "n": n,
        "seed": seed,
        "W0": W0,
        "S0": S0,
        "p1": p1_out,
        "A1_shuf": A1_shuf.astype(np.int8),
        "shuf_init_overlap": int(shuf_ov),
        "arms": pair_spec["arms"],
    }


def run_single_arm_task(task: dict) -> tuple[dict, dict[str, np.ndarray]]:
    """Execute one strictly-local Phase-2 trajectory and compute full terminal metrics."""
    arm = str(task["arm"])
    family = str(task["family"])
    mu_mem = float(task["mu_mem"])
    start_mode = str(task["start_mode"])
    n = int(task["n"])
    seed = int(task["seed"])
    W0 = task["W0"].astype(np.float64)
    A1 = task["A1"].astype(np.int8)
    S1 = task["S1"].astype(np.int8)
    A_init = task["A_init"].astype(np.int8)
    p1_stats = dict(task["p1_stats"])

    T_hold, max_steps = HEAL_CONFIG[n]
    W0_c = (W0 - 0.5).astype(np.float64)
    iu, iv = np.triu_indices(n, k=1)

    A = A_init.copy()
    S = S1.copy()
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_fast(A)
    sw0c = float(np.sum(W0_c[iu, iv][A[iu, iv] > 0]))

    rng_p2 = np.random.default_rng(task["p2_ss"])
    st = np.uint64(int(rng_p2.integers(1, (1 << 63) - 1, dtype=np.uint64)))

    t0 = time.perf_counter()
    tot_add = tot_del = tot_ls = steps_done = 0
    closed_step = -1
    while steps_done < max_steps:
        take = min(HEAL_CHUNK, max_steps - steps_done)
        sk2, sc, sw0c, aa, ad, als, sd, hit, st = run_strictly_local_mem(
            S, A, A2, adj, deg, kmat, W0_c, float(sk2), int(sc), float(sw0c),
            P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA, mu_mem, float(T_hold), int(take),
            HEAL_SPIN_PICKS, HEAL_P2HOP, HEAL_P3HOP, np.uint64(st), True,
        )
        tot_add += int(aa)
        tot_del += int(ad)
        tot_ls += int(als)
        steps_done += int(sd)
        if hit == 1:
            _, tk2_chk, tsc_chk, _, tw0c_chk = total_mem_energy(
                A, S, W0_c, P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA, mu_mem,
            )
            if abs(sk2 - tk2_chk) > 1e-8 or sc != tsc_chk or abs(sw0c - tw0c_chk) > 1e-9:
                raise RuntimeError(
                    f"Incremental drift on {arm} N={n} s={seed}: "
                    f"dk2={abs(sk2 - tk2_chk):.3e}, dsc={sc - tsc_chk}, dw0={abs(sw0c - tw0c_chk):.3e}"
                )
            sk2 = tk2_chk
            sc = tsc_chk
            sw0c = tw0c_chk
            if tk2_chk < 1e-10 and tsc_chk == 0:
                is_flat, _ = base.classify_flat_surface_strict(A)
                if is_flat:
                    closed_step = steps_done
                    break
    p2_sec = time.perf_counter() - t0

    H_fin, true_k2, true_sc, true_m, true_w0c = total_mem_energy(
        A, S, W0_c, P2_J2, P2_ALPHA, P2_GAMMA, P2_ETA, mu_mem,
    )
    inc_k2_err = abs(float(sk2) - true_k2)
    inc_sc_err = abs(int(sc) - true_sc)
    inc_w0c_err = abs(float(sw0c) - true_w0c)
    max_inc_err = float(
        P2_GAMMA * inc_k2_err + P2_ETA * float(inc_sc_err) + abs(mu_mem) * inc_w0c_err
    )
    if inc_sc_err != 0 or max_inc_err >= 1e-10:
        raise RuntimeError(
            f"Terminal incremental energy error {max_inc_err:.3e} (sc_err={inc_sc_err}) on {arm} N={n} s={seed}"
        )

    G = nx.from_numpy_array(A)
    is_conn = bool(nx.is_connected(G))
    is_bip = bool(nx.is_bipartite(G))
    degs = A.sum(axis=1)
    frac_d4 = float(np.mean(degs == 4))
    tri, sq = base.count_triangles_and_squares(A)
    rms_k = float(math.sqrt(max(0.0, true_k2) / max(1, true_m)))
    _, _, _, kmat_ex, _, _, _ = _compute_full_state_fast(A)
    em = A[iu, iv] != 0
    ks = kmat_ex[iu[em], iv[em]]
    frac_flat = float(np.mean(np.abs(ks) < 1e-9)) if len(ks) > 0 else 0.0

    # Microscopic A1 retention per SPECIFICATION Section 3: |E(A1) cap E(A)| / |E(A1)|
    m1 = int(np.sum(A1[iu, iv] > 0))
    inter_edges = int(np.sum((A1[iu, iv] > 0) & (A[iu, iv] > 0)))
    edge_retention = float(inter_edges / max(1, m1))

    # Within-bipartition W0 memory (immune to bipartition-cut confound)
    w0_on_bip, w0_off_bip, w0_diff_bip, w0_bip_p = compute_within_bip_w0(W0, A, S)

    # Mesoscopic geometric memory rho_S(D_A1, D_A)
    rho_s, rho_p, mean_edge_d1, odd_null_d1 = e66c.compute_geometric_memory(A1, S1, A)

    # Exact flat 2D manifold certification + A01 classification
    spin_blind_flat, ori = base.classify_flat_surface_strict(A)
    a01_key = ""
    ori_label = ""
    is_closed = False
    if spin_blind_flat:
        try:
            a01_key = str(a01_surface.classify(G).key)
        except Exception:
            a01_key = ""
        ori_label = "T2" if ori else "K2"
        is_closed = bool(
            is_conn and is_bip and frac_d4 == 1.0 and true_sc == 0 and rms_k < 1e-8 and a01_key != ""
        )

    diam = int(nx.diameter(G)) if is_conn else -1
    mean_dist = float(nx.average_shortest_path_length(G)) if is_conn else float("nan")
    n_conn = int(nx.node_connectivity(G)) if is_conn else 0
    L_mat = nx.laplacian_matrix(G).toarray().astype(np.float64)
    lam2 = float(np.linalg.eigvalsh(L_mat)[1]) if n > 1 else 0.0
    sh2_b, _ = base.generate_shuffled_webs(
        G, np.random.default_rng(task["sh2_bip_ss"]), bip_preserve=True, n_reps=SHUF_REPS,
    ) if is_conn else ({"mean_dist": float("nan")}, None)
    dr_bip = float(mean_dist / sh2_b["mean_dist"]) if (is_conn and sh2_b["mean_dist"] > 0) else float("nan")

    row = dict(p1_stats)
    row.update({
        "arm": arm,
        "family": family,
        "start_mode": start_mode,
        "mu_mem": float(mu_mem),
        "n": int(n),
        "seed": int(seed),
        "T_heal": float(T_hold),
        "max_steps": int(max_steps),
        "p2_seconds": round(float(p2_sec), 3),
        "steps_done": int(steps_done),
        "closed_step": int(closed_step),
        "p2_acc_add": int(tot_add),
        "p2_acc_del": int(tot_del),
        "p2_acc_ls": int(tot_ls),
        "H_final": float(H_fin),
        "sum_w0c": float(true_w0c),
        "max_inc_err": float(max_inc_err),
        "is_connected": bool(is_conn),
        "is_bipartite": bool(is_bip),
        "m1_edges": int(m1),
        "m_edges": int(true_m),
        "mean_deg": float(np.mean(degs)),
        "frac_d4": float(frac_d4),
        "triangles": int(tri),
        "squares": int(sq),
        "sum_cong": int(true_sc),
        "rms_kappa": float(rms_k),
        "frac_flat_edges": float(frac_flat),
        "is_closed": bool(is_closed),
        "a01_key": str(a01_key),
        "orientability": str(ori_label),
        "inter_edges": int(inter_edges),
        "edge_retention": float(edge_retention),
        "chance_retention": float(8.0 / n),
        "w0_on_bip_mean": float(w0_on_bip),
        "w0_off_bip_mean": float(w0_off_bip),
        "w0_diff_bip": float(w0_diff_bip),
        "w0_bip_p": float(w0_bip_p),
        "rho_S": float(rho_s),
        "rho_S_pval": float(rho_p),
        "mean_dA1_of_A_edges": float(mean_edge_d1),
        "odd_null_dA1": float(odd_null_d1),
        "diam": int(diam),
        "mean_dist": float(mean_dist),
        "lambda2": float(lam2),
        "node_connectivity": int(n_conn),
        "dist_ratio_bip": float(dr_bip),
    })
    arrs = {
        f"A_{arm}_N{n}_s{seed}": A.astype(np.int8),
        f"S_{arm}_N{n}_s{seed}": S.astype(np.int8),
    }
    return row, arrs


def _sign_test_greater(x: np.ndarray, y: np.ndarray) -> dict:
    wins = int(np.sum(x > y))
    losses = int(np.sum(x < y))
    ties = int(np.sum(x == y))
    n_eff = wins + losses
    p_gt = float(binomtest(wins, n_eff, 0.5, alternative="greater").pvalue) if n_eff > 0 else 1.0
    p_2s = float(binomtest(wins, n_eff, 0.5, alternative="two-sided").pvalue) if n_eff > 0 else 1.0
    return {"wins": wins, "losses": losses, "ties": ties, "p_greater": p_gt, "p_two_sided": p_2s}


def _wilcoxon_exact(x: np.ndarray, y: np.ndarray) -> dict:
    diff = np.asarray(x, dtype=np.float64) - np.asarray(y, dtype=np.float64)
    nz = diff[diff != 0.0]
    wins = int(np.sum(diff > 0.0))
    losses = int(np.sum(diff < 0.0))
    ties = int(np.sum(diff == 0.0))
    mean_d = float(np.mean(diff))
    med_d = float(np.median(diff))
    if len(nz) == 0:
        return {"wins": wins, "losses": losses, "ties": ties, "mean_diff": mean_d, "median_diff": med_d, "p_greater": 1.0, "p_two_sided": 1.0}
    p_gt = float(wilcoxon(nz, alternative="greater", method="exact").pvalue)
    p_2s = float(wilcoxon(nz, alternative="two-sided", method="exact").pvalue)
    return {"wins": wins, "losses": losses, "ties": ties, "mean_diff": mean_d, "median_diff": med_d, "p_greater": p_gt, "p_two_sided": p_2s}


def evaluate_gates(df: pd.DataFrame) -> tuple[dict, dict, dict]:
    """Evaluate all pre-registered aggregates, paired tests, and strict H100g/h/i gates."""
    aggs: dict[str, dict] = {}
    for (arm, n), sub in df.groupby(["arm", "n"]):
        key = f"{arm}_N{int(n)}"
        cl = sub[sub["is_closed"]]
        aggs[key] = {
            "count": int(len(sub)),
            "connected_count": int(sub["is_connected"].sum()),
            "closed_count": int(len(cl)),
            "rms_kappa_mean": float(sub["rms_kappa"].mean()),
            "frac_flat_mean": float(sub["frac_flat_edges"].mean()),
            "frac_d4_mean": float(sub["frac_d4"].mean()),
            "w0_diff_bip_mean": float(sub["w0_diff_bip"].mean()),
            "w0_bip_p_lt_1e3_count": int((sub["w0_bip_p"] < 1e-3).sum()),
            "edge_retention_mean": float(sub["edge_retention"].mean()),
            "rho_S_mean": float(sub["rho_S"].mean()),
            "mean_dist_mean": float(sub["mean_dist"].mean()),
            "dist_ratio_bip_mean": float(sub["dist_ratio_bip"].mean()),
            "steps_done_mean": float(sub["steps_done"].mean()),
            "closed_w0_diff_bip_mean": float(cl["w0_diff_bip"].mean()) if len(cl) > 0 else float("nan"),
            "closed_w0_bip_p_max": float(cl["w0_bip_p"].max()) if len(cl) > 0 else float("nan"),
            "closed_ret_mean": float(cl["edge_retention"].mean()) if len(cl) > 0 else float("nan"),
            "closed_rho_S_mean": float(cl["rho_S"].mean()) if len(cl) > 0 else float("nan"),
            "closed_steps_mean": float(cl["closed_step"].mean()) if len(cl) > 0 else float("nan"),
            "closed_T2_count": int((cl["orientability"] == "T2").sum()),
            "closed_K2_count": int((cl["orientability"] == "K2").sum()),
        }

    def arm_df(name: str) -> pd.DataFrame:
        return df[df["arm"] == name].sort_values(["n", "seed"]).reset_index(drop=True)

    d_int = arm_df("mem_int")
    d_m0 = arm_df("mem0")
    d_over = arm_df("mem_over")
    d_shuf = arm_df("shuf_mem_int")
    d_b0 = arm_df("ablate_b0_mem_int")

    assert len(d_int) == len(d_m0) == len(d_over) == len(d_shuf) == len(d_b0) == 24
    for other in (d_m0, d_over, d_shuf, d_b0):
        assert np.array_equal(d_int["n"].to_numpy(), other["n"].to_numpy())
        assert np.array_equal(d_int["seed"].to_numpy(), other["seed"].to_numpy())

    c_int_48 = int(d_int[d_int["n"] == 48]["is_closed"].sum())
    c_int_64 = int(d_int[d_int["n"] == 64]["is_closed"].sum())
    c_int_tot = c_int_48 + c_int_64
    c_m0_tot = int(d_m0["is_closed"].sum())
    c_over_tot = int(d_over["is_closed"].sum())
    c_shuf_tot = int(d_shuf["is_closed"].sum())
    c_b0_tot = int(d_b0["is_closed"].sum())

    fisher_int_vs_over_p = float(
        fisher_exact([[c_int_tot, 24 - c_int_tot], [c_over_tot, 24 - c_over_tot]], alternative="greater").pvalue
    )

    # Mutually closed pairs for mem_int vs shuf_mem_int speed contrast
    both_cl_mask = d_int["is_closed"].to_numpy() & d_shuf["is_closed"].to_numpy()
    if int(np.sum(both_cl_mask)) > 0:
        steps_contrast = _wilcoxon_exact(
            d_shuf.loc[both_cl_mask, "closed_step"].to_numpy(),
            d_int.loc[both_cl_mask, "closed_step"].to_numpy(),
        )
        steps_contrast["n_mutually_closed"] = int(np.sum(both_cl_mask))
    else:
        steps_contrast = {"n_mutually_closed": 0, "p_greater": 1.0, "p_two_sided": 1.0}

    paired = {
        "closures": {
            "mem_int_N48": c_int_48, "mem_int_N64": c_int_64, "mem_int_total": c_int_tot,
            "mem0_total": c_m0_tot, "mem_over_total": c_over_tot,
            "shuf_mem_int_total": c_shuf_tot, "ablate_b0_mem_int_total": c_b0_tot,
            "fisher_mem_int_gt_mem_over_p": fisher_int_vs_over_p,
        },
        "mem_int_vs_mem0_w0_diff_bip_sign": _sign_test_greater(d_int["w0_diff_bip"].to_numpy(), d_m0["w0_diff_bip"].to_numpy()),
        "mem_int_vs_mem0_w0_diff_bip_wilcox": _wilcoxon_exact(d_int["w0_diff_bip"].to_numpy(), d_m0["w0_diff_bip"].to_numpy()),
        "mem_int_vs_mem0_ret_wilcox": _wilcoxon_exact(d_int["edge_retention"].to_numpy(), d_m0["edge_retention"].to_numpy()),
        "mem_int_vs_mem0_rhoS_wilcox": _wilcoxon_exact(d_int["rho_S"].to_numpy(), d_m0["rho_S"].to_numpy()),
        "mem_over_vs_mem_int_rms_kappa_wilcox": _wilcoxon_exact(d_over["rms_kappa"].to_numpy(), d_int["rms_kappa"].to_numpy()),
        "mem_over_vs_mem_int_w0_diff_bip_wilcox": _wilcoxon_exact(d_over["w0_diff_bip"].to_numpy(), d_int["w0_diff_bip"].to_numpy()),
        "shuf_vs_mem0_w0_diff_bip_sign": _sign_test_greater(d_shuf["w0_diff_bip"].to_numpy(), d_m0["w0_diff_bip"].to_numpy()),
        "shuf_vs_mem0_w0_diff_bip_wilcox": _wilcoxon_exact(d_shuf["w0_diff_bip"].to_numpy(), d_m0["w0_diff_bip"].to_numpy()),
        "mem_int_vs_ablate_b0_rhoS_wilcox": _wilcoxon_exact(d_int["rho_S"].to_numpy(), d_b0["rho_S"].to_numpy()),
        "mem_int_vs_shuf_ret_contrast": _wilcoxon_exact(d_int["edge_retention"].to_numpy(), d_shuf["edge_retention"].to_numpy()),
        "mem_int_vs_shuf_rhoS_contrast": _wilcoxon_exact(d_int["rho_S"].to_numpy(), d_shuf["rho_S"].to_numpy()),
        "mem_int_vs_shuf_steps_to_close_contrast": steps_contrast,
    }

    # --- H100g ---
    a_int_48 = aggs["mem_int_N48"]
    a_int_64 = aggs["mem_int_N64"]
    cl_int = d_int[d_int["is_closed"]]
    h100g = {
        "s1_closure_yield": bool(c_int_48 >= 5 and c_int_64 >= 4 and c_int_tot >= 10),
        "s2_closed_w0_memory": bool(
            len(cl_int) > 0
            and a_int_48["closed_count"] > 0
            and a_int_64["closed_count"] > 0
            and a_int_48["closed_w0_diff_bip_mean"] >= 0.025
            and a_int_64["closed_w0_diff_bip_mean"] >= 0.025
            and bool((cl_int["w0_bip_p"] < 1e-3).all())
            and paired["mem_int_vs_mem0_w0_diff_bip_sign"]["wins"] >= 22
            and paired["mem_int_vs_mem0_w0_diff_bip_sign"]["p_greater"] < 1e-4
        ),
        "s3_closed_ret_and_rho": bool(
            a_int_48["closed_count"] > 0
            and a_int_64["closed_count"] > 0
            and a_int_48["closed_ret_mean"] >= 0.27
            and a_int_64["closed_ret_mean"] >= 0.20
            and a_int_48["closed_rho_S_mean"] >= 0.08
            and a_int_64["closed_rho_S_mean"] >= 0.08
            and paired["mem_int_vs_mem0_ret_wilcox"]["p_greater"] < 1e-3
            and paired["mem_int_vs_mem0_rhoS_wilcox"]["p_greater"] < 1e-3
        ),
    }

    # --- H100h ---
    h100h = {
        "s1_overpin_kills_closure": bool(
            c_int_tot > c_over_tot
            and fisher_int_vs_over_p < 0.01
            and c_over_tot <= 3
        ),
        "s2_overpin_raises_curvature_while_pinning_w0": bool(
            paired["mem_over_vs_mem_int_rms_kappa_wilcox"]["wins"] >= 20
            and paired["mem_over_vs_mem_int_rms_kappa_wilcox"]["p_greater"] < 1e-3
            and paired["mem_over_vs_mem_int_w0_diff_bip_wilcox"]["wins"] >= 20
        ),
    }

    # --- H100i ---
    h100i = {
        "s1_shuf_equilibrium_anchoring": bool(
            c_shuf_tot >= 6
            and paired["shuf_vs_mem0_w0_diff_bip_sign"]["wins"] >= 22
            and paired["shuf_vs_mem0_w0_diff_bip_sign"]["p_greater"] < 1e-4
        ),
        "s2_plaq_beats_ablate_rho": bool(
            paired["mem_int_vs_ablate_b0_rhoS_wilcox"]["p_greater"] < 0.05
        ),
    }

    gates = {
        "H100g_simultaneous_closure_and_memory": {
            "passed": all(h100g.values()),
            "passed_count": int(sum(h100g.values())),
            "total_count": len(h100g),
            "checks": h100g,
        },
        "H100h_lean4_overpinning_ceiling": {
            "passed": all(h100h.values()),
            "passed_count": int(sum(h100h.values())),
            "total_count": len(h100h),
            "checks": h100h,
        },
        "H100i_equilibrium_anchoring_vs_plaquette_prewiring": {
            "passed": all(h100i.values()),
            "passed_count": int(sum(h100i.values())),
            "total_count": len(h100i),
            "checks": h100i,
        },
    }
    return aggs, paired, gates


def _sha256_arr(arr: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()


def run_single_replay_json(arm_name: str, n: int, seed: int) -> None:
    """Run one exact trajectory from scratch and print JSON checksums + terminal metrics."""
    warmup_kernels()
    pair_specs = build_pair_specs()
    spec = next(p for p in pair_specs if p["n"] == n and p["seed"] == seed)
    prep = prepare_phase1_pair(spec)
    arm_info = prep["arms"][arm_name]
    fam = arm_info["family"]
    A_init = prep["A1_shuf"] if arm_info["start_mode"] == "A1_shuf" else prep["p1"][fam]["A1"]
    task = {
        "arm": arm_name,
        "family": fam,
        "mu_mem": arm_info["mu_mem"],
        "start_mode": arm_info["start_mode"],
        "n": n,
        "seed": seed,
        "W0": prep["W0"],
        "A1": prep["p1"][fam]["A1"],
        "S1": prep["p1"][fam]["S1"],
        "A_init": A_init,
        "p1_stats": prep["p1"][fam]["stats"],
        "p2_ss": arm_info["p2_ss"],
        "sh2_bip_ss": arm_info["sh2_bip_ss"],
    }
    row, arrs = run_single_arm_task(task)
    payload = {
        "row": row,
        "hashes": {
            "W0": _sha256_arr(prep["W0"]),
            "A1": _sha256_arr(prep["p1"][fam]["A1"]),
            "S1": _sha256_arr(prep["p1"][fam]["S1"]),
            "A_init": _sha256_arr(A_init),
            "A": _sha256_arr(arrs[f"A_{arm_name}_N{n}_s{seed}"]),
            "S": _sha256_arr(arrs[f"S_{arm_name}_N{n}_s{seed}"]),
        },
    }
    print(json.dumps(payload), flush=True)


def run_reanalyze() -> None:
    """Recompute summary.json cleanly from archived runs.csv without re-running trajectories."""
    df = pd.read_csv(OUT_DIR / "runs.csv")
    old = json.loads((OUT_DIR / "summary.json").read_text(encoding="utf-8"))
    aggs, paired, gates = evaluate_gates(df)
    old["aggregates"] = aggs
    old["paired_tests"] = paired
    old["gates"] = gates
    (OUT_DIR / "summary.json").write_text(json.dumps(old, indent=2), encoding="utf-8")
    for gname, gval in gates.items():
        print(f"  {gname}: {'PASS' if gval['passed'] else 'FAIL'} ({gval['passed_count']}/{gval['total_count']})", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="EXP-066d Synaptic-Inertia Strictly-Local Flat-Sheet Experiment")
    parser.add_argument("--workers", type=int, default=MAX_WORKERS)
    parser.add_argument("--single-run-json", action="store_true")
    parser.add_argument("--arm", type=str, default="mem_int")
    parser.add_argument("--n", type=int, default=48)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--reanalyze", action="store_true")
    args = parser.parse_args()

    if args.single_run_json:
        run_single_replay_json(args.arm, args.n, args.seed)
        return
    if args.reanalyze:
        run_reanalyze()
        return

    t0 = time.perf_counter()
    warmup_kernels()
    t_jit = time.perf_counter() - t0
    print(f"EXP-066d kernels ready in {t_jit:.1f}s. Preparing 24 Phase-1 pairs...", flush=True)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ckpt_dir = OUT_DIR / "_ckpt"
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    pair_specs = build_pair_specs()
    t_p1_0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        prepped_pairs = list(ex.map(prepare_phase1_pair, pair_specs))
    t_p1 = time.perf_counter() - t_p1_0
    print(f"24 Phase-1 pairs + shuffles prepared in {t_p1:.1f}s. Launching 120 Phase-2 arms on {args.workers} workers...", flush=True)

    npz_data: dict[str, np.ndarray] = {}
    all_rows: list[dict] = []
    pending_tasks: list[dict] = []

    for prep in prepped_pairs:
        n = prep["n"]
        seed = prep["seed"]
        npz_data[f"W0_N{n}_s{seed}"] = prep["W0"].astype(np.float64)
        npz_data[f"S0_N{n}_s{seed}"] = prep["S0"].astype(np.int8)
        npz_data[f"A1_af_plaq_N{n}_s{seed}"] = prep["p1"]["af_plaq"]["A1"]
        npz_data[f"S1_af_plaq_N{n}_s{seed}"] = prep["p1"]["af_plaq"]["S1"]
        npz_data[f"A1_af_ablate_b0_N{n}_s{seed}"] = prep["p1"]["af_ablate_b0"]["A1"]
        npz_data[f"S1_af_ablate_b0_N{n}_s{seed}"] = prep["p1"]["af_ablate_b0"]["S1"]
        npz_data[f"A1_shuf_N{n}_s{seed}"] = prep["A1_shuf"]

        for arm_name, fam, mu_mem, start_mode in ARMS:
            ck_json = ckpt_dir / f"{arm_name}_N{n}_s{seed}.json"
            ck_npz = ckpt_dir / f"{arm_name}_N{n}_s{seed}.npz"
            if ck_json.exists() and ck_npz.exists():
                row = json.loads(ck_json.read_text(encoding="utf-8"))
                arrs = dict(np.load(ck_npz))
                all_rows.append(row)
                npz_data.update(arrs)
                continue
            arm_info = prep["arms"][arm_name]
            A_init = prep["A1_shuf"] if start_mode == "A1_shuf" else prep["p1"][fam]["A1"]
            pending_tasks.append({
                "arm": arm_name,
                "family": fam,
                "mu_mem": mu_mem,
                "start_mode": start_mode,
                "n": n,
                "seed": seed,
                "W0": prep["W0"],
                "A1": prep["p1"][fam]["A1"],
                "S1": prep["p1"][fam]["S1"],
                "A_init": A_init,
                "p1_stats": prep["p1"][fam]["stats"],
                "p2_ss": arm_info["p2_ss"],
                "sh2_bip_ss": arm_info["sh2_bip_ss"],
            })

    if len(all_rows) > 0:
        print(f"Resumed {len(all_rows)}/120 completed arms from checkpoint.", flush=True)

    if pending_tasks:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            fut_map = {ex.submit(run_single_arm_task, t): t for t in pending_tasks}
            done_cnt = len(all_rows)
            for fut in as_completed(fut_map):
                row, arrs = fut.result()
                done_cnt += 1
                arm = row["arm"]
                n = row["n"]
                seed = row["seed"]
                ck_json = ckpt_dir / f"{arm}_N{n}_s{seed}.json"
                ck_npz = ckpt_dir / f"{arm}_N{n}_s{seed}.npz"
                tmp_json = ckpt_dir / f".tmp_{arm}_N{n}_s{seed}.json"
                tmp_npz = ckpt_dir / f".tmp_{arm}_N{n}_s{seed}.npz"
                tmp_json.write_text(json.dumps(row), encoding="utf-8")
                np.savez_compressed(tmp_npz, **arrs)
                os.replace(tmp_npz, ck_npz)
                os.replace(tmp_json, ck_json)
                all_rows.append(row)
                npz_data.update(arrs)
                cl_str = (
                    f"CLOSED@{row['closed_step']/1e6:4.1f}M({row['orientability']}:{row['a01_key']})"
                    if row["is_closed"] else f"rms={row['rms_kappa']:.3f}"
                )
                print(
                    f"[{done_cnt:3d}/120] {arm:17s} N={n:2d} s={seed:2d} | "
                    f"p2={row['p2_seconds']:5.1f}s {cl_str:27s} | "
                    f"w0d={row['w0_diff_bip']:+.4f} ret={100*row['edge_retention']:4.1f}% "
                    f"rhoS={row['rho_S']:+.3f} conn={int(row['is_connected'])}",
                    flush=True,
                )

    runtime_s = time.perf_counter() - t0
    arm_order = {a[0]: i for i, a in enumerate(ARMS)}
    df = pd.DataFrame(all_rows)
    df["_ao"] = df["arm"].map(arm_order)
    df = df.sort_values(["n", "_ao", "seed"]).drop(columns=["_ao"]).reset_index(drop=True)

    aggs, paired, gates = evaluate_gates(df)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_data)

    summary = {
        "experiment": "EXP-066d",
        "seed_stream": list(SEED_STREAM),
        "runtime_seconds": round(runtime_s, 2),
        "jit_seconds": round(t_jit, 2),
        "phase1_seconds": round(t_p1, 2),
        "max_workers": int(args.workers),
        "n_runs": int(len(df)),
        "mu_ceiling_lean": float(MU_CEILING_LEAN),
        "heal_config": {str(k): {"T": v[0], "max_steps": v[1]} for k, v in HEAL_CONFIG.items()},
        "all_connected": bool(df["is_connected"].all()),
        "max_inc_err_overall": float(df["max_inc_err"].max()),
        "aggregates": aggs,
        "paired_tests": paired,
        "gates": gates,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\nEXP-066d completed in {runtime_s:.1f}s ({len(df)} runs).", flush=True)
    for gname, gval in gates.items():
        print(f"  {gname}: {'PASS' if gval['passed'] else 'FAIL'} ({gval['passed_count']}/{gval['total_count']}) -> {gval['checks']}", flush=True)


if __name__ == "__main__":
    main()
