"""EXP-062d: Positive-Curvature Stabilized Discrete Einstein-Hilbert Gravity &
1-Ball Curvature Back-Reaction Under Strictly Local O(N)-Canceling g-H-REMD.

Author: Aleksandr Safronov, in collaboration with AI.
Pre-registered in experiments/EXP-062d/SPECIFICATION.md (commit 9f07027).

Unified coordinate-free, strictly local Hamiltonian on (S, phi, G):
  H_EH+(S, phi, G) = -J sum_{e={u,v}} S_u S_v
                     + lam4 sum_v (d_v - 4)^2
                     + gamma sum_e kappa_OR^(1/2)(e)^2
                     + alpha_pos sum_e max(0, kappa_OR^(1/2)(e))
                     + eta sum_{{u,v} not in E} max(0, c(u,v) - 2)^2
                     - B sum_v phi_v [ (1 - t) R_v(G) + t * mean_{w in N(v)} R_w(G) ],
where R_v(G) := sum_{u in N_G(v)} kappa_OR^(1/2)(u, v).

Exact O(N)-canceling 14-replica coupling-ladder g-H-REMD at constant T0 = 0.32:
  Delta_swap(X_i <-> X_j) = beta0 * (B_i - B_j) * (Phi_Rbar(X_j) - Phi_Rbar(X_i)).

Fresh disjoint seed stream: np.random.SeedSequence([62064, 317]).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
os.environ["NUMBA_CACHE_DIR"] = str(Path(tempfile.gettempdir()) / "nb_exp062d")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit
from scipy.stats import binomtest, wilcoxon

OUT_DIR = ROOT / "results" / "EXP-062d"
SEED_STREAM = (62064, 317)

J_SPIN = -6.5
LAM4 = 11.0
GAMMA = 5.0
ALPHA_POS = 3.0
ETA = 2.0
B_PRIMARY = 16.0
T_MIX_PRIMARY = 2.0 / 3.0
B_CTRL_PT_DIMER = 8.0
B_CTRL_PT_WEIGHT = 16.0
T0 = 0.32
SPIN_PICKS = 4
MATTER_PICKS = 12

FRAC_14: tuple[float, ...] = (
    1.000, 0.935, 0.870, 0.805, 0.740, 0.670, 0.595,
    0.515, 0.430, 0.340, 0.250, 0.165, 0.080, 0.000,
)
P2_REMD = 0.004
P3_REMD = 0.012

PRE_SCHEDULE: list[tuple[str, float, int, float, float]] = [
    ("p1", 4.20, 4000, 0.25, 0.35),
    ("p2", 2.60, 10000, 0.25, 0.35),
    ("p3", 1.80, 14000, 0.22, 0.35),
    ("p4", 1.25, 16000, 0.16, 0.32),
    ("p5", 0.90, 16000, 0.08, 0.20),
    ("p6", 0.62, 14000, 0.04, 0.12),
    ("p7", 0.42, 10000, 0.02, 0.06),
]

REMD_BURN_ROUNDS = 1400
REMD_BURN_STEPS_PER_ROUND = 20
N_EQ_SAMPLES = 30
REMD_SAMPLE_ROUNDS_PER_SNAP = 10
REMD_SAMPLE_STEPS_PER_ROUND = 20

FROZEN_REMD_BURN_ROUNDS = 100
FROZEN_REMD_STEPS_PER_ROUND = 40
FROZEN_SAMPLE_ROUNDS_PER_SNAP = 4

TORUS_BASELINES: dict[int, dict[str, float]] = {
    36: {"d_unif": 108.0 / 35.0, "p1_unif": 4.0 / 35.0, "ple2_unif": 12.0 / 35.0},
    48: {"d_unif": 168.0 / 47.0, "p1_unif": 4.0 / 47.0, "ple2_unif": 12.0 / 47.0},
}


# ---------------------------------------------------------------------------
# Self-contained Numba primitives (exact non-edge congestion + exact lazy ORC)
# ---------------------------------------------------------------------------


@njit(cache=True)
def _rng_next(state: np.uint64) -> tuple[np.uint64, np.uint64]:
    x = state + np.uint64(0x9E3779B97F4A7C15)
    z = x
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return x, z


@njit(cache=True)
def _rng_u01(state: np.uint64) -> tuple[np.uint64, float]:
    state, z = _rng_next(state)
    return state, float(z >> np.uint64(11)) * (1.0 / 9007199254740992.0)


@njit(cache=True)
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


@njit(cache=True)
def _add_adj(adj: np.ndarray, deg: np.ndarray, u: int, v: int) -> None:
    adj[u, deg[u]] = v
    deg[u] += 1
    adj[v, deg[v]] = u
    deg[v] += 1


@njit(cache=True)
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


@njit(cache=True)
def _exact_orc_edge_int_mcf_fast(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray, u: int, v: int
) -> float:
    """Exact alpha=1/2 Ollivier-Ricci curvature via integer min-cost flow."""
    du = int(deg[u])
    dv = int(deg[v])
    scale = 2 * du * dv

    L_nodes = np.empty(du + 1, dtype=np.int32)
    L_sup = np.empty(du + 1, dtype=np.int64)
    R_nodes = np.empty(dv + 1, dtype=np.int32)
    R_dem = np.empty(dv + 1, dtype=np.int64)
    nl = 0
    nr = 0

    net_u = du * dv - du
    if net_u > 0:
        L_nodes[nl] = u
        L_sup[nl] = net_u
        nl += 1
    elif net_u < 0:
        R_nodes[nr] = u
        R_dem[nr] = -net_u
        nr += 1

    net_v = dv - du * dv
    if net_v > 0:
        L_nodes[nl] = v
        L_sup[nl] = net_v
        nl += 1
    elif net_v < 0:
        R_nodes[nr] = v
        R_dem[nr] = -net_v
        nr += 1

    for i in range(du):
        w = adj[u, i]
        if w == v:
            continue
        mu_v = du if A[v, w] != 0 else 0
        net = dv - mu_v
        if net > 0:
            L_nodes[nl] = w
            L_sup[nl] = net
            nl += 1
        elif net < 0:
            R_nodes[nr] = w
            R_dem[nr] = -net
            nr += 1

    for j in range(dv):
        w = adj[v, j]
        if w == u or A[u, w] != 0:
            continue
        R_nodes[nr] = w
        R_dem[nr] = du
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
    qcap = V * V + 16
    queue = np.empty(qcap, dtype=np.int32)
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
        tail = (tail + 1) % qcap
        in_q[SRC] = 1
        while head != tail:
            x = queue[head]
            head = (head + 1) % qcap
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
                            tail = (tail + 1) % qcap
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


@njit(cache=True)
def _exact_orc_edge_lazy_ultra(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray, u: int, v: int
) -> float:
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

    return _exact_orc_edge_int_mcf_fast(A, A2, adj, deg, u, v)


@njit(cache=True)
def _compute_full_state_stabilized(
    A: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, float, float, int, int]:
    """Exact from-scratch state with sum_k2, sum_kp = sum max(0, kappa), and non-edge congestion."""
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
            if A[i, j] == 0:
                ex = A2[i, j] - 2
                if ex > 0:
                    sum_cong += ex * ex
    kmat = np.zeros((n, n), dtype=np.float64)
    sum_k2 = 0.0
    sum_kp = 0.0
    m_edges = 0
    for i in range(n):
        for j in range(i + 1, n):
            if A[i, j] != 0:
                k = _exact_orc_edge_lazy_ultra(A, A2, adj, deg, i, j)
                kmat[i, j] = k
                kmat[j, i] = k
                sum_k2 += k * k
                if k > 0.0:
                    sum_kp += k
                m_edges += 1
    return A2, adj, deg, kmat, sum_k2, sum_kp, sum_cong, m_edges


@njit(cache=True)
def _eval_R_bar_vertex(adj: np.ndarray, deg: np.ndarray, kmat: np.ndarray, v: int, t_mix: float) -> float:
    dv = deg[v]
    Rv = 0.0
    for i in range(dv):
        Rv += kmat[v, adj[v, i]]
    if t_mix == 0.0 or dv == 0:
        return (1.0 - t_mix) * Rv
    nbr_sum = 0.0
    for i in range(dv):
        w = adj[v, i]
        dw = deg[w]
        Rw = 0.0
        for j in range(dw):
            Rw += kmat[w, adj[w, j]]
        nbr_sum += Rw
    return (1.0 - t_mix) * Rv + t_mix * (nbr_sum / float(dv))


@njit(cache=True)
def _eval_phi_Rbar_exact(
    phi: np.ndarray, adj: np.ndarray, deg: np.ndarray, kmat: np.ndarray, t_mix: float
) -> float:
    n = phi.shape[0]
    tot = 0.0
    for v in range(n):
        if phi[v] != 0:
            tot += float(phi[v]) * _eval_R_bar_vertex(adj, deg, kmat, v, t_mix)
    return tot


@njit(cache=True)
def _toggle_fast_nonedge(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray, u: int, v: int, delta: int
) -> int:
    d_cong = 0
    if delta == 1:
        ex_uv = A2[u, v] - 2
        if ex_uv > 0:
            d_cong -= ex_uv * ex_uv
        A[u, v] = 1
        A[v, u] = 1
        dv = deg[v]
        for idx in range(dv):
            w = adj[v, idx]
            old_val = A2[u, w]
            new_val = old_val + 1
            A2[u, w] = new_val
            A2[w, u] = new_val
            if A[u, w] == 0:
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
            if A[v, w] == 0:
                o_ex = old_val - 2 if old_val > 2 else 0
                n_ex = new_val - 2 if new_val > 2 else 0
                d_cong += n_ex * n_ex - o_ex * o_ex
        _add_adj(adj, deg, u, v)
    else:
        A[u, v] = 0
        A[v, u] = 0
        ex_uv = A2[u, v] - 2
        if ex_uv > 0:
            d_cong += ex_uv * ex_uv
        _rem_adj(adj, deg, u, v)
        dv = deg[v]
        for idx in range(dv):
            w = adj[v, idx]
            old_val = A2[u, w]
            new_val = old_val - 1
            A2[u, w] = new_val
            A2[w, u] = new_val
            if A[u, w] == 0:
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
            if A[v, w] == 0:
                o_ex = old_val - 2 if old_val > 2 else 0
                n_ex = new_val - 2 if new_val > 2 else 0
                d_cong += n_ex * n_ex - o_ex * o_ex
    return d_cong


@njit(cache=True)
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


@njit(cache=True)
def _run_stage_eh_stabilized_numba(
    S: np.ndarray,
    phi: np.ndarray,
    A: np.ndarray,
    A2: np.ndarray,
    adj: np.ndarray,
    deg: np.ndarray,
    kmat: np.ndarray,
    sum_k2: float,
    sum_kp: float,
    sum_phiRbar: float,
    sum_cong: int,
    J: float,
    lam4: float,
    gamma: float,
    alpha_pos: float,
    eta: float,
    B_coup: float,
    t_mix: float,
    T: float,
    n_steps: int,
    spin_picks: int,
    matter_picks: int,
    do_graph: int,
    p_2hop: float,
    p_3hop: float,
    seed_u64: np.uint64,
) -> tuple[float, float, float, int, int, int, int, np.uint64]:
    """Single strictly local joint (S, phi, G) stabilized Einstein-Hilbert kernel.
    Zero Tarjan/BFS, zero Wolff, zero global pair sampling, zero global edge counter,
    zero direct phi_u * phi_v interaction, exact symmetric Hastings ratio == 1.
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
    old_aff_k = np.empty(n * n, dtype=np.float64)
    rem_old_k = np.empty(2, dtype=np.float64)
    graph_prop = 0
    graph_acc = 0
    matter_acc = 0
    p_cut_3hop = p_2hop + p_3hop

    for _step in range(n_steps):
        # 1. Radius-1 single-spin heat-bath
        if J != 0.0 and spin_picks > 0:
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

        # 2. Radius-1 conserved 1-hop Kawasaki particle swap phi_u <-> phi_v
        if matter_picks > 0:
            for _mp in range(matter_picks):
                state, ru = _rng_next(state)
                u = int(np.int64(ru % np.uint64(n)))
                du = deg[u]
                if du < 1:
                    continue
                state, ridx = _rng_next(state)
                v = adj[u, int(np.int64(ridx % np.uint64(du)))]
                pu = phi[u]
                pv = phi[v]
                if pu == pv:
                    continue
                Ru = _eval_R_bar_vertex(adj, deg, kmat, u, t_mix)
                Rv = _eval_R_bar_vertex(adj, deg, kmat, v, t_mix)
                d_phiR = float(pv - pu) * (Ru - Rv)
                dH = -B_coup * d_phiR
                accept = dH <= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(-dH * inv_T)
                if accept:
                    phi[u] = pv
                    phi[v] = pu
                    sum_phiRbar += d_phiR
                    matter_acc += 1

        # 3. Strictly local radius<=3 graph move (L2 + L3 + LS)
        if do_graph == 0:
            continue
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
            graph_prop += 1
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
                d_spin = -J * float(dot)
                d_deg = lam4 * float(
                    (du0 - 3) * (du0 - 3) - (du0 - 4) * (du0 - 4)
                    + (dv0 - 3) * (dv0 - 3) - (dv0 - 4) * (dv0 - 4)
                )
                d_cong = _toggle_fast_nonedge(A, A2, adj, deg, u, v, 1)
                d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta_ultra(
                    A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 0
                )
                d_kp = 0.0
                for idx in range(n_aff):
                    ai = aff_u[idx]
                    bi = aff_v[idx]
                    ok = kmat[ai, bi]
                    nk = aff_k[idx]
                    old_aff_k[idx] = ok
                    if nk > 0.0:
                        d_kp += nk
                    if ok > 0.0:
                        d_kp -= ok
                    kmat[ai, bi] = nk
                    kmat[bi, ai] = nk
                new_phiRbar = _eval_phi_Rbar_exact(phi, adj, deg, kmat, t_mix)
                d_phiR = new_phiRbar - sum_phiRbar
                dH = d_spin + d_deg + gamma * d_k2 + alpha_pos * d_kp + eta * float(d_cong) - B_coup * d_phiR
                accept = dH <= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(-dH * inv_T)
                if accept:
                    sum_cong += d_cong
                    sum_k2 += d_k2
                    sum_kp += d_kp
                    sum_phiRbar = new_phiRbar
                    graph_acc += 1
                else:
                    for idx in range(n_aff):
                        ai = aff_u[idx]
                        bi = aff_v[idx]
                        ok = old_aff_k[idx]
                        kmat[ai, bi] = ok
                        kmat[bi, ai] = ok
                    _toggle_fast_nonedge(A, A2, adj, deg, u, v, -1)
            else:
                d_spin = J * float(dot)
                d_deg = lam4 * float(
                    (du0 - 5) * (du0 - 5) - (du0 - 4) * (du0 - 4)
                    + (dv0 - 5) * (dv0 - 5) - (dv0 - 4) * (dv0 - 4)
                )
                d_cong = _toggle_fast_nonedge(A, A2, adj, deg, u, v, -1)
                rem_u[0] = u
                rem_v[0] = v
                rem_old_k[0] = kmat[u, v]
                d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta_ultra(
                    A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 1
                )
                d_kp = -(rem_old_k[0] if rem_old_k[0] > 0.0 else 0.0)
                kmat[u, v] = 0.0
                kmat[v, u] = 0.0
                for idx in range(n_aff):
                    ai = aff_u[idx]
                    bi = aff_v[idx]
                    ok = kmat[ai, bi]
                    nk = aff_k[idx]
                    old_aff_k[idx] = ok
                    if nk > 0.0:
                        d_kp += nk
                    if ok > 0.0:
                        d_kp -= ok
                    kmat[ai, bi] = nk
                    kmat[bi, ai] = nk
                new_phiRbar = _eval_phi_Rbar_exact(phi, adj, deg, kmat, t_mix)
                d_phiR = new_phiRbar - sum_phiRbar
                dH = d_spin + d_deg + gamma * d_k2 + alpha_pos * d_kp + eta * float(d_cong) - B_coup * d_phiR
                accept = dH <= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(-dH * inv_T)
                if accept:
                    sum_cong += d_cong
                    sum_k2 += d_k2
                    sum_kp += d_kp
                    sum_phiRbar = new_phiRbar
                    graph_acc += 1
                else:
                    for idx in range(n_aff):
                        ai = aff_u[idx]
                        bi = aff_v[idx]
                        ok = old_aff_k[idx]
                        kmat[ai, bi] = ok
                        kmat[bi, ai] = ok
                    kmat[u, v] = rem_old_k[0]
                    kmat[v, u] = rem_old_k[0]
                    _toggle_fast_nonedge(A, A2, adj, deg, u, v, 1)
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
            u, v, x, y = a, c, d, b
            graph_prop += 1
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
                _toggle_fast_nonedge(A, A2, adj, deg, u, v, -1)
                + _toggle_fast_nonedge(A, A2, adj, deg, x, y, -1)
                + _toggle_fast_nonedge(A, A2, adj, deg, u, x, 1)
                + _toggle_fast_nonedge(A, A2, adj, deg, v, y, 1)
            )
            rem_u[0] = u
            rem_v[0] = v
            rem_u[1] = x
            rem_v[1] = y
            rem_old_k[0] = kmat[u, v]
            rem_old_k[1] = kmat[x, y]
            d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta_ultra(
                A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 2
            )
            d_kp = 0.0
            if rem_old_k[0] > 0.0:
                d_kp -= rem_old_k[0]
            if rem_old_k[1] > 0.0:
                d_kp -= rem_old_k[1]
            kmat[u, v] = 0.0
            kmat[v, u] = 0.0
            kmat[x, y] = 0.0
            kmat[y, x] = 0.0
            for idx in range(n_aff):
                ai = aff_u[idx]
                bi = aff_v[idx]
                ok = kmat[ai, bi]
                nk = aff_k[idx]
                old_aff_k[idx] = ok
                if nk > 0.0:
                    d_kp += nk
                if ok > 0.0:
                    d_kp -= ok
                kmat[ai, bi] = nk
                kmat[bi, ai] = nk
            new_phiRbar = _eval_phi_Rbar_exact(phi, adj, deg, kmat, t_mix)
            d_phiR = new_phiRbar - sum_phiRbar
            dH = d_spin + gamma * d_k2 + alpha_pos * d_kp + eta * float(d_cong) - B_coup * d_phiR
            accept = dH <= 0.0
            if not accept:
                state, u01 = _rng_u01(state)
                accept = u01 < math.exp(-dH * inv_T)
            if accept:
                sum_cong += d_cong
                sum_k2 += d_k2
                sum_kp += d_kp
                sum_phiRbar = new_phiRbar
                graph_acc += 1
            else:
                for idx in range(n_aff):
                    ai = aff_u[idx]
                    bi = aff_v[idx]
                    ok = old_aff_k[idx]
                    kmat[ai, bi] = ok
                    kmat[bi, ai] = ok
                kmat[u, v] = rem_old_k[0]
                kmat[v, u] = rem_old_k[0]
                kmat[x, y] = rem_old_k[1]
                kmat[y, x] = rem_old_k[1]
                _toggle_fast_nonedge(A, A2, adj, deg, v, y, -1)
                _toggle_fast_nonedge(A, A2, adj, deg, u, x, -1)
                _toggle_fast_nonedge(A, A2, adj, deg, x, y, 1)
                _toggle_fast_nonedge(A, A2, adj, deg, u, v, 1)
    return sum_k2, sum_kp, sum_phiRbar, sum_cong, graph_prop, graph_acc, matter_acc, state


