"""EXP-062c: Exact Strictly Local O(N)-Canceling Coupling-Ladder g-H-REMD for
Discrete Einstein-Hilbert Back-Reaction & Emergent Gravity.

Single coordinate-free, strictly local radius<=3 Hamiltonian on (S, phi, G) in
{-1, +1}^N x Phi_{N, M} x C_N (Theorem 23):
  H_EH(S, phi, G) = -J sum_{e={u,v}} S_u S_v
                    + lam4 sum_v (d_v - 4)^2
                    + gamma sum_e kappa_OR^(1/2)(e)^2
                    + eta sum_{{u,v} not in E} max(0, c(u,v) - 2)^2
                    - g sum_v phi_v R_v(G),
where R_v(G) := sum_{u in N_G(v)} kappa_OR^(1/2)(u, v).

Exact cure prescribed by Role 6's audit of EXP-062b:
  1. Constant cold temperature T0 = 0.32 and identical bulk constants
     (J = -6.5, lam4 = 11.0, gamma = 5.0, eta = 2.0) across all K = 5 replicas,
     tempering ONLY the matter-curvature coupling g_r across
     G_LADDER = (4.75, 3.60, 2.50, 1.30, 0.00).
  2. Exact Metropolis replica-exchange exponent:
       Delta_swap = beta0 * (g_i - g_j) * (Phi_R(X_j) - Phi_R(X_i)),
     canceling all O(N) bulk spin, degree, curvature-squared, and congestion
     energies identically (machine-checked in Lean 4: g_hremd_swap_cancellation_exact).
  3. Target replica r = 0 (g_0 = 4.75, g_0/gamma = 0.950 > 0.875) samples the exact
     unmodified Einstein-Hilbert Boltzmann equilibrium; lam4 = 11.0 anneals |E| = 2N
     cleanly during the g = 0 pre-quench while leaving 4-regular energies identical.

Pre-registered in experiments/EXP-062c/SPECIFICATION.md (commit bff6f6d).
Fresh disjoint seed stream: np.random.SeedSequence([62063, 251]).
"""

from __future__ import annotations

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
os.environ["NUMBA_CACHE_DIR"] = str(Path(tempfile.gettempdir()) / "nb_exp062c")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit
from scipy.stats import binomtest, wilcoxon

from emergence.layout3d import positions

OUT_DIR = ROOT / "results" / "EXP-062c"
SEED_STREAM = (62063, 251)

J_SPIN = -6.5
LAM4 = 11.0
GAMMA = 5.0
ETA = 2.0
G_COUP = 4.75
T0 = 0.32
SPIN_PICKS = 4
MATTER_PICKS = 12

G_LADDER: tuple[float, ...] = (4.75, 3.60, 2.50, 1.30, 0.00)
G_LADDER_NULL: tuple[float, ...] = (0.00, 0.00, 0.00, 0.00, 0.00)
P2_REMD = 0.004
P3_REMD = 0.012

PRE_SCHEDULE: list[tuple[str, float, int, float, float]] = [
    ("p1", 4.20, 4000, 0.25, 0.35),
    ("p2", 2.60, 10000, 0.25, 0.35),
    ("p3", 1.80, 14000, 0.22, 0.35),
    ("p4", 1.25, 14000, 0.16, 0.32),
    ("p5", 0.90, 10000, 0.08, 0.20),
]

REMD_BURN_ROUNDS = 1600
REMD_BURN_STEPS_PER_ROUND = 25
N_EQ_SAMPLES = 30
REMD_SAMPLE_ROUNDS_PER_SNAP = 10
REMD_SAMPLE_STEPS_PER_ROUND = 25

FROZEN_REMD_BURN_ROUNDS = 80
FROZEN_REMD_STEPS_PER_ROUND = 40
FROZEN_SAMPLE_ROUNDS_PER_SNAP = 4

TORUS_BASELINES: dict[int, dict[str, float]] = {
    36: {"d_unif": 108.0 / 35.0, "p1_unif": 4.0 / 35.0, "ple2_unif": 12.0 / 35.0},
    48: {"d_unif": 168.0 / 47.0, "p1_unif": 4.0 / 47.0, "ple2_unif": 12.0 / 47.0},
}


# ---------------------------------------------------------------------------
# Self-contained cached Numba primitives (exact non-edge congestion + fast ORC)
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
    """Exact alpha=1/2 Ollivier-Ricci curvature via neighbor-only integer min-cost flow."""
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
def _compute_full_state_nonedge(
    A: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, float, int, int]:
    """Exact from-scratch state with non-edge congestion sum_{{i,j} not in E} max(0, c(i,j)-2)^2."""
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


@njit(cache=True)
def _toggle_fast_nonedge(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray, u: int, v: int, delta: int
) -> int:
    """Exact incremental update of A, A2, adj, deg, and non-edge congestion."""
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
def _eval_phi_R_delta(
    phi: np.ndarray,
    kmat: np.ndarray,
    aff_u: np.ndarray,
    aff_v: np.ndarray,
    aff_k: np.ndarray,
    n_aff: int,
    rem_u: np.ndarray,
    rem_v: np.ndarray,
    n_rem: int,
) -> float:
    """Exact change in sum_v phi_v R_v(G) = sum_{e={a,b}} (phi_a + phi_b) kappa(a, b)."""
    d_phiR = 0.0
    for idx in range(n_rem):
        ru = rem_u[idx]
        rv = rem_v[idx]
        p_sum = float(phi[ru] + phi[rv])
        if p_sum != 0.0:
            d_phiR -= p_sum * kmat[ru, rv]
    for idx in range(n_aff):
        ai = aff_u[idx]
        bi = aff_v[idx]
        p_sum = float(phi[ai] + phi[bi])
        if p_sum != 0.0:
            d_phiR += p_sum * (aff_k[idx] - kmat[ai, bi])
    return d_phiR


