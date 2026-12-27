"""EXP-036: Single-Rule Coordinate-Free Crystallization of Closed Flat 2D Manifolds (T^2 / K^2)
From Coupled AF Spins, Exact LP Ollivier-Ricci Flatness, and Purely 2-Hop Local Congestion.

Single coordinate-free, zero-square-counting Hamiltonian on connected simple graphs
(ZERO hard degree-4, ZERO hard bipartition, ZERO explicit square counting, ZERO coordinates):

    H(S, G) = -J sum_{i<j} A_ij S_i S_j
              + gamma sum_{e in E} kappa_OR(e)^2
              + lam sum_i (d_i - 4)^2
              + eta sum_{u < v} max(0, (A^2)_uv - 2)^2,   S in {-1, +1}^N (q = 1).

By Theorem 1 (mathematics/proofs/cn2_ricci_flat_surface_theorem.md), whenever 2*lam > |J|,
H(S, G) >= -2|J|N with equality IF AND ONLY IF the 4-cycle complex K(G) is a closed,
connected, flat Euclidean 2-manifold (flat torus T^2 or flat Klein bottle K^2).

Pre-registered in experiments/EXP-036/SPECIFICATION.md (commit 820d52f).
Fresh disjoint seed stream: np.random.SeedSequence([36036, 71]).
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

from emergence.compute import full_speed
from emergence.layout3d import packed, positions

OUT_DIR = ROOT / "results" / "EXP-036"

Q_SPINS = 1
N_LIST = (36, 48)
N_SEEDS = 8
SA_STAGES = 20
SA_STEPS_PER_STAGE = 8000
SA_T_START = 7.50
SA_T_END = 0.06
PT_TEMPS = np.array([0.08, 0.22, 0.45, 0.72, 1.02, 1.38, 1.82, 2.35, 3.00, 3.85, 4.95, 6.50], dtype=np.float64)
PT_ROUNDS = 640
PT_STEPS_PER_ROUND = 25
SPIN_PICKS_PER_STEP = 4
WOLFF_EVERY = 10
BOOT_REPS = 2000

# (arm_name, mode, J, gamma, lam, eta)
ARMS: list[tuple[str, str, float, float, float, float]] = [
    ("cn2_af_ricci_sa_wolff", "sa_wolff", -3.00, 16.0, 7.5, 4.0),
    ("no_cn2_af_ricci_sa_wolff", "sa_wolff", -3.00, 16.0, 7.5, 0.0),
    ("cn2_pure_ricci_sa", "sa_pure", 0.00, 16.0, 7.5, 4.0),
    ("cn2_af_ricci_pt_wolff", "pt_wolff", -3.00, 16.0, 7.5, 4.0),
]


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
    """Compute exact A2, deg, kmat, sum_k2, and integer sum_cong = sum_{i<j} max(0, A2[i,j]-2)^2."""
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
    """Incrementally update A, A2, deg and return exact integer delta_sum_cong."""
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
def _compute_total_energy_numba(
    S: np.ndarray,
    A: np.ndarray,
    deg: np.ndarray,
    sum_k2: float,
    sum_cong: int,
    J: float,
    gamma: float,
    lam: float,
    eta: float,
) -> float:
    n = A.shape[0]
    e_spin = 0.0
    if J != 0.0:
        acc = 0
        for i in range(n):
            si = S[0, i]
            for j in range(i + 1, n):
                if A[i, j] != 0:
                    acc += si * S[0, j]
        e_spin = -J * float(acc)
    e_deg = 0.0
    for i in range(n):
        d = deg[i] - 4
        e_deg += float(d * d)
    return e_spin + gamma * sum_k2 + lam * e_deg + eta * float(sum_cong)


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
    seed_u64: np.uint64,
) -> tuple[float, int, int, int, np.uint64]:
    """Run n_steps of exact detailed-balance coupled spin heat-bath + AF Wolff + connected MH."""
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

    acc_count = 0
    prop_count = 0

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
        if u_move < 0.5:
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


def classify_flat_surface_orientable(A: np.ndarray) -> bool | None:
    """Given a perfect flat 2D quadrangulation (every edge in exactly 2 distinct 4-cycles),
    return True iff orientable (flat 2-torus T^2) and False iff non-orientable (flat Klein bottle K^2)."""
    n = A.shape[0]
    adj = [set(np.where(A[i] != 0)[0].tolist()) for i in range(n)]
    faces_set: dict[tuple[int, ...], tuple[int, int, int, int]] = {}
    for a in range(n):
        for b in adj[a]:
            if b <= a:
                continue
            for c in adj[b]:
                if c <= a or c == a:
                    continue
                for d in adj[c]:
                    if d <= a or d == b or d not in adj[a]:
                        continue
                    # Canonical undirected 4-cycle key (min vertex first, smaller neighbor second)
                    cyc = (a, b, c, d) if b < d else (a, d, c, b)
                    faces_set[cyc] = cyc
    faces = list(faces_set.values())
    if len(faces) == 0:
        return None

    # Map each undirected edge -> list of (face_idx, dir_sign) where dir_sign=+1 if (u->v) with u<v
    edge_inc: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for fi, cyc in enumerate(faces):
        for k in range(4):
            u, v = cyc[k], cyc[(k + 1) % 4]
            if u < v:
                edge_inc.setdefault((u, v), []).append((fi, +1))
            else:
                edge_inc.setdefault((v, u), []).append((fi, -1))

    if any(len(lst) != 2 for lst in edge_inc.values()):
        return None

    # Consistent orientation requires the two incident faces to traverse shared edge in OPPOSITE directions
    f_adj: list[list[tuple[int, int]]] = [[] for _ in range(len(faces))]
    for lst in edge_inc.values():
        (f1, s1), (f2, s2) = lst
        rel = -1 if s1 == s2 else +1  # orient[f2] must equal rel * orient[f1]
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
                    return False
    return True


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


def make_initial_connected_er(n: int, rng: np.random.Generator) -> np.ndarray:
    p = 4.0 / float(n - 1)
    for _ in range(1000):
        upper = np.triu(rng.random((n, n)) < p, k=1)
        A = (upper | upper.T).astype(np.int8)
        if nx.is_connected(nx.from_numpy_array(A)):
            return A
    G = nx.from_numpy_array(A)
    comps = [list(c) for c in nx.connected_components(G)]
    for k in range(len(comps) - 1):
        u = int(comps[k][int(rng.integers(0, len(comps[k])))])
        v = int(comps[k + 1][int(rng.integers(0, len(comps[k + 1])))])
        A[u, v] = A[v, u] = 1
    return A


def run_pt_ladder(
    n: int,
    J: float,
    gamma: float,
    lam: float,
    eta: float,
    temps: np.ndarray,
    n_rounds: int,
    steps_per_round: int,
    wolff_every: int,
    rng: np.random.Generator,
) -> tuple[list[np.ndarray], list[np.ndarray], float, float, float, float]:
    R = len(temps)
    betas = 1.0 / temps
    A_list = [make_initial_connected_er(n, rng) for _ in range(R)]
    S_list = [rng.choice(np.array([-1, 1], dtype=np.int8), size=(Q_SPINS, n)) for _ in range(R)]
    A2_list, deg_list, kmat_list, sk2_list, cong_list = [], [], [], [], []
    for r in range(R):
        A2, deg, kmat, sk2, sc = _compute_full_state(A_list[r])
        A2_list.append(A2)
        deg_list.append(deg)
        kmat_list.append(kmat)
        sk2_list.append(sk2)
        cong_list.append(sc)

    states = [np.uint64(int(rng.integers(1, 2**63 - 1))) for _ in range(R)]
    swap_props = np.zeros(R - 1, dtype=np.int64)
    swap_accs = np.zeros(R - 1, dtype=np.int64)
    walker_tag = [-1] * R
    walker_tag[0] = 0
    walker_tag[R - 1] = 1
    half_trips = 0
    cold_props = 0
    cold_accs = 0

    for rd in range(1, n_rounds + 1):
        for r in range(R):
            sk2_new, sc_new, pr, ac, st_new = _run_stage_numba(
                S_list[r],
                A_list[r],
                A2_list[r],
                deg_list[r],
                kmat_list[r],
                sk2_list[r],
                cong_list[r],
                J,
                gamma,
                lam,
                eta,
                float(temps[r]),
                steps_per_round,
                SPIN_PICKS_PER_STEP,
                wolff_every,
                np.uint64(states[r]),
            )
            sk2_list[r] = sk2_new
            cong_list[r] = sc_new
            states[r] = np.uint64(st_new)
            if r == 0:
                cold_props += pr
                cold_accs += ac

        start_r = 0 if (rd % 2 == 1) else 1
        for r in range(start_r, R - 1, 2):
            H_r = _compute_total_energy_numba(S_list[r], A_list[r], deg_list[r], sk2_list[r], cong_list[r], J, gamma, lam, eta)
            H_p = _compute_total_energy_numba(
                S_list[r + 1], A_list[r + 1], deg_list[r + 1], sk2_list[r + 1], cong_list[r + 1], J, gamma, lam, eta
            )
            log_acc = (betas[r] - betas[r + 1]) * (H_r - H_p)
            swap_props[r] += 1
            if log_acc >= 0.0 or rng.random() < math.exp(log_acc):
                A_list[r], A_list[r + 1] = A_list[r + 1], A_list[r]
                S_list[r], S_list[r + 1] = S_list[r + 1], S_list[r]
                A2_list[r], A2_list[r + 1] = A2_list[r + 1], A2_list[r]
                deg_list[r], deg_list[r + 1] = deg_list[r + 1], deg_list[r]
                kmat_list[r], kmat_list[r + 1] = kmat_list[r + 1], kmat_list[r]
                sk2_list[r], sk2_list[r + 1] = sk2_list[r + 1], sk2_list[r]
                cong_list[r], cong_list[r + 1] = cong_list[r + 1], cong_list[r]
                walker_tag[r], walker_tag[r + 1] = walker_tag[r + 1], walker_tag[r]
                swap_accs[r] += 1

        if walker_tag[0] == 1:
            half_trips += 1
            walker_tag[0] = 0
        elif walker_tag[0] == -1:
            walker_tag[0] = 0
        if walker_tag[R - 1] == 0:
            half_trips += 1
            walker_tag[R - 1] = 1
        elif walker_tag[R - 1] == -1:
            walker_tag[R - 1] = 1

    A2_ex, deg_ex, kmat_ex, sk2_ex, sc_ex = _compute_full_state(A_list[0])
    assert np.array_equal(A2_list[0], A2_ex) and np.array_equal(deg_list[0], deg_ex)
    assert cong_list[0] == sc_ex, f"PT cong drift {cong_list[0]} vs {sc_ex}"
    if gamma != 0.0:
        assert abs(sk2_list[0] - sk2_ex) < 1e-10 and np.max(np.abs(kmat_list[0] - kmat_ex)) < 1e-12
    assert _is_connected_numba(A_list[0])

    rates = [float(swap_accs[i]) / float(swap_props[i]) if swap_props[i] > 0 else 0.0 for i in range(R - 1)]
    mean_sw = float(np.mean(rates)) if rates else 0.0
    min_sw = float(np.min(rates)) if rates else 0.0
    cold_acc = cold_accs / float(cold_props) if cold_props > 0 else 0.0
    return A_list, S_list, mean_sw, min_sw, 0.5 * float(half_trips), cold_acc


def _run_single_job(
    job: tuple[int, str, str, float, float, float, float, int, np.random.SeedSequence]
) -> tuple[dict, str, np.ndarray, np.ndarray, tuple[str, dict] | None]:
    full_speed()
    n, arm_name, mode, J, gamma, lam, eta, seed_idx, child_ss = job
    rng = np.random.default_rng(child_ss)

    record_movie = (
        n == 48
        and seed_idx == 0
        and arm_name in ("no_cn2_af_ricci_sa_wolff", "cn2_pure_ricci_sa", "cn2_af_ricci_sa_wolff")
    )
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

    if mode == "pt_wolff":
        A_list, S_list, pt_swap_rate, min_adj_swap_rate, pt_round_trips, acc_rate = run_pt_ladder(
            n, J, gamma, lam, eta, PT_TEMPS, PT_ROUNDS, PT_STEPS_PER_ROUND, WOLFF_EVERY, rng
        )
        A = A_list[0]
        S = S_list[0]
    else:
        A = make_initial_connected_er(n, rng)
        S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(Q_SPINS, n))
        A2, deg, kmat, sum_k2, sum_cong = _compute_full_state(A)
        if record_movie:
            _snap("init", 0, SA_T_START, A, S)
        temps = np.geomspace(SA_T_START, SA_T_END, SA_STAGES)
        st_u64 = np.uint64(int(rng.integers(1, 2**63 - 1)))
        w_ev = WOLFF_EVERY if mode == "sa_wolff" else 0
        tot_pr, tot_ac = 0, 0
        snap_st = {1, 4, 7, 10, 13, 15, 17, 19}
        for si, T in enumerate(temps):
            sum_k2, sum_cong, pr, ac, st_u64 = _run_stage_numba(
                S, A, A2, deg, kmat, sum_k2, sum_cong, J, gamma, lam, eta, float(T), SA_STEPS_PER_STAGE, SPIN_PICKS_PER_STEP, w_ev, np.uint64(st_u64)
            )
            tot_pr += pr
            tot_ac += ac
            if record_movie and si in snap_st:
                _snap(f"s{si + 1}", (si + 1) * SA_STEPS_PER_STAGE, float(T), A, S)
        A2_ex, deg_ex, kmat_ex, sk2_ex, sc_ex = _compute_full_state(A)
        assert np.array_equal(A2, A2_ex) and np.array_equal(deg, deg_ex)
        assert sum_cong == sc_ex, f"SA cong drift {sum_cong} vs {sc_ex}"
        if gamma != 0.0:
            assert abs(sum_k2 - sk2_ex) < 1e-10 and np.max(np.abs(kmat - kmat_ex)) < 1e-12
        assert _is_connected_numba(A)
        pt_swap_rate = float("nan")
        min_adj_swap_rate = float("nan")
        pt_round_trips = float("nan")
        acc_rate = tot_ac / float(tot_pr) if tot_pr > 0 else 0.0

    # Measure all pre-registered observables using exact full state
    A2_ex, deg_ex, kmat_ex, sum_k2_ex, sum_cong_ex = _compute_full_state(A)
    G = nx.from_numpy_array(A)
    m = G.number_of_edges()
    iu, iv = np.triu_indices(n, k=1)
    mask = A[iu, iv] != 0
    eu, ev = iu[mask], iv[mask]
    kappas = np.array([kmat_ex[u, v] for u, v in zip(eu, ev)], dtype=np.float64)
    mean_kappa = float(np.mean(kappas)) if m > 0 else 0.0
    rms_kappa = math.sqrt(float(np.mean(kappas ** 2))) if m > 0 else 0.0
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
    bal_cut, sweep_cut_min = compute_balanced_cuts(A)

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
    perfect_flat_surface = bool(
        is_bip and frac_deg4 == 1.0 and rms_kappa < 1e-9 and n_cn_gt2 == 0 and node_conn >= 3
    )
    surf_orient = classify_flat_surface_orientable(A) if perfect_flat_surface else None

    e_spin = -0.5 * J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
    e_deg = lam * float(np.sum((deg_ex - 4) ** 2))
    e_cong = eta * float(sum_cong_ex)
    final_H = e_spin + gamma * sum_k2_ex + e_deg + e_cong
    h_min_ref = -2.0 * abs(J) * float(n)

    row = {
        "arm": arm_name,
        "mode": mode,
        "n": int(n),
        "seed": int(seed_idx),
        "J": float(J),
        "gamma": float(gamma),
        "lam": float(lam),
        "eta": float(eta),
        "pt_swap_rate": pt_swap_rate,
        "min_adj_swap_rate": min_adj_swap_rate,
        "pt_round_trips": pt_round_trips,
        "abs_magnetization": abs_mag,
        "zero_mag": bool(abs_mag == 0),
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
        "bal_cut": int(bal_cut),
        "sweep_cut_min": int(sweep_cut_min),
        "mean_dist": mean_dist,
        "diam": diam,
        "reeb_1width": int(reeb_w),
        "reeb_1width_over_diam": reeb_over_d,
        "rewired_mean_dist": rew_dist,
        "dist_ratio_vs_rewired": dist_ratio,
        "dist_ratio_vs_bipartite_rewired": dist_ratio_bip,
        "perfect_flat_surface": perfect_flat_surface,
        "surface_orientable": "" if surf_orient is None else ("torus" if surf_orient else "klein"),
        "acc_rate": acc_rate,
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

    master_ss = np.random.SeedSequence([36036, 71])
    total_runs = len(N_LIST) * len(ARMS) * N_SEEDS
    child_streams = master_ss.spawn(total_runs + 2)
    boot_rng = np.random.default_rng(child_streams[-1])

    jobs = []
    s_idx = 0
    for n in N_LIST:
        for arm_name, mode, J, gamma, lam, eta in ARMS:
            for seed_idx in range(N_SEEDS):
                jobs.append((n, arm_name, mode, J, gamma, lam, eta, seed_idx, child_streams[s_idx]))
                s_idx += 1

    n_workers = min(8, os.cpu_count() or 4)
    print(f"Running {len(jobs)} EXP-036 jobs across {n_workers} worker processes...", flush=True)

    rows: list[dict] = []
    saved_arrays: dict[str, np.ndarray] = {}
    movie_data: dict[str, dict] = {
        "meta": {
            "experiment": "EXP-036",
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
    with open(OUT_DIR / "cn2_ricci_movie_data.json", "w", encoding="utf-8") as f:
        json.dump(movie_data, f, separators=(",", ":"))

    agg: dict[str, dict[str, dict]] = {}
    ci_cols = [
        "pt_swap_rate",
        "min_adj_swap_rate",
        "pt_round_trips",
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
            cell: dict[str, object] = {
                "n_runs": int(len(sub)),
                "zero_mag_count": int(sub["zero_mag"].sum()),
                "bipartite_count": int(sub["odd_cycle_free"].sum()),
                "n_3connected": int(sub["is_3connected"].sum()),
                "n_3connected_bipartite": int(len(sub_3c_bip)),
                "min_bal_cut_3c": int(sub_3c["bal_cut"].min()) if len(sub_3c) > 0 else 0,
                "perfect_flat_surface_count": int(sub["perfect_flat_surface"].sum()),
                "torus_count": int((sub["surface_orientable"] == "torus").sum()),
                "klein_count": int((sub["surface_orientable"] == "klein").sum()),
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

    # Evaluate pre-registered gates verbatim from SPECIFICATION.md (820d52f)
    gates: dict[str, dict] = {}

    # H078a_g1_cn2_eliminates_k23_and_deepens_flatness
    g1_ok = True
    g1_det = {}
    for n_str in ("36", "48"):
        pri = agg["cn2_af_ricci_sa_wolff"][n_str]
        noc = agg["no_cn2_af_ricci_sa_wolff"][n_str]
        pur = agg["cn2_pure_ricci_sa"][n_str]
        c_bip = (
            pri["bipartite_count"] >= 6
            and pri["zero_mag_count"] >= 7
            and 3.95 <= pri["mean_deg"]["mean"] <= 4.05
        )
        c_k23 = (
            pri["frac_edges_in_gt2_sq"]["mean"] <= 0.02
            and pri["frac_edges_in_gt2_sq"]["ci_hi"] < noc["frac_edges_in_gt2_sq"]["ci_lo"]
        )
        c_flat = (
            pri["rms_kappa"]["mean"] <= 0.075
            and pri["frac_flat_edges"]["mean"] >= 0.85
            and pri["frac_edges_in_2sq"]["mean"] >= 0.85
            and pri["rms_kappa"]["ci_hi"] < pur["rms_kappa"]["ci_lo"]
        )
        ok_n = bool(c_bip and c_k23 and c_flat)
        g1_ok = g1_ok and ok_n
        g1_det[f"N{n_str}"] = {
            "pass": ok_n,
            "bip_ok": bool(c_bip),
            "k23_ok": bool(c_k23),
            "flat_ok": bool(c_flat),
            "bip": pri["bipartite_count"],
            "zmag": pri["zero_mag_count"],
            "gt2sq": pri["frac_edges_in_gt2_sq"]["mean"],
            "noc_gt2sq": noc["frac_edges_in_gt2_sq"]["mean"],
            "rms": pri["rms_kappa"]["mean"],
            "pur_rms": pur["rms_kappa"]["mean"],
            "flatE": pri["frac_flat_edges"]["mean"],
            "f2sq": pri["frac_edges_in_2sq"]["mean"],
        }
    gates["H078a_g1_cn2_eliminates_k23_and_deepens_flatness"] = {"pass": g1_ok, "details": g1_det}

    # H078b_g2_perfect_flat_2d_crystallization
    g2_ok = True
    g2_det = {}
    p36 = agg["cn2_af_ricci_sa_wolff"]["36"]
    p48 = agg["cn2_af_ricci_sa_wolff"]["48"]
    n36 = agg["no_cn2_af_ricci_sa_wolff"]["36"]
    n48 = agg["no_cn2_af_ricci_sa_wolff"]["48"]
    u36 = agg["cn2_pure_ricci_sa"]["36"]
    u48 = agg["cn2_pure_ricci_sa"]["48"]

    c_crys_36 = (
        p36["perfect_flat_surface_count"] >= 3
        and p36["perfect_flat_surface_count"] > n36["perfect_flat_surface_count"]
        and p36["perfect_flat_surface_count"] > u36["perfect_flat_surface_count"]
    )
    c_crys_48 = (
        p48["perfect_flat_surface_count"] >= 1
        and p48["perfect_flat_surface_count"] > n48["perfect_flat_surface_count"]
        and p48["perfect_flat_surface_count"] > u48["perfect_flat_surface_count"]
    )
    c_3c_36 = p36["n_3connected"] >= 7 and p36["min_bal_cut_3c"] >= 10
    c_3c_48 = p48["n_3connected"] >= 7 and p48["min_bal_cut_3c"] >= 10
    r36 = p36["dist_ratio_bip_3c"]
    r48 = p48["dist_ratio_bip_3c"]
    c_ext_36 = r36["mean"] is not None and r36["mean"] >= 1.10 and r36["ci_lo"] > 1.07
    c_ext_48 = r48["mean"] is not None and r48["mean"] >= 1.16 and r48["ci_lo"] > 1.12
    c_grow = p48["mean_dist"]["ci_lo"] > p36["mean_dist"]["ci_hi"]
    c_anti = (
        p48["d_s_loc_15"]["mean"] >= 1.65
        and p48["p6_over_inv_n"]["mean"] >= 2.0
        and p48["reeb_1width"]["mean"] >= 5.5
    )
    g2_ok = bool(c_crys_36 and c_crys_48 and c_3c_36 and c_3c_48 and c_ext_36 and c_ext_48 and c_grow and c_anti)
    g2_det = {
        "c_crys_36": bool(c_crys_36),
        "c_crys_48": bool(c_crys_48),
        "perf_36": p36["perfect_flat_surface_count"],
        "perf_48": p48["perfect_flat_surface_count"],
        "torus_36": p36["torus_count"],
        "klein_36": p36["klein_count"],
        "torus_48": p48["torus_count"],
        "klein_48": p48["klein_count"],
        "c_3c_36": bool(c_3c_36),
        "c_3c_48": bool(c_3c_48),
        "c_ext_36": bool(c_ext_36),
        "c_ext_48": bool(c_ext_48),
        "r3b_36": r36["mean"],
        "r3b_48": r48["mean"],
        "c_grow": bool(c_grow),
        "c_anti": bool(c_anti),
        "ds15_48": p48["d_s_loc_15"]["mean"],
        "rw_48": p48["reeb_1width"]["mean"],
    }
    gates["H078b_g2_perfect_flat_2d_crystallization"] = {"pass": g2_ok, "details": g2_det}

    hypotheses = {
        "H078a": "OBSERVED" if g1_ok else "REFUTED",
        "H078b": "OBSERVED" if g2_ok else "REFUTED",
    }

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-036",
        "seed_stream": [36036, 71],
        "runtime_seconds": round(elapsed, 2),
        "config": {
            "q_spins": Q_SPINS,
            "n_list": list(N_LIST),
            "n_seeds": N_SEEDS,
            "sa_stages": SA_STAGES,
            "sa_steps_per_stage": SA_STEPS_PER_STAGE,
            "pt_temps": PT_TEMPS.tolist(),
            "pt_rounds": PT_ROUNDS,
            "pt_steps_per_round": PT_STEPS_PER_ROUND,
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

    print(f"EXP-036 complete in {elapsed:.2f}s | Gates: {summary['gates_passed']}/{summary['gates_total']}")
    print("Hypotheses:", json.dumps(hypotheses))
    for arm_name, _, _, _, _, _ in ARMS:
        for n_str in ("36", "48"):
            c = agg[arm_name][n_str]
            r3b = c["dist_ratio_bip_3c"]["mean"]
            r3b_s = f"{r3b:.3f}" if r3b is not None else "  nan"
            rt = c["pt_round_trips"]["mean"]
            rt_s = f"{rt:.1f}" if rt is not None else "n/a"
            print(
                f"  {arm_name:24s} N={n_str} | bip={c['bipartite_count']}/8 perf={c['perfect_flat_surface_count']}/8 "
                f"(T={c['torus_count']},K={c['klein_count']}) rms={c['rms_kappa']['mean']:.3f} "
                f"flat={c['frac_flat_edges']['mean']:.2f} 2sq={c['frac_edges_in_2sq']['mean']:.2f} "
                f"gt2={c['frac_edges_in_gt2_sq']['mean']:.2f} r3b={r3b_s} bal={c['min_bal_cut_3c']:2d} "
                f"ds15={c['d_s_loc_15']['mean']:.2f} rw={c['reeb_1width']['mean']:.2f} rt={rt_s}"
            )


if __name__ == "__main__":
    main()