# ---------------------------------------------------------------------------
# Exact from-scratch helpers, diagnostics, & g-H-REMD round driver
# ---------------------------------------------------------------------------


def total_eh_stabilized_energy(
    A: np.ndarray,
    S: np.ndarray,
    phi: np.ndarray,
    J: float,
    lam4: float,
    gamma: float,
    alpha_pos: float,
    eta: float,
    B_coup: float,
    t_mix: float,
) -> tuple[float, float, float, float, int, np.ndarray, np.ndarray]:
    """Exact from-scratch evaluation of H_EH+(S, phi, G)."""
    _, adj, deg, kmat, sk2, skp, sc, _ = _compute_full_state_stabilized(A)
    degs = deg.astype(np.float64)
    e_spin = (
        -0.5 * J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
        if J != 0.0
        else 0.0
    )
    e_deg = lam4 * float(np.sum((degs - 4.0) ** 2))
    R_vec = np.sum(kmat, axis=1)
    Rbar_vec = np.array(
        [_eval_R_bar_vertex(adj, deg, kmat, v, t_mix) for v in range(len(A))], dtype=np.float64
    )
    sum_phiRbar = float(np.dot(phi.astype(np.float64), Rbar_vec))
    H = e_spin + e_deg + gamma * float(sk2) + alpha_pos * float(skp) + eta * float(sc) - B_coup * sum_phiRbar
    return float(H), float(sk2), float(skp), float(sum_phiRbar), int(sc), R_vec, Rbar_vec


