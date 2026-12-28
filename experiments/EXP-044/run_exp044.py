"""EXP-044: Exact-Symmetric Local z-Bridged 2-Switch & Balanced Single-Rule Multi-Size
Closed Flat 2D Manifold Crystallization (N = 36, 48; n = 12 Paired Seeds).

Single coordinate-free, zero-square-counting, zero-parameter-ramping Hamiltonian on
connected simple graphs (ZERO hard degree-4, ZERO hard bipartition, ZERO explicit square
counting, ZERO coordinates):

    H(S, G) = -J sum_{i<j} A_ij S_i S_j
              + gamma sum_{e in E} kappa_OR(e)^2
              + lam sum_i (d_i - 4)^2
              + eta sum_{u < v} max(0, (A^2)_uv - 2)^2,   S in {-1, +1}^N (q = 1).

Pre-registered in experiments/EXP-044/SPECIFICATION.md (commit bbfeb7a).
Fresh disjoint seed stream: np.random.SeedSequence([44044, 89]).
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

OUT_DIR = ROOT / "results" / "EXP-044"

Q_SPINS = 1
N_LIST = (36, 48)
N_SEEDS = 12
SPIN_PICKS_PER_STEP = 4
WOLFF_EVERY = 10
BOOT_REPS = 2000

# (arm_name, mode, J, gamma, lam, eta)
ARMS: list[tuple[str, str, float, float, float, float]] = [
    ("local_zsw_eta30", "sa_wolff", -3.00, 10.0, 7.5, 3.00),
    ("no_spin_zsw_null", "sa_pure", 0.00, 10.0, 7.5, 3.00),
]


def build_three_move_schedule() -> list[tuple[str, float, int, float, float]]:
    """Return exact 34-stage (340,000-step) 3-move schedule from SPECIFICATION.md (bbfeb7a):
    Each tuple is (stage_label, T, n_steps, p_add_del, p_local_sw) with
    p_global_sw = 1.0 - p_add_del - p_local_sw.
    """
    sched: list[tuple[str, float, int, float, float]] = []
    for idx, t_val in enumerate([4.50, 2.20, 1.30, 1.05, 0.88, 0.74, 0.64, 0.55], start=1):
        sched.append((f"p0_{idx}", float(t_val), 10000, 0.50, 0.35))
    for idx, t_val in enumerate([0.72, 0.62, 0.54, 0.46, 0.38, 0.32, 0.25, 0.16, 0.08], start=1):
        sched.append((f"w1_{idx}", float(t_val), 10000, 0.10, 0.70))
    for idx, t_val in enumerate([0.66, 0.58, 0.50, 0.42, 0.36, 0.28, 0.22, 0.14, 0.06], start=1):
        sched.append((f"w2_{idx}", float(t_val), 10000, 0.10, 0.70))
    for idx, t_val in enumerate([0.56, 0.48, 0.40, 0.34, 0.26, 0.18, 0.10, 0.04], start=1):
        sched.append((f"w3_{idx}", float(t_val), 10000, 0.10, 0.70))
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
def _is_connected_numba(A: np.ndarray) -> bool:
    n = A.shape[0]
    visited = np.zeros(n, dtype=np.int8)
    queue = np.empty(n, dtype=np.int32)
    visited[0] = 1
    queue[0] = 0
    head = 0
    tail = 1
    while head < tail:
        u = queue[head]
        head += 1
        for v in range(n):
            if A[u, v] != 0 and visited[v] == 0:
                visited[v] = 1
                queue[tail] = v
                tail += 1
    return tail == n


@njit(cache=False)
def _list_non_bridges_numba(A: np.ndarray) -> tuple[np.ndarray, np.ndarray, int]:
    n = A.shape[0]
    max_e = n * (n - 1) // 2
    nb_u = np.empty(max_e, dtype=np.int32)
    nb_v = np.empty(max_e, dtype=np.int32)

    disc = np.full(n, -1, dtype=np.int32)
    low = np.zeros(n, dtype=np.int32)
    parent = np.full(n, -1, dtype=np.int32)
    is_bridge = np.zeros((n, n), dtype=np.int8)

    stk_node = np.empty(n + 2, dtype=np.int32)
    stk_next = np.empty(n + 2, dtype=np.int32)
    timer = 0

    for root in range(n):
        if disc[root] != -1:
            continue
        top = 0
        stk_node[0] = root
        stk_next[0] = 0
        disc[root] = timer
        low[root] = timer
        timer += 1

        while top >= 0:
            u = stk_node[top]
            v = stk_next[top]
            found = False
            while v < n:
                if A[u, v] != 0:
                    stk_next[top] = v + 1
                    if disc[v] == -1:
                        parent[v] = u
                        disc[v] = timer
                        low[v] = timer
                        timer += 1
                        top += 1
                        stk_node[top] = v
                        stk_next[top] = 0
                        found = True
                        break
                    elif v != parent[u]:
                        if disc[v] < low[u]:
                            low[u] = disc[v]
                v += 1
            if not found:
                top -= 1
                p = parent[u]
                if p != -1:
                    if low[u] < low[p]:
                        low[p] = low[u]
                    if low[u] > disc[p]:
                        is_bridge[p, u] = 1
                        is_bridge[u, p] = 1

    cnt = 0
    for i in range(n):
        for j in range(i + 1, n):
            if A[i, j] != 0 and is_bridge[i, j] == 0:
                nb_u[cnt] = i
                nb_v[cnt] = j
                cnt += 1
    return nb_u, nb_v, cnt


@njit(cache=False)
def _exact_orc_edge_int_mcf(
    A: np.ndarray, A2: np.ndarray, deg: np.ndarray, u: int, v: int
) -> float:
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
        cap[1 + nl + b, SNK] = R_dem[b]

    INF = np.int32(1000000000)
    dist = np.empty(V, dtype=np.int32)
    prev = np.empty(V, dtype=np.int32)
    inq = np.empty(V, dtype=np.int8)
    q_size = V * V + 16
    queue = np.empty(q_size, dtype=np.int32)

    total_cost = np.int64(0)
    while True:
        for i in range(V):
            dist[i] = INF
            prev[i] = -1
            inq[i] = 0
        dist[SRC] = 0
        inq[SRC] = 1
        head = 0
        tail = 1
        queue[0] = SRC

        while head != tail:
            curr = queue[head]
            head += 1
            if head == q_size:
                head = 0
            inq[curr] = 0
            dc = dist[curr]
            for nxt in range(V):
                if cap[curr, nxt] > 0:
                    nd = dc + cost[curr, nxt]
                    if nd < dist[nxt]:
                        dist[nxt] = nd
                        prev[nxt] = curr
                        if inq[nxt] == 0:
                            inq[nxt] = 1
                            queue[tail] = nxt
                            tail += 1
                            if tail == q_size:
                                tail = 0

        if dist[SNK] == INF:
            break

        flow = np.int64(1000000000000000)
        cur = SNK
        while cur != SRC:
            p = prev[cur]
            if cap[p, cur] < flow:
                flow = cap[p, cur]
            cur = p

        cur = SNK
        while cur != SRC:
            p = prev[cur]
            cap[p, cur] -= flow
            cap[cur, p] += flow
            cur = p

        total_cost += flow * np.int64(dist[SNK])

    return 1.0 - float(total_cost) / float(scale)


@njit(cache=False)
def _compute_full_state(A: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, float, int]:
    n = A.shape[0]
    A_i = A.astype(np.int32)
    A2 = np.zeros((n, n), dtype=np.int32)
    deg = np.zeros(n, dtype=np.int32)
    for i in range(n):
        s = 0
        for k in range(n):
            if A_i[i, k] != 0:
                s += 1
                for j in range(n):
                    if A_i[k, j] != 0:
                        A2[i, j] += 1
        deg[i] = s
    kmat = np.zeros((n, n), dtype=np.float64)
    sum_k2 = 0.0
    sum_cong = 0
    for i in range(n):
        for j in range(i + 1, n):
            c = A2[i, j]
            if c > 2:
                ex = c - 2
                sum_cong += ex * ex
            if A_i[i, j] != 0:
                k = _exact_orc_edge_int_mcf(A_i, A2, deg, i, j)
                kmat[i, j] = k
                kmat[j, i] = k
                sum_k2 += k * k
    return A2, deg, kmat, sum_k2, sum_cong


@njit(cache=False)
def _toggle_edge_A2_deg_cong(
    A: np.ndarray, A2: np.ndarray, deg: np.ndarray, u: int, v: int, delta: int
) -> int:
    n = A.shape[0]
    new_val = 1 if delta == 1 else 0
    A[u, v] = new_val
    A[v, u] = new_val
    deg[u] += delta
    deg[v] += delta
    A2[u, u] += delta
    A2[v, v] += delta
    d_cong = 0
    for w in range(n):
        if w == u or w == v:
            continue
        if A[v, w] != 0:
            old = A2[u, w]
            nw = old + delta
            A2[u, w] = nw
            A2[w, u] = nw
            o_ex = old - 2 if old > 2 else 0
            n_ex = nw - 2 if nw > 2 else 0
            d_cong += n_ex * n_ex - o_ex * o_ex
        if A[u, w] != 0:
            old = A2[v, w]
            nw = old + delta
            A2[v, w] = nw
            A2[w, v] = nw
            o_ex = old - 2 if old > 2 else 0
            n_ex = nw - 2 if nw > 2 else 0
            d_cong += n_ex * n_ex - o_ex * o_ex
    return d_cong


@njit(cache=False)
def _eval_local_orc_delta(
    A: np.ndarray,
    A2: np.ndarray,
    deg: np.ndarray,
    kmat: np.ndarray,
    in_U: np.ndarray,
    removed_u: np.ndarray,
    removed_v: np.ndarray,
    n_rem: int,
) -> tuple[float, np.ndarray, np.ndarray, np.ndarray, int]:
    n = A.shape[0]
    max_aff = n * n // 2
    aff_u = np.empty(max_aff, dtype=np.int32)
    aff_v = np.empty(max_aff, dtype=np.int32)
    aff_k = np.empty(max_aff, dtype=np.float64)
    n_aff = 0
    d_sum_k2 = 0.0

    for r in range(n_rem):
        ru = removed_u[r]
        rv = removed_v[r]
        old_k = kmat[ru, rv]
        d_sum_k2 -= old_k * old_k

    for a in range(n):
        ua = in_U[a]
        for b in range(a + 1, n):
            if A[a, b] != 0 and (ua != 0 or in_U[b] != 0):
                old_k = kmat[a, b]
                new_k = _exact_orc_edge_int_mcf(A, A2, deg, a, b)
                d_sum_k2 += new_k * new_k - old_k * old_k
                aff_u[n_aff] = a
                aff_v[n_aff] = b
                aff_k[n_aff] = new_k
                n_aff += 1

    return d_sum_k2, aff_u, aff_v, aff_k, n_aff


@njit(cache=False)
def _wolff_af_step_numba(S: np.ndarray, A: np.ndarray, J: float, T: float, state: np.uint64) -> np.uint64:
    if J == 0.0:
        return state
    n = A.shape[0]
    p_add = 1.0 - math.exp(-2.0 * abs(J) / T)
    want_sign = -1 if J < 0.0 else 1

    in_c = np.zeros(n, dtype=np.int8)
    queue = np.empty(n, dtype=np.int32)

    state, r0 = _rng_next(state)
    v0 = int(np.int64(r0 % np.uint64(n)))
    in_c[v0] = 1
    queue[0] = v0
    head = 0
    tail = 1

    while head < tail:
        u = queue[head]
        head += 1
        su = S[0, u]
        for w in range(n):
            if A[u, w] != 0 and in_c[w] == 0:
                if su * S[0, w] == want_sign:
                    state, u01 = _rng_u01(state)
                    if u01 < p_add:
                        in_c[w] = 1
                        queue[tail] = w
                        tail += 1

    for i in range(tail):
        u = queue[i]
        S[0, u] = -S[0, u]
    return state


@njit(cache=False)
def _run_stage_numba(
    S: np.ndarray,
    A: np.ndarray,
    A2: np.ndarray,
    deg: np.ndarray,
    kmat: np.ndarray,
    sum_k2: float,
    sum_cong: int,
    J: float,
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
) -> tuple[float, int, int, int, np.uint64]:
    """Exact detailed-balance 3-move kernel at fixed (T, p_add_del, p_local_sw):
      - u_move < p_add_del: exact-Hastings connected add / non-bridge delete
      - p_add_del <= u_move < p_add_del + p_local_sw: exact-symmetric local z-bridged 2-edge switch
      - otherwise: symmetric connected global 2-edge switch
    """
    q = S.shape[0]
    n = A.shape[0]
    m_max = n * (n - 1) // 2
    inv_T = 1.0 / T
    state = seed_u64
    if state == np.uint64(0):
        state = np.uint64(0x9E3779B97F4A7C15)

    in_U = np.zeros(n, dtype=np.int8)
    rem_u = np.empty(2, dtype=np.int32)
    rem_v = np.empty(2, dtype=np.int32)
    cand_u = np.empty(m_max, dtype=np.int32)
    cand_v = np.empty(m_max, dtype=np.int32)
    nbr_z = np.empty(n, dtype=np.int32)
    nbr_a = np.empty(n, dtype=np.int32)
    nbr_b = np.empty(n, dtype=np.int32)

    acc_count = 0
    prop_count = 0
    p_cut_local = p_add_del + p_local_sw

    for step_idx in range(n_steps):
        if J != 0.0:
            for _sp in range(spin_picks):
                state, r_v = _rng_next(state)
                vi = int(np.int64(r_v % np.uint64(n)))
                for alpha in range(q):
                    h = 0
                    for k in range(n):
                        if A[vi, k] != 0:
                            h += S[alpha, k]
                    x = 2.0 * J * float(h) * inv_T
                    if x >= 0.0:
                        p_plus = 1.0 / (1.0 + math.exp(-x))
                    else:
                        ex = math.exp(x)
                        p_plus = ex / (1.0 + ex)
                    state, u01 = _rng_u01(state)
                    S[alpha, vi] = 1 if u01 < p_plus else -1
            if wolff_every > 0 and (step_idx % wolff_every) == 0:
                state = _wolff_af_step_numba(S, A, J, T, state)

        state, u_move = _rng_u01(state)
        if u_move < p_add_del:
            a_cnt = 0
            for i in range(n):
                for j in range(i + 1, n):
                    if A[i, j] == 0:
                        cand_u[a_cnt] = i
                        cand_v[a_cnt] = j
                        a_cnt += 1
            nb_u, nb_v, b_cur = _list_non_bridges_numba(A)

            if b_cur == 0:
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
            if do_add:
                state, r_p = _rng_next(state)
                pk = int(np.int64(r_p % np.uint64(a_cnt)))
                u = cand_u[pk]
                v = cand_v[pk]

                for idx in range(n):
                    in_U[idx] = 0
                in_U[u] = 1
                in_U[v] = 1
                for w in range(n):
                    if A[u, w] != 0 or A[v, w] != 0:
                        in_U[w] = 1

                dot = 0
                if J != 0.0:
                    for alpha in range(q):
                        dot += S[alpha, u] * S[alpha, v]
                d_spin = -J * float(dot)
                du0 = deg[u]
                dv0 = deg[v]
                d_deg = lam * float(
                    (du0 + 1 - 4) * (du0 + 1 - 4) - (du0 - 4) * (du0 - 4)
                    + (dv0 + 1 - 4) * (dv0 + 1 - 4) - (dv0 - 4) * (dv0 - 4)
                )

                d_cong = _toggle_edge_A2_deg_cong(A, A2, deg, u, v, 1)
                if gamma != 0.0:
                    d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta(
                        A, A2, deg, kmat, in_U, rem_u, rem_v, 0
                    )
                else:
                    d_k2 = 0.0
                    n_aff = 0
                    aff_u = rem_u
                    aff_v = rem_v
                    aff_k = np.empty(0, dtype=np.float64)

                _, _, b_new = _list_non_bridges_numba(A)
                a_new = a_cnt - 1
                p_del_new = 1.0 if a_new == 0 else 0.5
                log_hast = math.log((p_del_new * float(a_cnt)) / (p_add_cur * float(b_new)))
                dH = d_spin + gamma * d_k2 + d_deg + eta * float(d_cong)
                log_acc = log_hast - dH * inv_T

                accept = False
                if log_acc >= 0.0:
                    accept = True
                else:
                    state, u01 = _rng_u01(state)
                    if u01 < math.exp(log_acc):
                        accept = True

                if accept:
                    sum_cong += d_cong
                    if gamma != 0.0:
                        sum_k2 += d_k2
                        for idx in range(n_aff):
                            a_i = aff_u[idx]
                            b_i = aff_v[idx]
                            k_i = aff_k[idx]
                            kmat[a_i, b_i] = k_i
                            kmat[b_i, a_i] = k_i
                    acc_count += 1
                else:
                    _toggle_edge_A2_deg_cong(A, A2, deg, u, v, -1)
            else:
                state, r_p = _rng_next(state)
                pk = int(np.int64(r_p % np.uint64(b_cur)))
                u = nb_u[pk]
                v = nb_v[pk]

                for idx in range(n):
                    in_U[idx] = 0
                in_U[u] = 1
                in_U[v] = 1
                for w in range(n):
                    if A[u, w] != 0 or A[v, w] != 0:
                        in_U[w] = 1

                dot = 0
                if J != 0.0:
                    for alpha in range(q):
                        dot += S[alpha, u] * S[alpha, v]
                d_spin = +J * float(dot)
                du0 = deg[u]
                dv0 = deg[v]
                d_deg = lam * float(
                    (du0 - 1 - 4) * (du0 - 1 - 4) - (du0 - 4) * (du0 - 4)
                    + (dv0 - 1 - 4) * (dv0 - 1 - 4) - (dv0 - 4) * (dv0 - 4)
                )

                d_cong = _toggle_edge_A2_deg_cong(A, A2, deg, u, v, -1)
                rem_u[0] = u
                rem_v[0] = v
                if gamma != 0.0:
                    d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta(
                        A, A2, deg, kmat, in_U, rem_u, rem_v, 1
                    )
                else:
                    d_k2 = 0.0
                    n_aff = 0
                    aff_u = rem_u
                    aff_v = rem_v
                    aff_k = np.empty(0, dtype=np.float64)

                _, _, b_new = _list_non_bridges_numba(A)
                a_new = a_cnt + 1
                p_add_new = 1.0 if b_new == 0 else 0.5
                log_hast = math.log((p_add_new * float(b_cur)) / (p_del_cur * float(a_new)))
                dH = d_spin + gamma * d_k2 + d_deg + eta * float(d_cong)
                log_acc = log_hast - dH * inv_T

                accept = False
                if log_acc >= 0.0:
                    accept = True
                else:
                    state, u01 = _rng_u01(state)
                    if u01 < math.exp(log_acc):
                        accept = True

                if accept:
                    sum_cong += d_cong
                    if gamma != 0.0:
                        sum_k2 += d_k2
                        kmat[u, v] = 0.0
                        kmat[v, u] = 0.0
                        for idx in range(n_aff):
                            a_i = aff_u[idx]
                            b_i = aff_v[idx]
                            k_i = aff_k[idx]
                            kmat[a_i, b_i] = k_i
                            kmat[b_i, a_i] = k_i
                    acc_count += 1
                else:
                    _toggle_edge_A2_deg_cong(A, A2, deg, u, v, 1)
        else:
            # Both local z-bridged 2-edge switch and global 2-edge switch are exact-symmetric
            # (unit Hastings ratio) proposing {(u, v), (x, y)} -> {(u, x), (v, y)}.
            if u_move < p_cut_local:
                state, r_z = _rng_next(state)
                z = int(np.int64(r_z % np.uint64(n)))
                if deg[z] < 2:
                    continue
                nz_cnt = 0
                for k in range(n):
                    if A[z, k] != 0:
                        nbr_z[nz_cnt] = k
                        nz_cnt += 1
                state, r_a = _rng_next(state)
                ia = int(np.int64(r_a % np.uint64(nz_cnt)))
                state, r_b = _rng_next(state)
                ib = int(np.int64(r_b % np.uint64(nz_cnt - 1)))
                if ib >= ia:
                    ib += 1
                a = nbr_z[ia]
                b = nbr_z[ib]
                if deg[a] < 2 or deg[b] < 2:
                    continue
                na_cnt = 0
                for k in range(n):
                    if A[a, k] != 0 and k != z:
                        nbr_a[na_cnt] = k
                        na_cnt += 1
                nb_cnt = 0
                for k in range(n):
                    if A[b, k] != 0 and k != z:
                        nbr_b[nb_cnt] = k
                        nb_cnt += 1
                state, r_c = _rng_next(state)
                c = nbr_a[int(np.int64(r_c % np.uint64(na_cnt)))]
                state, r_d = _rng_next(state)
                d = nbr_b[int(np.int64(r_d % np.uint64(nb_cnt)))]
                if c == b or d == a or c == d:
                    continue
                if A[a, d] != 0 or A[b, c] != 0:
                    continue
                # Map {(a, c), (b, d)} -> {(a, d), (b, c)} onto {(u, v), (x, y)} -> {(u, x), (v, y)}
                u = a
                v = c
                x = d
                y = b
            else:
                m = 0
                for i in range(n):
                    for j in range(i + 1, n):
                        if A[i, j] != 0:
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
            for idx in range(n):
                in_U[idx] = 0
            in_U[u] = 1
            in_U[v] = 1
            in_U[x] = 1
            in_U[y] = 1
            for w in range(n):
                if A[u, w] != 0 or A[v, w] != 0 or A[x, w] != 0 or A[y, w] != 0:
                    in_U[w] = 1

            dc1 = _toggle_edge_A2_deg_cong(A, A2, deg, u, v, -1)
            dc2 = _toggle_edge_A2_deg_cong(A, A2, deg, x, y, -1)
            dc3 = _toggle_edge_A2_deg_cong(A, A2, deg, u, x, 1)
            dc4 = _toggle_edge_A2_deg_cong(A, A2, deg, v, y, 1)
            d_cong = dc1 + dc2 + dc3 + dc4

            if not _is_connected_numba(A):
                _toggle_edge_A2_deg_cong(A, A2, deg, v, y, -1)
                _toggle_edge_A2_deg_cong(A, A2, deg, u, x, -1)
                _toggle_edge_A2_deg_cong(A, A2, deg, x, y, 1)
                _toggle_edge_A2_deg_cong(A, A2, deg, u, v, 1)
                continue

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
                d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta(
                    A, A2, deg, kmat, in_U, rem_u, rem_v, 2
                )
            else:
                d_k2 = 0.0
                n_aff = 0
                aff_u = rem_u
                aff_v = rem_v
                aff_k = np.empty(0, dtype=np.float64)

            dH = d_spin + gamma * d_k2 + eta * float(d_cong)
            accept = False
            if dH <= 0.0:
                accept = True
            else:
                state, u01 = _rng_u01(state)
                if u01 < math.exp(-dH * inv_T):
                    accept = True

            if accept:
                sum_cong += d_cong
                if gamma != 0.0:
                    sum_k2 += d_k2
                    kmat[u, v] = 0.0
                    kmat[v, u] = 0.0
                    kmat[x, y] = 0.0
                    kmat[y, x] = 0.0
                    for idx in range(n_aff):
                        a_i = aff_u[idx]
                        b_i = aff_v[idx]
                        k_i = aff_k[idx]
                        kmat[a_i, b_i] = k_i
                        kmat[b_i, a_i] = k_i
                acc_count += 1
            else:
                _toggle_edge_A2_deg_cong(A, A2, deg, v, y, -1)
                _toggle_edge_A2_deg_cong(A, A2, deg, u, x, -1)
                _toggle_edge_A2_deg_cong(A, A2, deg, x, y, 1)
                _toggle_edge_A2_deg_cong(A, A2, deg, u, v, 1)

    return sum_k2, sum_cong, prop_count, acc_count, state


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
    A_i = A.astype(np.int64)
    A2 = A_i @ A_i
    n_tri = int(np.sum(A_i * A2)) // 6
    cn = A2.copy()
    np.fill_diagonal(cn, 0)
    n_sq = int(np.sum(cn * (cn - 1) // 2)) // 4
    return n_tri, n_sq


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
        au = np.where(A[u] != 0)[0]
        au = au[au != v]
        bv = np.where(A[v] != 0)[0]
        bv = bv[bv != u]
        sq_e = int(np.sum(A[np.ix_(au, bv)])) if (len(au) > 0 and len(bv) > 0) else 0
        if sq_e == 2:
            n_eq2 += 1
        elif sq_e > 2:
            n_gt2 += 1
    return n_eq2 / float(m), n_gt2 / float(m)


def classify_flat_surface_strict(A: np.ndarray) -> tuple[bool, bool | None]:
    n = A.shape[0]
    adj = [set(np.where(A[i] != 0)[0].tolist()) for i in range(n)]
    if any(len(adj[i]) != 4 for i in range(n)):
        return False, None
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
    m = sum(len(adj[i]) for i in range(n)) // 2
    if n - m + len(faces) != 0 or len(faces) != n:
        return False, None
    edge_inc: dict[tuple[int, int], list[tuple[int, int]]] = {}
    vert_links = [nx.Graph() for _ in range(n)]
    for fi, cyc in enumerate(faces):
        for k in range(4):
            u, v = cyc[k], cyc[(k + 1) % 4]
            if u < v:
                edge_inc.setdefault((u, v), []).append((fi, +1))
            else:
                edge_inc.setdefault((v, u), []).append((fi, -1))
            vert_links[u].add_edge(cyc[(k - 1) % 4], cyc[(k + 1) % 4])
    if len(edge_inc) != m or any(len(lst) != 2 for lst in edge_inc.values()):
        return False, None
    for i in range(n):
        lk = vert_links[i]
        if lk.number_of_nodes() != 4 or lk.number_of_edges() != 4 or not nx.is_connected(lk):
            return False, None
        if any(d != 2 for _, d in lk.degree()):
            return False, None
    f_adj: list[list[tuple[int, int]]] = [[] for _ in range(len(faces))]
    for lst in edge_inc.values():
        (f1, s1), (f2, s2) = lst
        rel = -1 if s1 == s2 else +1
        f_adj[f1].append((f2, rel))
        f_adj[f2].append((f1, rel))
    orient = [0] * len(faces)
    for start in range(len(faces)):
        if orient[start] != 0:
            continue
        orient[start] = 1
        q = [start]
        while q:
            u = q.pop()
            for v, rel in f_adj[u]:
                want = orient[u] * rel
                if orient[v] == 0:
                    orient[v] = want
                    q.append(v)
                elif orient[v] != want:
                    return True, False
    return True, True


def exact_local_spectral_dims(A: np.ndarray) -> dict[str, float]:
    n = A.shape[0]
    deg = A.sum(axis=1).astype(np.float64)
    inv_sqrt = 1.0 / np.sqrt(deg)
    M = 0.5 * (np.eye(n) + (inv_sqrt[:, None] * A.astype(np.float64)) * inv_sqrt[None, :])
    evals = np.clip(np.linalg.eigvalsh(M), 0.0, 1.0)
    P = {t: float(np.mean(evals ** t)) for t in range(3, 17)}
    out: dict[str, float] = {}
    for t in (4, 6, 8, 12, 15):
        out[f"d_s_loc_{t}"] = -2.0 * (math.log(P[t + 1]) - math.log(P[t - 1])) / (math.log(t + 1) - math.log(t - 1))
    out["p6_over_inv_n"] = P[6] * float(n)
    return out


def compute_balanced_cuts(A: np.ndarray) -> tuple[int, int]:
    n = A.shape[0]
    A_i = A.astype(np.int64)
    deg = A_i.sum(axis=1).astype(np.float64)
    L = np.diag(deg) - A_i.astype(np.float64)
    _, evecs = np.linalg.eigh(L)
    v2 = evecs[:, 1]
    order_pos = np.argsort(v2, kind="mergesort")
    order_neg = np.argsort(-v2, kind="mergesort")

    k_lo = max(1, n // 4)
    k_hi = min(n - 1, (3 * n + 3) // 4)
    sweep_min = int(A_i.sum()) // 2
    for order in (order_pos, order_neg):
        in_left = np.zeros(n, dtype=np.int8)
        cur_cut = 0
        for step_k in range(1, k_hi + 1):
            u = int(order[step_k - 1])
            d_left = int(np.sum(A_i[u, in_left == 1]))
            d_tot = int(A_i[u].sum())
            cur_cut += (d_tot - d_left) - d_left
            in_left[u] = 1
            if step_k >= k_lo and cur_cut < sweep_min:
                sweep_min = cur_cut

    half = n // 2
    best_bal = int(A_i.sum()) // 2
    for order in (order_pos, order_neg):
        side = np.zeros(n, dtype=np.int8)
        side[order[:half]] = 1
        cur_cut = int(np.sum(A_i[np.ix_(side == 1, side == 0)]))
        improved = True
        while improved:
            improved = False
            left_idx = np.where(side == 1)[0]
            right_idx = np.where(side == 0)[0]
            ext_l = A_i[np.ix_(left_idx, right_idx)].sum(axis=1)
            int_l = A_i[np.ix_(left_idx, left_idx)].sum(axis=1)
            D_l = ext_l - int_l
            ext_r = A_i[np.ix_(right_idx, left_idx)].sum(axis=1)
            int_r = A_i[np.ix_(right_idx, right_idx)].sum(axis=1)
            D_r = ext_r - int_r
            gains = D_l[:, None] + D_r[None, :] - 2 * A_i[np.ix_(left_idx, right_idx)]
            max_g = int(np.max(gains))
            if max_g > 0:
                flat_pos = int(np.argmax(gains))
                ia, ib = divmod(flat_pos, len(right_idx))
                side[int(left_idx[ia])] = 0
                side[int(right_idx[ib])] = 1
                cur_cut -= max_g
                improved = True
        if cur_cut < best_bal:
            best_bal = cur_cut

    return int(best_bal), int(sweep_min)


def compute_reeb_1width(G: nx.Graph) -> int:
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
    G: nx.Graph, rng: np.random.Generator, n_rewires: int = 5, bipartite_only: bool = False
) -> float:
    n = G.number_of_nodes()
    m = G.number_of_edges()
    if n <= 3 or m <= n - 1:
        return float(nx.average_shortest_path_length(G))
    base = nx.convert_node_labels_to_integers(G)
    color = nx.bipartite.color(base) if bipartite_only else None
    vals: list[float] = []
    for _ in range(n_rewires):
        H = base.copy()
        edges = (
            [(u, v) if color[u] == 0 else (v, u) for u, v in H.edges()]
            if (bipartite_only and color is not None)
            else list(H.edges())
        )
        n_tries = 12 * m
        for _t in range(n_tries):
            i1 = int(rng.integers(0, m))
            i2 = int(rng.integers(0, m - 1))
            if i2 >= i1:
                i2 += 1
            u, v = edges[i1]
            x, y = edges[i2]
            if bipartite_only:
                if u == x or v == y or H.has_edge(u, y) or H.has_edge(x, v):
                    continue
                H.remove_edge(u, v)
                H.remove_edge(x, y)
                H.add_edge(u, y)
                H.add_edge(x, v)
                if nx.is_connected(H):
                    edges[i1] = (u, y)
                    edges[i2] = (x, v)
                else:
                    H.remove_edge(u, y)
                    H.remove_edge(x, v)
                    H.add_edge(u, v)
                    H.add_edge(x, y)
            else:
                if rng.random() < 0.5:
                    x, y = y, x
                if u == x or v == y or u == y or v == x or H.has_edge(u, x) or H.has_edge(v, y):
                    continue
                H.remove_edge(u, v)
                H.remove_edge(x, y)
                H.add_edge(u, x)
                H.add_edge(v, y)
                if nx.is_connected(H):
                    edges[i1] = (u, x)
                    edges[i2] = (v, y)
                else:
                    H.remove_edge(u, x)
                    H.remove_edge(v, y)
                    H.add_edge(u, v)
                    H.add_edge(x, y)
        vals.append(float(nx.average_shortest_path_length(H)))
    return float(np.mean(vals))


def exact_min_bisection_milp(
    A: np.ndarray, threshold: int = 8, time_limit: float = 20.0, feas_limit: float = 15.0
) -> tuple[int, int, bool]:
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    mask = A[iu, iv] != 0
    eu, ev = iu[mask], iv[mask]
    m = len(eu)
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


def compute_systole_f2(A: np.ndarray) -> int:
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    mask = A[iu, iv] != 0
    edges = [(int(u), int(v)) for u, v in zip(iu[mask], iv[mask])]
    edge_idx = {e: idx for idx, e in enumerate(edges)}

    adj = [set(np.where(A[i] != 0)[0].tolist()) for i in range(n)]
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

    basis: dict[int, int] = {}
    for cyc in faces_set.values():
        vec = 0
        for k in range(4):
            u, v = cyc[k], cyc[(k + 1) % 4]
            if u > v:
                u, v = v, u
            vec ^= 1 << edge_idx[(u, v)]
        while vec:
            msb = vec.bit_length() - 1
            if msb in basis:
                vec ^= basis[msb]
            else:
                basis[msb] = vec
                break

    def _is_bounding(vec: int) -> bool:
        while vec:
            msb = vec.bit_length() - 1
            if msb in basis:
                vec ^= basis[msb]
            else:
                return False
        return True

    best = n + 1
    adj_list = [sorted(adj[i]) for i in range(n)]
    for root in range(n):
        dist = [-1] * n
        parent = [-1] * n
        path_mask = [0] * n
        dist[root] = 0
        q = [root]
        head = 0
        while head < len(q):
            u = q[head]
            head += 1
            if 2 * dist[u] + 1 >= best:
                continue
            for v in adj_list[u]:
                e = (u, v) if u < v else (v, u)
                ebit = 1 << edge_idx[e]
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    parent[v] = u
                    path_mask[v] = path_mask[u] ^ ebit
                    q.append(v)
                elif parent[u] != v and parent[v] != u:
                    cyc_len = dist[u] + dist[v] + 1
                    if cyc_len < best:
                        cyc_mask = path_mask[u] ^ path_mask[v] ^ ebit
                        if not _is_bounding(cyc_mask):
                            best = cyc_len
    return int(best) if best <= n else 0


def clopper_pearson_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    lo = 0.0 if k == 0 else float(beta_dist.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return lo, hi


def make_initial_connected_er(n: int, rng: np.random.Generator) -> np.ndarray:
    p = 4.0 / float(n - 1)
    for _ in range(1000):
        upper = np.triu(rng.random((n, n)) < p, k=1)
        A = (upper | upper.T).astype(np.int8)
        if nx.is_connected(nx.from_numpy_array(A)):
            return A
    raise RuntimeError(f"Failed to sample connected ER graph (n={n}) within 1000 rejection attempts")


def _run_single_job(
    job: tuple[int, str, str, float, float, float, float, int, np.ndarray, np.ndarray, np.random.SeedSequence]
) -> tuple[dict, str, np.ndarray, np.ndarray, tuple[str, dict] | None]:
    full_speed()
    n, arm_name, mode, J, gamma, lam, eta, seed_idx, A0, S0, child_ss = job
    rng = np.random.default_rng(child_ss)

    record_movie = n == 48 and seed_idx == 0
    frames: list[dict] = []
    prev_pos: np.ndarray | None = None

    def _snap(stage_label: str, step_num: int, T_val: float, A_cur: np.ndarray, S_cur: np.ndarray) -> None:
        nonlocal prev_pos
        G_s = nx.from_numpy_array(A_cur)
        pos = positions(G_s, before=prev_pos, rounds=180)
        prev_pos = pos
        _, _, km_s, sk2_s, sc_s = _compute_full_state(A_cur)
        iu, iv = np.triu_indices(n, k=1)
        mask = A_cur[iu, iv] != 0
        eu, ev = iu[mask], iv[mask]
        m_s = len(eu)
        edges_list = [[int(u), int(v)] for u, v in zip(eu, ev)]
        edge_flat = [1 if abs(km_s[u, v]) < 1e-9 else 0 for u, v in zip(eu, ev)]
        frames.append(
            {
                "stage": stage_label,
                "step": int(step_num),
                "T": round(float(T_val), 3),
                "positions": packed(pos),
                "edges": edges_list,
                "edge_flat": edge_flat,
                "spin0": [int(x) for x in S_cur[0]],
                "rms_kappa": round(math.sqrt(sk2_s / float(m_s)), 3) if m_s > 0 else 0.0,
                "frac_flat": round(float(np.mean(edge_flat)), 3) if m_s > 0 else 0.0,
                "is_bipartite": bool(nx.is_bipartite(G_s)),
                "mean_dist": round(float(nx.average_shortest_path_length(G_s)), 2),
                "sum_cong": int(sc_s),
            }
        )

    A = A0.copy()
    S = S0.copy()
    A2, deg, kmat, sum_k2, sum_cong = _compute_full_state(A)
    sched = build_three_move_schedule()
    if record_movie:
        _snap("init", 0, sched[0][1], A, S)

    st_u64 = np.uint64(int(rng.integers(1, 2**63 - 1)))
    w_ev = WOLFF_EVERY if mode == "sa_wolff" else 0
    tot_pr, tot_ac, cum_steps = 0, 0, 0
    snap_labels = {"p0_4", "p0_8", "w1_5", "w1_9", "w2_5", "w2_9", "w3_3", "w3_6", "w3_8"}

    for lbl, T, n_steps, p_ad, p_loc in sched:
        sum_k2, sum_cong, pr, ac, st_u64 = _run_stage_numba(
            S,
            A,
            A2,
            deg,
            kmat,
            sum_k2,
            sum_cong,
            J,
            gamma,
            lam,
            eta,
            float(T),
            int(n_steps),
            SPIN_PICKS_PER_STEP,
            w_ev,
            float(p_ad),
            float(p_loc),
            np.uint64(st_u64),
        )
        tot_pr += pr
        tot_ac += ac
        cum_steps += int(n_steps)
        if record_movie and lbl in snap_labels:
            _snap(lbl, cum_steps, float(T), A, S)

    A2_ex, deg_ex, kmat_ex, sum_k2_ex, sum_cong_ex = _compute_full_state(A)
    assert np.array_equal(A2, A2_ex) and np.array_equal(deg, deg_ex)
    assert sum_cong == sum_cong_ex, f"cong drift {sum_cong} vs {sum_cong_ex}"
    if gamma != 0.0:
        assert abs(sum_k2 - sum_k2_ex) < 1e-10 and np.max(np.abs(kmat - kmat_ex)) < 1e-12
    assert _is_connected_numba(A)

    G = nx.from_numpy_array(A)
    m = G.number_of_edges()
    iu, iv = np.triu_indices(n, k=1)
    mask = A[iu, iv] != 0
    eu, ev = iu[mask], iv[mask]
    kappas = np.array([kmat_ex[u, v] for u, v in zip(eu, ev)], dtype=np.float64)
    mean_kappa = float(np.mean(kappas)) if m > 0 else 0.0
    rms_kappa = math.sqrt(float(np.mean(kappas ** 2))) if m > 0 else 0.0
    max_abs_kappa = float(np.max(np.abs(kappas))) if m > 0 else 0.0
    frac_flat_edges = float(np.mean(np.abs(kappas) < 1e-9)) if m > 0 else 0.0

    all_flat_v = 0
    for i in range(n):
        ok_v = True
        for j in range(n):
            if A[i, j] != 0 and abs(kmat_ex[i, j]) >= 1e-9:
                ok_v = False
                break
        if ok_v and deg_ex[i] > 0:
            all_flat_v += 1
    frac_all_flat_verts = all_flat_v / float(n)

    off_cn = A2_ex[iu, iv]
    max_cn = int(np.max(off_cn)) if len(off_cn) > 0 else 0
    n_cn_gt2 = int(np.sum(off_cn > 2))

    n_tri, n_sq = count_triangles_and_squares(A)
    n_pent = int(count_pentagons_numba(A))
    frac_2sq, frac_gt2sq = count_edge_square_multiplicities(A)
    is_bip = bool(nx.is_bipartite(G))
    abs_mag = int(abs(int(np.sum(S[0]))))

    if m > 0:
        prods = S[:, eu] * S[:, ev]
        frust = float(np.mean(prods > 0)) if J < 0.0 else float(np.mean(prods < 0))
    else:
        frust = 0.0

    node_conn = int(nx.node_connectivity(G))
    L_mat = np.diag(deg_ex.astype(np.float64)) - A.astype(np.float64)
    lam2 = float(np.linalg.eigvalsh(L_mat)[1])
    bal_cut_heur, sweep_cut_min = compute_balanced_cuts(A)
    bal_cut_exact, bal_cut_dual_lb, bal_cut_certified = exact_min_bisection_milp(A, threshold=8)

    mean_dist = float(nx.average_shortest_path_length(G))
    diam = int(nx.diameter(G))
    reeb_w = compute_reeb_1width(G)
    reeb_over_d = float(reeb_w) / float(diam) if diam > 0 else 0.0

    rew_dist = rewire_connected_degree_preserving(G, rng, n_rewires=5, bipartite_only=False)
    dist_ratio = mean_dist / rew_dist if rew_dist > 0.0 else 1.0
    if is_bip:
        rew_bip = rewire_connected_degree_preserving(G, rng, n_rewires=5, bipartite_only=True)
        dist_ratio_bip = mean_dist / rew_bip if rew_bip > 0.0 else 1.0
    else:
        dist_ratio_bip = float("nan")

    spec = exact_local_spectral_dims(A)
    mean_deg = float(np.mean(deg_ex))
    frac_deg4 = float(np.mean(deg_ex == 4))

    e_spin = -0.5 * J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
    e_deg = lam * float(np.sum((deg_ex - 4) ** 2))
    e_cong = eta * float(sum_cong_ex)
    final_H = e_spin + gamma * sum_k2_ex + e_deg + e_cong
    h_min_ref = -2.0 * abs(J) * float(n)

    sb_manif, sb_orient = (False, None)
    if frac_deg4 == 1.0 and max_abs_kappa < 1e-9 and n_cn_gt2 == 0:
        sb_manif, sb_orient = classify_flat_surface_strict(A)
    spin_blind_flat_surface = bool(sb_manif and sb_orient is not None)

    perfect_flat_surface = bool(
        spin_blind_flat_surface and is_bip and abs(final_H - h_min_ref) < 1e-9
    )
    systole_f2 = compute_systole_f2(A) if spin_blind_flat_surface else 0
    joint_bip_zmag_deg4 = bool(is_bip and abs_mag == 0 and frac_deg4 == 1.0)
    total_mc_ticks = sum(st for _, _, st, _, _ in sched)

    row = {
        "arm": arm_name,
        "mode": mode,
        "n": int(n),
        "seed": int(seed_idx),
        "J": float(J),
        "gamma": float(gamma),
        "lam": float(lam),
        "eta": float(eta),
        "abs_magnetization": abs_mag,
        "zero_mag": bool(abs_mag == 0),
        "joint_bip_zmag_deg4": joint_bip_zmag_deg4,
        "n_edges": int(m),
        "mean_deg": mean_deg,
        "frac_deg4": frac_deg4,
        "final_energy": final_H,
        "energy_gap_to_min": final_H - h_min_ref,
        "e_cong": e_cong,
        "sum_cong": int(sum_cong_ex),
        "max_cn": max_cn,
        "n_cn_gt2_pairs": n_cn_gt2,
        "mean_kappa": mean_kappa,
        "rms_kappa": rms_kappa,
        "max_abs_kappa": max_abs_kappa,
        "frac_flat_edges": frac_flat_edges,
        "frac_all_flat_verts": frac_all_flat_verts,
        "triangles": int(n_tri),
        "triangles_per_n": n_tri / float(n),
        "squares": int(n_sq),
        "squares_per_n": n_sq / float(n),
        "pentagons": int(n_pent),
        "pentagons_per_n": n_pent / float(n),
        "frac_edges_in_2sq": frac_2sq,
        "frac_edges_in_gt2_sq": frac_gt2sq,
        "odd_cycle_free": is_bip,
        "frustrated_edge_frac": frust,
        "node_connectivity": node_conn,
        "is_3connected": bool(node_conn >= 3),
        "lambda_2": lam2,
        "bal_cut": int(bal_cut_exact),
        "bal_cut_dual_lb": int(bal_cut_dual_lb),
        "bal_cut_certified": bool(bal_cut_certified),
        "bal_cut_heuristic": int(bal_cut_heur),
        "sweep_cut_min": int(sweep_cut_min),
        "mean_dist": mean_dist,
        "diam": diam,
        "reeb_1width": int(reeb_w),
        "reeb_1width_over_diam": reeb_over_d,
        "rewired_mean_dist": rew_dist,
        "dist_ratio_vs_rewired": dist_ratio,
        "dist_ratio_vs_bipartite_rewired": dist_ratio_bip,
        "spin_blind_flat_surface": spin_blind_flat_surface,
        "spin_blind_orientable": "" if not spin_blind_flat_surface else ("torus" if sb_orient else "klein"),
        "perfect_flat_surface": perfect_flat_surface,
        "surface_orientable": "" if not perfect_flat_surface else ("torus" if sb_orient else "klein"),
        "systole_f2": int(systole_f2),
        "acc_rate": tot_ac / float(tot_pr) if tot_pr > 0 else 0.0,
        "acc_per_tick": tot_ac / float(total_mc_ticks),
        **spec,
    }
    key = f"{arm_name}_N{n}_s{seed_idx}"
    movie_payload = (arm_name, {"frames": frames}) if record_movie else None
    return row, key, A.astype(np.uint8), S.astype(np.int8), movie_payload


def bootstrap_ci(vals: np.ndarray, rng: np.random.Generator, reps: int = BOOT_REPS) -> tuple[float, float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    arr = arr[~np.isnan(arr)]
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

    master_ss = np.random.SeedSequence([44044, 89])
    n_inits = len(N_LIST) * N_SEEDS
    n_runs = len(N_LIST) * len(ARMS) * N_SEEDS
    all_streams = master_ss.spawn(n_inits + n_runs + 2)
    init_streams = all_streams[:n_inits]
    run_streams = all_streams[n_inits : n_inits + n_runs]
    boot_rng = np.random.default_rng(all_streams[-1])

    init_states: dict[tuple[int, int], tuple[np.ndarray, np.ndarray]] = {}
    i_idx = 0
    for n in N_LIST:
        for seed_idx in range(N_SEEDS):
            rng_init = np.random.default_rng(init_streams[i_idx])
            A0 = make_initial_connected_er(n, rng_init)
            S0 = rng_init.choice(np.array([-1, 1], dtype=np.int8), size=(Q_SPINS, n))
            init_states[(n, seed_idx)] = (A0, S0)
            i_idx += 1

    jobs = []
    s_idx = 0
    for n in N_LIST:
        for arm_name, mode, J, gamma, lam, eta in ARMS:
            for seed_idx in range(N_SEEDS):
                A0, S0 = init_states[(n, seed_idx)]
                jobs.append((n, arm_name, mode, J, gamma, lam, eta, seed_idx, A0, S0, run_streams[s_idx]))
                s_idx += 1

    n_workers = min(12, os.cpu_count() or 8)
    print(
        f"Running {len(jobs)} EXP-044 jobs (340k MC steps each: focused P0 + exact local z-switch 3-move kernel) across {n_workers} workers...",
        flush=True,
    )

    rows: list[dict] = []
    saved_arrays: dict[str, np.ndarray] = {}
    movie_data: dict[str, dict] = {
        "meta": {
            "experiment": "EXP-044",
            "n": 48,
            "seed": 0,
            "note": "3D vertex coordinates computed solely from graph shortest-path distances via stress majorization for drawing only.",
        },
        "arms": {},
    }

    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        for done_idx, (row, key, A_u8, S_i8, movie_payload) in enumerate(pool.map(_run_single_job, jobs), start=1):
            rows.append(row)
            saved_arrays[f"A_{key}"] = A_u8
            saved_arrays[f"S_{key}"] = S_i8
            if movie_payload is not None:
                movie_data["arms"][movie_payload[0]] = movie_payload[1]
            if done_idx % 8 == 0 or done_idx == len(jobs):
                print(f"  Completed {done_idx}/{len(jobs)} jobs ({time.perf_counter() - t0:.1f}s)", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **saved_arrays)
    with open(OUT_DIR / "zsw_movie_data.json", "w", encoding="utf-8") as f:
        json.dump(movie_data, f, separators=(",", ":"))

    agg: dict[str, dict[str, dict]] = {}
    ci_cols = [
        "abs_magnetization",
        "final_energy",
        "energy_gap_to_min",
        "e_cong",
        "n_cn_gt2_pairs",
        "mean_deg",
        "frac_deg4",
        "mean_kappa",
        "rms_kappa",
        "frac_flat_edges",
        "frac_all_flat_verts",
        "triangles_per_n",
        "squares_per_n",
        "pentagons_per_n",
        "frac_edges_in_2sq",
        "frac_edges_in_gt2_sq",
        "frustrated_edge_frac",
        "node_connectivity",
        "lambda_2",
        "bal_cut",
        "sweep_cut_min",
        "mean_dist",
        "diam",
        "reeb_1width",
        "reeb_1width_over_diam",
        "dist_ratio_vs_rewired",
        "dist_ratio_vs_bipartite_rewired",
        "d_s_loc_4",
        "d_s_loc_6",
        "d_s_loc_8",
        "d_s_loc_12",
        "d_s_loc_15",
        "p6_over_inv_n",
    ]
    for arm_name, _, _, _, _, _ in ARMS:
        agg[arm_name] = {}
        for n in N_LIST:
            sub = df[(df["arm"] == arm_name) & (df["n"] == n)]
            sub_3c = sub[sub["is_3connected"]]
            sub_3c_bip = sub[sub["is_3connected"] & sub["odd_cycle_free"]]
            perf_cnt = int(sub["perfect_flat_surface"].sum())
            sb_cnt = int(sub["spin_blind_flat_surface"].sum())
            cp_perf_lo, cp_perf_hi = clopper_pearson_ci(perf_cnt, int(len(sub)))
            cp_sb_lo, cp_sb_hi = clopper_pearson_ci(sb_cnt, int(len(sub)))
            cell: dict[str, object] = {
                "n_runs": int(len(sub)),
                "zero_mag_count": int(sub["zero_mag"].sum()),
                "bipartite_count": int(sub["odd_cycle_free"].sum()),
                "joint_bip_zmag_deg4_count": int(sub["joint_bip_zmag_deg4"].sum()),
                "n_3connected": int(sub["is_3connected"].sum()),
                "n_3connected_bipartite": int(len(sub_3c_bip)),
                "all_bal_cut_certified_3c": bool(sub_3c["bal_cut_certified"].all()) if len(sub_3c) > 0 else False,
                "min_bal_cut_3c": int(sub_3c["bal_cut"].min()) if len(sub_3c) > 0 else 0,
                "min_bal_cut_dual_lb_3c": int(sub_3c["bal_cut_dual_lb"].min()) if len(sub_3c) > 0 else 0,
                "perfect_flat_surface_count": perf_cnt,
                "perfect_flat_surface_cp95": [cp_perf_lo, cp_perf_hi],
                "spin_blind_flat_surface_count": sb_cnt,
                "spin_blind_flat_surface_cp95": [cp_sb_lo, cp_sb_hi],
                "torus_count": int((sub["surface_orientable"] == "torus").sum()),
                "klein_count": int((sub["surface_orientable"] == "klein").sum()),
                "spin_blind_torus_count": int((sub["spin_blind_orientable"] == "torus").sum()),
                "spin_blind_klein_count": int((sub["spin_blind_orientable"] == "klein").sum()),
                "systoles_f2_perfect": [int(x) for x in sub[sub["perfect_flat_surface"]]["systole_f2"].tolist()],
            }
            for col in ci_cols:
                m, lo, hi = bootstrap_ci(sub[col].to_numpy(), boot_rng)
                cell[col] = {
                    "mean": None if math.isnan(m) else m,
                    "ci_lo": None if math.isnan(lo) else lo,
                    "ci_hi": None if math.isnan(hi) else hi,
                }
            m3, lo3, hi3 = bootstrap_ci(sub_3c["dist_ratio_vs_rewired"].to_numpy(), boot_rng)
            cell["dist_ratio_3c"] = {
                "mean": None if math.isnan(m3) else m3,
                "ci_lo": None if math.isnan(lo3) else lo3,
                "ci_hi": None if math.isnan(hi3) else hi3,
            }
            m3b, lo3b, hi3b = bootstrap_ci(sub_3c_bip["dist_ratio_vs_bipartite_rewired"].to_numpy(), boot_rng)
            cell["dist_ratio_bip_3c"] = {
                "mean": None if math.isnan(m3b) else m3b,
                "ci_lo": None if math.isnan(lo3b) else lo3b,
                "ci_hi": None if math.isnan(hi3b) else hi3b,
            }
            agg[arm_name][str(n)] = cell

    # Evaluate pre-registered gates verbatim from SPECIFICATION.md (bbfeb7a)
    gates: dict[str, dict] = {}
    p36 = agg["local_zsw_eta30"]["36"]
    p48 = agg["local_zsw_eta30"]["48"]
    n36 = agg["no_spin_zsw_null"]["36"]
    n48 = agg["no_spin_zsw_null"]["48"]

    # H082a_g1_single_rule_multi_size_crystallization
    c_crys_36 = p36["perfect_flat_surface_count"] >= 5
    c_crys_48 = p48["perfect_flat_surface_count"] >= 3
    c_bip_36 = p36["bipartite_count"] >= 10 and p36["zero_mag_count"] >= 10 and 3.98 <= p36["mean_deg"]["mean"] <= 4.02
    c_bip_48 = p48["bipartite_count"] >= 10 and p48["zero_mag_count"] >= 10 and 3.98 <= p48["mean_deg"]["mean"] <= 4.02
    c_flat_36 = (
        p36["rms_kappa"]["mean"] <= 0.060
        and p36["frac_flat_edges"]["mean"] >= 0.90
        and p36["frac_edges_in_2sq"]["mean"] >= 0.88
        and p36["frac_edges_in_gt2_sq"]["mean"] <= 0.06
    )
    c_flat_48 = (
        p48["rms_kappa"]["mean"] <= 0.080
        and p48["frac_flat_edges"]["mean"] >= 0.86
        and p48["frac_edges_in_2sq"]["mean"] >= 0.84
        and p48["frac_edges_in_gt2_sq"]["mean"] <= 0.08
    )
    c_null = (
        n36["bipartite_count"] == 0
        and n36["perfect_flat_surface_count"] == 0
        and n48["bipartite_count"] == 0
        and n48["perfect_flat_surface_count"] == 0
    )
    g1_ok = bool(c_crys_36 and c_crys_48 and c_bip_36 and c_bip_48 and c_flat_36 and c_flat_48 and c_null)
    gates["H082a_g1_single_rule_multi_size_crystallization"] = {
        "pass": g1_ok,
        "details": {
            "c_crys_36": bool(c_crys_36),
            "c_crys_48": bool(c_crys_48),
            "perf_36": p36["perfect_flat_surface_count"],
            "perf_48": p48["perfect_flat_surface_count"],
            "torus_36": p36["torus_count"],
            "klein_36": p36["klein_count"],
            "torus_48": p48["torus_count"],
            "klein_48": p48["klein_count"],
            "c_bip_36": bool(c_bip_36),
            "c_bip_48": bool(c_bip_48),
            "c_flat_36": bool(c_flat_36),
            "c_flat_48": bool(c_flat_48),
            "c_null": bool(c_null),
            "rms_36": p36["rms_kappa"]["mean"],
            "rms_48": p48["rms_kappa"]["mean"],
            "flatE_36": p36["frac_flat_edges"]["mean"],
            "flatE_48": p48["frac_flat_edges"]["mean"],
            "f2sq_36": p36["frac_edges_in_2sq"]["mean"],
            "f2sq_48": p48["frac_edges_in_2sq"]["mean"],
            "gt2sq_36": p36["frac_edges_in_gt2_sq"]["mean"],
            "gt2sq_48": p48["frac_edges_in_gt2_sq"]["mean"],
        },
    }

    # H082b_g2_non_pinched_2d_geometry_and_milp_cut
    c_3c_36 = p36["n_3connected"] == 12 and p36["all_bal_cut_certified_3c"] and p36["min_bal_cut_dual_lb_3c"] >= 8
    c_3c_48 = p48["n_3connected"] == 12 and p48["all_bal_cut_certified_3c"] and p48["min_bal_cut_dual_lb_3c"] >= 8
    r36 = p36["dist_ratio_bip_3c"]
    r48 = p48["dist_ratio_bip_3c"]
    c_ext_36 = r36["mean"] is not None and r36["mean"] >= 1.06
    c_ext_48 = r48["mean"] is not None and r48["mean"] >= 1.12
    c_grow = p48["mean_dist"]["ci_lo"] > p36["mean_dist"]["ci_hi"]
    c_anti = p48["d_s_loc_15"]["mean"] >= 1.72 and p48["reeb_1width"]["mean"] >= 5.50
    g2_ok = bool(c_3c_36 and c_3c_48 and c_ext_36 and c_ext_48 and c_grow and c_anti)
    gates["H082b_g2_non_pinched_2d_geometry_and_milp_cut"] = {
        "pass": g2_ok,
        "details": {
            "c_3c_36": bool(c_3c_36),
            "c_3c_48": bool(c_3c_48),
            "cert_36": bool(p36["all_bal_cut_certified_3c"]),
            "cert_48": bool(p48["all_bal_cut_certified_3c"]),
            "min_bal_36": p36["min_bal_cut_3c"],
            "min_bal_dual_lb_36": p36["min_bal_cut_dual_lb_3c"],
            "min_bal_48": p48["min_bal_cut_3c"],
            "min_bal_dual_lb_48": p48["min_bal_cut_dual_lb_3c"],
            "c_ext_36": bool(c_ext_36),
            "c_ext_48": bool(c_ext_48),
            "r3b_36": r36["mean"],
            "r3b_48": r48["mean"],
            "r3b_denom_36": p36["n_3connected_bipartite"],
            "r3b_denom_48": p48["n_3connected_bipartite"],
            "c_grow": bool(c_grow),
            "c_anti": bool(c_anti),
            "ds15_48": p48["d_s_loc_15"]["mean"],
            "rw_48": p48["reeb_1width"]["mean"],
        },
    }

    # H082c_astra_spin_blind_advantage
    sb_det: dict[str, object] = {}
    sb_ok = True
    for n in N_LIST:
        sub_p = df[(df["arm"] == "local_zsw_eta30") & (df["n"] == n)].sort_values("seed")
        sub_0 = df[(df["arm"] == "no_spin_zsw_null") & (df["n"] == n)].sort_values("seed")
        vp = sub_p["spin_blind_flat_surface"].to_numpy(dtype=np.int32)
        v0 = sub_0["spin_blind_flat_surface"].to_numpy(dtype=np.int32)
        diff = vp - v0
        n10 = int(np.sum(diff == 1))
        n01 = int(np.sum(diff == -1))
        mean_adv = float(np.mean(diff))
        p_sign = float(binomtest(n10, n10 + n01, 0.5, alternative="greater").pvalue) if (n10 + n01) > 0 else 1.0
        ok_n = bool(mean_adv > 0.0)
        sb_ok = bool(sb_ok and ok_n)
        sb_det[f"N{n}"] = {
            "pass": ok_n,
            "eta30_spin_blind": int(np.sum(vp)),
            "null_spin_blind": int(np.sum(v0)),
            "paired_mean_advantage": mean_adv,
            "n10": n10,
            "n01": n01,
            "sign_test_p_one_sided": p_sign,
        }
    gates["H082c_astra_spin_blind_advantage"] = {"pass": sb_ok, "details": sb_det}

    hypotheses = {
        "H082a": "OBSERVED" if g1_ok else "REFUTED",
        "H082b": "OBSERVED" if g2_ok else "REFUTED",
        "H082c": "OBSERVED" if sb_ok else "REFUTED",
    }

    sched_meta = build_three_move_schedule()
    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-044",
        "seed_stream": [44044, 89],
        "runtime_seconds": round(elapsed, 2),
        "config": {
            "q_spins": Q_SPINS,
            "n_list": list(N_LIST),
            "n_seeds": N_SEEDS,
            "schedule": [
                {
                    "stage": lbl,
                    "T": t_val,
                    "steps": n_st,
                    "p_add_del": p_ad,
                    "p_local_sw": p_loc,
                    "p_global_sw": round(1.0 - p_ad - p_loc, 6),
                }
                for lbl, t_val, n_st, p_ad, p_loc in sched_meta
            ],
            "total_steps": sum(n_st for _, _, n_st, _, _ in sched_meta),
            "spin_picks_per_step": SPIN_PICKS_PER_STEP,
            "wolff_every": WOLFF_EVERY,
            "boot_reps": BOOT_REPS,
        },
        "arms": agg,
        "gates": gates,
        "gates_passed": int(sum(1 for g in gates.values() if g["pass"])),
        "gates_total": int(len(gates)),
        "hypotheses": hypotheses,
    }
    with open(OUT_DIR / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"EXP-044 complete in {elapsed:.2f}s | Gates: {summary['gates_passed']}/{summary['gates_total']}")
    print("Hypotheses:", json.dumps(hypotheses))
    for arm_name, _, _, _, _, _ in ARMS:
        for n_str in ("36", "48"):
            c = agg[arm_name][n_str]
            r3b = c["dist_ratio_bip_3c"]["mean"]
            r3b_s = f"{r3b:.3f}" if r3b is not None else "  nan"
            print(
                f"  {arm_name:<18s} N={n_str} | bip={c['bipartite_count']:2d}/12 "
                f"perf={c['perfect_flat_surface_count']:2d}/12 (T={c['torus_count']},K={c['klein_count']}) "
                f"sb={c['spin_blind_flat_surface_count']:2d}/12 "
                f"rms={c['rms_kappa']['mean']:.3f} flat={c['frac_flat_edges']['mean']:.2f} "
                f"2sq={c['frac_edges_in_2sq']['mean']:.2f} gt2={c['frac_edges_in_gt2_sq']['mean']:.2f} "
                f"r3b={r3b_s} bal={c['min_bal_cut_3c']:2d} (lb={c['min_bal_cut_dual_lb_3c']:2d}) "
                f"ds15={c['d_s_loc_15']['mean']:.2f} rw={c['reeb_1width']['mean']:.2f}"
            )


if __name__ == "__main__":
    main()