@njit(cache=True)
def _run_stage_eh_local_numba(
    S: np.ndarray,
    phi: np.ndarray,
    A: np.ndarray,
    A2: np.ndarray,
    adj: np.ndarray,
    deg: np.ndarray,
    kmat: np.ndarray,
    sum_k2: float,
    sum_phiR: float,
    sum_cong: int,
    J: float,
    lam4: float,
    gamma: float,
    eta: float,
    g_coup: float,
    T: float,
    n_steps: int,
    spin_picks: int,
    matter_picks: int,
    do_graph: int,
    p_2hop: float,
    p_3hop: float,
    seed_u64: np.uint64,
) -> tuple[float, float, int, int, int, int, np.uint64]:
    """Single strictly local radius<=3 joint (S, phi, G) Einstein-Hilbert kernel.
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
                Ru = 0.0
                for k in range(du):
                    Ru += kmat[u, adj[u, k]]
                Rv = 0.0
                dv = deg[v]
                for k in range(dv):
                    Rv += kmat[v, adj[v, k]]
                d_phiR = float(pv - pu) * (Ru - Rv)
                dH = -g_coup * d_phiR
                accept = dH <= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(-dH * inv_T)
                if accept:
                    phi[u] = pv
                    phi[v] = pu
                    sum_phiR += d_phiR
                    matter_acc += 1

        # 3. Strictly local radius<=3 graph move (L2 + L3 + LS)
        if do_graph == 0:
            continue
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
                d_phiR = _eval_phi_R_delta(phi, kmat, aff_u, aff_v, aff_k, n_aff, rem_u, rem_v, 0)
                dH = d_spin + d_deg + gamma * d_k2 + eta * float(d_cong) - g_coup * d_phiR
                accept = dH <= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(-dH * inv_T)
                if accept:
                    sum_cong += d_cong
                    sum_k2 += d_k2
                    sum_phiR += d_phiR
                    for idx in range(n_aff):
                        ai = aff_u[idx]
                        bi = aff_v[idx]
                        ki = aff_k[idx]
                        kmat[ai, bi] = ki
                        kmat[bi, ai] = ki
                    graph_acc += 1
                else:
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
                d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta_ultra(
                    A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 1
                )
                d_phiR = _eval_phi_R_delta(phi, kmat, aff_u, aff_v, aff_k, n_aff, rem_u, rem_v, 1)
                dH = d_spin + d_deg + gamma * d_k2 + eta * float(d_cong) - g_coup * d_phiR
                accept = dH <= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(-dH * inv_T)
                if accept:
                    sum_cong += d_cong
                    sum_k2 += d_k2
                    sum_phiR += d_phiR
                    kmat[u, v] = 0.0
                    kmat[v, u] = 0.0
                    for idx in range(n_aff):
                        ai = aff_u[idx]
                        bi = aff_v[idx]
                        ki = aff_k[idx]
                        kmat[ai, bi] = ki
                        kmat[bi, ai] = ki
                    graph_acc += 1
                else:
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
            d_k2, aff_u, aff_v, aff_k, n_aff = _eval_local_orc_delta_ultra(
                A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 2
            )
            d_phiR = _eval_phi_R_delta(phi, kmat, aff_u, aff_v, aff_k, n_aff, rem_u, rem_v, 2)
            dH = d_spin + gamma * d_k2 + eta * float(d_cong) - g_coup * d_phiR
            accept = dH <= 0.0
            if not accept:
                state, u01 = _rng_u01(state)
                accept = u01 < math.exp(-dH * inv_T)
            if accept:
                sum_cong += d_cong
                sum_k2 += d_k2
                sum_phiR += d_phiR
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
                graph_acc += 1
            else:
                _toggle_fast_nonedge(A, A2, adj, deg, v, y, -1)
                _toggle_fast_nonedge(A, A2, adj, deg, u, x, -1)
                _toggle_fast_nonedge(A, A2, adj, deg, x, y, 1)
                _toggle_fast_nonedge(A, A2, adj, deg, u, v, 1)
    return sum_k2, sum_phiR, sum_cong, graph_prop, graph_acc, matter_acc, state


# ---------------------------------------------------------------------------
# Exact from-scratch helpers, 2D manifold diagnostics, g-H-REMD round, & init
# ---------------------------------------------------------------------------


def total_eh_energy(
    A: np.ndarray,
    S: np.ndarray,
    phi: np.ndarray,
    J: float,
    lam4: float,
    gamma: float,
    eta: float,
    g_coup: float,
) -> tuple[float, float, float, int, np.ndarray]:
    """Exact from-scratch evaluation of H_EH(S, phi, G)."""
    _, _, _, kmat, sk2, sc, _ = _compute_full_state_nonedge(A)
    degs = np.sum(A, axis=1, dtype=np.float64)
    e_spin = (
        -0.5 * J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
        if J != 0.0
        else 0.0
    )
    e_deg = lam4 * float(np.sum((degs - 4.0) ** 2))
    R_vec = np.sum(kmat, axis=1)
    sum_phiR = float(np.dot(phi.astype(np.float64), R_vec))
    H = e_spin + e_deg + gamma * float(sk2) + eta * float(sc) - g_coup * sum_phiR
    return float(H), float(sk2), float(sum_phiR), int(sc), R_vec


def replica_H(
    A: np.ndarray,
    S: np.ndarray,
    deg: np.ndarray,
    sk2: float,
    sum_phiR: float,
    sc: int,
    J: float,
    lam4: float,
    gamma: float,
    eta: float,
    g_coup: float,
) -> float:
    e_spin = (
        -0.5 * J * float(np.sum((S.astype(np.float64) @ A.astype(np.float64)) * S.astype(np.float64)))
        if J != 0.0
        else 0.0
    )
    e_deg = lam4 * float(np.sum((deg.astype(np.float64) - 4.0) ** 2))
    return float(e_spin + e_deg + gamma * float(sk2) + eta * float(sc) - g_coup * float(sum_phiR))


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
    """Deterministic paired initial connected ER(N, 4.5/(N-1)) + spins + M particles."""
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
    """Exact Ricci-flat canonical 2D torus: C_6 x C_6 (N=36) or C_6 x C_8 (N=48)."""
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


def run_ghremd_round(
    reps: list[dict],
    round_idx: int,
    steps_per_round: int,
    g_ladder: tuple[float, ...],
    T0: float,
    p2: float,
    p3: float,
    J: float,
    lam4: float,
    gamma: float,
    eta: float,
    spin_picks: int,
    matter_picks: int,
    do_graph: int,
    rng_sw: np.random.Generator,
    w_last_end: list[int] | None = None,
) -> tuple[int, int, int, int, int]:
    """Execute one strictly local K-replica g-H-REMD round + exact O(N)-canceling Metropolis swap.

    Exact Metropolis swap exponent at constant temperature T0 = 1 / beta0:
      Delta_swap(X_i <-> X_j) = beta0 * (g_i - g_j) * (Phi_R(X_j) - Phi_R(X_i)),
    where all O(N) bulk spin, degree, curvature-squared, and congestion energies cancel identically.
    """
    K = len(g_ladder)
    beta0 = 1.0 / T0
    g_acc0 = 0
    m_acc_tot = 0
    for r in range(K):
        rep = reps[r]
        sk2_r, pr_r, sc_r, _, ga, ma, rs_r = _run_stage_eh_local_numba(
            rep["S"], rep["phi"], rep["A"], rep["A2"], rep["adj"], rep["deg"], rep["kmat"],
            rep["sk2"], rep["sum_phiR"], rep["sc"],
            J, lam4, gamma, eta, g_ladder[r], T0, steps_per_round,
            spin_picks, matter_picks, do_graph, p2, p3, np.uint64(rep["rs"]),
        )
        rep["sk2"] = float(sk2_r)
        rep["sum_phiR"] = float(pr_r)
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
        arg = beta0 * (g_ladder[i] - g_ladder[j]) * (rj["sum_phiR"] - ri["sum_phiR"])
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


def _capture_movie_frame(
    label: str,
    T: float,
    A: np.ndarray,
    phi: np.ndarray,
    kmat: np.ndarray,
    prev_pts: np.ndarray | None,
) -> tuple[dict, np.ndarray]:
    G = nx.from_numpy_array(A)
    pts = positions(G, before=prev_pts)
    R_vec = np.sum(kmat, axis=1)
    eu, ev = np.where(np.triu(A, 1) > 0)
    edges = [[int(u), int(v), round(float(kmat[u, v]), 4)] for u, v in zip(eu, ev)]
    p_idx = np.where(phi == 1)[0].tolist()
    d12 = int(nx.shortest_path_length(G, p_idx[0], p_idx[1])) if len(p_idx) == 2 else -1
    frame = {
        "label": label,
        "T": round(float(T), 3),
        "pts": np.round(pts, 4).tolist(),
        "edges": edges,
        "phi": [int(x) for x in phi.tolist()],
        "R": [round(float(r), 4) for r in R_vec.tolist()],
        "frac_d4": round(float(np.mean(np.sum(A, axis=1) == 4)), 4),
        "R_matter": round(float(np.mean(R_vec[phi == 1])), 4),
        "d12": d12,
    }
    return frame, pts


def run_dynamic_trajectory(task: dict) -> dict:
    """Execute one dynamic 5-replica strictly local g-H-REMD Einstein-Hilbert trajectory."""
    arm = str(task["arm"])
    arm_id = int(task["arm_id"])
    n = int(task["n"])
    seed_idx = int(task["seed_idx"])
    n_part = int(task["n_part"])
    g_coup = float(task["g_coup"])
    capture_movie = bool(task["capture_movie"])
    g_ladder = G_LADDER if g_coup > 0.0 else G_LADDER_NULL

    t0 = time.perf_counter()
    A, S, phi = make_paired_initial_state(n, seed_idx, n_part)
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_nonedge(A)
    sum_phiR = float(np.dot(phi.astype(np.float64), np.sum(kmat, axis=1)))
    rs_pre = derive_slot_seed_u64(arm_id, n, seed_idx, 0)

    movie_frames: list[dict] = []
    prev_pts: np.ndarray | None = None
    if capture_movie:
        fr, prev_pts = _capture_movie_frame("init", 4.20, A, phi, kmat, prev_pts)
        movie_frames.append(fr)

    total_graph_acc = 0
    total_matter_acc = 0
    for st_label, T, n_steps, p2, p3 in PRE_SCHEDULE:
        sk2, sum_phiR, sc, _, g_acc, m_acc, rs_pre = _run_stage_eh_local_numba(
            S, phi, A, A2, adj, deg, kmat, sk2, sum_phiR, sc,
            J_SPIN, LAM4, GAMMA, ETA, 0.0, T, n_steps,
            SPIN_PICKS, MATTER_PICKS, 1, p2, p3, np.uint64(rs_pre),
        )
        total_graph_acc += int(g_acc)
        total_matter_acc += int(m_acc)
        if capture_movie and st_label in ("p1", "p3", "p5"):
            fr, prev_pts = _capture_movie_frame(st_label, T, A, phi, kmat, prev_pts)
            movie_frames.append(fr)

    # Clone cleanly quenched manifold into K=5 replicas for exact O(N)-canceling g-H-REMD
    K = len(g_ladder)
    reps: list[dict] = []
    for r in range(K):
        reps.append({
            "A": A.copy(),
            "S": S.copy(),
            "phi": phi.copy(),
            "A2": A2.copy(),
            "adj": adj.copy(),
            "deg": deg.copy(),
            "kmat": kmat.copy(),
            "sk2": float(sk2),
            "sum_phiR": float(sum_phiR),
            "sc": int(sc),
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
            reps, ridx, REMD_BURN_STEPS_PER_ROUND, g_ladder, T0, P2_REMD, P3_REMD,
            J_SPIN, LAM4, GAMMA, ETA, SPIN_PICKS, MATTER_PICKS, 1, rng_sw, w_last_end,
        )
        total_graph_acc += ga0
        total_matter_acc += ma_t
        pt_swap_prop += sp
        pt_swap_acc += sa
        half_trips_tot += ht
        if capture_movie and ridx in (399, 799, 1199, 1599):
            rep0 = reps[0]
            fr, prev_pts = _capture_movie_frame(
                f"rx_{ridx + 1:04d}", T0, rep0["A"], rep0["phi"], rep0["kmat"], prev_pts
            )
            movie_frames.append(fr)

    # Equilibrium sampling on physical target replica r=0 (g_0 = g_coup, T0 = 0.32)
    eq_graph_acc = 0
    eq_matter_acc = 0
    d4_list, deg_m_list, bulk_rms_list, tri_ratio_list = [], [], [], []
    R_m_list, R_b_list, R_r0_list, R_r1_list, R_r2_list, R_r3_list = [], [], [], [], [], []
    d12_list, p1_list, ple2_list = [], [], []
    all_conn = True
    all_cons = True

    for snap in range(N_EQ_SAMPLES):
        for sub_r in range(REMD_SAMPLE_ROUNDS_PER_SNAP):
            ga0, ma_t, sp, sa, ht = run_ghremd_round(
                reps, REMD_BURN_ROUNDS + REMD_SAMPLE_ROUNDS_PER_SNAP * snap + sub_r,
                REMD_SAMPLE_STEPS_PER_ROUND, g_ladder, T0, P2_REMD, P3_REMD,
                J_SPIN, LAM4, GAMMA, ETA, SPIN_PICKS, MATTER_PICKS, 1, rng_sw, w_last_end,
            )
            eq_graph_acc += ga0
            eq_matter_acc += ma_t
            total_graph_acc += ga0
            total_matter_acc += ma_t
            pt_swap_prop += sp
            pt_swap_acc += sa
            half_trips_tot += ht

        rep0 = reps[0]
        A0, deg0, kmat0, phi0 = rep0["A"], rep0["deg"], rep0["kmat"], rep0["phi"]
        if capture_movie and snap in (2, 5, 8, 11, 14, 17, 20, 23, 26, 29):
            fr, prev_pts = _capture_movie_frame(f"eq_{snap + 1:02d}", T0, A0, phi0, kmat0, prev_pts)
            movie_frames.append(fr)

        G = nx.from_numpy_array(A0)
        if not nx.is_connected(G):
            all_conn = False
        if int(np.sum(phi0)) != n_part:
            all_cons = False

        p_idx = np.where(phi0 == 1)[0]
        R_vec = np.sum(kmat0, axis=1)
        d4_list.append(float(np.mean(deg0 == 4)))
        deg_m_list.append(float(np.mean(deg0[p_idx])))
        R_m_list.append(float(np.mean(R_vec[p_idx])))

        m_edges = int(np.sum(A0)) // 2
        A_i64 = A0.astype(np.int64)
        tri_cnt = int(np.trace(A_i64 @ A_i64 @ A_i64)) // 6
        tri_ratio_list.append(float(tri_cnt) / max(1, m_edges))

        if n_part == 2:
            p1_v, p2_v = int(p_idx[0]), int(p_idx[1])
            d1 = nx.single_source_shortest_path_length(G, p1_v)
            d2 = nx.single_source_shortest_path_length(G, p2_v)
            d12 = int(d1[p2_v])
            d12_list.append(float(d12))
            p1_list.append(1.0 if d12 == 1 else 0.0)
            ple2_list.append(1.0 if d12 <= 2 else 0.0)
            dmin = np.array([min(d1[v], d2[v]) for v in range(n)], dtype=np.int32)
        else:
            p1_v = int(p_idx[0])
            d1 = nx.single_source_shortest_path_length(G, p1_v)
            dmin = np.array([d1[v] for v in range(n)], dtype=np.int32)

        R_r0_list.append(float(np.mean(R_vec[dmin == 0])))
        if np.any(dmin == 1):
            R_r1_list.append(float(np.mean(R_vec[dmin == 1])))
        if np.any(dmin >= 2):
            R_b_list.append(float(np.mean(R_vec[dmin >= 2])))
        if np.any(dmin == 2):
            R_r2_list.append(float(np.mean(R_vec[dmin == 2])))
        if np.any(dmin >= 3):
            R_r3_list.append(float(np.mean(R_vec[dmin >= 3])))

        eu, ev = np.where(np.triu(A0, 1) > 0)
        bulk_e = (dmin[eu] >= 2) & (dmin[ev] >= 2)
        if np.any(bulk_e):
            bulk_rms_list.append(float(np.sqrt(np.mean(kmat0[eu[bulk_e], ev[bulk_e]] ** 2))))

    # Exact from-scratch end-of-run Hamiltonian & 2D diagnostics on replica 0
    rep0 = reps[0]
    Af, Sf, phif = rep0["A"], rep0["S"], rep0["phi"]
    H_ref, sk2_ref, pr_ref, sc_ref, R_ref = total_eh_energy(Af, Sf, phif, J_SPIN, LAM4, GAMMA, ETA, g_coup)
    H_inc = replica_H(Af, Sf, rep0["deg"], rep0["sk2"], rep0["sum_phiR"], rep0["sc"], J_SPIN, LAM4, GAMMA, ETA, g_coup)
    max_inc_err = float(
        max(abs(H_inc - H_ref), abs(rep0["sk2"] - sk2_ref), abs(rep0["sum_phiR"] - pr_ref), abs(rep0["sc"] - sc_ref))
    )

    G_f = nx.from_numpy_array(Af)
    n_comp_final = int(nx.number_connected_components(G_f))
    A_i64 = Af.astype(np.int64)
    tri_final = int(np.trace(A_i64 @ A_i64 @ A_i64)) // 6
    p_idx_f = np.where(phif == 1)[0]
    d12_final = int(nx.shortest_path_length(G_f, int(p_idx_f[0]), int(p_idx_f[1]))) if n_part == 2 else -1
    reeb_w = compute_reeb_1width(G_f)
    ds15 = compute_d_s_loc_15(Af)

    row = {
        "arm": arm,
        "n": n,
        "seed_idx": seed_idx,
        "n_part": n_part,
        "g_coup": g_coup,
        "do_graph": 1,
        "n_comp_final": n_comp_final,
        "all_connected": int(all_conn and n_comp_final == 1),
        "all_conserved": int(all_cons and int(np.sum(phif)) == n_part),
        "max_inc_err": max_inc_err,
        "H_final": H_ref,
        "frac_d4": float(np.mean(d4_list)),
        "deg_matter": float(np.mean(deg_m_list)),
        "bulk_rms_kappa": float(np.mean(bulk_rms_list)) if bulk_rms_list else float("nan"),
        "tri_ratio": float(np.mean(tri_ratio_list)),
        "tri_final": tri_final,
        "R_matter": float(np.mean(R_m_list)),
        "R_bulk": float(np.mean(R_b_list)) if R_b_list else float("nan"),
        "R_r0": float(np.mean(R_r0_list)),
        "R_r1": float(np.mean(R_r1_list)) if R_r1_list else float("nan"),
        "R_r2": float(np.mean(R_r2_list)) if R_r2_list else float("nan"),
        "R_r3plus": float(np.mean(R_r3_list)) if R_r3_list else float("nan"),
        "mean_d12": float(np.mean(d12_list)) if d12_list else float("nan"),
        "mean_P1": float(np.mean(p1_list)) if p1_list else float("nan"),
        "mean_Ple2": float(np.mean(ple2_list)) if ple2_list else float("nan"),
        "d12_final": d12_final,
        "R_probe": float("nan"),
        "d_well": float("nan"),
        "reeb_1width": float(reeb_w),
        "d_s_loc_15": float(ds15),
        "eq_graph_acc": eq_graph_acc,
        "total_graph_acc": total_graph_acc,
        "eq_matter_acc": eq_matter_acc,
        "total_matter_acc": total_matter_acc,
        "pt_swap_prop": pt_swap_prop,
        "pt_swap_acc": pt_swap_acc,
        "pt_swap_rate": float(pt_swap_acc) / max(1, pt_swap_prop),
        "full_round_trips": int(half_trips_tot // 2),
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }
    return {
        "key": f"{arm}_N{n}_s{seed_idx}",
        "row": row,
        "A": Af,
        "S": Sf,
        "phi": phif,
        "R_vec": R_ref,
        "movie_frames": movie_frames if capture_movie else None,
    }


def run_frozen_flat_control(n: int, seed_idx: int, capture_movie: bool = False) -> dict:
    """Frozen Ricci-flat torus control (g_0=4.75 ON, do_graph=0, M=2, identical 5-replica g-H-REMD)."""
    t0 = time.perf_counter()
    A = make_canonical_torus(n)
    _, S, phi0 = make_paired_initial_state(n, seed_idx, 2)
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_nonedge(A)
    sum_phiR0 = float(np.dot(phi0.astype(np.float64), np.sum(kmat, axis=1)))

    K = len(G_LADDER)
    reps: list[dict] = []
    for r in range(K):
        reps.append({
            "A": A.copy(), "S": S.copy(), "phi": phi0.copy(),
            "A2": A2.copy(), "adj": adj.copy(), "deg": deg.copy(), "kmat": kmat.copy(),
            "sk2": float(sk2), "sum_phiR": float(sum_phiR0), "sc": int(sc),
            "rs": derive_slot_seed_u64(3, n, seed_idx, r + 1),
            "wid": r,
        })
    rng_sw = derive_swap_rng(3, n, seed_idx)
    w_last_end = [0] * K
    w_last_end[0] = 1
    w_last_end[K - 1] = -1

    movie_frames: list[dict] = []
    prev_pts: np.ndarray | None = None
    if capture_movie:
        fr, prev_pts = _capture_movie_frame("init", T0, A, reps[0]["phi"], kmat, prev_pts)
        movie_frames.append(fr)

    total_matter_acc = 0
    pt_swap_prop = 0
    pt_swap_acc = 0
    half_trips_tot = 0
    burn_capture_map = {9: "p1", 19: "p3", 29: "p5", 39: "rx_0400", 51: "rx_0800", 65: "rx_1200", 79: "rx_1600"}
    for ridx in range(FROZEN_REMD_BURN_ROUNDS):
        _, ma_t, sp, sa, ht = run_ghremd_round(
            reps, ridx, FROZEN_REMD_STEPS_PER_ROUND, G_LADDER, T0, 0.0, 0.0,
            0.0, LAM4, GAMMA, ETA, 0, MATTER_PICKS, 0, rng_sw, w_last_end,
        )
        total_matter_acc += ma_t
        pt_swap_prop += sp
        pt_swap_acc += sa
        half_trips_tot += ht
        if capture_movie and ridx in burn_capture_map:
            fr, prev_pts = _capture_movie_frame(burn_capture_map[ridx], T0, A, reps[0]["phi"], kmat, prev_pts)
            movie_frames.append(fr)

    G = nx.from_numpy_array(A)
    d_all = dict(nx.all_pairs_shortest_path_length(G))
    d12_list, p1_list, ple2_list = [], [], []
    eq_matter_acc = 0
    for snap in range(N_EQ_SAMPLES):
        for sub_r in range(FROZEN_SAMPLE_ROUNDS_PER_SNAP):
            _, ma_t, sp, sa, ht = run_ghremd_round(
                reps, FROZEN_REMD_BURN_ROUNDS + FROZEN_SAMPLE_ROUNDS_PER_SNAP * snap + sub_r,
                FROZEN_REMD_STEPS_PER_ROUND, G_LADDER, T0, 0.0, 0.0,
                0.0, LAM4, GAMMA, ETA, 0, MATTER_PICKS, 0, rng_sw, w_last_end,
            )
            eq_matter_acc += ma_t
            total_matter_acc += ma_t
            pt_swap_prop += sp
            pt_swap_acc += sa
            half_trips_tot += ht
        ph0 = reps[0]["phi"]
        if capture_movie and snap in (2, 5, 8, 11, 14, 17, 20, 23, 26, 29):
            fr, prev_pts = _capture_movie_frame(f"eq_{snap + 1:02d}", T0, A, ph0, kmat, prev_pts)
            movie_frames.append(fr)
        p_idx = np.where(ph0 == 1)[0]
        d12 = int(d_all[int(p_idx[0])][int(p_idx[1])])
        d12_list.append(float(d12))
        p1_list.append(1.0 if d12 == 1 else 0.0)
        ple2_list.append(1.0 if d12 <= 2 else 0.0)

    phif = reps[0]["phi"]
    H_ref, _, _, _, R_ref = total_eh_energy(A, S, phif, J_SPIN, LAM4, GAMMA, ETA, G_COUP)
    p_idx_f = np.where(phif == 1)[0]
    row = {
        "arm": "frozen_flat_g475_2p",
        "n": n,
        "seed_idx": seed_idx,
        "n_part": 2,
        "g_coup": G_COUP,
        "do_graph": 0,
        "n_comp_final": 1,
        "all_connected": 1,
        "all_conserved": int(int(np.sum(phif)) == 2),
        "max_inc_err": float(abs(reps[0]["sum_phiR"])),
        "H_final": H_ref,
        "frac_d4": 1.0,
        "deg_matter": 4.0,
        "bulk_rms_kappa": 0.0,
        "tri_ratio": 0.0,
        "tri_final": 0,
        "R_matter": 0.0,
        "R_bulk": 0.0,
        "R_r0": 0.0,
        "R_r1": 0.0,
        "R_r2": 0.0,
        "R_r3plus": 0.0,
        "mean_d12": float(np.mean(d12_list)),
        "mean_P1": float(np.mean(p1_list)),
        "mean_Ple2": float(np.mean(ple2_list)),
        "d12_final": int(d_all[int(p_idx_f[0])][int(p_idx_f[1])]),
        "R_probe": float("nan"),
        "d_well": float("nan"),
        "reeb_1width": float(compute_reeb_1width(G)),
        "d_s_loc_15": float(compute_d_s_loc_15(A)),
        "eq_graph_acc": 0,
        "total_graph_acc": 0,
        "eq_matter_acc": eq_matter_acc,
        "total_matter_acc": total_matter_acc,
        "pt_swap_prop": pt_swap_prop,
        "pt_swap_acc": pt_swap_acc,
        "pt_swap_rate": float(pt_swap_acc) / max(1, pt_swap_prop),
        "full_round_trips": int(half_trips_tot // 2),
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }
    return {
        "key": f"frozen_flat_g475_2p_N{n}_s{seed_idx}",
        "row": row,
        "A": A,
        "S": S,
        "phi": phif,
        "R_vec": R_ref,
        "movie_frames": movie_frames if capture_movie else None,
    }


def run_fixed_curved_probe(
    A_curved: np.ndarray, S_curved: np.ndarray, seed_idx: int, g_coup: float, arm: str, arm_id: int
) -> dict:
    """Direction 2 (G -> M) 5-replica g-H-REMD probe on frozen curved graph from paired coupled_1p_halo."""
    t0 = time.perf_counter()
    n = A_curved.shape[0]
    A = A_curved.copy()
    S = S_curved.copy()
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_nonedge(A)
    R_vec = np.sum(kmat, axis=1)
    max_R = float(np.max(R_vec))
    well_set = [v for v in range(n) if R_vec[v] >= max_R - 1e-9]
    G = nx.from_numpy_array(A)
    d_all = dict(nx.all_pairs_shortest_path_length(G))
    d_well_map = {v: min(d_all[v][w] for w in well_set) for v in range(n)}
    far_v = int(max(range(n), key=lambda v: (d_well_map[v], -v)))
    g_ladder = G_LADDER if g_coup > 0.0 else G_LADDER_NULL

    K = len(g_ladder)
    reps: list[dict] = []
    for r in range(K):
        ph = np.zeros(n, dtype=np.int8)
        ph[far_v] = 1
        reps.append({
            "A": A.copy(), "S": S.copy(), "phi": ph,
            "A2": A2.copy(), "adj": adj.copy(), "deg": deg.copy(), "kmat": kmat.copy(),
            "sk2": float(sk2), "sum_phiR": float(R_vec[far_v]), "sc": int(sc),
            "rs": derive_slot_seed_u64(arm_id, n, seed_idx, r + 1),
            "wid": r,
        })
    rng_sw = derive_swap_rng(arm_id, n, seed_idx)
    w_last_end = [0] * K
    w_last_end[0] = 1
    w_last_end[K - 1] = -1

    total_matter_acc = 0
    pt_swap_prop = 0
    pt_swap_acc = 0
    half_trips_tot = 0
    for ridx in range(FROZEN_REMD_BURN_ROUNDS):
        _, ma_t, sp, sa, ht = run_ghremd_round(
            reps, ridx, FROZEN_REMD_STEPS_PER_ROUND, g_ladder, T0, 0.0, 0.0,
            0.0, LAM4, GAMMA, ETA, 0, MATTER_PICKS, 0, rng_sw, w_last_end,
        )
        total_matter_acc += ma_t
        pt_swap_prop += sp
        pt_swap_acc += sa
        half_trips_tot += ht

    r_obs, d_obs = [], []
    eq_matter_acc = 0
    for snap in range(N_EQ_SAMPLES):
        for sub_r in range(FROZEN_SAMPLE_ROUNDS_PER_SNAP):
            _, ma_t, sp, sa, ht = run_ghremd_round(
                reps, FROZEN_REMD_BURN_ROUNDS + FROZEN_SAMPLE_ROUNDS_PER_SNAP * snap + sub_r,
                FROZEN_REMD_STEPS_PER_ROUND, g_ladder, T0, 0.0, 0.0,
                0.0, LAM4, GAMMA, ETA, 0, MATTER_PICKS, 0, rng_sw, w_last_end,
            )
            eq_matter_acc += ma_t
            total_matter_acc += ma_t
            pt_swap_prop += sp
            pt_swap_acc += sa
            half_trips_tot += ht
        p_cur = int(np.where(reps[0]["phi"] == 1)[0][0])
        r_obs.append(float(R_vec[p_cur]))
        d_obs.append(float(d_well_map[p_cur]))

    phif = reps[0]["phi"]
    H_ref, _, pr_ref, _, R_ref = total_eh_energy(A, S, phif, J_SPIN, LAM4, GAMMA, ETA, g_coup)
    row = {
        "arm": arm,
        "n": n,
        "seed_idx": seed_idx,
        "n_part": 1,
        "g_coup": g_coup,
        "do_graph": 0,
        "n_comp_final": 1,
        "all_connected": 1,
        "all_conserved": int(int(np.sum(phif)) == 1),
        "max_inc_err": float(abs(reps[0]["sum_phiR"] - pr_ref)),
        "H_final": H_ref,
        "frac_d4": float(np.mean(deg == 4)),
        "deg_matter": float(deg[int(np.where(phif == 1)[0][0])]),
        "bulk_rms_kappa": float("nan"),
        "tri_ratio": float("nan"),
        "tri_final": int(np.trace(A.astype(np.int64) @ A.astype(np.int64) @ A.astype(np.int64)) // 6),
        "R_matter": float(np.mean(r_obs)),
        "R_bulk": float(np.mean(R_vec)),
        "R_r0": float(np.mean(r_obs)),
        "R_r1": float("nan"),
        "R_r2": float("nan"),
        "R_r3plus": float("nan"),
        "mean_d12": float("nan"),
        "mean_P1": float("nan"),
        "mean_Ple2": float("nan"),
        "d12_final": -1,
        "R_probe": float(np.mean(r_obs)),
        "d_well": float(np.mean(d_obs)),
        "reeb_1width": float(compute_reeb_1width(G)),
        "d_s_loc_15": float(compute_d_s_loc_15(A)),
        "eq_graph_acc": 0,
        "total_graph_acc": 0,
        "eq_matter_acc": eq_matter_acc,
        "total_matter_acc": total_matter_acc,
        "pt_swap_prop": pt_swap_prop,
        "pt_swap_acc": pt_swap_acc,
        "pt_swap_rate": float(pt_swap_acc) / max(1, pt_swap_prop),
        "full_round_trips": int(half_trips_tot // 2),
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }
    return {
        "key": f"{arm}_N{n}_s{seed_idx}",
        "row": row,
        "A": A,
        "S": S,
        "phi": phif,
        "R_vec": R_ref,
        "movie_frames": None,
    }


def bootstrap_ci(vals: np.ndarray, n_boot: int = 10000, seed: int = 62063251) -> list[float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = vals[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return [float(lo), float(hi)]


def safe_wilcoxon_p(a: np.ndarray, b: np.ndarray) -> float:
    diff = np.asarray(a, dtype=np.float64) - np.asarray(b, dtype=np.float64)
    if np.all(diff == 0.0):
        return 1.0
    return float(wilcoxon(diff, zero_method="wilcox", alternative="two-sided").pvalue)


def evaluate_gates(df: pd.DataFrame) -> dict:
    """Evaluate exact pre-registered H098a, H098b, H098c gates from runs DataFrame."""
    dyn = df[df["do_graph"] == 1]
    c2 = df[df["arm"] == "coupled_2p"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    n0 = df[df["arm"] == "null_g0_2p"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    ff = df[df["arm"] == "frozen_flat_g475_2p"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    c1 = df[df["arm"] == "coupled_1p_halo"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    fw = df[df["arm"] == "fixed_curved_well_probe"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    fg = df[df["arm"] == "fixed_curved_g0_probe"].sort_values(["n", "seed_idx"]).reset_index(drop=True)

    c2_36, c2_48 = c2[c2["n"] == 36], c2[c2["n"] == 48]
    n0_36, n0_48 = n0[n0["n"] == 36], n0[n0["n"] == 48]
    ff_36, ff_48 = ff[ff["n"] == 36], ff[ff["n"] == 48]

    # H098a
    s1_int = bool(
        len(dyn) == 46
        and int(dyn["all_connected"].sum()) == 46
        and int(dyn["all_conserved"].sum()) == 46
        and float(dyn["max_inc_err"].max()) < 1e-10
    )
    s2_bulk = bool(
        all(
            float(sub["frac_d4"].mean()) >= 0.90
            and 3.70 <= float(sub["deg_matter"].mean()) <= 4.30
            and float(sub["bulk_rms_kappa"].mean()) <= 0.16
            and float(sub["tri_ratio"].mean()) < 0.05
            for sub in (c2_36, c2_48)
        )
    )
    wins_Rm = int(np.sum(c2["R_matter"].to_numpy() > n0["R_matter"].to_numpy()))
    p_Rm = float(binomtest(wins_Rm, len(c2), 0.5, alternative="two-sided").pvalue)
    s3_dir1 = bool(
        all(
            float(sub["R_matter"].mean()) >= 0.50
            and float((sub["R_matter"] - sub["R_bulk"]).mean()) >= 0.55
            for sub in (c2_36, c2_48)
        )
        and wins_Rm >= 17
        and p_Rm < 0.001
    )
    halo_mono = int(
        np.sum(
            (c1["R_r0"].to_numpy() > 0.0)
            & (c1["R_r0"].to_numpy() > c1["R_r1"].to_numpy())
            & (c1["R_r1"].to_numpy() > c1["R_bulk"].to_numpy())
        )
    )
    p_halo = float(binomtest(halo_mono, len(c1), 0.5, alternative="two-sided").pvalue)
    s4_halo = bool(
        float(c1["R_r0"].mean()) >= 0.55
        and float((c1["R_r1"] - c1["R_bulk"]).mean()) >= 0.10
        and halo_mono >= 9
        and p_halo < 0.025
    )

    # H098b
    wins_dir2 = int(
        np.sum(
            (fw["R_probe"].to_numpy() > fg["R_probe"].to_numpy())
            & (fw["d_well"].to_numpy() < fg["d_well"].to_numpy())
        )
    )
    p_dir2 = float(binomtest(wins_dir2, len(fw), 0.5, alternative="two-sided").pvalue)
    s1_dir2 = bool(
        float(fw["R_probe"].mean()) >= 0.50
        and float(fw["d_well"].mean()) <= 1.20
        and float(fg["d_well"].mean()) >= 2.20
        and wins_dir2 == 10
        and p_dir2 < 0.002
    )
    s2_flat_null = bool(
        all(
            abs(float(sub["mean_d12"].mean()) - TORUS_BASELINES[sz]["d_unif"]) <= 0.25
            and abs(float(sub["mean_P1"].mean()) - TORUS_BASELINES[sz]["p1_unif"]) <= 0.05
            for sz, sub in ((36, ff_36), (48, ff_48))
        )
    )

    # H098c
    c2_d12 = c2["mean_d12"].to_numpy()
    n0_d12 = n0["mean_d12"].to_numpy()
    ff_d12 = ff["mean_d12"].to_numpy()
    wins_d12_n0 = int(np.sum(c2_d12 < n0_d12))
    wins_d12_ff = int(np.sum(c2_d12 < ff_d12))
    p_d12_n0 = float(binomtest(wins_d12_n0, len(c2), 0.5, alternative="two-sided").pvalue)
    p_d12_ff = float(binomtest(wins_d12_ff, len(c2), 0.5, alternative="two-sided").pvalue)
    pw_d12_n0 = safe_wilcoxon_p(c2_d12, n0_d12)
    pw_d12_ff = safe_wilcoxon_p(c2_d12, ff_d12)

    ci_c2_d12 = bootstrap_ci(c2_d12, seed=62063251)
    ci_n0_d12 = bootstrap_ci(n0_d12, seed=62063252)
    ci_ff_d12 = bootstrap_ci(ff_d12, seed=62063253)

    s1_attr = bool(
        float(c2_36["mean_d12"].mean()) <= 2.10
        and float(n0_36["mean_d12"].mean()) >= 2.60
        and float(ff_36["mean_d12"].mean()) >= 2.80
        and float(c2_48["mean_d12"].mean()) <= 2.30
        and float(n0_48["mean_d12"].mean()) >= 2.90
        and float(ff_48["mean_d12"].mean()) >= 3.20
        and wins_d12_n0 >= 14
        and p_d12_n0 < 0.035
        and pw_d12_n0 < 0.005
        and wins_d12_ff >= 14
        and p_d12_ff < 0.035
        and pw_d12_ff < 0.005
        and ci_c2_d12[1] < ci_n0_d12[0]
        and ci_c2_d12[1] < ci_ff_d12[0]
    )

    c2_p1, n0_p1, ff_p1 = c2["mean_P1"].to_numpy(), n0["mean_P1"].to_numpy(), ff["mean_P1"].to_numpy()
    c2_p2, n0_p2, ff_p2 = c2["mean_Ple2"].to_numpy(), n0["mean_Ple2"].to_numpy(), ff["mean_Ple2"].to_numpy()
    wins_p1_n0 = int(np.sum(c2_p1 > n0_p1))
    wins_p1_ff = int(np.sum(c2_p1 > ff_p1))
    p_p1_n0 = float(binomtest(wins_p1_n0, len(c2), 0.5, alternative="two-sided").pvalue)
    p_p1_ff = float(binomtest(wins_p1_ff, len(c2), 0.5, alternative="two-sided").pvalue)
    pw_p1_n0 = safe_wilcoxon_p(c2_p1, n0_p1)
    pw_p1_ff = safe_wilcoxon_p(c2_p1, ff_p1)

    wins_ple2_n0 = int(np.sum(c2_p2 > n0_p2))
    wins_ple2_ff = int(np.sum(c2_p2 > ff_p2))
    p_ple2_n0 = float(binomtest(wins_ple2_n0, len(c2), 0.5, alternative="two-sided").pvalue)
    p_ple2_ff = float(binomtest(wins_ple2_ff, len(c2), 0.5, alternative="two-sided").pvalue)
    pw_ple2_n0 = safe_wilcoxon_p(c2_p2, n0_p2)
    pw_ple2_ff = safe_wilcoxon_p(c2_p2, ff_p2)

    s2_bind = bool(
        all(
            float(sc2["mean_P1"].mean()) >= 0.55
            and float(sc2["mean_P1"].mean()) >= 4.0 * max(1e-9, float(sn0["mean_P1"].mean()))
            and float(sc2["mean_P1"].mean()) >= 4.0 * max(1e-9, float(sff["mean_P1"].mean()))
            and float(sc2["mean_Ple2"].mean()) >= 0.65
            for sc2, sn0, sff in ((c2_36, n0_36, ff_36), (c2_48, n0_48, ff_48))
        )
        and wins_p1_n0 >= 14
        and p_p1_n0 < 0.035
        and pw_p1_n0 < 0.005
        and wins_p1_ff >= 14
        and p_p1_ff < 0.035
        and pw_p1_ff < 0.005
        and wins_ple2_n0 >= 14
        and p_ple2_n0 < 0.035
        and pw_ple2_n0 < 0.005
        and wins_ple2_ff >= 14
        and p_ple2_ff < 0.035
        and pw_ple2_ff < 0.005
    )

    s3_active = bool(
        int((c2["eq_graph_acc"] > 0).sum()) == 18
        and int((c2["total_matter_acc"] > 0).sum()) == 18
        and int((c2["pt_swap_acc"] > 0).sum()) == 18
    )

    return {
        "H098a": {
            "pass": bool(s1_int and s2_bulk and s3_dir1 and s4_halo),
            "subchecks": {
                "s1_integrity": s1_int,
                "s2_bulk_flatness": s2_bulk,
                "s3_dir1_well": s3_dir1,
                "s4_single_mass_halo": s4_halo,
            },
            "stats": {
                "wins_R_matter_vs_null": wins_Rm,
                "p_R_matter_vs_null": p_Rm,
                "halo_monotonic_wins": halo_mono,
                "p_halo_monotonic": p_halo,
                "max_inc_err_dyn": float(dyn["max_inc_err"].max()),
            },
        },
        "H098b": {
            "pass": bool(s1_dir2 and s2_flat_null),
            "subchecks": {
                "s1_dir2_capture": s1_dir2,
                "s2_frozen_flat_zero_force": s2_flat_null,
            },
            "stats": {
                "wins_dir2_both": wins_dir2,
                "p_dir2_both": p_dir2,
                "ff36_d12": float(ff_36["mean_d12"].mean()),
                "ff48_d12": float(ff_48["mean_d12"].mean()),
            },
        },
        "H098c": {
            "pass": bool(s1_attr and s2_bind and s3_active),
            "subchecks": {
                "s1_pair_attraction": s1_attr,
                "s2_binding_enhancement": s2_bind,
                "s3_active_coevolution": s3_active,
            },
            "stats": {
                "wins_d12_vs_null": wins_d12_n0,
                "p_d12_vs_null": p_d12_n0,
                "pw_d12_vs_null": pw_d12_n0,
                "wins_d12_vs_frozen": wins_d12_ff,
                "p_d12_vs_frozen": p_d12_ff,
                "pw_d12_vs_frozen": pw_d12_ff,
                "wins_P1_vs_null": wins_p1_n0,
                "p_P1_vs_null": p_p1_n0,
                "pw_P1_vs_null": pw_p1_n0,
                "wins_P1_vs_frozen": wins_p1_ff,
                "p_P1_vs_frozen": p_p1_ff,
                "pw_P1_vs_frozen": pw_p1_ff,
                "wins_Ple2_vs_null": wins_ple2_n0,
                "p_Ple2_vs_null": p_ple2_n0,
                "pw_Ple2_vs_null": pw_ple2_n0,
                "wins_Ple2_vs_frozen": wins_ple2_ff,
                "p_Ple2_vs_frozen": p_ple2_ff,
                "pw_Ple2_vs_frozen": pw_ple2_ff,
                "ci_coupled_d12": ci_c2_d12,
                "ci_null_d12": ci_n0_d12,
                "ci_frozen_d12": ci_ff_d12,
            },
        },
    }


def _warmup_numba() -> None:
    A = make_canonical_torus(36)[:6, :6].copy()
    for i in range(6):
        A[i, (i + 1) % 6] = A[(i + 1) % 6, i] = 1
    S = np.ones((1, 6), dtype=np.int8)
    phi = np.array([1, 0, 0, 1, 0, 0], dtype=np.int8)
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_nonedge(A)
    pr = float(np.dot(phi.astype(np.float64), np.sum(kmat, axis=1)))
    _run_stage_eh_local_numba(
        S, phi, A, A2, adj, deg, kmat, sk2, pr, sc,
        J_SPIN, LAM4, GAMMA, ETA, G_COUP, 1.0, 20, 2, 2, 1, 0.3, 0.3, np.uint64(1),
    )


ARM_SUMMARY_COLS = (
    "frac_d4", "deg_matter", "bulk_rms_kappa", "tri_ratio",
    "R_matter", "R_bulk", "R_r0", "R_r1", "R_r2", "R_r3plus",
    "mean_d12", "mean_P1", "mean_Ple2", "R_probe", "d_well",
    "reeb_1width", "d_s_loc_15", "pt_swap_rate", "full_round_trips",
)


def main() -> None:
    t_start = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Warming up cached Numba strictly local g-H-REMD Einstein-Hilbert kernel...", flush=True)
    _warmup_numba()

    dynamic_tasks: list[dict] = []
    for n, n_seeds in ((36, 10), (48, 8)):
        for s in range(n_seeds):
            dynamic_tasks.append({
                "arm": "coupled_2p", "arm_id": 1, "n": n, "seed_idx": s,
                "n_part": 2, "g_coup": G_COUP, "capture_movie": (n == 36 and s == 0),
            })
            dynamic_tasks.append({
                "arm": "null_g0_2p", "arm_id": 2, "n": n, "seed_idx": s,
                "n_part": 2, "g_coup": 0.0, "capture_movie": (n == 36 and s == 0),
            })
    for s in range(10):
        dynamic_tasks.append({
            "arm": "coupled_1p_halo", "arm_id": 4, "n": 36, "seed_idx": s,
            "n_part": 1, "g_coup": G_COUP, "capture_movie": (s == 0),
        })

    print(f"Running {len(dynamic_tasks)} dynamic 5-replica g-H-REMD trajectories across max_workers=4...", flush=True)
    dyn_results: list[dict] = []
    with ProcessPoolExecutor(max_workers=4) as ex:
        for res in ex.map(run_dynamic_trajectory, dynamic_tasks):
            dyn_results.append(res)

    print("Running 18 frozen-flat controls and 20 frozen curved-well g-H-REMD probes...", flush=True)
    all_results: list[dict] = list(dyn_results)
    for n, n_seeds in ((36, 10), (48, 8)):
        for s in range(n_seeds):
            all_results.append(run_frozen_flat_control(n, s, capture_movie=(n == 36 and s == 0)))

    halo_map = {
        r["row"]["seed_idx"]: (r["A"], r["S"])
        for r in dyn_results
        if r["row"]["arm"] == "coupled_1p_halo"
    }
    for s in range(10):
        A_c, S_c = halo_map[s]
        all_results.append(run_fixed_curved_probe(A_c, S_c, s, G_COUP, "fixed_curved_well_probe", 5))
        all_results.append(run_fixed_curved_probe(A_c, S_c, s, 0.0, "fixed_curved_g0_probe", 6))

    df = pd.DataFrame([r["row"] for r in all_results])
    df = df.sort_values(["arm", "n", "seed_idx"]).reset_index(drop=True)
    df.to_csv(OUT_DIR / "runs.csv", index=False)

    npz_payload: dict[str, np.ndarray] = {}
    movie_payload: dict[str, list[dict]] = {}
    for r in all_results:
        k = r["key"]
        npz_payload[f"{k}__A"] = r["A"].astype(np.int8)
        npz_payload[f"{k}__S"] = r["S"].astype(np.int8)
        npz_payload[f"{k}__phi"] = r["phi"].astype(np.int8)
        npz_payload[f"{k}__R"] = r["R_vec"].astype(np.float64)
        if r["movie_frames"] is not None:
            movie_payload[k] = r["movie_frames"]
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_payload)
    (OUT_DIR / "movie_trajectories.json").write_text(json.dumps(movie_payload), encoding="utf-8")

    arm_summary: dict[str, dict] = {}
    for (arm, n), grp in df.groupby(["arm", "n"]):
        entry: dict[str, float | int | None] = {"n_runs": int(len(grp))}
        for col in ARM_SUMMARY_COLS:
            vals = grp[col].dropna()
            entry[col] = float(vals.mean()) if len(vals) > 0 else None
        arm_summary[f"{arm}_N{int(n)}"] = entry

    gates = evaluate_gates(df)
    wall_s = round(time.perf_counter() - t_start, 2)
    summary = {
        "experiment": "EXP-062c",
        "seed_stream": list(SEED_STREAM),
        "params": {
            "J": J_SPIN,
            "lam4": LAM4,
            "gamma": GAMMA,
            "eta": ETA,
            "g_coup": G_COUP,
            "T0": T0,
            "g_ladder": list(G_LADDER),
            "p2_remd": P2_REMD,
            "p3_remd": P3_REMD,
            "spin_picks": SPIN_PICKS,
            "matter_picks": MATTER_PICKS,
            "remd_burn_rounds": REMD_BURN_ROUNDS,
            "remd_burn_steps_per_round": REMD_BURN_STEPS_PER_ROUND,
            "n_eq_samples": N_EQ_SAMPLES,
            "remd_sample_rounds_per_snap": REMD_SAMPLE_ROUNDS_PER_SNAP,
            "remd_sample_steps_per_round": REMD_SAMPLE_STEPS_PER_ROUND,
            "wolff_every": 0,
        },
        "n_total_runs": int(len(df)),
        "wall_seconds": wall_s,
        "arm_summary": arm_summary,
        "gates": gates,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\nEXP-062c complete in {wall_s:.2f}s ({len(df)} total trajectories).")
    for gname in ("H098a", "H098b", "H098c"):
        ginfo = gates[gname]
        print(f"  {gname}: {'PASS' if ginfo['pass'] else 'FAIL'} | subchecks={ginfo['subchecks']}")


if __name__ == "__main__":
    main()