def replica_H(
    A: np.ndarray,
    S: np.ndarray,
    deg: np.ndarray,
    sk2: float,
    skp: float,
    sum_phiRbar: float,
    sc: int,
    J: float,
    lam4: float,
    gamma: float,
    alpha_pos: float,
    eta: float,
    B_coup: float,
) -> float:
    e_spin = (
        -0.5 * J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
        if J != 0.0
        else 0.0
    )
    e_deg = lam4 * float(np.sum((deg.astype(np.float64) - 4.0) ** 2))
    return float(
        e_spin + e_deg + gamma * float(sk2) + alpha_pos * float(skp) + eta * float(sc) - B_coup * float(sum_phiRbar)
    )


def compute_d_s_loc_15(A: np.ndarray) -> float:
    deg = A.sum(axis=1).astype(np.float64)
    inv_sqrt = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1.0)), 0.0)
    S = (A.astype(np.float64) * inv_sqrt[:, None]) * inv_sqrt[None, :]
    evals = np.linalg.eigvalsh(S)
    lazy = 0.5 * (1.0 + evals)
    pt = float(np.mean(lazy ** 15))
    pt1 = float(np.mean(lazy ** 16))
    return float(-2.0 * (math.log(pt1) - math.log(pt)) / (math.log(16.0) - math.log(15.0)))


def compute_reeb_1width(G: nx.Graph) -> int:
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


def make_paired_initial_state(n: int, seed_idx: int, n_part: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    tag = 100 if n_part == 2 else 200
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], tag, n, seed_idx])
    rng = np.random.default_rng(ss)
    p = 4.5 / (n - 1)
    while True:
        R = rng.random((n, n))
        A = np.triu((R < p).astype(np.int8), k=1)
        A = (A + A.T).astype(np.int8)
        if nx.is_connected(nx.from_numpy_array(A)):
            break
    S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n)).astype(np.int8)
    phi = np.zeros(n, dtype=np.int8)
    idx = rng.choice(n, size=n_part, replace=False)
    phi[idx] = 1
    return A, S, phi


def make_canonical_torus(n: int) -> np.ndarray:
    if n == 36:
        rows, cols = 6, 6
    elif n == 48:
        rows, cols = 6, 8
    else:
        raise ValueError(f"Unsupported torus size N={n}")
    A = np.zeros((n, n), dtype=np.int8)
    for r in range(rows):
        for c in range(cols):
            u = r * cols + c
            for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                v = ((r + dr) % rows) * cols + ((c + dc) % cols)
                A[u, v] = 1
    return A


def derive_slot_seed_u64(arm_id: int, n: int, seed_idx: int, slot: int) -> np.uint64:
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 9000 + arm_id, n, seed_idx, slot])
    return np.uint64(int(ss.generate_state(1, dtype=np.uint64)[0]))


def derive_swap_rng(arm_id: int, n: int, seed_idx: int) -> np.random.Generator:
    ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 9000 + arm_id, n, seed_idx, 99])
    return np.random.default_rng(ss)


def make_B_ladder(B0: float) -> tuple[float, ...]:
    if B0 > 0.0:
        return tuple(float(B0 * f) for f in FRAC_14)
    return tuple(0.0 for _ in FRAC_14)


def run_ghremd_round(
    reps: list[dict],
    round_idx: int,
    steps_per_round: int,
    B_ladder: tuple[float, ...],
    t_mix: float,
    T0_val: float,
    p2: float,
    p3: float,
    J: float,
    lam4: float,
    gamma: float,
    alpha_pos: float,
    eta: float,
    spin_picks: int,
    matter_picks: int,
    do_graph: int,
    rng_sw: np.random.Generator,
    w_last_end: list[int] | None = None,
) -> tuple[int, int, int, int, int]:
    K = len(B_ladder)
    beta0 = 1.0 / T0_val
    g_acc0 = 0
    m_acc_tot = 0
    for r in range(K):
        rep = reps[r]
        sk2_r, skp_r, pr_r, sc_r, _, ga, ma, rs_r = _run_stage_eh_stabilized_numba(
            rep["S"], rep["phi"], rep["A"], rep["A2"], rep["adj"], rep["deg"], rep["kmat"],
            rep["sk2"], rep["skp"], rep["sum_phiRbar"], rep["sc"],
            J, lam4, gamma, alpha_pos, eta, B_ladder[r], t_mix, T0_val, steps_per_round,
            spin_picks, matter_picks, do_graph, p2, p3, np.uint64(rep["rs"]),
        )
        rep["sk2"] = float(sk2_r)
        rep["skp"] = float(skp_r)
        rep["sum_phiRbar"] = float(pr_r)
        rep["sc"] = int(sc_r)
        rep["rs"] = np.uint64(rs_r)
        m_acc_tot += int(ma)
        if r == 0:
            g_acc0 += int(ga)

    start = 0 if (round_idx % 2 == 0) else 1
    sw_prop = 0
    sw_acc = 0
    for i in range(start, K - 1, 2):
        j = i + 1
        sw_prop += 1
        ri, rj = reps[i], reps[j]
        arg = beta0 * (B_ladder[i] - B_ladder[j]) * (rj["sum_phiRbar"] - ri["sum_phiRbar"])
        if arg >= 0.0 or rng_sw.random() < math.exp(arg):
            rs_i, rs_j = ri["rs"], rj["rs"]
            reps[i], reps[j] = rj, ri
            reps[i]["rs"], reps[j]["rs"] = rs_i, rs_j
            sw_acc += 1

    half_trips = 0
    if w_last_end is not None:
        w0 = reps[0]["wid"]
        if w_last_end[w0] == -1:
            half_trips += 1
            w_last_end[w0] = 1
        elif w_last_end[w0] == 0:
            w_last_end[w0] = 1
        wk = reps[K - 1]["wid"]
        if w_last_end[wk] == 1:
            half_trips += 1
            w_last_end[wk] = -1
        elif w_last_end[wk] == 0:
            w_last_end[wk] = -1
    return g_acc0, m_acc_tot, sw_prop, sw_acc, half_trips


