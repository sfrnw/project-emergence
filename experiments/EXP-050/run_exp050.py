"""EXP-050: Unconstrained-Topology (Zero Hard Global Connectivity) Multi-Size Flat 2D Manifold
Crystallization (N = 48, 64; n = 12 Paired Unconstrained ER Seeds).

Single coordinate-free, zero-square-counting, zero-parameter-ramping Hamiltonian evaluated on
ALL simple undirected graphs G in G_N (connected OR disconnected — ZERO Tarjan bridge DFS,
ZERO _is_connected rejection, ZERO hard degree-4, ZERO hard bipartition, ZERO square counting,
ZERO coordinates):

    H(S, G) = -J sum_{i<j} A_ij S_i S_j - mu |E(G)|
              + gamma sum_{e in E} kappa_OR(e)^2
              + lam sum_i (d_i - 4)^2
              + eta sum_{u < v} max(0, (A^2)_uv - 2)^2,   S in {-1, +1}^N (q = 1).

Primary Arm (`free_conn_b8w_eta20`): J = -3.00, mu = 0.00, gamma = 10.0, lam = 7.5, eta = 2.00.
Causal Control (`free_conn_edge_ctrl`): J = 0.00, mu = 3.00, gamma = 10.0, lam = 7.5, eta = 2.00
(exact matched -3|E| ground-state slope -6N without antiferromagnetic spins).

Pre-registered in experiments/EXP-050/SPECIFICATION.md (commit 57dbeb2).
Fresh disjoint seed stream: np.random.SeedSequence([50050, 107]).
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
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix
from scipy.stats import beta as beta_dist
from scipy.stats import binomtest

from emergence.compute import full_speed
from emergence.layout3d import packed, positions
import surface as a01_surface

OUT_DIR = ROOT / "results" / "EXP-050"

Q_SPINS = 1
N_LIST = (48, 64)
N_SEEDS = 12
SPIN_PICKS_PER_STEP = 4
WOLFF_EVERY = 80
BOOT_REPS = 2000

# (arm_name, mode, J, mu, gamma, lam, eta)
ARMS: list[tuple[str, str, float, float, float, float, float]] = [
    ("free_conn_b8w_eta20", "sa_wolff", -3.00, 0.00, 10.0, 7.5, 2.00),
    ("free_conn_edge_ctrl", "sa_pure", 0.00, 3.00, 10.0, 7.5, 2.00),
]


def build_free_b8w_schedule() -> list[tuple[str, float, int, float, float]]:
    """Return exact 67-stage (2,066,000-step) monotonic Burgers-resetting glide schedule from
    SPECIFICATION.md (57dbeb2):
    Each tuple is (stage_label, T, n_steps, p_add_del, p_local_sw) with
    p_global_sw = 1.0 - p_add_del - p_local_sw.
    """
    sched: list[tuple[str, float, int, float, float]] = []
    p0_stages = [
        (4.50, 10000),
        (2.00, 12000),
        (1.35, 22000),
        (1.10, 24000),
        (0.92, 24000),
        (0.78, 22000),
        (0.66, 18000),
        (0.56, 16000),
    ]
    for idx, (t_val, n_st) in enumerate(p0_stages, start=1):
        sched.append((f"p0_{idx}", float(t_val), int(n_st), 0.55, 0.30))
    peaks = [0.68, 0.65, 0.62, 0.60, 0.58, 0.56, 0.54, 0.50]
    for w_i, hi in enumerate(peaks, start=1):
        h2 = max(0.46, round(hi * 0.86, 3))
        sched.append((f"w{w_i}_h1", float(hi), 18000, 0.02, 0.88))
        sched.append((f"w{w_i}_h2", float(h2), 18000, 0.01, 0.92))
        for s_i, tg in enumerate([0.46, 0.41, 0.36, 0.31, 0.26], start=1):
            sched.append((f"w{w_i}_g{s_i}", float(tg), 40000, 0.005, 0.960))
    for s_i, tq in enumerate([0.18, 0.10, 0.04], start=1):
        sched.append((f"q_{s_i}", float(tq), 10000, 0.002, 0.968))
    return sched


@njit(cache=False)
def _rng_next(state: np.uint64) -> tuple[np.uint64, np.uint64]:
    state ^= state >> np.uint64(12)
    state ^= state << np.uint64(25)
    state ^= state >> np.uint64(27)
    r = state * np.uint64(2685821657736338717)
    return state, r


@njit(cache=False)
def _rng_u01(state: np.uint64) -> tuple[np.uint64, float]:
    state, r = _rng_next(state)
    u = float(r >> np.uint64(11)) * (1.0 / 9007199254740992.0)
    return state, u


@njit(cache=False)
def _build_adj(A: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    n = A.shape[0]
    adj = np.empty((n, n), dtype=np.int32)
    deg = np.zeros(n, dtype=np.int32)
    for i in range(n):
        c = 0
        for j in range(n):
            if A[i, j] != 0:
                adj[i, c] = j
                c += 1
        deg[i] = c
    return adj, deg


@njit(cache=False)
def _add_adj(adj: np.ndarray, deg: np.ndarray, u: int, v: int) -> None:
    adj[u, deg[u]] = v
    deg[u] += 1
    adj[v, deg[v]] = u
    deg[v] += 1


@njit(cache=False)
def _rem_adj(adj: np.ndarray, deg: np.ndarray, u: int, v: int) -> None:
    du = deg[u]
    for i in range(du):
        if adj[u, i] == v:
            adj[u, i] = adj[u, du - 1]
            deg[u] = du - 1
            break
    dv = deg[v]
    for i in range(dv):
        if adj[v, i] == u:
            adj[v, i] = adj[v, dv - 1]
            deg[v] = dv - 1
            break


@njit(cache=False)
def _exact_orc_edge_int_mcf(
    A: np.ndarray, A2: np.ndarray, deg: np.ndarray, u: int, v: int
) -> float:
    """Exact alpha=1/2 Ollivier-Ricci curvature via integer min-cost flow."""
    n = A.shape[0]
    du = int(deg[u])
    dv = int(deg[v])
    scale = 2 * du * dv

    L_nodes = np.empty(du + 1, dtype=np.int32)
    L_sup = np.empty(du + 1, dtype=np.int64)
    R_nodes = np.empty(dv + 1, dtype=np.int32)
    R_dem = np.empty(dv + 1, dtype=np.int64)
    nl = 0
    nr = 0

    for w in range(n):
        mu_u = 0
        if w == u:
            mu_u = du * dv
        elif A[u, w] != 0:
            mu_u = dv

        mu_v = 0
        if w == v:
            mu_v = du * dv
        elif A[v, w] != 0:
            mu_v = du

        net = mu_u - mu_v
        if net > 0:
            L_nodes[nl] = w
            L_sup[nl] = net
            nl += 1
        elif net < 0:
            R_nodes[nr] = w
            R_dem[nr] = -net
            nr += 1

    if nl == 0 or nr == 0:
        return 1.0

    if nl == 1 and nr == 1:
        x = L_nodes[0]
        y = R_nodes[0]
        c = 1 if A[x, y] != 0 else (2 if A2[x, y] > 0 else 3)
        return 1.0 - float(L_sup[0] * c) / float(scale)

    V = nl + nr + 2
    SRC = 0
    SNK = V - 1
    cap = np.zeros((V, V), dtype=np.int64)
    cost = np.zeros((V, V), dtype=np.int32)

    for a in range(nl):
        ia = 1 + a
        cap[SRC, ia] = L_sup[a]
        xa = L_nodes[a]
        for b in range(nr):
            ib = 1 + nl + b
            yb = R_nodes[b]
            c = 1 if A[xa, yb] != 0 else (2 if A2[xa, yb] > 0 else 3)
            cap[ia, ib] = L_sup[a] if L_sup[a] < R_dem[b] else R_dem[b]
            cost[ia, ib] = c
            cost[ib, ia] = -c

    for b in range(nr):
        ib = 1 + nl + b
        cap[ib, SNK] = R_dem[b]

    INF = 10**9
    dist = np.empty(V, dtype=np.int32)
    par = np.empty(V, dtype=np.int32)
    in_q = np.empty(V, dtype=np.int8)
    queue = np.empty(V * V + 8, dtype=np.int32)
    tot_cost = np.int64(0)

    while True:
        for i in range(V):
            dist[i] = INF
            par[i] = -1
            in_q[i] = 0
        dist[SRC] = 0
        head = 0
        tail = 0
        queue[tail] = SRC
        tail += 1
        in_q[SRC] = 1
        while head < tail:
            x = queue[head]
            head += 1
            in_q[x] = 0
            dx = dist[x]
            for y in range(V):
                if cap[x, y] > 0:
                    nd = dx + cost[x, y]
                    if nd < dist[y]:
                        dist[y] = nd
                        par[y] = x
                        if in_q[y] == 0:
                            queue[tail] = y
                            tail += 1
                            in_q[y] = 1
        if par[SNK] == -1:
            break
        push = np.int64(10**18)
        cur = SNK
        while cur != SRC:
            p = par[cur]
            if cap[p, cur] < push:
                push = cap[p, cur]
            cur = p
        cur = SNK
        while cur != SRC:
            p = par[cur]
            cap[p, cur] -= push
            cap[cur, p] += push
            cur = p
        tot_cost += push * np.int64(dist[SNK])

    return 1.0 - float(tot_cost) / float(scale)


@njit(cache=False)
def _exact_orc_edge_lazy_ultra(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray, u: int, v: int
) -> float:
    """Exact alpha=1/2 Ollivier-Ricci curvature with zero-alloc Birkhoff reduction
    for equal degrees 1 <= du == dv <= 4, falling back to full integer MCF otherwise.
    """
    du = int(deg[u])
    dv = int(deg[v])
    if du == dv and du <= 4:
        x0 = -1
        x1 = -1
        x2 = -1
        kl = 0
        for i in range(du):
            w = adj[u, i]
            if w != v and A[v, w] == 0:
                if kl == 0:
                    x0 = w
                elif kl == 1:
                    x1 = w
                else:
                    x2 = w
                kl += 1
        y0 = -1
        y1 = -1
        y2 = -1
        kr = 0
        for j in range(dv):
            w = adj[v, j]
            if w != u and A[u, w] == 0:
                if kr == 0:
                    y0 = w
                elif kr == 1:
                    y1 = w
                else:
                    y2 = w
                kr += 1
        if kl == 0:
            tot = du - 1
        elif kl == 1:
            c00 = 1 if A[x0, y0] != 0 else (2 if A2[x0, y0] > 0 else 3)
            tot = (du - 1) + c00
        elif kl == 2:
            c00 = 1 if A[x0, y0] != 0 else (2 if A2[x0, y0] > 0 else 3)
            c01 = 1 if A[x0, y1] != 0 else (2 if A2[x0, y1] > 0 else 3)
            c10 = 1 if A[x1, y0] != 0 else (2 if A2[x1, y0] > 0 else 3)
            c11 = 1 if A[x1, y1] != 0 else (2 if A2[x1, y1] > 0 else 3)
            m0 = c00 + c11
            m1 = c01 + c10
            tot = (du - 1) + (m0 if m0 < m1 else m1)
        else:
            c00 = 1 if A[x0, y0] != 0 else (2 if A2[x0, y0] > 0 else 3)
            c01 = 1 if A[x0, y1] != 0 else (2 if A2[x0, y1] > 0 else 3)
            c02 = 1 if A[x0, y2] != 0 else (2 if A2[x0, y2] > 0 else 3)
            c10 = 1 if A[x1, y0] != 0 else (2 if A2[x1, y0] > 0 else 3)
            c11 = 1 if A[x1, y1] != 0 else (2 if A2[x1, y1] > 0 else 3)
            c12 = 1 if A[x1, y2] != 0 else (2 if A2[x1, y2] > 0 else 3)
            c20 = 1 if A[x2, y0] != 0 else (2 if A2[x2, y0] > 0 else 3)
            c21 = 1 if A[x2, y1] != 0 else (2 if A2[x2, y1] > 0 else 3)
            c22 = 1 if A[x2, y2] != 0 else (2 if A2[x2, y2] > 0 else 3)
            best = c00 + c11 + c22
            s = c00 + c12 + c21
            if s < best:
                best = s
            s = c01 + c10 + c22
            if s < best:
                best = s
            s = c01 + c12 + c20
            if s < best:
                best = s
            s = c02 + c10 + c21
            if s < best:
                best = s
            s = c02 + c11 + c20
            if s < best:
                best = s
            tot = (du - 1) + best
        return 1.0 - float(tot) / float(2 * du)

    return _exact_orc_edge_int_mcf(A, A2, deg, u, v)


@njit(cache=False)
def _compute_full_state(A: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, float, int, int]:
    n = A.shape[0]
    adj, deg = _build_adj(A)
    A2 = np.zeros((n, n), dtype=np.int32)
    for i in range(n):
        for j in range(i + 1, n):
            s = 0
            for k in range(n):
                s += int(A[i, k]) * int(A[k, j])
            A2[i, j] = s
            A2[j, i] = s
    sum_cong = 0
    for i in range(n):
        for j in range(i + 1, n):
            ex = A2[i, j] - 2
            if ex > 0:
                sum_cong += ex * ex
    kmat = np.zeros((n, n), dtype=np.float64)
    sum_k2 = 0.0
    m_edges = 0
    for i in range(n):
        for j in range(i + 1, n):
            if A[i, j] != 0:
                k = _exact_orc_edge_lazy_ultra(A, A2, adj, deg, i, j)
                kmat[i, j] = k
                kmat[j, i] = k
                sum_k2 += k * k
                m_edges += 1
    return A2, adj, deg, kmat, sum_k2, sum_cong, m_edges


@njit(cache=False)
def _toggle_fast(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray, u: int, v: int, delta: int
) -> int:
    d_cong = 0
    if delta == 1:
        A[u, v] = 1
        A[v, u] = 1
        dv = deg[v]
        for idx in range(dv):
            w = adj[v, idx]
            old_val = A2[u, w]
            new_val = old_val + 1
            A2[u, w] = new_val
            A2[w, u] = new_val
            o_ex = old_val - 2 if old_val > 2 else 0
            n_ex = new_val - 2 if new_val > 2 else 0
            d_cong += n_ex * n_ex - o_ex * o_ex
        du = deg[u]
        for idx in range(du):
            w = adj[u, idx]
            old_val = A2[v, w]
            new_val = old_val + 1
            A2[v, w] = new_val
            A2[w, v] = new_val
            o_ex = old_val - 2 if old_val > 2 else 0
            n_ex = new_val - 2 if new_val > 2 else 0
            d_cong += n_ex * n_ex - o_ex * o_ex
        _add_adj(adj, deg, u, v)
    else:
        A[u, v] = 0
        A[v, u] = 0
        _rem_adj(adj, deg, u, v)
        dv = deg[v]
        for idx in range(dv):
            w = adj[v, idx]
            old_val = A2[u, w]
            new_val = old_val - 1
            A2[u, w] = new_val
            A2[w, u] = new_val
            o_ex = old_val - 2 if old_val > 2 else 0
            n_ex = new_val - 2 if new_val > 2 else 0
            d_cong += n_ex * n_ex - o_ex * o_ex
        du = deg[u]
        for idx in range(du):
            w = adj[u, idx]
            old_val = A2[v, w]
            new_val = old_val - 1
            A2[v, w] = new_val
            A2[w, v] = new_val
            o_ex = old_val - 2 if old_val > 2 else 0
            n_ex = new_val - 2 if new_val > 2 else 0
            d_cong += n_ex * n_ex - o_ex * o_ex
    return d_cong


@njit(cache=False)
def _eval_local_orc_delta_ultra(
    A: np.ndarray,
    A2: np.ndarray,
    adj: np.ndarray,
    deg: np.ndarray,
    kmat: np.ndarray,
    u_list: np.ndarray,
    n_u: int,
    seen_e: np.ndarray,
    stamp: int,
    rem_u: np.ndarray,
    rem_v: np.ndarray,
    n_rem: int,
) -> tuple[float, np.ndarray, np.ndarray, np.ndarray, int]:
    max_aff = 0
    for idx in range(n_u):
        max_aff += deg[u_list[idx]]
    aff_u = np.empty(max_aff, dtype=np.int32)
    aff_v = np.empty(max_aff, dtype=np.int32)
    aff_k = np.empty(max_aff, dtype=np.float64)
    n_aff = 0
    delta_k2 = 0.0
    for idx in range(n_rem):
        ru = rem_u[idx]
        rv = rem_v[idx]
        old_k = kmat[ru, rv]
        delta_k2 -= old_k * old_k
    for idx in range(n_u):
        a = u_list[idx]
        da = deg[a]
        for j in range(da):
            b = adj[a, j]
            x = a if a < b else b
            y = b if a < b else a
            if seen_e[x, y] != stamp:
                seen_e[x, y] = stamp
                new_k = _exact_orc_edge_lazy_ultra(A, A2, adj, deg, x, y)
                old_k = kmat[x, y]
                delta_k2 += new_k * new_k - old_k * old_k
                aff_u[n_aff] = x
                aff_v[n_aff] = y
                aff_k[n_aff] = new_k
                n_aff += 1
    return delta_k2, aff_u, aff_v, aff_k, n_aff


@njit(cache=False)
def _wolff_fast(
    S: np.ndarray, adj: np.ndarray, deg: np.ndarray, J: float, T: float, state: np.uint64
) -> np.uint64:
    q = S.shape[0]
    n = deg.shape[0]
    p_add = 1.0 - math.exp(-2.0 * abs(J) / T)
    in_cluster = np.zeros(n, dtype=np.int8)
    queue = np.empty(n, dtype=np.int32)
    for alpha in range(q):
        for i in range(n):
            in_cluster[i] = 0
        state, rv = _rng_next(state)
        root = int(np.int64(rv % np.uint64(n)))
        in_cluster[root] = 1
        queue[0] = root
        head = 0
        tail = 1
        while head < tail:
            u = queue[head]
            head += 1
            su = S[alpha, u]
            du = deg[u]
            for idx in range(du):
                v = adj[u, idx]
                if in_cluster[v] == 0 and (su * S[alpha, v] == -1):
                    state, u01 = _rng_u01(state)
                    if u01 < p_add:
                        in_cluster[v] = 1
                        queue[tail] = v
                        tail += 1
        for k in range(tail):
            S[alpha, queue[k]] = -S[alpha, queue[k]]
    return state


@njit(cache=False)
def _run_stage_free_numba(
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
    gamma: float,
    lam: float,
    eta: float,
    T: float,
    n_steps: int,
    spin_picks: int,
    wolff_every: int,
    p_add_del: float,
    p_local_sw: float,
    seed_u64: np.uint64,
) -> tuple[float, int, int, int, int, np.uint64]:
    """Unconstrained exact-detailed-balance 3-move kernel on ALL 2^{N(N-1)/2} simple graphs:
      - ZERO Tarjan bridge DFS, ZERO _is_connected rejection!
      - u_move < p_add_del: balanced 50/50 unconstrained edge add / edge delete with exact O(1)
        Hastings factor (forced boundary p_add=1 at m=0, p_del=1 at a=0).
      - p_add_del <= u_move < p_add_del + p_local_sw: unconstrained exact-symmetric local z-switch.
      - otherwise: unconstrained exact-symmetric global 2-edge switch.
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
                du0 = deg[u]
                dv0 = deg[v]
                d_deg = lam * float(
                    (du0 + 1 - 4) * (du0 + 1 - 4) - (du0 - 4) * (du0 - 4)
                    + (dv0 + 1 - 4) * (dv0 + 1 - 4) - (dv0 - 4) * (dv0 - 4)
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
                m_new = m_edges + 1
                a_new = a_cnt - 1
                p_del_new = 1.0 if a_new == 0 else 0.5
                log_hast = math.log((p_del_new * float(a_cnt)) / (p_add_cur * float(m_new)))
                dH = d_spin_edge + gamma * d_k2 + d_deg + eta * float(d_cong)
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
                du0 = deg[u]
                dv0 = deg[v]
                d_deg = lam * float(
                    (du0 - 1 - 4) * (du0 - 1 - 4) - (du0 - 4) * (du0 - 4)
                    + (dv0 - 1 - 4) * (dv0 - 1 - 4) - (dv0 - 4) * (dv0 - 4)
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
                m_new = m_edges - 1
                a_new = a_cnt + 1
                p_add_new = 1.0 if m_new == 0 else 0.5
                log_hast = math.log((p_add_new * float(m_edges)) / (p_del_cur * float(a_new)))
                dH = d_spin_edge + gamma * d_k2 + d_deg + eta * float(d_cong)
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
                state, r1 = _rng_next(state)
                i1 = int(np.int64(r1 % np.uint64(m)))
                state, r2 = _rng_next(state)
                i2 = int(np.int64(r2 % np.uint64(m - 1)))
                if i2 >= i1:
                    i2 += 1
                u = cand_u[i1]
                v = cand_v[i1]
                x = cand_u[i2]
                y = cand_v[i2]
                state, r3 = _rng_next(state)
                if (r3 & np.uint64(1)) != np.uint64(0):
                    tmp = x
                    x = y
                    y = tmp
                if u == x or u == y or v == x or v == y:
                    continue
                if A[u, x] != 0 or A[v, y] != 0:
                    continue

            prop_count += 1
            stamp += 1
            n_u = 0
            for endv in (u, v, x, y):
                if in_U[endv] != stamp:
                    in_U[endv] = stamp
                    u_list[n_u] = endv
                    n_u += 1
                de = deg[endv]
                for k in range(de):
                    w = adj[endv, k]
                    if in_U[w] != stamp:
                        in_U[w] = stamp
                        u_list[n_u] = w
                        n_u += 1

            dc1 = _toggle_fast(A, A2, adj, deg, u, v, -1)
            dc2 = _toggle_fast(A, A2, adj, deg, x, y, -1)
            dc3 = _toggle_fast(A, A2, adj, deg, u, x, 1)
            dc4 = _toggle_fast(A, A2, adj, deg, v, y, 1)
            d_cong = dc1 + dc2 + dc3 + dc4

            # ZERO global connectivity check! Disconnected graphs are freely allowed.
            dot_diff = 0
            if J != 0.0:
                for alpha in range(q):
                    dot_diff += (
                        S[alpha, u] * S[alpha, x]
                        + S[alpha, v] * S[alpha, y]
                        - S[alpha, u] * S[alpha, v]
                        - S[alpha, x] * S[alpha, y]
                    )
            d_spin = -J * float(dot_diff)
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


@njit(cache=False)
def count_pentagons_numba(A: np.ndarray) -> int:
    n = A.shape[0]
    total = 0
    for v0 in range(n):
        for v1 in range(v0 + 1, n):
            if A[v0, v1] == 0:
                continue
            for v2 in range(v0 + 1, n):
                if v2 == v1 or A[v1, v2] == 0:
                    continue
                for v3 in range(v0 + 1, n):
                    if v3 == v1 or v3 == v2 or A[v2, v3] == 0:
                        continue
                    for v4 in range(v0 + 1, n):
                        if v4 == v1 or v4 == v2 or v4 == v3:
                            continue
                        if A[v3, v4] != 0 and A[v4, v0] != 0:
                            total += 1
    return total // 2


def count_triangles_and_squares(A: np.ndarray) -> tuple[int, int]:
    Af = A.astype(np.int64)
    A2 = Af @ Af
    A3 = A2 @ Af
    tri = int(np.trace(A3) // 6)
    iu, iv = np.triu_indices(A.shape[0], k=1)
    cn = A2[iu, iv]
    sq = int(np.sum(cn * (cn - 1) // 2) // 2)
    return tri, sq


def count_edge_square_multiplicities(A: np.ndarray) -> tuple[float, float]:
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    mask = A[iu, iv] != 0
    eu, ev = iu[mask], iv[mask]
    m = len(eu)
    if m == 0:
        return 0.0, 0.0
    n_eq2 = 0
    n_gt2 = 0
    for u, v in zip(eu, ev):
        nu = np.flatnonzero(A[u])
        nv = np.flatnonzero(A[v])
        nu = nu[nu != v]
        nv = nv[nv != u]
        sq_e = int(np.sum(A[np.ix_(nu, nv)])) - int(np.sum(A[u] * A[v]))
        if sq_e == 2:
            n_eq2 += 1
        elif sq_e > 2:
            n_gt2 += 1
    return float(n_eq2 / m), float(n_gt2 / m)


def classify_flat_surface_strict(A: np.ndarray) -> tuple[bool, bool | None]:
    """Spin-blind strict closed connected flat Euclidean 2-manifold classifier."""
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    if not nx.is_connected(G):
        return False, None
    if any(d != 4 for _, d in G.degree()):
        return False, None
    Af = A.astype(np.int64)
    A2 = Af @ Af
    iu, iv = np.triu_indices(n, k=1)
    if int(np.max(A2[iu, iv])) > 2:
        return False, None
    tri, sq = count_triangles_and_squares(A)
    if tri != 0 or sq != n:
        return False, None
    faces_set: set[tuple[int, int, int, int]] = set()
    for u in range(n):
        for v in range(u + 1, n):
            if A[u, v] == 0 and A2[u, v] == 2:
                ws = np.flatnonzero(A[u] * A[v])
                if len(ws) == 2:
                    w1, w2 = int(ws[0]), int(ws[1])
                    if A[w1, w2] != 0:
                        continue
                    cyc = [u, w1, v, w2]
                    m_i = int(np.argmin(cyc))
                    rot = cyc[m_i:] + cyc[:m_i]
                    if rot[1] > rot[3]:
                        rot = [rot[0], rot[3], rot[2], rot[1]]
                    faces_set.add(tuple(rot))
    if len(faces_set) != n:
        return False, None
    edge_inc: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for f_idx, f in enumerate(faces_set):
        for k in range(4):
            a, b = f[k], f[(k + 1) % 4]
            ek = (a, b) if a < b else (b, a)
            sgn = 1 if a < b else -1
            edge_inc.setdefault(ek, []).append((f_idx, sgn))
    if len(edge_inc) != 2 * n or any(len(v) != 2 for v in edge_inc.values()):
        return False, None
    for v in range(n):
        nbrs = list(G.neighbors(v))
        link = nx.Graph()
        link.add_nodes_from(nbrs)
        for f in faces_set:
            if v in f:
                pos = f.index(v)
                link.add_edge(f[(pos - 1) % 4], f[(pos + 1) % 4])
        if not (nx.is_connected(link) and all(d == 2 for _, d in link.degree())):
            return False, None
    n_f = len(faces_set)
    adj_f: list[list[tuple[int, int]]] = [[] for _ in range(n_f)]
    for pair in edge_inc.values():
        (f1, s1), (f2, s2) = pair
        rel = -1 if s1 == s2 else 1
        adj_f[f1].append((f2, rel))
        adj_f[f2].append((f1, rel))
    ori = [0] * n_f
    ori[0] = 1
    q_f = [0]
    orientable = True
    while q_f and orientable:
        cur = q_f.pop()
        for nxt, rel in adj_f[cur]:
            want = ori[cur] * rel
            if ori[nxt] == 0:
                ori[nxt] = want
                q_f.append(nxt)
            elif ori[nxt] != want:
                orientable = False
                break
    return True, orientable


def exact_local_spectral_dims(A: np.ndarray) -> dict[str, float]:
    n = A.shape[0]
    deg = A.sum(axis=1).astype(np.float64)
    inv_sqrt = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1.0)), 0.0)
    S = (A.astype(np.float64) * inv_sqrt[:, None]) * inv_sqrt[None, :]
    evals = np.linalg.eigvalsh(S)
    lazy = 0.5 * (1.0 + evals)
    out: dict[str, float] = {}
    for t in (4, 6, 8, 12, 15, 20):
        pt = float(np.mean(lazy ** t))
        pt1 = float(np.mean(lazy ** (t + 1)))
        out[f"d_s_loc_{t}"] = float(-2.0 * (math.log(pt1) - math.log(pt)) / (math.log(t + 1) - math.log(t)))
    out["p6_over_inv_n"] = float(n * np.mean(lazy ** 6))
    return out


def compute_reeb_1width(G: nx.Graph) -> int:
    """Exact EXP-046 discrete Urysohn / Reeb 1-width: min over roots s of max diameter
    of distance-<=2 layer components in BFS spheres around s (returns 0 if disconnected).
    """
    if not nx.is_connected(G):
        return 0
    nodes = list(G.nodes())
    dist = dict(nx.all_pairs_shortest_path_length(G))
    best = 10**9
    for s in nodes:
        layers: dict[int, list[int]] = {}
        for v, d in dist[s].items():
            layers.setdefault(d, []).append(v)
        w_s = 0
        for lv in layers.values():
            k = len(lv)
            if k <= 1:
                continue
            visited = [False] * k
            for start in range(k):
                if visited[start]:
                    continue
                comp = [start]
                visited[start] = True
                head = 0
                while head < len(comp):
                    ci = comp[head]
                    head += 1
                    du = dist[lv[ci]]
                    for j in range(k):
                        if not visited[j] and du[lv[j]] <= 2:
                            visited[j] = True
                            comp.append(j)
                if len(comp) > 1:
                    cd = 0
                    for a_i in range(len(comp)):
                        du = dist[lv[comp[a_i]]]
                        for b_i in range(a_i + 1, len(comp)):
                            dv = du[lv[comp[b_i]]]
                            if dv > cd:
                                cd = dv
                    if cd > w_s:
                        w_s = cd
        if w_s < best:
            best = w_s
    return int(best)


def rewire_connected_degree_preserving(
    G: nx.Graph, rng: np.random.Generator, bipartite: bool = False, n_reps: int = 8
) -> float:
    if not nx.is_connected(G):
        return float("nan")
    edges_orig = list(G.edges())
    m = len(edges_orig)
    color = nx.bipartite.color(G) if bipartite else None
    vals: list[float] = []
    for _ in range(n_reps):
        H = G.copy()
        elist = list(edges_orig)
        n_swaps = 10 * m
        for _sw in range(n_swaps):
            i1 = int(rng.integers(0, m))
            i2 = int(rng.integers(0, m - 1))
            if i2 >= i1:
                i2 += 1
            u, v = elist[i1]
            x, y = elist[i2]
            if rng.integers(0, 2) == 1:
                x, y = y, x
            if u == x or u == y or v == x or v == y:
                continue
            if bipartite and color is not None:
                if color[u] == color[x] or color[v] == color[y]:
                    continue
            if H.has_edge(u, x) or H.has_edge(v, y):
                continue
            H.remove_edge(u, v)
            H.remove_edge(x, y)
            H.add_edge(u, x)
            H.add_edge(v, y)
            if nx.is_connected(H):
                elist[i1] = (u, x)
                elist[i2] = (v, y)
            else:
                H.remove_edge(u, x)
                H.remove_edge(v, y)
                H.add_edge(u, v)
                H.add_edge(x, y)
        vals.append(float(nx.average_shortest_path_length(H)))
    return float(np.mean(vals))


def exact_min_bisection_milp(
    A: np.ndarray, threshold: int = 8, time_limit: float = 12.0, feas_limit: float = 15.0
) -> tuple[int, int, bool]:
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    mask = A[iu, iv] != 0
    eu, ev = iu[mask], iv[mask]
    m = len(eu)
    if m == 0:
        return 0, 0, True
    c = np.concatenate([np.zeros(n, dtype=np.float64), np.ones(m, dtype=np.float64)])
    integrality = np.concatenate([np.ones(n, dtype=np.int8), np.zeros(m, dtype=np.int8)])
    lb = np.zeros(n + m, dtype=np.float64)
    ub = np.ones(n + m, dtype=np.float64)
    ub[0] = 0.0

    rows: list[int] = []
    cols: list[int] = []
    vals: list[float] = []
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
    lo = np.zeros(nr, dtype=np.float64)
    hi = np.full(nr, np.inf, dtype=np.float64)
    lo[0] = hi[0] = float(n // 2)
    M = csc_matrix((vals, (rows, cols)), shape=(nr, n + m))

    res = milp(
        c=c,
        integrality=integrality,
        bounds=Bounds(lb, ub),
        constraints=LinearConstraint(M, lo, hi),
        options={"time_limit": float(time_limit), "mip_rel_gap": 0.0},
    )
    if res.status == 0 and res.fun is not None:
        primal = int(round(float(res.fun)))
        dual_lb = int(math.ceil(float(res.mip_dual_bound) - 1e-7)) if res.mip_dual_bound is not None else primal
        dual_lb = min(dual_lb, primal)
        return primal, dual_lb, True

    if res.mip_dual_bound is not None:
        dual_lb = int(math.ceil(float(res.mip_dual_bound) - 1e-7))
        if dual_lb >= threshold:
            primal = int(round(float(res.fun))) if res.fun is not None else -1
            return primal, dual_lb, True

    rows_f = rows + [nr] * m
    cols_f = cols + [n + e_idx for e_idx in range(m)]
    vals_f = vals + [1.0] * m
    lo_f = np.concatenate([lo, np.array([-np.inf], dtype=np.float64)])
    hi_f = np.concatenate([hi, np.array([float(threshold - 1)], dtype=np.float64)])
    M_f = csc_matrix((vals_f, (rows_f, cols_f)), shape=(nr + 1, n + m))
    res_f = milp(
        c=np.zeros(n + m, dtype=np.float64),
        integrality=integrality,
        bounds=Bounds(lb, ub),
        constraints=LinearConstraint(M_f, lo_f, hi_f),
        options={"time_limit": float(feas_limit)},
    )
    if res_f.status == 2:
        primal = int(round(float(res.fun))) if res.fun is not None else -1
        return primal, threshold, True
    if res_f.status == 0 and res_f.x is not None:
        x_sol = np.rint(res_f.x[:n]).astype(np.int8)
        witness_cut = int(np.sum(np.abs(x_sol[eu] - x_sol[ev])))
        return witness_cut, 0, True
    primal = int(round(float(res.fun))) if res.fun is not None else -1
    dual_lb = int(math.ceil(float(res.mip_dual_bound) - 1e-7)) if res.mip_dual_bound is not None else 0
    return primal, dual_lb, False


def clopper_pearson_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    lo = 0.0 if k == 0 else float(beta_dist.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return lo, hi


def make_unconstrained_er(n: int, rng: np.random.Generator) -> np.ndarray:
    """Sample completely unconstrained ER graph G(N, p=4/(N-1)) — disconnected graphs kept!"""
    p = 4.0 / float(n - 1)
    R = rng.random((n, n))
    A = np.triu((R < p).astype(np.int8), k=1)
    return (A + A.T).astype(np.int8)


def _run_single_job(
    args: tuple[str, str, float, float, float, float, float, int, int, np.ndarray, np.ndarray, int, bool]
) -> tuple[dict, np.ndarray, np.ndarray, dict | None]:
    full_speed()
    arm, mode, J, mu, gamma, lam, eta, n, seed, A0, S0, run_seed_int, record_movie = args
    rng = np.random.default_rng(run_seed_int)
    movie_frames: list[dict] = []

    init_G = nx.from_numpy_array(A0)
    init_n_components = int(nx.number_connected_components(init_G))
    init_lcc_size = int(max(len(c) for c in nx.connected_components(init_G)))

    def _snap(stage_label: str, cum_steps: int, T_cur: float, A_cur: np.ndarray, S_cur: np.ndarray) -> None:
        G_s = nx.from_numpy_array(A_cur)
        _, _, _, kmat_s, sk2_s, sc_s, _ = _compute_full_state(A_cur)
        iu_s, iv_s = np.triu_indices(n, k=1)
        m_s = A_cur[iu_s, iv_s] != 0
        es_u, es_v = iu_s[m_s], iv_s[m_s]
        ks_s = kmat_s[es_u, es_v]
        pos_s = packed(positions(G_s))
        n_comp_s = int(nx.number_connected_components(G_s))
        lcc_nodes = max(nx.connected_components(G_s), key=len)
        lcc_g = G_s.subgraph(lcc_nodes)
        md_s = float(nx.average_shortest_path_length(lcc_g)) if len(lcc_nodes) > 1 else 0.0
        movie_frames.append(
            {
                "stage": stage_label,
                "step": int(cum_steps),
                "T": float(T_cur),
                "positions": pos_s,
                "edges": [[int(u), int(v)] for u, v in zip(es_u, es_v)],
                "edge_flat": [bool(abs(kv) < 1e-9) for kv in ks_s],
                "spin0": [int(x) for x in S_cur[0]],
                "rms_kappa": float(np.sqrt(np.mean(ks_s ** 2))) if len(ks_s) > 0 else 0.0,
                "frac_flat": float(np.mean(np.abs(ks_s) < 1e-9)) if len(ks_s) > 0 else 0.0,
                "mean_dist": md_s,
                "is_bipartite": bool(nx.is_bipartite(G_s)),
                "sum_cong": int(sc_s),
                "n_components": n_comp_s,
                "lcc_size": int(len(lcc_nodes)),
            }
        )

    A = A0.copy()
    S = S0.copy()
    A2, adj, deg, kmat, sum_k2, sum_cong, m_edges = _compute_full_state(A)
    sched = build_free_b8w_schedule()
    if record_movie:
        _snap("init", 0, sched[0][1], A, S)

    st_u64 = np.uint64(int(rng.integers(1, 2**63 - 1)))
    w_ev = WOLFF_EVERY if mode == "sa_wolff" else 0
    tot_pr, tot_ac, cum_steps = 0, 0, 0
    snap_labels = {"p0_8", "w1_g5", "w2_g5", "w3_g5", "w4_g5", "w5_g5", "w6_g5", "w7_g5", "w8_g5", "q_3"}

    for lbl, T, n_steps, p_ad, p_loc in sched:
        sum_k2, sum_cong, m_edges, pr, ac, st_u64 = _run_stage_free_numba(
            S, A, A2, adj, deg, kmat, sum_k2, sum_cong, m_edges,
            J, mu, gamma, lam, eta, float(T), int(n_steps),
            SPIN_PICKS_PER_STEP, w_ev, float(p_ad), float(p_loc), np.uint64(st_u64),
        )
        tot_pr += pr
        tot_ac += ac
        cum_steps += int(n_steps)
        if record_movie and lbl in snap_labels:
            _snap(lbl, cum_steps, float(T), A, S)

    A2_ex, _, deg_ex, kmat_ex, sum_k2_ex, sum_cong_ex, m_ex = _compute_full_state(A)
    assert np.array_equal(A2, A2_ex) and np.array_equal(deg, deg_ex) and m_edges == m_ex
    assert sum_cong == sum_cong_ex, f"cong drift {sum_cong} vs {sum_cong_ex}"
    assert abs(sum_k2 - sum_k2_ex) < 1e-9, f"k2 drift {sum_k2} vs {sum_k2_ex}"
    assert float(np.max(np.abs(kmat - kmat_ex))) < 1e-12

    G = nx.from_numpy_array(A)
    n_comps = int(nx.number_connected_components(G))
    lcc_size = int(max(len(c) for c in nx.connected_components(G)))
    lcc_frac = float(lcc_size / n)
    is_connected = bool(n_comps == 1)

    iu, iv = np.triu_indices(n, k=1)
    emask = A[iu, iv] != 0
    eu, ev = iu[emask], iv[emask]
    ks = kmat_ex[eu, ev]
    mean_deg = float(np.mean(deg_ex))
    frac_deg4 = float(np.mean(deg_ex == 4))
    abs_mag = int(abs(int(np.sum(S[0]))))
    zero_mag = bool(abs_mag == 0)
    odd_cycle_free = bool(nx.is_bipartite(G))
    joint_bip_zmag_deg4 = bool(is_connected and odd_cycle_free and zero_mag and frac_deg4 == 1.0)
    e_spin = float(-J * np.sum(S[0, eu].astype(np.int64) * S[0, ev].astype(np.int64))) if J != 0.0 else 0.0
    e_edge = float(-mu * m_ex)
    e_deg = float(lam * np.sum((deg_ex - 4) ** 2))
    e_cong = float(eta * sum_cong_ex)
    final_energy = float(e_spin + e_edge + gamma * sum_k2_ex + e_deg + e_cong)
    ref_ground = -6.0 * float(n)
    energy_gap = float(final_energy - ref_ground)
    max_cn = int(np.max(A2_ex[iu, iv]))
    n_cn_gt2 = int(np.sum(A2_ex[iu, iv] > 2))

    mean_k = float(np.mean(ks)) if len(ks) > 0 else 0.0
    rms_k = float(np.sqrt(np.mean(ks ** 2))) if len(ks) > 0 else 0.0
    max_abs_k = float(np.max(np.abs(ks))) if len(ks) > 0 else 0.0
    frac_flat = float(np.mean(np.abs(ks) < 1e-9)) if len(ks) > 0 else 0.0
    all_flat_v = 0
    for vi in range(n):
        nbrs = np.flatnonzero(A[vi])
        if len(nbrs) > 0 and np.all(np.abs(kmat_ex[vi, nbrs]) < 1e-9):
            all_flat_v += 1
    frac_all_flat_v = float(all_flat_v / n)

    tri, sq = count_triangles_and_squares(A)
    pent = int(count_pentagons_numba(A))
    f_2sq, f_gt2sq = count_edge_square_multiplicities(A)
    frust = float(np.mean((S[0, eu] * S[0, ev]) > 0)) if len(eu) > 0 else 0.0

    n_conn = int(nx.node_connectivity(G)) if is_connected else 0
    is_3c = bool(n_conn >= 3)
    L_mat = nx.laplacian_matrix(G).toarray().astype(np.float64)
    lam2 = float(np.linalg.eigvalsh(L_mat)[1])
    milp_thr = 8 if n == 48 else 10
    bal_cut, bal_lb, bal_cert = exact_min_bisection_milp(A, threshold=milp_thr, time_limit=12.0, feas_limit=15.0)

    if is_connected:
        mean_d = float(nx.average_shortest_path_length(G))
        diam = int(nx.diameter(G))
        rw = int(compute_reeb_1width(G))
        rw_over_d = float(rw / diam) if diam > 0 else 0.0
        rew_md = rewire_connected_degree_preserving(G, rng, bipartite=False, n_reps=8)
        dist_ratio = float(mean_d / rew_md)
        if odd_cycle_free:
            rew_bip = rewire_connected_degree_preserving(G, rng, bipartite=True, n_reps=8)
            dist_ratio_bip: float | None = float(mean_d / rew_bip)
        else:
            dist_ratio_bip = None
    else:
        mean_d = float("nan")
        diam = 0
        rw = 0
        rw_over_d = 0.0
        rew_md = float("nan")
        dist_ratio = float("nan")
        dist_ratio_bip = None

    sb_surf, sb_ori = classify_flat_surface_strict(A)
    sb_ori_str = ("torus" if sb_ori else "klein") if sb_surf else ""

    a01_key = ""
    a01_kind = ""
    a01_systole = 0
    a01_shape = ""
    a01_bipartite = False
    try:
        deck = a01_surface.classify(G)
        a01_key = deck.key
        a01_kind = deck.kind
        a01_systole = int(deck.systole)
        a01_shape = str(a01_surface.shape(deck.n, deck.systole))
        a01_bipartite = bool(deck.bipartite)
    except a01_surface.NotSurface:
        pass
    assert bool(a01_key) == sb_surf, f"A01 classify mismatch vs strict classifier on {arm}_N{n}_s{seed}"

    perf_surf = bool(sb_surf and odd_cycle_free and abs(final_energy - ref_ground) < 1e-9)
    perf_ori_str = sb_ori_str if perf_surf else ""
    spec_dims = exact_local_spectral_dims(A)

    row = {
        "arm": arm,
        "mode": mode,
        "n": int(n),
        "seed": int(seed),
        "J": float(J),
        "mu": float(mu),
        "gamma": float(gamma),
        "lam": float(lam),
        "eta": float(eta),
        "init_n_components": init_n_components,
        "init_lcc_size": init_lcc_size,
        "n_components": n_comps,
        "lcc_size": lcc_size,
        "lcc_frac": lcc_frac,
        "is_connected": is_connected,
        "abs_magnetization": abs_mag,
        "zero_mag": zero_mag,
        "joint_bip_zmag_deg4": joint_bip_zmag_deg4,
        "n_edges": int(m_ex),
        "mean_deg": mean_deg,
        "frac_deg4": frac_deg4,
        "final_energy": final_energy,
        "energy_gap_to_min": energy_gap,
        "e_cong": e_cong,
        "sum_cong": int(sum_cong_ex),
        "max_cn": max_cn,
        "n_cn_gt2_pairs": n_cn_gt2,
        "mean_kappa": mean_k,
        "rms_kappa": rms_k,
        "max_abs_kappa": max_abs_k,
        "frac_flat_edges": frac_flat,
        "frac_all_flat_verts": frac_all_flat_v,
        "triangles": int(tri),
        "triangles_per_n": float(tri / n),
        "squares": int(sq),
        "squares_per_n": float(sq / n),
        "pentagons": pent,
        "pentagons_per_n": float(pent / n),
        "frac_edges_in_2sq": f_2sq,
        "frac_edges_in_gt2_sq": f_gt2sq,
        "odd_cycle_free": odd_cycle_free,
        "frustrated_edge_frac": frust,
        "node_connectivity": n_conn,
        "is_3connected": is_3c,
        "lambda_2": lam2,
        "bal_cut": int(bal_cut),
        "bal_cut_dual_lb": int(bal_lb),
        "bal_cut_certified": bool(bal_cert),
        "mean_dist": mean_d,
        "diam": diam,
        "reeb_1width": rw,
        "reeb_1width_over_diam": rw_over_d,
        "rewired_mean_dist": rew_md,
        "dist_ratio_vs_rewired": dist_ratio,
        "dist_ratio_vs_bipartite_rewired": dist_ratio_bip,
        "spin_blind_flat_surface": bool(sb_surf),
        "spin_blind_orientable": sb_ori_str,
        "perfect_flat_surface": perf_surf,
        "surface_orientable": perf_ori_str,
        "a01_key": a01_key,
        "a01_kind": a01_kind,
        "a01_systole": a01_systole,
        "a01_shape": a01_shape,
        "a01_bipartite": a01_bipartite,
        "acc_rate": float(tot_ac / max(1, tot_pr)),
        "acc_per_tick": float(tot_ac / float(cum_steps)),
        **spec_dims,
    }
    movie_obj = {"arm": arm, "n": n, "seed": seed, "frames": movie_frames} if record_movie else None
    return row, A, S, movie_obj


def bootstrap_ci(vals: np.ndarray, rng: np.random.Generator, reps: int = BOOT_REPS) -> tuple[float, float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    if len(arr) == 0:
        return float("nan"), float("nan"), float("nan")
    mean = float(np.mean(arr))
    idx = rng.integers(0, len(arr), size=(reps, len(arr)))
    means = np.mean(arr[idx], axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return mean, float(lo), float(hi)


def main() -> None:
    full_speed()
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    master_ss = np.random.SeedSequence([50050, 107])
    init_ss, run_ss, boot_ss = master_ss.spawn(3)
    init_children = init_ss.spawn(len(N_LIST) * N_SEEDS)
    run_children = run_ss.spawn(len(ARMS) * len(N_LIST) * N_SEEDS)

    paired_inits: dict[tuple[int, int], tuple[np.ndarray, np.ndarray]] = {}
    c_idx = 0
    for n in N_LIST:
        for seed in range(N_SEEDS):
            rng_i = np.random.default_rng(init_children[c_idx])
            c_idx += 1
            A0 = make_unconstrained_er(n, rng_i)
            S0 = rng_i.choice(np.array([-1, 1], dtype=np.int8), size=(Q_SPINS, n))
            paired_inits[(n, seed)] = (A0, S0)

    jobs = []
    r_idx = 0
    for arm, mode, J, mu, gamma, lam, eta in ARMS:
        for n in N_LIST:
            for seed in range(N_SEEDS):
                A0, S0 = paired_inits[(n, seed)]
                run_seed_int = int(run_children[r_idx].generate_state(1, dtype=np.uint64)[0])
                r_idx += 1
                rec_movie = bool(n == 64 and seed == 0)
                jobs.append((arm, mode, J, mu, gamma, lam, eta, n, seed, A0, S0, run_seed_int, rec_movie))

    max_workers = min(16, os.cpu_count() or 12)
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        results = list(ex.map(_run_single_job, jobs))

    rows: list[dict] = []
    npz_dict: dict[str, np.ndarray] = {}
    movie_data: dict[str, dict] = {"experiment": "EXP-050", "n": 64, "seed": 0, "arms": {}}
    for row, A, S, m_obj in results:
        rows.append(row)
        tag = f"{row['arm']}_N{row['n']}_s{row['seed']}"
        npz_dict[f"A_{tag}"] = A
        npz_dict[f"S_{tag}"] = S
        if m_obj is not None:
            movie_data["arms"][row["arm"]] = m_obj

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_dict)
    (OUT_DIR / "free_movie_data.json").write_text(json.dumps(movie_data, indent=2), encoding="utf-8")

    boot_rng = np.random.default_rng(boot_ss)
    agg: dict[str, dict] = {}
    for arm, _, _, _, _, _, _ in ARMS:
        for n in N_LIST:
            sub = df[(df["arm"] == arm) & (df["n"] == n)]
            sub_3c = sub[sub["is_3connected"]]
            cell_key = f"{arm}_N{n}"
            perf_k = int(sub["perfect_flat_surface"].sum())
            sb_k = int(sub["spin_blind_flat_surface"].sum())
            comp_k = int((sub["perfect_flat_surface"] & (sub["a01_shape"] == "compact")).sum())
            inter_k = int((sub["perfect_flat_surface"] & (sub["a01_shape"] == "intermediate")).sum())
            thin_k = int((sub["perfect_flat_surface"] & (sub["a01_shape"] == "thin")).sum())
            perf_lo, perf_hi = clopper_pearson_ci(perf_k, N_SEEDS)
            sb_lo, sb_hi = clopper_pearson_ci(sb_k, N_SEEDS)

            def _bci(series: pd.Series) -> dict[str, float]:
                m_v, lo_v, hi_v = bootstrap_ci(series.dropna().to_numpy(dtype=np.float64), boot_rng)
                return {"mean": m_v, "ci_lo": lo_v, "ci_hi": hi_v}

            a01_counts = sub.loc[sub["perfect_flat_surface"], "a01_key"].value_counts().to_dict()
            agg[cell_key] = {
                "arm": arm,
                "n": int(n),
                "n_seeds": N_SEEDS,
                "init_disconnected_count": int((sub["init_n_components"] > 1).sum()),
                "single_component_count": int(sub["is_connected"].sum()),
                "deg4_exact_count": int((sub["frac_deg4"] == 1.0).sum()),
                "perfect_flat_surface_count": perf_k,
                "perfect_flat_surface_rate": float(perf_k / N_SEEDS),
                "perfect_ci95": [perf_lo, perf_hi],
                "spin_blind_flat_surface_count": sb_k,
                "spin_blind_flat_surface_rate": float(sb_k / N_SEEDS),
                "spin_blind_ci95": [sb_lo, sb_hi],
                "compact_crystal_count": comp_k,
                "intermediate_crystal_count": inter_k,
                "thin_crystal_count": thin_k,
                "a01_class_counts": a01_counts,
                "torus_count": int((sub["surface_orientable"] == "torus").sum()),
                "klein_count": int((sub["surface_orientable"] == "klein").sum()),
                "bipartite_count": int(sub["odd_cycle_free"].sum()),
                "zero_mag_count": int(sub["zero_mag"].sum()),
                "joint_bip_zmag_deg4_count": int(sub["joint_bip_zmag_deg4"].sum()),
                "n_3connected": int(len(sub_3c)),
                "all_bal_cut_certified_3c": bool(len(sub_3c) > 0 and bool(sub_3c["bal_cut_certified"].all())),
                "min_bal_cut_dual_lb_3c": int(sub_3c["bal_cut_dual_lb"].min()) if len(sub_3c) > 0 else 0,
                "mean_deg": _bci(sub["mean_deg"]),
                "frac_deg4": _bci(sub["frac_deg4"]),
                "rms_kappa": _bci(sub["rms_kappa"]),
                "frac_flat_edges": _bci(sub["frac_flat_edges"]),
                "frac_edges_in_2sq": _bci(sub["frac_edges_in_2sq"]),
                "frac_edges_in_gt2_sq": _bci(sub["frac_edges_in_gt2_sq"]),
                "mean_dist": _bci(sub["mean_dist"]),
                "dist_ratio_bip_3c": _bci(sub_3c["dist_ratio_vs_bipartite_rewired"]),
                "d_s_loc_12": _bci(sub["d_s_loc_12"]),
                "d_s_loc_15": _bci(sub["d_s_loc_15"]),
                "d_s_loc_20": _bci(sub["d_s_loc_20"]),
                "reeb_1width": _bci(sub["reeb_1width"]),
            }

    p48 = agg["free_conn_b8w_eta20_N48"]
    p64 = agg["free_conn_b8w_eta20_N64"]
    c48 = agg["free_conn_edge_ctrl_N48"]
    c64 = agg["free_conn_edge_ctrl_N64"]

    # H086a
    g1_checks = {
        "n48_single_comp_12": p48["single_component_count"] == 12,
        "n64_single_comp_12": p64["single_component_count"] == 12,
        "n48_perfect_ge7": p48["perfect_flat_surface_count"] >= 7,
        "n64_perfect_ge3": p64["perfect_flat_surface_count"] >= 3,
        "n64_compact_ge2": p64["compact_crystal_count"] >= 2,
        "n48_bip_12": p48["bipartite_count"] == 12,
        "n64_bip_12": p64["bipartite_count"] == 12,
        "n48_zmag_12": p48["zero_mag_count"] == 12,
        "n64_zmag_12": p64["zero_mag_count"] == 12,
        "n48_deg4_ge11": p48["deg4_exact_count"] >= 11,
        "n64_deg4_ge11": p64["deg4_exact_count"] >= 11,
        "n48_deg_band": 3.99 <= p48["mean_deg"]["mean"] <= 4.01,
        "n64_deg_band": 3.99 <= p64["mean_deg"]["mean"] <= 4.01,
        "n48_rms_le055": p48["rms_kappa"]["mean"] <= 0.055,
        "n48_flat_ge92": p48["frac_flat_edges"]["mean"] >= 0.92,
        "n48_2sq_ge90": p48["frac_edges_in_2sq"]["mean"] >= 0.90,
        "n48_gt2_le05": p48["frac_edges_in_gt2_sq"]["mean"] <= 0.05,
        "n64_rms_le075": p64["rms_kappa"]["mean"] <= 0.075,
        "n64_flat_ge89": p64["frac_flat_edges"]["mean"] >= 0.89,
        "n64_2sq_ge87": p64["frac_edges_in_2sq"]["mean"] >= 0.87,
        "n64_gt2_le06": p64["frac_edges_in_gt2_sq"]["mean"] <= 0.06,
        "ctrl48_bip_0": c48["bipartite_count"] == 0,
        "ctrl64_bip_0": c64["bipartite_count"] == 0,
        "ctrl48_perf_0": c48["perfect_flat_surface_count"] == 0,
        "ctrl64_perf_0": c64["perfect_flat_surface_count"] == 0,
        "ctrl48_sb_0": c48["spin_blind_flat_surface_count"] == 0,
        "ctrl64_sb_0": c64["spin_blind_flat_surface_count"] == 0,
    }
    h086a_pass = all(g1_checks.values())

    # H086b
    g2_checks = {
        "n48_3conn_12": p48["n_3connected"] == 12,
        "n64_3conn_12": p64["n_3connected"] == 12,
        "n48_milp_cert": p48["all_bal_cut_certified_3c"],
        "n64_milp_cert": p64["all_bal_cut_certified_3c"],
        "n48_milp_lb_ge8": p48["min_bal_cut_dual_lb_3c"] >= 8,
        "n64_milp_lb_ge10": p64["min_bal_cut_dual_lb_3c"] >= 10,
        "mean_dist_grows_64_gt_48": p64["mean_dist"]["ci_lo"] > p48["mean_dist"]["ci_hi"],
        "n48_dist_ratio_bip_ge112": p48["dist_ratio_bip_3c"]["mean"] >= 1.12,
        "n64_dist_ratio_bip_ge118": p64["dist_ratio_bip_3c"]["mean"] >= 1.18,
        "n64_ds15_ge178": p64["d_s_loc_15"]["mean"] >= 1.78,
        "n48_reeb_ge550": p48["reeb_1width"]["mean"] >= 5.50,
        "n64_reeb_ge600": p64["reeb_1width"]["mean"] >= 6.00,
    }
    h086b_pass = all(g2_checks.values())

    # H086c
    paired_stats: dict[str, dict] = {}
    pool_n10, pool_n01 = 0, 0
    for n in N_LIST:
        s_p = df[(df["arm"] == "free_conn_b8w_eta20") & (df["n"] == n)].sort_values("seed")["spin_blind_flat_surface"].to_numpy(dtype=int)
        s_c = df[(df["arm"] == "free_conn_edge_ctrl") & (df["n"] == n)].sort_values("seed")["spin_blind_flat_surface"].to_numpy(dtype=int)
        n10 = int(np.sum((s_p == 1) & (s_c == 0)))
        n01 = int(np.sum((s_p == 0) & (s_c == 1)))
        pool_n10 += n10
        pool_n01 += n01
        pval = float(binomtest(n10, n10 + n01, 0.5, alternative="greater").pvalue) if (n10 + n01) > 0 else 1.0
        paired_stats[f"N{n}"] = {
            "primary_hits": int(np.sum(s_p)),
            "ctrl_hits": int(np.sum(s_c)),
            "paired_mean_adv": float(np.mean(s_p - s_c)),
            "n10": n10,
            "n01": n01,
            "exact_sign_test_p_one_sided": pval,
        }
    pool_p = float(binomtest(pool_n10, pool_n10 + pool_n01, 0.5, alternative="greater").pvalue) if (pool_n10 + pool_n01) > 0 else 1.0
    paired_stats["pooled"] = {
        "primary_hits": int(paired_stats["N48"]["primary_hits"] + paired_stats["N64"]["primary_hits"]),
        "ctrl_hits": int(paired_stats["N48"]["ctrl_hits"] + paired_stats["N64"]["ctrl_hits"]),
        "paired_mean_adv": float((pool_n10 - pool_n01) / (2 * N_SEEDS)),
        "n10": pool_n10,
        "n01": pool_n01,
        "exact_sign_test_p_one_sided": pool_p,
    }
    g3_checks = {
        "n48_adv_pos": paired_stats["N48"]["paired_mean_adv"] > 0.0,
        "n64_adv_pos": paired_stats["N64"]["paired_mean_adv"] > 0.0,
        "n48_p_lt_001": paired_stats["N48"]["exact_sign_test_p_one_sided"] < 0.01,
        "pooled_p_lt_0001": paired_stats["pooled"]["exact_sign_test_p_one_sided"] < 0.001,
    }
    h086c_pass = all(g3_checks.values())

    runtime = round(time.perf_counter() - t0, 2)
    sched_dump = [
        {"stage": lbl, "T": T, "steps": st, "p_add_del": pad, "p_local_sw": ploc, "p_global_sw": round(1.0 - pad - ploc, 6)}
        for lbl, T, st, pad, ploc in build_free_b8w_schedule()
    ]
    summary = {
        "experiment": "EXP-050",
        "seed_stream": [50050, 107],
        "runtime_seconds": runtime,
        "config": {
            "q_spins": Q_SPINS,
            "n_list": list(N_LIST),
            "n_seeds": N_SEEDS,
            "spin_picks_per_step": SPIN_PICKS_PER_STEP,
            "wolff_every": WOLFF_EVERY,
            "unconstrained_connectivity": True,
            "total_steps_per_job": sum(x["steps"] for x in sched_dump),
            "schedule": sched_dump,
            "arms": [{"arm": a, "mode": m, "J": J, "mu": mu, "gamma": g, "lam": l, "eta": e} for a, m, J, mu, g, l, e in ARMS],
        },
        "aggregates": agg,
        "paired_spin_blind": paired_stats,
        "gates": {
            "H086a_g1_free_topology_multi_size_crystallization": {"passed": h086a_pass, "checks": g1_checks},
            "H086b_g2_free_topology_non_pinched_2d_geometry_and_exact_reeb": {"passed": h086b_pass, "checks": g2_checks},
            "H086c_spin_blind_advantage_under_free_topology": {"passed": h086c_pass, "checks": g3_checks},
        },
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"EXP-050 complete in {runtime:.2f}s | "
        f"N48: conn={p48['single_component_count']}/12 (init_disc={p48['init_disconnected_count']}), "
        f"perf={p48['perfect_flat_surface_count']}/12 (comp={p48['compact_crystal_count']}, thin={p48['thin_crystal_count']}), rw={p48['reeb_1width']['mean']:.2f} | "
        f"N64: conn={p64['single_component_count']}/12 (init_disc={p64['init_disconnected_count']}), "
        f"perf={p64['perfect_flat_surface_count']}/12 (comp={p64['compact_crystal_count']}, thin={p64['thin_crystal_count']}), rw={p64['reeb_1width']['mean']:.2f} | "
        f"ctrl_edge={c48['spin_blind_flat_surface_count']}/12,{c64['spin_blind_flat_surface_count']}/12 | "
        f"gates=({h086a_pass}, {h086b_pass}, {h086c_pass})"
    )


if __name__ == "__main__":
    main()