def _snapshot_metrics(
    A: np.ndarray, S: np.ndarray, phi: np.ndarray, kmat: np.ndarray, t_mix: float
) -> dict:
    n = len(A)
    G = nx.from_numpy_array(A)
    degs = np.sum(A, axis=1)
    frac_d4 = float(np.mean(degs == 4))
    occ = np.where(phi == 1)[0]
    deg_matter = float(np.mean(degs[occ]))
    R_vec = np.sum(kmat, axis=1)
    adj, deg = _build_adj(A)
    Rbar_vec = np.array([_eval_R_bar_vertex(adj, deg, kmat, v, t_mix) for v in range(n)], dtype=np.float64)
    R_matter = float(np.mean(R_vec[occ]))
    Rbar_matter = float(np.mean(Rbar_vec[occ]))

    dists = {int(ov): nx.single_source_shortest_path_length(G, int(ov)) for ov in occ}
    dmin = [min(dists[int(ov)].get(v, 99) for ov in occ) for v in range(n)]

    eu, ev = np.where(np.triu(A, 1) > 0)
    m_edges = len(eu)
    bulk_ks = [float(kmat[u, v]) for u, v in zip(eu, ev) if dmin[int(u)] >= 2 and dmin[int(v)] >= 2]
    bulk_rms = float(math.sqrt(np.mean([k * k for k in bulk_ks]))) if bulk_ks else 0.0
    bulk_verts = [float(R_vec[v]) for v in range(n) if dmin[v] >= 2]
    R_bulk = float(np.mean(bulk_verts)) if bulk_verts else 0.0

    tri_count = int(sum(nx.triangles(G).values()) // 3)
    tri_ratio = float(tri_count) / float(max(1, m_edges))
    sum_kp = float(sum(max(0.0, float(kmat[u, v])) for u, v in zip(eu, ev)))

    r0 = float(np.mean([R_vec[v] for v in range(n) if dmin[v] == 0]))
    r1_l = [R_vec[v] for v in range(n) if dmin[v] == 1]
    r2_l = [R_vec[v] for v in range(n) if dmin[v] == 2]
    rge2_l = [R_vec[v] for v in range(n) if dmin[v] >= 2]

    d12 = float("nan")
    p1 = float("nan")
    ple2 = float("nan")
    if len(occ) == 2:
        d = dists[int(occ[0])].get(int(occ[1]), 99)
        d12 = float(d)
        p1 = 1.0 if d == 1 else 0.0
        ple2 = 1.0 if d <= 2 else 0.0

    return {
        "frac_d4": frac_d4,
        "deg_matter": deg_matter,
        "bulk_rms_kappa": bulk_rms,
        "tri_ratio": tri_ratio,
        "sum_kp": sum_kp,
        "R_matter": R_matter,
        "Rbar_matter": Rbar_matter,
        "R_bulk": R_bulk,
        "R_r0": r0,
        "R_r1": float(np.mean(r1_l)) if r1_l else 0.0,
        "R_r2": float(np.mean(r2_l)) if r2_l else 0.0,
        "R_rge2": float(np.mean(rge2_l)) if rge2_l else 0.0,
        "d12": d12,
        "p1": p1,
        "ple2": ple2,
    }


def run_dynamic_trajectory(task: dict) -> dict:
    arm = str(task["arm"])
    arm_id = int(task["arm_id"])
    n = int(task["n"])
    seed_idx = int(task["seed_idx"])
    n_part = int(task["n_part"])
    B0 = float(task["B0"])
    t_mix = float(task["t_mix"])
    B_ladder = make_B_ladder(B0)
    K = len(B_ladder)

    t0 = time.perf_counter()
    A, S, phi = make_paired_initial_state(n, seed_idx, n_part)
    A2, adj, deg, kmat, sk2, skp, sc, _ = _compute_full_state_stabilized(A)
    sum_phiRbar = _eval_phi_Rbar_exact(phi, adj, deg, kmat, t_mix)
    rs_pre = derive_slot_seed_u64(arm_id, n, seed_idx, 0)

    total_graph_acc = 0
    total_matter_acc = 0
    for _, T, n_steps, p2, p3 in PRE_SCHEDULE:
        sk2, skp, sum_phiRbar, sc, _, g_acc, m_acc, rs_pre = _run_stage_eh_stabilized_numba(
            S, phi, A, A2, adj, deg, kmat, sk2, skp, sum_phiRbar, sc,
            J_SPIN, LAM4, GAMMA, ALPHA_POS, ETA, 0.0, t_mix, T, n_steps,
            SPIN_PICKS, MATTER_PICKS, 1, p2, p3, np.uint64(rs_pre),
        )
        rs_pre = np.uint64(rs_pre)
        total_graph_acc += int(g_acc)
        total_matter_acc += int(m_acc)

    reps: list[dict] = []
    for r in range(K):
        reps.append({
            "A": A.copy(), "S": S.copy(), "phi": phi.copy(),
            "A2": A2.copy(), "adj": adj.copy(), "deg": deg.copy(), "kmat": kmat.copy(),
            "sk2": float(sk2), "skp": float(skp), "sum_phiRbar": float(sum_phiRbar), "sc": int(sc),
            "rs": derive_slot_seed_u64(arm_id, n, seed_idx, r + 1),
            "wid": r,
        })
    rng_sw = derive_swap_rng(arm_id, n, seed_idx)
    w_last_end = [0] * K
    w_last_end[0] = 1
    w_last_end[K - 1] = -1
    half_trips_tot = 0
    pt_swap_prop = 0
    pt_swap_acc = 0

    for ridx in range(REMD_BURN_ROUNDS):
        ga0, ma_t, sp, sa, ht = run_ghremd_round(
            reps, ridx, REMD_BURN_STEPS_PER_ROUND, B_ladder, t_mix, T0, P2_REMD, P3_REMD,
            J_SPIN, LAM4, GAMMA, ALPHA_POS, ETA, SPIN_PICKS, MATTER_PICKS, 1, rng_sw, w_last_end,
        )
        total_graph_acc += ga0
        total_matter_acc += ma_t
        pt_swap_prop += sp
        pt_swap_acc += sa
        half_trips_tot += ht

    eq_graph_acc = 0
    snaps: list[dict] = []
    max_inc_err = 0.0

    for sidx in range(N_EQ_SAMPLES):
        for kidx in range(REMD_SAMPLE_ROUNDS_PER_SNAP):
            ga0, ma_t, sp, sa, ht = run_ghremd_round(
                reps, REMD_BURN_ROUNDS + sidx * REMD_SAMPLE_ROUNDS_PER_SNAP + kidx,
                REMD_SAMPLE_STEPS_PER_ROUND, B_ladder, t_mix, T0, P2_REMD, P3_REMD,
                J_SPIN, LAM4, GAMMA, ALPHA_POS, ETA, SPIN_PICKS, MATTER_PICKS, 1, rng_sw, w_last_end,
            )
            eq_graph_acc += ga0
            total_graph_acc += ga0
            total_matter_acc += ma_t
            pt_swap_prop += sp
            pt_swap_acc += sa
            half_trips_tot += ht

        rep0 = reps[0]
        snaps.append(_snapshot_metrics(rep0["A"], rep0["S"], rep0["phi"], rep0["kmat"], t_mix))
        if sidx in (0, N_EQ_SAMPLES - 1):
            H_ex, _, _, _, _, _, _ = total_eh_stabilized_energy(
                rep0["A"], rep0["S"], rep0["phi"],
                J_SPIN, LAM4, GAMMA, ALPHA_POS, ETA, B0, t_mix,
            )
            H_inc = replica_H(
                rep0["A"], rep0["S"], rep0["deg"],
                rep0["sk2"], rep0["skp"], rep0["sum_phiRbar"], rep0["sc"],
                J_SPIN, LAM4, GAMMA, ALPHA_POS, ETA, B0,
            )
            err = abs(H_ex - H_inc)
            if err > max_inc_err:
                max_inc_err = err

    rep0 = reps[0]
    Af = rep0["A"]
    Sf = rep0["S"]
    phif = rep0["phi"]
    H_final, sk2_f, skp_f, sphi_f, sc_f, R_vec_f, Rbar_vec_f = total_eh_stabilized_energy(
        Af, Sf, phif, J_SPIN, LAM4, GAMMA, ALPHA_POS, ETA, B0, t_mix
    )
    Gf = nx.from_numpy_array(Af)
    n_comp = nx.number_connected_components(Gf)
    tri_final = int(sum(nx.triangles(Gf).values()) // 3)
    occ_f = np.where(phif == 1)[0]
    d12_final = (
        int(nx.shortest_path_length(Gf, int(occ_f[0]), int(occ_f[1])))
        if (len(occ_f) == 2 and n_comp == 1)
        else -1
    )

    row = {
        "arm": arm,
        "arm_id": arm_id,
        "n": n,
        "seed_idx": seed_idx,
        "n_part": n_part,
        "B0": B0,
        "t_mix": t_mix,
        "alpha_pos": ALPHA_POS,
        "n_comp": int(n_comp),
        "n_part_final": int(np.sum(phif)),
        "is_bipartite_final": int(nx.is_bipartite(Gf)),
        "tri_final": tri_final,
        "d12_final": d12_final,
        "H_final": float(H_final),
        "sk2_final": float(sk2_f),
        "skp_final": float(skp_f),
        "sum_phiRbar_final": float(sphi_f),
        "cong_final": int(sc_f),
        "max_inc_err": float(max_inc_err),
        "frac_d4": float(np.mean([s["frac_d4"] for s in snaps])),
        "deg_matter": float(np.mean([s["deg_matter"] for s in snaps])),
        "bulk_rms_kappa": float(np.mean([s["bulk_rms_kappa"] for s in snaps])),
        "tri_ratio": float(np.mean([s["tri_ratio"] for s in snaps])),
        "sum_kappa_pos": float(np.mean([s["sum_kp"] for s in snaps])),
        "R_matter": float(np.mean([s["R_matter"] for s in snaps])),
        "Rbar_matter": float(np.mean([s["Rbar_matter"] for s in snaps])),
        "R_bulk": float(np.mean([s["R_bulk"] for s in snaps])),
        "R_r0": float(np.mean([s["R_r0"] for s in snaps])),
        "R_r1": float(np.mean([s["R_r1"] for s in snaps])),
        "R_r2": float(np.mean([s["R_r2"] for s in snaps])),
        "R_rge2": float(np.mean([s["R_rge2"] for s in snaps])),
        "mean_d12": float(np.mean([s["d12"] for s in snaps])) if n_part == 2 else float("nan"),
        "mean_P1": float(np.mean([s["p1"] for s in snaps])) if n_part == 2 else float("nan"),
        "mean_Ple2": float(np.mean([s["ple2"] for s in snaps])) if n_part == 2 else float("nan"),
        "R_probe": float("nan"),
        "Rbar_probe": float("nan"),
        "d_well": float("nan"),
        "d_s_loc_15": compute_d_s_loc_15(Af),
        "reeb_1width": compute_reeb_1width(Gf) if n_comp == 1 else 0,
        "eq_graph_acc": int(eq_graph_acc),
        "total_graph_acc": int(total_graph_acc),
        "total_matter_acc": int(total_matter_acc),
        "pt_swap_prop": int(pt_swap_prop),
        "pt_swap_acc": int(pt_swap_acc),
        "pt_swap_rate": float(pt_swap_acc) / float(max(1, pt_swap_prop)),
        "full_round_trips": float(half_trips_tot) / 2.0,
        "runtime_s": float(time.perf_counter() - t0),
    }
    return {
        "row": row,
        "key": f"{arm}_N{n}_s{seed_idx}",
        "A": Af,
        "S": Sf,
        "phi": phif,
        "R": R_vec_f,
        "Rbar": Rbar_vec_f,
    }


def run_frozen_trajectory(task: dict) -> dict:
    arm = str(task["arm"])
    arm_id = int(task["arm_id"])
    n = int(task["n"])
    seed_idx = int(task["seed_idx"])
    n_part = int(task["n_part"])
    B0 = float(task["B0"])
    t_mix = float(task["t_mix"])
    B_ladder = make_B_ladder(B0)
    K = len(B_ladder)
    t0 = time.perf_counter()

    if arm == "frozen_flat_2p":
        A = make_canonical_torus(n)
        _, S, phi0 = make_paired_initial_state(n, seed_idx, 2)
        S = S.copy()
        phi = phi0.copy()
        peak_set: list[int] = []
        dist_all = dict(nx.all_pairs_shortest_path_length(nx.from_numpy_array(A)))
    else:
        A = task["fixed_A"].copy()
        S = task["fixed_S"].copy()
        G = nx.from_numpy_array(A)
        dist_all = dict(nx.all_pairs_shortest_path_length(G))
        _, adj0, deg0, kmat0, _, _, _, _ = _compute_full_state_stabilized(A)
        Rbar0 = np.array([_eval_R_bar_vertex(adj0, deg0, kmat0, v, t_mix) for v in range(n)], dtype=np.float64)
        rmax = float(np.max(Rbar0))
        peak_set = [v for v in range(n) if Rbar0[v] >= rmax - 1e-9]
        d_to_peak = [min(dist_all[v][w] for w in peak_set) for v in range(n)]
        far_v = max(range(n), key=lambda v: (d_to_peak[v], -v))
        phi = np.zeros(n, dtype=np.int8)
        phi[far_v] = 1

    A2, adj, deg, kmat, sk2, skp, sc, _ = _compute_full_state_stabilized(A)
    R_vec = np.sum(kmat, axis=1)
    Rbar_vec = np.array([_eval_R_bar_vertex(adj, deg, kmat, v, t_mix) for v in range(n)], dtype=np.float64)
    sum_phiRbar = _eval_phi_Rbar_exact(phi, adj, deg, kmat, t_mix)

    reps: list[dict] = []
    for r in range(K):
        reps.append({
            "A": A, "S": S, "phi": phi.copy(),
            "A2": A2, "adj": adj, "deg": deg, "kmat": kmat,
            "sk2": float(sk2), "skp": float(skp), "sum_phiRbar": float(sum_phiRbar), "sc": int(sc),
            "rs": derive_slot_seed_u64(arm_id, n, seed_idx, r + 1),
            "wid": r,
        })
    rng_sw = derive_swap_rng(arm_id, n, seed_idx)
    w_last_end = [0] * K
    w_last_end[0] = 1
    w_last_end[K - 1] = -1
    half_trips_tot = 0
    pt_swap_prop = 0
    pt_swap_acc = 0
    total_matter_acc = 0

    for ridx in range(FROZEN_REMD_BURN_ROUNDS):
        _, ma_t, sp, sa, ht = run_ghremd_round(
            reps, ridx, FROZEN_REMD_STEPS_PER_ROUND, B_ladder, t_mix, T0, 0.0, 0.0,
            0.0, LAM4, GAMMA, ALPHA_POS, ETA, 0, MATTER_PICKS, 0, rng_sw, w_last_end,
        )
        total_matter_acc += ma_t
        pt_swap_prop += sp
        pt_swap_acc += sa
        half_trips_tot += ht

    d12_list, p1_list, ple2_list = [], [], []
    r_probe_list, rbar_probe_list, d_well_list = [], [], []
    for sidx in range(N_EQ_SAMPLES):
        for kidx in range(FROZEN_SAMPLE_ROUNDS_PER_SNAP):
            _, ma_t, sp, sa, ht = run_ghremd_round(
                reps, FROZEN_REMD_BURN_ROUNDS + sidx * FROZEN_SAMPLE_ROUNDS_PER_SNAP + kidx,
                FROZEN_REMD_STEPS_PER_ROUND, B_ladder, t_mix, T0, 0.0, 0.0,
                0.0, LAM4, GAMMA, ALPHA_POS, ETA, 0, MATTER_PICKS, 0, rng_sw, w_last_end,
            )
            total_matter_acc += ma_t
            pt_swap_prop += sp
            pt_swap_acc += sa
            half_trips_tot += ht
        phir = reps[0]["phi"]
        occ = np.where(phir == 1)[0]
        if n_part == 2:
            d = dist_all[int(occ[0])][int(occ[1])]
            d12_list.append(float(d))
            p1_list.append(1.0 if d == 1 else 0.0)
            ple2_list.append(1.0 if d <= 2 else 0.0)
        else:
            v = int(occ[0])
            r_probe_list.append(float(R_vec[v]))
            rbar_probe_list.append(float(Rbar_vec[v]))
            d_well_list.append(float(min(dist_all[v][w] for w in peak_set)))

    phif = reps[0]["phi"]
    H_final, sk2_f, skp_f, sphi_f, sc_f, R_vec_f, Rbar_vec_f = total_eh_stabilized_energy(
        A, S, phif, J_SPIN, LAM4, GAMMA, ALPHA_POS, ETA, B0, t_mix
    )
    Gf = nx.from_numpy_array(A)
    n_comp = nx.number_connected_components(Gf)
    tri_final = int(sum(nx.triangles(Gf).values()) // 3)
    occ_f = np.where(phif == 1)[0]
    d12_final = int(dist_all[int(occ_f[0])][int(occ_f[1])]) if len(occ_f) == 2 else -1

    row = {
        "arm": arm,
        "arm_id": arm_id,
        "n": n,
        "seed_idx": seed_idx,
        "n_part": n_part,
        "B0": B0,
        "t_mix": t_mix,
        "alpha_pos": ALPHA_POS,
        "n_comp": int(n_comp),
        "n_part_final": int(np.sum(phif)),
        "is_bipartite_final": int(nx.is_bipartite(Gf)),
        "tri_final": tri_final,
        "d12_final": d12_final,
        "H_final": float(H_final),
        "sk2_final": float(sk2_f),
        "skp_final": float(skp_f),
        "sum_phiRbar_final": float(sphi_f),
        "cong_final": int(sc_f),
        "max_inc_err": 0.0,
        "frac_d4": float(np.mean(np.sum(A, axis=1) == 4)),
        "deg_matter": float(np.mean(np.sum(A, axis=1)[occ_f])),
        "bulk_rms_kappa": 0.0,
        "tri_ratio": float(tri_final) / float(max(1, Gf.number_of_edges())),
        "sum_kappa_pos": float(skp_f),
        "R_matter": float(np.mean(R_vec_f[occ_f])),
        "Rbar_matter": float(np.mean(Rbar_vec_f[occ_f])),
        "R_bulk": 0.0,
        "R_r0": float("nan"),
        "R_r1": float("nan"),
        "R_r2": float("nan"),
        "R_rge2": float("nan"),
        "mean_d12": float(np.mean(d12_list)) if n_part == 2 else float("nan"),
        "mean_P1": float(np.mean(p1_list)) if n_part == 2 else float("nan"),
        "mean_Ple2": float(np.mean(ple2_list)) if n_part == 2 else float("nan"),
        "R_probe": float(np.mean(r_probe_list)) if n_part == 1 else float("nan"),
        "Rbar_probe": float(np.mean(rbar_probe_list)) if n_part == 1 else float("nan"),
        "d_well": float(np.mean(d_well_list)) if n_part == 1 else float("nan"),
        "d_s_loc_15": compute_d_s_loc_15(A),
        "reeb_1width": compute_reeb_1width(Gf) if n_comp == 1 else 0,
        "eq_graph_acc": 0,
        "total_graph_acc": 0,
        "total_matter_acc": int(total_matter_acc),
        "pt_swap_prop": int(pt_swap_prop),
        "pt_swap_acc": int(pt_swap_acc),
        "pt_swap_rate": float(pt_swap_acc) / float(max(1, pt_swap_prop)),
        "full_round_trips": float(half_trips_tot) / 2.0,
        "runtime_s": float(time.perf_counter() - t0),
    }
    return {
        "row": row,
        "key": f"{arm}_N{n}_s{seed_idx}",
        "A": A.copy(),
        "S": S.copy(),
        "phi": phif.copy(),
        "R": R_vec_f,
        "Rbar": Rbar_vec_f,
    }


def _bootstrap_ci(vals: np.ndarray, n_boot: int = 10000, seed: int = 62064) -> list[float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def _paired_wilcoxon_p(x: np.ndarray, y: np.ndarray) -> float:
    diff = x - y
    if np.all(np.abs(diff) < 1e-12):
        return 1.0
    return float(wilcoxon(diff, alternative="two-sided").pvalue)


def evaluate_gates(df: pd.DataFrame) -> dict:
    dyn_arms = {"coupled_2p", "null_B0_2p", "ctrl_pt_B8_2p", "ctrl_pt_B16_2p", "coupled_1p_halo"}
    df_dyn = df[df["arm"].isin(dyn_arms)]

    # Arm summary table
    arm_summary = {}
    for (arm, n), sub in df.groupby(["arm", "n"]):
        k = f"{arm}_N{int(n)}"
        arm_summary[k] = {
            "count": int(len(sub)),
            "n_comp_eq1": int(np.sum(sub["n_comp"] == 1)),
            "is_bipartite_final": int(np.sum(sub["is_bipartite_final"] == 1)),
            "frac_d4": float(sub["frac_d4"].mean()),
            "deg_matter": float(sub["deg_matter"].mean()),
            "bulk_rms_kappa": float(sub["bulk_rms_kappa"].mean()),
            "tri_ratio": float(sub["tri_ratio"].mean()),
            "sum_kappa_pos": float(sub["sum_kappa_pos"].mean()),
            "R_matter": float(sub["R_matter"].mean()),
            "Rbar_matter": float(sub["Rbar_matter"].mean()),
            "R_bulk": float(sub["R_bulk"].mean()),
            "R_r0": float(sub["R_r0"].mean()) if sub["R_r0"].notna().any() else None,
            "R_r1": float(sub["R_r1"].mean()) if sub["R_r1"].notna().any() else None,
            "R_r2": float(sub["R_r2"].mean()) if sub["R_r2"].notna().any() else None,
            "R_rge2": float(sub["R_rge2"].mean()) if sub["R_rge2"].notna().any() else None,
            "mean_d12": float(sub["mean_d12"].mean()) if sub["mean_d12"].notna().any() else None,
            "mean_P1": float(sub["mean_P1"].mean()) if sub["mean_P1"].notna().any() else None,
            "mean_Ple2": float(sub["mean_Ple2"].mean()) if sub["mean_Ple2"].notna().any() else None,
            "R_probe": float(sub["R_probe"].mean()) if sub["R_probe"].notna().any() else None,
            "Rbar_probe": float(sub["Rbar_probe"].mean()) if sub["Rbar_probe"].notna().any() else None,
            "d_well": float(sub["d_well"].mean()) if sub["d_well"].notna().any() else None,
            "d_s_loc_15": float(sub["d_s_loc_15"].mean()),
            "reeb_1width": float(sub["reeb_1width"].mean()),
            "pt_swap_rate": float(sub["pt_swap_rate"].mean()),
            "full_round_trips": float(sub["full_round_trips"].mean()),
        }

    # Helper to align paired 2p arms
    def paired_series(arm_name: str, col: str) -> np.ndarray:
        sub = df[df["arm"] == arm_name].sort_values(["n", "seed_idx"])
        return sub[col].to_numpy(dtype=np.float64)

    # --- H102a ---
    s1_int = bool(
        len(df_dyn) == 82
        and (df_dyn["n_comp"] == 1).all()
        and (df_dyn["n_part_final"] == df_dyn["n_part"]).all()
        and float(df_dyn["max_inc_err"].max()) < 1e-10
    )
    c36 = arm_summary["coupled_2p_N36"]
    c48 = arm_summary["coupled_2p_N48"]
    s2_flat = bool(
        c36["frac_d4"] >= 0.90 and c48["frac_d4"] >= 0.90
        and 3.70 <= c36["deg_matter"] <= 4.30 and 3.70 <= c48["deg_matter"] <= 4.30
        and c36["bulk_rms_kappa"] <= 0.18 and c48["bulk_rms_kappa"] <= 0.18
        and c36["tri_ratio"] < 0.05 and c48["tri_ratio"] < 0.05
        and c36["sum_kappa_pos"] <= 4.00 and c48["sum_kappa_pos"] <= 4.00
    )
    R_c = paired_series("coupled_2p", "R_matter")
    R_n = paired_series("null_B0_2p", "R_matter")
    w_R = int(np.sum(R_c > R_n))
    p_R = float(binomtest(w_R, len(R_c), 0.5, alternative="two-sided").pvalue)
    s3_well = bool(
        c36["R_matter"] >= 0.50 and c48["R_matter"] >= 0.50
        and (c36["R_matter"] - c36["R_bulk"]) >= 0.55
        and (c48["R_matter"] - c48["R_bulk"]) >= 0.55
        and w_R >= 17 and p_R < 0.001
    )
    h1p = df[df["arm"] == "coupled_1p_halo"].sort_values("seed_idx")
    mono_1p = int(
        np.sum((h1p["R_r0"] > 0.0) & (h1p["R_r0"] > h1p["R_r1"]) & (h1p["R_r1"] > h1p["R_rge2"]))
    )
    p_1p = float(binomtest(mono_1p, len(h1p), 0.5, alternative="two-sided").pvalue)
    s4_halo = bool(
        float(h1p["R_r0"].mean()) >= 0.45
        and float((h1p["R_r1"] - h1p["R_rge2"]).mean()) >= 0.10
        and mono_1p >= 9 and p_1p < 0.025
    )
    H102a_pass = s1_int and s2_flat and s3_well and s4_halo

    # --- H102b ---
    fw = df[df["arm"] == "fixed_curved_well_probe"].sort_values("seed_idx")
    f0 = df[df["arm"] == "fixed_curved_B0_probe"].sort_values("seed_idx")
    w_dir2 = int(
        np.sum(
            (fw["Rbar_probe"].to_numpy() > f0["Rbar_probe"].to_numpy())
            & (fw["d_well"].to_numpy() < f0["d_well"].to_numpy())
        )
    )
    p_dir2 = float(binomtest(w_dir2, len(fw), 0.5, alternative="two-sided").pvalue)
    s1_dir2 = bool(
        float(fw["R_probe"].mean()) >= 0.40
        and float(fw["d_well"].mean()) <= 1.20
        and float(f0["d_well"].mean()) >= 2.20
        and w_dir2 == 10 and p_dir2 < 0.002
    )
    ff36 = arm_summary["frozen_flat_2p_N36"]
    ff48 = arm_summary["frozen_flat_2p_N48"]
    s2_flat_ctrl = bool(
        abs(ff36["mean_d12"] - TORUS_BASELINES[36]["d_unif"]) <= 0.25
        and abs(ff36["mean_P1"] - TORUS_BASELINES[36]["p1_unif"]) <= 0.05
        and abs(ff48["mean_d12"] - TORUS_BASELINES[48]["d_unif"]) <= 0.25
        and abs(ff48["mean_P1"] - TORUS_BASELINES[48]["p1_unif"]) <= 0.05
    )
    H102b_pass = s1_dir2 and s2_flat_ctrl

    # --- H102c ---
    n36 = arm_summary["null_B0_2p_N36"]
    n48 = arm_summary["null_B0_2p_N48"]
    p8_36 = arm_summary["ctrl_pt_B8_2p_N36"]
    p8_48 = arm_summary["ctrl_pt_B8_2p_N48"]
    p16_36 = arm_summary["ctrl_pt_B16_2p_N36"]
    p16_48 = arm_summary["ctrl_pt_B16_2p_N48"]

    d_c = paired_series("coupled_2p", "mean_d12")
    d_n = paired_series("null_B0_2p", "mean_d12")
    d_f = paired_series("frozen_flat_2p", "mean_d12")
    d_p8 = paired_series("ctrl_pt_B8_2p", "mean_d12")
    d_p16 = paired_series("ctrl_pt_B16_2p", "mean_d12")

    p1_c = paired_series("coupled_2p", "mean_P1")
    p1_n = paired_series("null_B0_2p", "mean_P1")
    p1_f = paired_series("frozen_flat_2p", "mean_P1")
    ple2_c = paired_series("coupled_2p", "mean_Ple2")
    ple2_n = paired_series("null_B0_2p", "mean_Ple2")
    ple2_f = paired_series("frozen_flat_2p", "mean_Ple2")

    w_d_n = int(np.sum(d_c < d_n))
    w_d_f = int(np.sum(d_c < d_f))
    p_d_n_sign = float(binomtest(w_d_n, 18, 0.5, alternative="two-sided").pvalue)
    p_d_f_sign = float(binomtest(w_d_f, 18, 0.5, alternative="two-sided").pvalue)
    p_d_n_wil = _paired_wilcoxon_p(d_c, d_n)
    p_d_f_wil = _paired_wilcoxon_p(d_c, d_f)
    ci_d_c = _bootstrap_ci(d_c, seed=620641)
    ci_d_n = _bootstrap_ci(d_n, seed=620642)
    ci_d_f = _bootstrap_ci(d_f, seed=620643)

    s1_attr = bool(
        c36["mean_d12"] <= 1.80 and n36["mean_d12"] >= 2.60 and ff36["mean_d12"] >= 2.80
        and c48["mean_d12"] <= 2.00 and n48["mean_d12"] >= 2.90 and ff48["mean_d12"] >= 3.20
        and w_d_n >= 15 and p_d_n_sign < 0.01 and p_d_n_wil < 0.002
        and w_d_f >= 15 and p_d_f_sign < 0.01 and p_d_f_wil < 0.002
        and ci_d_c[1] < ci_d_n[0] and ci_d_c[1] < ci_d_f[0]
    )

    w_p1_n = int(np.sum(p1_c > p1_n))
    w_p1_f = int(np.sum(p1_c > p1_f))
    w_pl2_n = int(np.sum(ple2_c > ple2_n))
    w_pl2_f = int(np.sum(ple2_c > ple2_f))
    p_p1_n_s = float(binomtest(w_p1_n, 18, 0.5, alternative="two-sided").pvalue)
    p_p1_f_s = float(binomtest(w_p1_f, 18, 0.5, alternative="two-sided").pvalue)
    p_pl2_n_s = float(binomtest(w_pl2_n, 18, 0.5, alternative="two-sided").pvalue)
    p_pl2_f_s = float(binomtest(w_pl2_f, 18, 0.5, alternative="two-sided").pvalue)
    p_p1_n_w = _paired_wilcoxon_p(p1_c, p1_n)
    p_p1_f_w = _paired_wilcoxon_p(p1_c, p1_f)
    p_pl2_n_w = _paired_wilcoxon_p(ple2_c, ple2_n)
    p_pl2_f_w = _paired_wilcoxon_p(ple2_c, ple2_f)

    s2_bind = bool(
        c36["mean_P1"] >= 0.70 and c48["mean_P1"] >= 0.70
        and c36["mean_P1"] >= 5.0 * max(1e-9, n36["mean_P1"])
        and c36["mean_P1"] >= 5.0 * max(1e-9, ff36["mean_P1"])
        and c48["mean_P1"] >= 5.0 * max(1e-9, n48["mean_P1"])
        and c48["mean_P1"] >= 5.0 * max(1e-9, ff48["mean_P1"])
        and c36["mean_Ple2"] >= 0.75 and c48["mean_Ple2"] >= 0.75
        and w_p1_n >= 15 and p_p1_n_s < 0.01 and p_p1_n_w < 0.002
        and w_p1_f >= 15 and p_p1_f_s < 0.01 and p_p1_f_w < 0.002
        and w_pl2_n >= 15 and p_pl2_n_s < 0.01 and p_pl2_n_w < 0.002
        and w_pl2_f >= 15 and p_pl2_f_s < 0.01 and p_pl2_f_w < 0.002
    )

    w_d_p8 = int(np.sum(d_c < d_p8))
    w_d_p16 = int(np.sum(d_c < d_p16))
    p_d_p8_w = _paired_wilcoxon_p(d_c, d_p8)
    p_d_p16_w = _paired_wilcoxon_p(d_c, d_p16)
    s3_pt_ctrl = bool(
        float(d_c.mean()) < float(d_p8.mean())
        and float(d_c.mean()) < float(d_p16.mean())
        and w_d_p8 >= 14 and p_d_p8_w < 0.01
        and w_d_p16 >= 14 and p_d_p16_w < 0.01
        and c36["mean_P1"] > p8_36["mean_P1"] + 0.25
        and c48["mean_P1"] > p8_48["mean_P1"] + 0.25
        and c36["mean_P1"] > p16_36["mean_P1"] + 0.25
        and c48["mean_P1"] > p16_48["mean_P1"] + 0.25
    )

    df_c2p = df[df["arm"] == "coupled_2p"]
    s4_coev = bool(
        len(df_c2p) == 18
        and (df_c2p["eq_graph_acc"] > 0).all()
        and (df_c2p["total_matter_acc"] > 0).all()
        and (df_c2p["pt_swap_acc"] > 0).all()
        and c36["full_round_trips"] >= 2.0
        and c48["full_round_trips"] >= 2.0
    )
    H102c_pass = s1_attr and s2_bind and s3_pt_ctrl and s4_coev

    return {
        "arm_summary": arm_summary,
        "paired_stats": {
            "R_matter_vs_null_wins": w_R,
            "R_matter_vs_null_sign_p": p_R,
            "halo_1p_monotonic_wins": mono_1p,
            "halo_1p_sign_p": p_1p,
            "dir2_capture_wins": w_dir2,
            "dir2_capture_sign_p": p_dir2,
            "d12_vs_null_wins": w_d_n,
            "d12_vs_null_sign_p": p_d_n_sign,
            "d12_vs_null_wilcoxon_p": p_d_n_wil,
            "d12_vs_flat_wins": w_d_f,
            "d12_vs_flat_sign_p": p_d_f_sign,
            "d12_vs_flat_wilcoxon_p": p_d_f_wil,
            "d12_vs_ptB8_wins": w_d_p8,
            "d12_vs_ptB8_wilcoxon_p": p_d_p8_w,
            "d12_vs_ptB16_wins": w_d_p16,
            "d12_vs_ptB16_wilcoxon_p": p_d_p16_w,
            "P1_vs_null_wins": w_p1_n,
            "P1_vs_null_wilcoxon_p": p_p1_n_w,
            "P1_vs_flat_wins": w_p1_f,
            "P1_vs_flat_wilcoxon_p": p_p1_f_w,
            "Ple2_vs_null_wins": w_pl2_n,
            "Ple2_vs_null_wilcoxon_p": p_pl2_n_w,
            "Ple2_vs_flat_wins": w_pl2_f,
            "Ple2_vs_flat_wilcoxon_p": p_pl2_f_w,
            "ci_d12_coupled": ci_d_c,
            "ci_d12_null": ci_d_n,
            "ci_d12_flat": ci_d_f,
        },
        "gates": {
            "H102a": {
                "pass": H102a_pass,
                "s1_integrity": s1_int,
                "s2_bulk_flatness_no_q4": s2_flat,
                "s3_dir1_well": s3_well,
                "s4_single_mass_halo": s4_halo,
            },
            "H102b": {
                "pass": H102b_pass,
                "s1_dir2_capture": s1_dir2,
                "s2_frozen_flat_zero_force": s2_flat_ctrl,
            },
            "H102c": {
                "pass": H102c_pass,
                "s1_pair_attraction": s1_attr,
                "s2_binding_enhancement": s2_bind,
                "s3_point_control_dominance": s3_pt_ctrl,
                "s4_active_coevolution": s4_coev,
            },
        },
        "all_gates_pass": bool(H102a_pass and H102b_pass and H102c_pass),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="EXP-062d Stabilized Emergent Gravity Runner")
    parser.add_argument("--replay", type=str, default=None, help="Single replay key, e.g. coupled_2p:36:0")
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4))
    args = parser.parse_args()

    if args.replay is not None:
        arm, n_s, s_s = args.replay.split(":")
        n_v, s_v = int(n_s), int(s_s)
        arm_map = {
            "coupled_2p": (1, 2, B_PRIMARY, T_MIX_PRIMARY),
            "null_B0_2p": (2, 2, 0.0, 0.0),
            "ctrl_pt_B8_2p": (3, 2, B_CTRL_PT_DIMER, 0.0),
            "ctrl_pt_B16_2p": (4, 2, B_CTRL_PT_WEIGHT, 0.0),
            "coupled_1p_halo": (6, 1, B_PRIMARY, T_MIX_PRIMARY),
        }
        arm_id, n_part, B0, t_mix = arm_map[arm]
        res = run_dynamic_trajectory({
            "arm": arm, "arm_id": arm_id, "n": n_v, "seed_idx": s_v,
            "n_part": n_part, "B0": B0, "t_mix": t_mix,
        })
        print(json.dumps(res["row"]))
        return

    t_start = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Warm up Numba JIT once before process pool
    _A_w, _S_w, _phi_w = make_paired_initial_state(12, 0, 2)
    _A2_w, _adj_w, _deg_w, _kmat_w, _sk2_w, _skp_w, _sc_w, _ = _compute_full_state_stabilized(_A_w)
    _sp_w = _eval_phi_Rbar_exact(_phi_w, _adj_w, _deg_w, _kmat_w, T_MIX_PRIMARY)
    _run_stage_eh_stabilized_numba(
        _S_w, _phi_w, _A_w, _A2_w, _adj_w, _deg_w, _kmat_w, _sk2_w, _skp_w, _sp_w, _sc_w,
        J_SPIN, LAM4, GAMMA, ALPHA_POS, ETA, B_PRIMARY, T_MIX_PRIMARY, T0, 5, 1, 1, 1, 0.1, 0.1, np.uint64(1),
    )

    # Phase 1: 82 dynamic trajectories
    dyn_tasks: list[dict] = []
    for n, n_seeds in [(36, 10), (48, 8)]:
        for s in range(n_seeds):
            dyn_tasks.append({"arm": "coupled_2p", "arm_id": 1, "n": n, "seed_idx": s, "n_part": 2, "B0": B_PRIMARY, "t_mix": T_MIX_PRIMARY})
            dyn_tasks.append({"arm": "null_B0_2p", "arm_id": 2, "n": n, "seed_idx": s, "n_part": 2, "B0": 0.0, "t_mix": 0.0})
            dyn_tasks.append({"arm": "ctrl_pt_B8_2p", "arm_id": 3, "n": n, "seed_idx": s, "n_part": 2, "B0": B_CTRL_PT_DIMER, "t_mix": 0.0})
            dyn_tasks.append({"arm": "ctrl_pt_B16_2p", "arm_id": 4, "n": n, "seed_idx": s, "n_part": 2, "B0": B_CTRL_PT_WEIGHT, "t_mix": 0.0})
    for s in range(10):
        dyn_tasks.append({"arm": "coupled_1p_halo", "arm_id": 6, "n": 36, "seed_idx": s, "n_part": 1, "B0": B_PRIMARY, "t_mix": T_MIX_PRIMARY})

    print(f"Running {len(dyn_tasks)} dynamic trajectories on {args.workers} workers...", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        dyn_results = list(ex.map(run_dynamic_trajectory, dyn_tasks))

    # Collect paired 1p terminal graphs for Direction 2 probes
    halo_by_seed = {r["row"]["seed_idx"]: r for r in dyn_results if r["row"]["arm"] == "coupled_1p_halo"}

    # Phase 2: 38 frozen trajectories (18 frozen_flat_2p + 10 fixed_curved_well_probe + 10 fixed_curved_B0_probe)
    frz_tasks: list[dict] = []
    for n, n_seeds in [(36, 10), (48, 8)]:
        for s in range(n_seeds):
            frz_tasks.append({"arm": "frozen_flat_2p", "arm_id": 5, "n": n, "seed_idx": s, "n_part": 2, "B0": B_PRIMARY, "t_mix": T_MIX_PRIMARY})
    for s in range(10):
        hr = halo_by_seed[s]
        frz_tasks.append({
            "arm": "fixed_curved_well_probe", "arm_id": 7, "n": 36, "seed_idx": s,
            "n_part": 1, "B0": B_PRIMARY, "t_mix": T_MIX_PRIMARY,
            "fixed_A": hr["A"], "fixed_S": hr["S"],
        })
        frz_tasks.append({
            "arm": "fixed_curved_B0_probe", "arm_id": 8, "n": 36, "seed_idx": s,
            "n_part": 1, "B0": 0.0, "t_mix": T_MIX_PRIMARY,
            "fixed_A": hr["A"], "fixed_S": hr["S"],
        })

    print(f"Running {len(frz_tasks)} frozen-geometry trajectories...", flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        frz_results = list(ex.map(run_frozen_trajectory, frz_tasks))

    all_results = dyn_results + frz_results
    df = pd.DataFrame([r["row"] for r in all_results])
    df.to_csv(OUT_DIR / "runs.csv", index=False)

    npz_dict: dict[str, np.ndarray] = {}
    for r in all_results:
        k = r["key"]
        npz_dict[f"{k}__A"] = r["A"]
        npz_dict[f"{k}__S"] = r["S"]
        npz_dict[f"{k}__phi"] = r["phi"]
        npz_dict[f"{k}__R"] = r["R"]
        npz_dict[f"{k}__Rbar"] = r["Rbar"]
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_dict)

    summary = evaluate_gates(df)
    summary["experiment_id"] = "EXP-062d"
    summary["seed_stream"] = list(SEED_STREAM)
    summary["params"] = {
        "J": J_SPIN, "lam4": LAM4, "gamma": GAMMA, "alpha_pos": ALPHA_POS, "eta": ETA,
        "B_primary": B_PRIMARY, "t_mix_primary": T_MIX_PRIMARY,
        "B_ctrl_pt_dimer": B_CTRL_PT_DIMER, "B_ctrl_pt_weight": B_CTRL_PT_WEIGHT,
        "T0": T0, "K_replicas": len(FRAC_14), "frac_ladder": list(FRAC_14),
    }
    summary["total_trajectories"] = int(len(df))
    summary["total_runtime_s"] = float(time.perf_counter() - t_start)

    with open(OUT_DIR / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"\n=== EXP-062d COMPLETE ({summary['total_runtime_s']:.1f}s, {len(df)} runs) ===", flush=True)
    for gname, ginfo in summary["gates"].items():
        print(f"  {gname}: {'PASS' if ginfo['pass'] else 'FAIL'} -> {ginfo}", flush=True)


if __name__ == "__main__":
    main()
