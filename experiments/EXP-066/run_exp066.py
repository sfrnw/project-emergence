"""EXP-066: Genuine Continuous All-to-All Plaquette Self-Wiring & Strictly Local
Edge-Retaining 2D Emergence (N = 48, 64; n = 8 Paired Dense Starts; 3 Arms = 48 Runs).

Unified coordinate-free, target-degree-free, connectivity-free, S_N-equivariant Phase-1
continuous functional on (S, W) in {-1, +1}^N x [0, 1]^{N x N} (symmetric, zero diagonal):

    E_phase1(S, W; tau) = -J sum_{i<j} W_ij S_i S_j
                          + (alpha/2) sum_i (d_i^2 - sum_j W_ij^2)
                          + eta sum_{u<v} max(0, (W^2)_uv - 2)^2
                          + beta sum_{u<v} W_uv * Phi(P3(W)_uv)
                          + tau sum_{i<j} W_ij (1 - W_ij),

where P3(W)_uv = (W^3)_uv - W_uv * (s_u + s_v - W_uv^2) (s_i = sum_k W_ik^2) is the exact
continuous simple 3-path sum and Phi(z) = (z - 2)^2 / (1 + (z - 2)^2) in [0, 1).

Phase 2 is 100% strictly local radius-<=3 rewiring (L2 + L3 + LS + radius-1 single-spin
heat-bath; ZERO global edge add/delete, ZERO global 2-switches, ZERO Tarjan/BFS,
ZERO Wolff clusters, ZERO target-degree integer 4) starting cool directly from (S1, A1).

Pre-registered in experiments/EXP-066/SPECIFICATION.md (commit f66a9a8).
Companion Proposed Theorem: mathematics/proofs/continuous_plaquette_locality_theorem.md
Lean 4.37.1 machine-verified core: mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean
Fresh disjoint seed stream: np.random.SeedSequence([66066, 131]).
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
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix
from scipy.stats import binomtest

from emergence.layout3d import packed, positions
import surface as a01_surface

OUT_DIR = ROOT / "results" / "EXP-066"
SEED_STREAM = (66066, 131)
N_LIST = (48, 64)
N_SEEDS = 8
MAX_WORKERS = 4
SPIN_PICKS_PER_STEP = 4
SHUF_REPS = 10
MILP_TIME_LIMIT = 40.0

# Phase-1 homotopy constants (frozen in SPECIFICATION.md f66a9a8)
P1_N_ORG = 140
P1_N_RAMP = 60
P1_TAU_ORG = 20.0
P1_TAU_HI = 350.0
P1_LR0 = 0.012
P1_POLISH_MAX = 250

# Phase-2 zero-target-4 strictly local Hamiltonian constants
P2_ALPHA = 4.0
P2_GAMMA = 10.0
P2_ETA = 2.0

# (arm_name, J1, alpha1, eta1, beta1, J2)
ARMS: list[tuple[str, float, float, float, float, float]] = [
    ("af_plaq_local", -112.0, 14.0, 4.0, 45.0, -28.0),
    ("af_ablate_b0", -98.0, 14.0, 4.0, 0.0, -28.0),
    ("hebb_pos_plaq", +112.0, 14.0, 4.0, 45.0, +28.0),
]


def build_phase2_schedule(n: int) -> list[tuple[str, float, int, float, float]]:
    """Exact pre-registered cool strictly-local Phase-2 schedule (SPECIFICATION.md f66a9a8)."""
    if n == 48:
        return [
            ("p2_s1", 0.14, 3500, 0.12, 0.28),
            ("p2_s2", 0.09, 4000, 0.08, 0.22),
            ("p2_final", 0.04, 3500, 0.04, 0.12),
        ]
    if n == 64:
        return [
            ("p2_s1", 0.14, 4550, 0.12, 0.28),
            ("p2_s2", 0.09, 5200, 0.08, 0.22),
            ("p2_final", 0.04, 4550, 0.04, 0.12),
        ]
    raise ValueError(f"Unsupported N={n}")


def make_all_to_all_start(n: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Dense noisy all-to-all continuous weights W_ij(0) ~ Uniform(0.4, 0.6) on ALL pairs,
    zero diagonal, symmetric, plus uniform random spins S(0) in {-1, +1}^N.
    """
    iu, iv = np.triu_indices(n, k=1)
    vals = rng.uniform(0.4, 0.6, size=len(iu))
    W0 = np.zeros((n, n), dtype=np.float64)
    W0[iu, iv] = vals
    W0[iv, iu] = vals
    S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, n))
    return W0, S0


def compute_p3_matrix(W: np.ndarray) -> np.ndarray:
    """Exact continuous simple 3-path matrix P3(W)_uv = (W^3)_uv - W_uv(s_u + s_v - W_uv^2)."""
    W2 = W @ W
    W3 = W2 @ W
    s_vec = np.sum(W * W, axis=1)
    P3 = W3 - W * (s_vec[:, None] + s_vec[None, :] - W * W)
    np.fill_diagonal(P3, 0.0)
    return P3


def energy_and_grad_phase1(
    S: np.ndarray,
    W: np.ndarray,
    J: float,
    alpha: float,
    eta: float,
    tau: float,
    beta: float,
) -> tuple[float, np.ndarray]:
    """Exact continuous Phase-1 energy E_phase1(S, W; tau) and exact analytical gradient
    with respect to unordered pair variables W_ij (i < j), returned as symmetric zero-diag matrix.
    """
    n = W.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    s0 = S[0].astype(np.float64) if S.ndim == 2 else S.astype(np.float64)
    ws = W[iu, iv]
    d = W.sum(axis=1)
    W2 = W @ W

    e_spin = float(-J * np.sum(ws * s0[iu] * s0[iv]))
    e_wedge = float(0.5 * alpha * np.sum(d * d - np.sum(W * W, axis=1)))
    ex = np.maximum(0.0, W2[iu, iv] - 2.0)
    e_cong = float(eta * np.sum(ex * ex))
    e_bin = float(tau * np.sum(ws * (1.0 - ws)))

    C = np.maximum(0.0, W2 - 2.0)
    np.fill_diagonal(C, 0.0)
    CW = C @ W
    grad = (
        -J * np.outer(s0, s0)
        + alpha * (d[:, None] + d[None, :] - 2.0 * W)
        + 2.0 * eta * (CW + CW.T)
        + tau * (1.0 - 2.0 * W)
    )

    e_p3 = 0.0
    if beta != 0.0:
        W3 = W2 @ W
        s_vec = np.sum(W * W, axis=1)
        P3 = W3 - W * (s_vec[:, None] + s_vec[None, :] - W * W)
        np.fill_diagonal(P3, 0.0)
        diff = P3 - 2.0
        denom = 1.0 + diff * diff
        Phi = (diff * diff) / denom
        np.fill_diagonal(Phi, 0.0)
        e_p3 = float(beta * np.sum(W[iu, iv] * Phi[iu, iv]))

        dPhi = (2.0 * diff) / (denom * denom)
        np.fill_diagonal(dPhi, 0.0)
        Q = W * dPhi
        np.fill_diagonal(Q, 0.0)
        QW2 = Q @ W2
        WQW = W @ Q @ W
        r_vec = np.sum(Q * W, axis=1)
        g_p3 = (
            Phi
            + (QW2 + QW2.T + WQW)
            - Q * (s_vec[:, None] + s_vec[None, :] - 3.0 * W * W)
            - 2.0 * W * (r_vec[:, None] + r_vec[None, :])
        )
        np.fill_diagonal(g_p3, 0.0)
        grad += beta * g_p3

    np.fill_diagonal(grad, 0.0)
    return float(e_spin + e_wedge + e_cong + e_bin + e_p3), grad


def continuous_phase1(
    W0: np.ndarray,
    S0: np.ndarray,
    J: float,
    alpha: float,
    eta: float,
    beta: float,
    rng: np.random.Generator | None,
    n_org: int = P1_N_ORG,
    n_ramp: int = P1_N_RAMP,
    tau_org: float = P1_TAU_ORG,
    tau_hi: float = P1_TAU_HI,
    record_snaps: bool = False,
) -> tuple[np.ndarray, np.ndarray, float, list[tuple[str, np.ndarray, np.ndarray]]]:
    """Continuous all-to-all self-wiring on [0, 1]^{N(N-1)/2} -> exact binary hypercube {0, 1}.
    If rng is None, spins S are held fixed (deterministic pure gradient flow for unit tests).
    """
    n = W0.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    W = W0.copy().astype(np.float64)
    np.fill_diagonal(W, 0.0)
    S = S0.copy().astype(np.int8)
    snaps: list[tuple[str, np.ndarray, np.ndarray]] = []
    if record_snaps:
        snaps.append(("p1_init_all2all", W.copy(), S.copy()))

    tot = n_org + n_ramp
    for sw in range(tot):
        frac = sw / max(1, tot - 1)
        T_s = 8.0 * ((0.35 / 8.0) ** frac)
        if rng is not None and J != 0.0:
            order = rng.permutation(n)
            for _ in range(3):
                for vi in order:
                    h = float(np.dot(W[vi], S[0]))
                    x = 2.0 * J * h / T_s
                    if x >= 0.0:
                        p_plus = 1.0 / (1.0 + math.exp(-x))
                    else:
                        ex = math.exp(x)
                        p_plus = ex / (1.0 + ex)
                    S[0, vi] = 1 if rng.random() < p_plus else -1

        if sw < n_org:
            tau_cur = tau_org * (sw / max(1, n_org - 1))
        else:
            r = (sw - n_org) / max(1, n_ramp - 1)
            tau_cur = tau_org + (tau_hi - tau_org) * (r * r)

        lr = P1_LR0 * (1.0 - 0.50 * frac)
        max_dx = 0.05 if sw < n_org else 0.025
        for _g in range(5):
            _, grad = energy_and_grad_phase1(S, W, J, alpha, eta, tau_cur, beta)
            gmax = float(np.max(np.abs(grad)))
            if gmax > 0.0:
                step = lr if gmax * lr <= max_dx else max_dx / gmax
                W = np.clip(W - step * grad, 0.0, 1.0)
                W = 0.5 * (W + W.T)
                np.fill_diagonal(W, 0.0)

        if record_snaps and sw in (19, 59, 119):
            snaps.append((f"p1_sw{sw + 1}", W.copy(), S.copy()))

    # Exact Lyapunov-monotone backtracking projected gradient polish at tau = tau_hi
    for _p in range(P1_POLISH_MAX):
        nb = float(np.max(np.minimum(W[iu, iv], 1.0 - W[iu, iv])))
        if nb < 1e-12:
            break
        mask_f = (W > 0.0) & (W < 1.0)
        if not np.any(mask_f):
            break
        e0, grad = energy_and_grad_phase1(S, W, J, alpha, eta, tau_hi, beta)
        gf = grad * mask_f
        gmax = float(np.max(np.abs(gf)))
        if gmax <= 1e-12:
            break
        step = 0.01 if gmax * 0.01 <= 0.04 else 0.04 / gmax
        accepted = False
        for _bt in range(10):
            W_try = np.clip(W - step * gf, 0.0, 1.0)
            W_try = 0.5 * (W_try + W_try.T)
            np.fill_diagonal(W_try, 0.0)
            e1, _ = energy_and_grad_phase1(S, W_try, J, alpha, eta, tau_hi, beta)
            if e1 <= e0 + 1e-12:
                W = W_try
                accepted = True
                break
            step *= 0.5
        if not accepted:
            break

    max_nonbin = float(np.max(np.minimum(W[iu, iv], 1.0 - W[iu, iv])))
    if record_snaps:
        snaps.append(("p1_binary", W.copy(), S.copy()))
    return W, S, max_nonbin, snaps


# ---- Self-contained cached Numba kernels for 100% strictly local radius<=3 Phase 2 ----
# ZERO global edge add/delete, ZERO global 2-switches, ZERO Tarjan/BFS, ZERO target-4 integer.

@njit(cache=True)
def _rng_next(state: np.uint64) -> tuple[np.uint64, np.uint64]:
    s = np.uint64(state)
    s ^= s >> np.uint64(12)
    s ^= s << np.uint64(25)
    s ^= s >> np.uint64(27)
    r = s * np.uint64(2685821657736338717)
    return s, r


@njit(cache=True)
def _rng_u01(state: np.uint64) -> tuple[np.uint64, float]:
    s, r = _rng_next(np.uint64(state))
    u = float(np.uint64(r) >> np.uint64(11)) * (1.0 / 9007199254740992.0)
    return s, u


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
        mu_u = du * dv if w == u else (dv if A[u, w] != 0 else 0)
        mu_v = du * dv if w == v else (du if A[v, w] != 0 else 0)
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
        tail = 1
        queue[0] = SRC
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


@njit(cache=True)
def _exact_orc_edge_fast(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray, u: int, v: int
) -> float:
    du = int(deg[u])
    dv = int(deg[v])
    if du == dv and du <= 4:
        x0 = -1; x1 = -1; x2 = -1; kl = 0
        for i in range(du):
            w = adj[u, i]
            if w != v and A[v, w] == 0:
                if kl == 0: x0 = w
                elif kl == 1: x1 = w
                else: x2 = w
                kl += 1
        y0 = -1; y1 = -1; y2 = -1; kr = 0
        for j in range(dv):
            w = adj[v, j]
            if w != u and A[u, w] == 0:
                if kr == 0: y0 = w
                elif kr == 1: y1 = w
                else: y2 = w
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
            m0 = c00 + c11; m1 = c01 + c10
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
            if s < best: best = s
            s = c01 + c10 + c22
            if s < best: best = s
            s = c01 + c12 + c20
            if s < best: best = s
            s = c02 + c10 + c21
            if s < best: best = s
            s = c02 + c11 + c20
            if s < best: best = s
            tot = (du - 1) + best
        return 1.0 - float(tot) / float(2 * du)

    if A2[u, v] == 0:
        if du > dv:
            u, v = v, u
            du, dv = dv, du
        ok = True
        M = 0
        for i in range(du):
            x = adj[u, i]
            if x == v:
                continue
            deg_x = 0
            for j in range(dv):
                y = adj[v, j]
                if y == u:
                    continue
                if A[x, y] != 0:
                    deg_x += 1
                    if deg_x > 1:
                        ok = False
                        break
                    M += 1
                elif A2[x, y] > 0:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            for j in range(dv):
                y = adj[v, j]
                if y == u:
                    continue
                deg_y = 0
                for i in range(du):
                    x = adj[u, i]
                    if x == v:
                        continue
                    if A[x, y] != 0:
                        deg_y += 1
                        if deg_y > 1:
                            ok = False
                            break
                if not ok:
                    break
        if ok:
            return (1.0 / float(du)) + (float(1 + M) / float(dv)) - 1.0

    return _exact_orc_edge_int_mcf(A, A2, deg, u, v)


@njit(cache=True)
def _compute_full_state_fast(
    A: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, float, int, int]:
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
                k = _exact_orc_edge_fast(A, A2, adj, deg, i, j)
                kmat[i, j] = k
                kmat[j, i] = k
                sum_k2 += k * k
                m_edges += 1
    return A2, adj, deg, kmat, sum_k2, sum_cong, m_edges


@njit(cache=True)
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


@njit(cache=True)
def _eval_local_orc_delta(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray,
    kmat: np.ndarray, u_list: np.ndarray, n_u: int, seen_e: np.ndarray,
    stamp: int, rem_u: np.ndarray, rem_v: np.ndarray, n_rem: int,
    aff_u: np.ndarray, aff_v: np.ndarray, aff_k: np.ndarray,
) -> tuple[float, int]:
    n_aff = 0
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
                nk = _exact_orc_edge_fast(A, A2, adj, deg, a, b)
                ok = kmat[a, b]
                d_k2 += nk * nk - ok * ok
                aff_u[n_aff] = a
                aff_v[n_aff] = b
                aff_k[n_aff] = nk
                n_aff += 1
    return d_k2, n_aff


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
    alpha_w: float,
    gamma: float,
    eta: float,
    T: float,
    n_steps: int,
    spin_picks: int,
    p_2hop: float,
    p_3hop: float,
    seed_u64: np.uint64,
) -> tuple[float, int, int, int, int, int, np.uint64]:
    """100% strictly local radius-<=3 kernel (L2 + L3 + LS + radius-1 single-spin heat-bath).
    ZERO Tarjan/BFS, ZERO global pair add/del, ZERO global 2-switch, ZERO global |E| Hastings
    factor (exact Q == Q', Theorem 20), ZERO cluster flips, ZERO target-degree integer.
    Returns (sum_k2, sum_cong, acc_add, acc_del, acc_ls, prop_total, next_seed).
    """
    q = S.shape[0]
    n = A.shape[0]
    m_max = n * (n - 1) // 2
    inv_T = 1.0 / T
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
    prop_count = 0
    p_cut_3hop = p_2hop + p_3hop

    for _step_idx in range(n_steps):
        if J != 0.0:
            for _sp in range(spin_picks):
                state, rv = _rng_next(state)
                vi = int(np.int64(rv % np.uint64(n)))
                dvi = deg[vi]
                for al in range(q):
                    h = 0
                    for k in range(dvi):
                        h += S[al, adj[vi, k]]
                    x = 2.0 * J * float(h) * inv_T
                    if x >= 0.0:
                        p_plus = 1.0 / (1.0 + math.exp(-x))
                    else:
                        ex = math.exp(x)
                        p_plus = ex / (1.0 + ex)
                    state, u01 = _rng_u01(state)
                    S[al, vi] = 1 if u01 < p_plus else -1

        state, u_move = _rng_u01(state)
        if u_move < p_cut_3hop:
            if u_move < p_2hop:
                # L2: 2-hop wedge toggle around random center z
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
                # L3: 3-hop path toggle u - z1 - z2 - v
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
            dot = 0
            if J != 0.0:
                for al in range(q):
                    dot += S[al, u] * S[al, v]
            du0 = deg[u]
            dv0 = deg[v]
            if A[u, v] == 0:
                d_spin = -J * float(dot)
                d_wedge = alpha_w * float(du0 + dv0)
                d_cong = _toggle_fast(A, A2, adj, deg, u, v, 1)
                if gamma != 0.0:
                    d_k2, n_aff = _eval_local_orc_delta(
                        A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 0, aff_u, aff_v, aff_k
                    )
                else:
                    d_k2 = 0.0; n_aff = 0
                dH = d_spin + d_wedge + gamma * d_k2 + eta * float(d_cong)
                accept = dH <= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(-dH * inv_T)
                if accept:
                    sum_cong += d_cong
                    if gamma != 0.0:
                        sum_k2 += d_k2
                        for idx in range(n_aff):
                            ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                            kmat[ai, bi] = ki; kmat[bi, ai] = ki
                    acc_add += 1
                else:
                    _toggle_fast(A, A2, adj, deg, u, v, -1)
            else:
                d_spin = J * float(dot)
                d_wedge = -alpha_w * float((du0 - 1) + (dv0 - 1))
                d_cong = _toggle_fast(A, A2, adj, deg, u, v, -1)
                rem_u[0] = u; rem_v[0] = v
                if gamma != 0.0:
                    d_k2, n_aff = _eval_local_orc_delta(
                        A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 1, aff_u, aff_v, aff_k
                    )
                else:
                    d_k2 = 0.0; n_aff = 0
                dH = d_spin + d_wedge + gamma * d_k2 + eta * float(d_cong)
                accept = dH <= 0.0
                if not accept:
                    state, u01 = _rng_u01(state)
                    accept = u01 < math.exp(-dH * inv_T)
                if accept:
                    sum_cong += d_cong
                    if gamma != 0.0:
                        sum_k2 += d_k2
                        kmat[u, v] = 0.0; kmat[v, u] = 0.0
                        for idx in range(n_aff):
                            ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                            kmat[ai, bi] = ki; kmat[bi, ai] = ki
                    acc_del += 1
                else:
                    _toggle_fast(A, A2, adj, deg, u, v, 1)
        else:
            # LS: strictly local radius-2 z-switch around center z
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
            prop_count += 1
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
            d_spin = 0.0
            if J != 0.0:
                dd = 0
                for al in range(q):
                    dd += (
                        S[al, u] * S[al, x] + S[al, v] * S[al, y]
                        - S[al, u] * S[al, v] - S[al, x] * S[al, y]
                    )
                d_spin = -J * float(dd)
            d_cong = (
                _toggle_fast(A, A2, adj, deg, u, v, -1)
                + _toggle_fast(A, A2, adj, deg, x, y, -1)
                + _toggle_fast(A, A2, adj, deg, u, x, 1)
                + _toggle_fast(A, A2, adj, deg, v, y, 1)
            )
            rem_u[0] = u; rem_v[0] = v; rem_u[1] = x; rem_v[1] = y
            if gamma != 0.0:
                d_k2, n_aff = _eval_local_orc_delta(
                    A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 2, aff_u, aff_v, aff_k
                )
            else:
                d_k2 = 0.0; n_aff = 0
            dH = d_spin + gamma * d_k2 + eta * float(d_cong)
            accept = dH <= 0.0
            if not accept:
                state, u01 = _rng_u01(state)
                accept = u01 < math.exp(-dH * inv_T)
            if accept:
                sum_cong += d_cong
                if gamma != 0.0:
                    sum_k2 += d_k2
                    kmat[u, v] = 0.0; kmat[v, u] = 0.0; kmat[x, y] = 0.0; kmat[y, x] = 0.0
                    for idx in range(n_aff):
                        ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                        kmat[ai, bi] = ki; kmat[bi, ai] = ki
                acc_ls += 1
            else:
                _toggle_fast(A, A2, adj, deg, v, y, -1)
                _toggle_fast(A, A2, adj, deg, u, x, -1)
                _toggle_fast(A, A2, adj, deg, x, y, 1)
                _toggle_fast(A, A2, adj, deg, u, v, 1)

    return sum_k2, sum_cong, acc_add, acc_del, acc_ls, prop_count, state


# ---- Exact Metric, Geometry & Symmetric MILP Evaluators ----

def count_triangles_and_squares(A: np.ndarray) -> tuple[int, int]:
    Af = A.astype(np.int64)
    A2 = Af @ Af
    tri = int(np.trace(A2 @ Af) // 6)
    iu, iv = np.triu_indices(A.shape[0], k=1)
    cn = A2[iu, iv]
    sq = int(np.sum(cn * (cn - 1) // 2) // 2)
    return tri, sq


def classify_flat_surface_strict(A: np.ndarray) -> tuple[bool, bool | None]:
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
    deg = A.sum(axis=1).astype(np.float64)
    inv_sqrt = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1.0)), 0.0)
    S = (A.astype(np.float64) * inv_sqrt[:, None]) * inv_sqrt[None, :]
    evals = np.linalg.eigvalsh(S)
    lazy = 0.5 * (1.0 + evals)
    out: dict[str, float] = {}
    for t in (6, 12, 15, 20):
        pt = float(np.mean(lazy ** t))
        pt1 = float(np.mean(lazy ** (t + 1)))
        out[f"d_s_loc_{t}"] = float(-2.0 * (math.log(pt1) - math.log(pt)) / (math.log(t + 1) - math.log(t)))
    return out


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


def exact_min_bisection_opt(A: np.ndarray, time_limit: float = MILP_TIME_LIMIT) -> tuple[int, int, bool]:
    """Exact HiGHS MILP min-bisection returning (primal_ub, dual_lb, is_optimal) in exact order."""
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
        rows.append(0); cols.append(i); vals.append(1.0)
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
    primal_ub = int(round(float(res.fun))) if res.fun is not None else -1
    dual_lb = int(math.ceil(float(res.mip_dual_bound) - 1e-7)) if res.mip_dual_bound is not None else 0
    if primal_ub >= 0:
        dual_lb = min(dual_lb, primal_ub)
    return primal_ub, dual_lb, bool(res.status == 0)


def generate_shuffled_webs(
    G: nx.Graph,
    rng: np.random.Generator,
    bip_preserve: bool,
    n_reps: int = SHUF_REPS,
) -> tuple[dict[str, float], list[np.ndarray]]:
    """Generate connected degree-matched shuffled webs (bipartition-preserving when bip_preserve
    and G is bipartite; general degree-preserving otherwise) and compute exact metrics.
    """
    if not nx.is_connected(G):
        return {
            "diam": float("nan"), "mean_dist": float("nan"),
            "sq": float("nan"), "lambda2": float("nan"),
        }, []
    is_bip = bip_preserve and nx.is_bipartite(G)
    color = nx.bipartite.color(G) if is_bip else None
    edges_orig = list(G.edges())
    m = len(edges_orig)
    diams, dists, sqs, lams, graphs = [], [], [], [], []
    for _ in range(n_reps):
        H = G.copy()
        for _att in range(10):
            H = G.copy()
            elist = list(edges_orig)
            for _ in range(10 * m):
                i1 = int(rng.integers(0, m))
                i2 = int(rng.integers(0, m - 1))
                if i2 >= i1:
                    i2 += 1
                u, v = elist[i1]
                x, y = elist[i2]
                if is_bip:
                    if color[u] != color[x]:
                        x, y = y, x
                    a1, b1, a2, b2 = u, y, x, v
                else:
                    if rng.integers(0, 2) == 1:
                        x, y = y, x
                    a1, b1, a2, b2 = u, x, v, y
                if a1 == b1 or a2 == b2 or a1 == a2 or b1 == b2:
                    continue
                if H.has_edge(a1, b1) or H.has_edge(a2, b2):
                    continue
                H.remove_edge(u, v); H.remove_edge(x, y)
                H.add_edge(a1, b1); H.add_edge(a2, b2)
                elist[i1] = (a1, b1); elist[i2] = (a2, b2)
            if nx.is_connected(H):
                break
        if not nx.is_connected(H):
            H = G.copy()
        diams.append(float(nx.diameter(H)))
        dists.append(float(nx.average_shortest_path_length(H)))
        Ah = nx.to_numpy_array(H, dtype=np.int8)
        _, sq_h = count_triangles_and_squares(Ah)
        sqs.append(float(sq_h))
        Lh = nx.laplacian_matrix(H).toarray().astype(np.float64)
        lams.append(float(np.linalg.eigvalsh(Lh)[1]))
        graphs.append(Ah)
    return {
        "diam": float(np.mean(diams)),
        "mean_dist": float(np.mean(dists)),
        "sq": float(np.mean(sqs)),
        "lambda2": float(np.mean(lams)),
    }, graphs


def total_discrete_energy(
    A: np.ndarray, S: np.ndarray, J: float, alpha: float, gamma: float, eta: float
) -> tuple[float, float, int, int]:
    _, _, deg, _, sum_k2, sum_cong, m_edges = _compute_full_state_fast(A)
    iu, iv = np.triu_indices(A.shape[0], k=1)
    em = A[iu, iv] != 0
    eu, ev = iu[em], iv[em]
    e_spin = float(-J * np.sum(S[0, eu].astype(np.int64) * S[0, ev].astype(np.int64))) if len(eu) > 0 else 0.0
    e_wedge = float(0.5 * alpha * np.sum(deg.astype(np.int64) * (deg.astype(np.int64) - 1)))
    H = float(e_spin + e_wedge + gamma * sum_k2 + eta * float(sum_cong))
    return H, float(sum_k2), int(sum_cong), int(m_edges)


def _snapshot_movie_frame(
    stage_label: str,
    W_or_A: np.ndarray,
    S: np.ndarray,
    is_continuous: bool,
    A1_ref: np.ndarray | None = None,
) -> dict:
    n = W_or_A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    if is_continuous:
        ws = W_or_A[iu, iv]
        active = ws >= 0.18
        eu, ev, ew = iu[active], iv[active], ws[active]
        if len(eu) > 5 * n:
            pts = []
            ga = math.pi * (3.0 - math.sqrt(5.0))
            for i in range(n):
                y = 1.0 - (2.0 * i + 1.0) / float(n)
                r = math.sqrt(max(0.0, 1.0 - y * y))
                th = ga * i
                pts.append([round(r * math.cos(th), 4), round(y, 4), round(r * math.sin(th), 4)])
        else:
            G_tmp = nx.from_numpy_array((W_or_A >= 0.25).astype(np.int8))
            pts = packed(positions(G_tmp))
        return {
            "stage": stage_label,
            "is_continuous": True,
            "positions": pts,
            "edges": [[int(u), int(v)] for u, v in zip(eu, ev)],
            "weights": [round(float(w), 3) for w in ew],
            "edge_retained": [False] * len(eu),
            "edge_flat": [False] * len(eu),
            "spin0": [int(x) for x in S[0]],
            "mean_deg": round(float(W_or_A.sum(axis=1).mean()), 3),
            "rms_kappa": 0.0,
            "squares": 0,
            "retention": 0.0,
            "max_nonbin": round(float(np.max(np.minimum(ws, 1.0 - ws))), 4),
        }
    else:
        A = W_or_A.astype(np.int8)
        G = nx.from_numpy_array(A)
        _, _, _, kmat, sk2, _, me = _compute_full_state_fast(A)
        em = A[iu, iv] != 0
        eu, ev = iu[em], iv[em]
        ks = kmat[eu, ev]
        _, sq = count_triangles_and_squares(A)
        pts = packed(positions(G))
        if A1_ref is not None:
            ret_flags = [bool(A1_ref[u, v] > 0) for u, v in zip(eu, ev)]
            ret_frac = float(sum(ret_flags)) / max(1, len(ret_flags))
        else:
            ret_flags = [True] * len(eu)
            ret_frac = 1.0
        return {
            "stage": stage_label,
            "is_continuous": False,
            "positions": pts,
            "edges": [[int(u), int(v)] for u, v in zip(eu, ev)],
            "weights": [1.0] * len(eu),
            "edge_retained": ret_flags,
            "edge_flat": [bool(abs(kv) < 1e-9) for kv in ks],
            "spin0": [int(x) for x in S[0]],
            "mean_deg": round(float(A.sum(axis=1).mean()), 3),
            "rms_kappa": round(float(math.sqrt(max(0.0, sk2) / max(1, me))), 4),
            "squares": int(sq),
            "retention": round(ret_frac, 4),
            "max_nonbin": 0.0,
        }


def run_single_simulation(
    task: dict,
) -> tuple[dict, np.ndarray, np.ndarray, np.ndarray, np.ndarray, dict[str, np.ndarray], list[dict] | None]:
    """Run Phase 1 + strictly-local Phase 2 + all non-MILP evaluations for one (arm, N, seed)."""
    arm = str(task["arm"])
    n = int(task["n"])
    seed = int(task["seed"])
    J1 = float(task["J1"])
    alpha1 = float(task["alpha1"])
    eta1 = float(task["eta1"])
    beta1 = float(task["beta1"])
    J2 = float(task["J2"])
    W0 = task["W0"]
    S0 = task["S0"]
    record_movie = bool(task["record_movie"])

    iu, iv = np.triu_indices(n, k=1)
    w0_vals = W0[iu, iv]
    w0_min = float(np.min(w0_vals))
    w0_max = float(np.max(w0_vals))
    assert w0_min >= 0.4 - 1e-12 and w0_max <= 0.6 + 1e-12

    rng_p1 = np.random.default_rng(task["p1_ss"])
    t0 = time.perf_counter()

    # Phase 1: Continuous all-to-all plaquette self-wiring -> exact binary hypercube {0, 1}
    W1, S1, max_nonbin, p1_snaps = continuous_phase1(
        W0, S0, J1, alpha1, eta1, beta1, rng_p1, record_snaps=record_movie
    )
    t_p1 = time.perf_counter() - t0
    A1 = (W1 >= 0.5).astype(np.int8)
    G1 = nx.from_numpy_array(A1)
    p1_conn = bool(nx.is_connected(G1))
    p1_bip = bool(nx.is_bipartite(G1))
    p1_absM = abs(int(np.sum(S1[0])))
    p1_tri, p1_sq = count_triangles_and_squares(A1)
    _, _, _, _, p1_sk2, p1_sc, p1_me = _compute_full_state_fast(A1)
    p1_rms = float(math.sqrt(max(0.0, p1_sk2) / max(1, p1_me)))
    p1_mean_deg = float(A1.sum(axis=1).mean())
    p1_fd4 = float(np.mean(A1.sum(axis=1) == 4))
    p1_diam = int(nx.diameter(G1)) if p1_conn else -1
    p1_md = float(nx.average_shortest_path_length(G1)) if p1_conn else float("nan")
    p1_rw = int(compute_reeb_1width(G1)) if p1_conn else 0
    L1 = nx.laplacian_matrix(G1).toarray().astype(np.float64)
    p1_lam2 = float(np.linalg.eigvalsh(L1)[1]) if n > 1 else 0.0

    # Shuffled nulls for Phase 1 (A1)
    rng_sh1_b = np.random.default_rng(task["sh1_bip_ss"])
    rng_sh1_g = np.random.default_rng(task["sh1_gen_ss"])
    sh1_b, sh1_b_gs = generate_shuffled_webs(G1, rng_sh1_b, bip_preserve=True, n_reps=SHUF_REPS)
    sh1_g, _ = generate_shuffled_webs(G1, rng_sh1_g, bip_preserve=False, n_reps=SHUF_REPS)
    p1_dr_bip = float(p1_md / sh1_b["mean_dist"]) if (p1_conn and sh1_b["mean_dist"] > 0) else float("nan")
    p1_dr_gen = float(p1_md / sh1_g["mean_dist"]) if (p1_conn and sh1_g["mean_dist"] > 0) else float("nan")

    movie_frames: list[dict] | None = [] if record_movie else None
    if record_movie and movie_frames is not None:
        for lbl, W_sn, S_sn in p1_snaps:
            is_c = lbl != "p1_binary"
            movie_frames.append(_snapshot_movie_frame(lbl, W_sn if is_c else A1, S_sn, is_continuous=is_c, A1_ref=A1))

    # Phase 2: 100% strictly local radius<=3 cool polish starting directly from (S1, A1)
    A = A1.copy()
    S = S1.copy()
    A2, adj, deg, kmat, sum_k2, sum_cong, _ = _compute_full_state_fast(A)
    rng_p2 = np.random.default_rng(task["p2_ss"])
    st_u64 = np.uint64(int(rng_p2.integers(1, (1 << 63) - 1, dtype=np.uint64)))
    sched = build_phase2_schedule(n)
    t_p2_0 = time.perf_counter()
    tot_add = 0
    tot_del = 0
    tot_ls = 0
    tot_prop = 0
    for lbl, T, n_st, p2, p3 in sched:
        sum_k2, sum_cong, a_add, a_del, a_ls, pr, st_u64 = _run_stage_strictly_local_numba(
            S, A, A2, adj, deg, kmat, float(sum_k2), int(sum_cong),
            J2, P2_ALPHA, P2_GAMMA, P2_ETA, float(T), int(n_st),
            SPIN_PICKS_PER_STEP, float(p2), float(p3), np.uint64(st_u64),
        )
        tot_add += int(a_add); tot_del += int(a_del); tot_ls += int(a_ls); tot_prop += int(pr)
        if record_movie and movie_frames is not None:
            movie_frames.append(_snapshot_movie_frame(lbl, A, S, is_continuous=False, A1_ref=A1))
    t_p2 = time.perf_counter() - t_p2_0

    # Exact from-scratch zero-drift check
    H_fin, true_k2, true_sc, true_m = total_discrete_energy(A, S, J2, P2_ALPHA, P2_GAMMA, P2_ETA)
    assert true_sc == sum_cong, f"sum_cong drift: {sum_cong} vs {true_sc}"
    assert abs(sum_k2 - true_k2) < 1e-8, f"sum_k2 drift: {sum_k2} vs {true_k2}"

    G = nx.from_numpy_array(A)
    n_comps = int(nx.number_connected_components(G))
    is_conn = bool(n_comps == 1)
    is_bip = bool(nx.is_bipartite(G))
    degs = A.sum(axis=1)
    mean_deg = float(np.mean(degs))
    frac_d4 = float(np.mean(degs == 4))
    tri, sq = count_triangles_and_squares(A)
    rms_k = float(math.sqrt(max(0.0, true_k2) / max(1, true_m)))
    _, _, _, kmat_ex, _, _, _ = _compute_full_state_fast(A)
    em = A[iu, iv] != 0
    ks = kmat_ex[iu[em], iv[em]]
    frac_flat = float(np.mean(np.abs(ks) < 1e-9)) if len(ks) > 0 else 0.0

    # Phase-1 edge retention & W0 memory survival
    inter_edges = int(np.sum((A1[iu, iv] > 0) & (A[iu, iv] > 0)))
    edge_retention = float(inter_edges / max(1, true_m))
    # Verify Lean 4 step-retention lower bound algebraically!
    assert inter_edges >= p1_me - tot_del - 2 * tot_ls
    w0_on_A = float(np.mean(W0[iu, iv][A[iu, iv] > 0])) if true_m > 0 else float("nan")
    w0_off_A = float(np.mean(W0[iu, iv][A[iu, iv] == 0])) if true_m < len(iu) else float("nan")
    w0_on_A1 = float(np.mean(W0[iu, iv][A1[iu, iv] > 0])) if p1_me > 0 else float("nan")

    # Optional exact A01 flat surface check (logged honestly)
    spin_blind_flat, _ = classify_flat_surface_strict(A)
    a01_key = ""
    perf_flat = False
    if spin_blind_flat:
        try:
            a01_key = str(a01_surface.classify(G).key)
        except Exception:
            a01_key = ""
        perf_flat = bool(is_conn and is_bip and frac_d4 == 1.0 and rms_k < 1e-9 and true_sc == 0 and a01_key != "")

    diam = int(nx.diameter(G)) if is_conn else -1
    mean_dist = float(nx.average_shortest_path_length(G)) if is_conn else float("nan")
    reeb_1w = int(compute_reeb_1width(G)) if is_conn else 0
    spec = exact_local_spectral_dims(A) if true_m > 0 else {"d_s_loc_15": 0.0}
    n_conn = int(nx.node_connectivity(G)) if is_conn else 0
    L_mat = nx.laplacian_matrix(G).toarray().astype(np.float64)
    lam2 = float(np.linalg.eigvalsh(L_mat)[1]) if n > 1 else 0.0
    spec_cut_lb = int(math.ceil(lam2 * n / 4.0 - 1e-9)) if is_conn else 0

    # Shuffled nulls for terminal A (BOTH bipartite-matched AND general)
    rng_sh2_b = np.random.default_rng(task["sh2_bip_ss"])
    rng_sh2_g = np.random.default_rng(task["sh2_gen_ss"])
    sh2_b, sh2_b_gs = generate_shuffled_webs(G, rng_sh2_b, bip_preserve=True, n_reps=SHUF_REPS)
    sh2_g, sh2_g_gs = generate_shuffled_webs(G, rng_sh2_g, bip_preserve=False, n_reps=SHUF_REPS)
    dr_bip = float(mean_dist / sh2_b["mean_dist"]) if (is_conn and sh2_b["mean_dist"] > 0) else float("nan")
    dr_gen = float(mean_dist / sh2_g["mean_dist"]) if (is_conn and sh2_g["mean_dist"] > 0) else float("nan")

    # Package exact shuffled graphs needed for sequential certified-optimal N=48 MILP
    milp_shufs: dict[str, np.ndarray] = {}
    if arm == "af_plaq_local" and n == 48 and is_conn and p1_conn:
        milp_shufs["sh1_bip_0"] = sh1_b_gs[0]
        milp_shufs["sh2_bip_0"] = sh2_b_gs[0]
        milp_shufs["sh2_bip_1"] = sh2_b_gs[1]
        milp_shufs["sh2_gen_0"] = sh2_g_gs[0]

    row = {
        "arm": arm,
        "n": n,
        "seed": seed,
        "J1": J1,
        "alpha1": alpha1,
        "eta1": eta1,
        "beta1": beta1,
        "J2": J2,
        "w0_min": w0_min,
        "w0_max": w0_max,
        # Phase 1 (A1) metrics
        "p1_max_nonbin": max_nonbin,
        "p1_connected": p1_conn,
        "p1_bipartite": p1_bip,
        "p1_abs_mag": p1_absM,
        "p1_m_edges": p1_me,
        "p1_mean_deg": p1_mean_deg,
        "p1_frac_d4": p1_fd4,
        "p1_sum_cong": p1_sc,
        "p1_triangles": p1_tri,
        "p1_squares": p1_sq,
        "p1_rms_kappa": p1_rms,
        "p1_diam": p1_diam,
        "p1_mean_dist": p1_md,
        "p1_reeb_1width": p1_rw,
        "p1_lambda2": p1_lam2,
        "p1_diam_bip_shuf": sh1_b["diam"],
        "p1_mean_dist_bip_shuf": sh1_b["mean_dist"],
        "p1_sq_bip_shuf": sh1_b["sq"],
        "p1_lambda2_bip_shuf": sh1_b["lambda2"],
        "p1_dist_ratio_bip": p1_dr_bip,
        "p1_dist_ratio_gen": p1_dr_gen,
        "p1_bal_cut": -1,
        "p1_bal_cut_lb": -1,
        "p1_bal_cut_opt": False,
        "p1_bal_cut_bip_shuf": float("nan"),
        "p1_bal_cut_bip_shuf_opt": False,
        # Phase 2 (A) metrics
        "final_energy": H_fin,
        "m_edges": true_m,
        "mean_deg": mean_deg,
        "frac_d4": frac_d4,
        "n_components": n_comps,
        "is_connected": is_conn,
        "is_bipartite": is_bip,
        "sum_cong": true_sc,
        "rms_kappa": rms_k,
        "frac_flat_edges": frac_flat,
        "triangles": tri,
        "squares": sq,
        "perfect_flat_surface": bool(perf_flat),
        "a01_key": a01_key,
        "node_connectivity": n_conn,
        "is_3connected": bool(n_conn >= 3),
        "inter_edges": inter_edges,
        "edge_retention": edge_retention,
        "p2_acc_add": tot_add,
        "p2_acc_del": tot_del,
        "p2_acc_ls": tot_ls,
        "p2_proposals": tot_prop,
        "w0_on_A1_mean": w0_on_A1,
        "w0_on_A_mean": w0_on_A,
        "w0_off_A_mean": w0_off_A,
        "diam": diam,
        "mean_dist": mean_dist,
        "lambda2": lam2,
        "spec_cut_lb": spec_cut_lb,
        "d_s_loc_15": float(spec["d_s_loc_15"]),
        "reeb_1width": reeb_1w,
        "diam_bip_shuf": sh2_b["diam"],
        "mean_dist_bip_shuf": sh2_b["mean_dist"],
        "sq_bip_shuf": sh2_b["sq"],
        "lambda2_bip_shuf": sh2_b["lambda2"],
        "dist_ratio_bip": dr_bip,
        "diam_gen_shuf": sh2_g["diam"],
        "mean_dist_gen_shuf": sh2_g["mean_dist"],
        "sq_gen_shuf": sh2_g["sq"],
        "lambda2_gen_shuf": sh2_g["lambda2"],
        "dist_ratio_gen": dr_gen,
        "bal_cut": -1,
        "bal_cut_lb": -1,
        "bal_cut_opt": False,
        "bal_cut_bip_shuf": float("nan"),
        "bal_cut_bip_shuf_opt": False,
        "bal_cut_gen_shuf": float("nan"),
        "bal_cut_gen_shuf_opt": False,
        "p1_seconds": round(t_p1, 3),
        "p2_seconds": round(t_p2, 3),
    }
    return row, A, S, A1, S1, milp_shufs, movie_frames


def evaluate_gates(df: pd.DataFrame) -> tuple[dict, dict, dict]:
    """Compute exact aggregates, paired exact sign tests, and pre-registered H096a/b/c gates."""
    aggs: dict[str, dict] = {}
    for arm_name, *_ in ARMS:
        for n in N_LIST:
            sub = df[(df["arm"] == arm_name) & (df["n"] == n)].sort_values("seed")
            key = f"{arm_name}_N{n}"
            aggs[key] = {
                "n_seeds": int(len(sub)),
                "p1_max_nonbin_max": float(sub["p1_max_nonbin"].max()),
                "p1_connected_count": int(sub["p1_connected"].sum()),
                "p1_bipartite_count": int(sub["p1_bipartite"].sum()),
                "p1_triangles_total": int(sub["p1_triangles"].sum()),
                "p1_mag0_count": int((sub["p1_abs_mag"] == 0).sum()),
                "p1_squares_mean": float(sub["p1_squares"].mean()),
                "p1_sq_bip_shuf_mean": float(sub["p1_sq_bip_shuf"].mean()),
                "p1_sq_gt_bip_count": int((sub["p1_squares"] > sub["p1_sq_bip_shuf"]).sum()),
                "p1_rms_kappa_mean": float(sub["p1_rms_kappa"].mean()),
                "p1_mean_dist_mean": float(sub["p1_mean_dist"].mean()),
                "p1_mean_dist_bip_shuf_mean": float(sub["p1_mean_dist_bip_shuf"].mean()),
                "p1_md_gt_bip_count": int((sub["p1_mean_dist"] > sub["p1_mean_dist_bip_shuf"]).sum()),
                "p1_dist_ratio_bip_mean": float(sub["p1_dist_ratio_bip"].mean()),
                "single_component_count": int(sub["is_connected"].sum()),
                "bipartite_count": int(sub["is_bipartite"].sum()),
                "triangles_total": int(sub["triangles"].sum()),
                "triangles_pos_count": int((sub["triangles"] > 0).sum()),
                "n_3connected": int(sub["is_3connected"].sum()),
                "mean_deg": float(sub["mean_deg"].mean()),
                "frac_d4_mean": float(sub["frac_d4"].mean()),
                "rms_kappa_mean": float(sub["rms_kappa"].mean()),
                "squares_mean": float(sub["squares"].mean()),
                "perfect_flat_surface_count": int(sub["perfect_flat_surface"].sum()),
                "edge_retention_mean": float(sub["edge_retention"].mean()),
                "edge_retention_min": float(sub["edge_retention"].min()),
                "w0_on_A_mean": float(sub["w0_on_A_mean"].mean()),
                "w0_off_A_mean": float(sub["w0_off_A_mean"].mean()),
                "w0_mem_pos_count": int((sub["w0_on_A_mean"] > sub["w0_off_A_mean"]).sum()),
                "diam_mean": float(sub["diam"].mean()),
                "diam_bip_shuf_mean": float(sub["diam_bip_shuf"].mean()),
                "diam_gen_shuf_mean": float(sub["diam_gen_shuf"].mean()),
                "diam_gt_bip_count": int((sub["diam"] > sub["diam_bip_shuf"]).sum()),
                "diam_gt_gen_count": int((sub["diam"] > sub["diam_gen_shuf"]).sum()),
                "mean_dist_mean": float(sub["mean_dist"].mean()),
                "mean_dist_bip_shuf_mean": float(sub["mean_dist_bip_shuf"].mean()),
                "mean_dist_gen_shuf_mean": float(sub["mean_dist_gen_shuf"].mean()),
                "md_gt_bip_count": int((sub["mean_dist"] > sub["mean_dist_bip_shuf"]).sum()),
                "md_gt_gen_count": int((sub["mean_dist"] > sub["mean_dist_gen_shuf"]).sum()),
                "dist_ratio_bip_mean": float(sub["dist_ratio_bip"].mean()),
                "dist_ratio_gen_mean": float(sub["dist_ratio_gen"].mean()),
                "lambda2_mean": float(sub["lambda2"].mean()),
                "lambda2_bip_shuf_mean": float(sub["lambda2_bip_shuf"].mean()),
                "lambda2_gen_shuf_mean": float(sub["lambda2_gen_shuf"].mean()),
                "lam2_lt_bip_count": int((sub["lambda2"] < sub["lambda2_bip_shuf"]).sum()),
                "lam2_lt_gen_count": int((sub["lambda2"] < sub["lambda2_gen_shuf"]).sum()),
                "d_s_loc_15_mean": float(sub["d_s_loc_15"].mean()),
                "reeb_1width_mean": float(sub["reeb_1width"].mean()),
            }

    p48 = df[(df["arm"] == "af_plaq_local") & (df["n"] == 48)].sort_values("seed")
    p64 = df[(df["arm"] == "af_plaq_local") & (df["n"] == 64)].sort_values("seed")
    ab48 = df[(df["arm"] == "af_ablate_b0") & (df["n"] == 48)].sort_values("seed")
    ab64 = df[(df["arm"] == "af_ablate_b0") & (df["n"] == 64)].sort_values("seed")
    hb48 = df[(df["arm"] == "hebb_pos_plaq") & (df["n"] == 48)].sort_values("seed")
    hb64 = df[(df["arm"] == "hebb_pos_plaq") & (df["n"] == 64)].sort_values("seed")
    p_all = pd.concat([p48, p64], ignore_index=True)
    ab_all = pd.concat([ab48, ab64], ignore_index=True)
    hb_all = pd.concat([hb48, hb64], ignore_index=True)

    # Exact MILP tests at N = 48 (af_plaq_local)
    p1_opt_all = bool(p48["p1_bal_cut_opt"].all() and p48["p1_bal_cut_bip_shuf_opt"].all())
    p1_cut_w = int((p48["p1_bal_cut"].values < p48["p1_bal_cut_bip_shuf"].values).sum())
    p1_cut_l = int((p48["p1_bal_cut"].values > p48["p1_bal_cut_bip_shuf"].values).sum())
    p1_cut_p = float(binomtest(p1_cut_w, p1_cut_w + p1_cut_l, 0.5, alternative="greater").pvalue) if (p1_cut_w + p1_cut_l) > 0 else 1.0

    p2_opt_all = bool(p48["bal_cut_opt"].all() and p48["bal_cut_bip_shuf_opt"].all() and p48["bal_cut_gen_shuf_opt"].all())
    p2_bip_w = int((p48["bal_cut"].values < p48["bal_cut_bip_shuf"].values).sum())
    p2_bip_l = int((p48["bal_cut"].values > p48["bal_cut_bip_shuf"].values).sum())
    p2_bip_p = float(binomtest(p2_bip_w, p2_bip_w + p2_bip_l, 0.5, alternative="greater").pvalue) if (p2_bip_w + p2_bip_l) > 0 else 1.0

    p2_gen_w = int((p48["bal_cut"].values < p48["bal_cut_gen_shuf"].values).sum())
    p2_gen_l = int((p48["bal_cut"].values > p48["bal_cut_gen_shuf"].values).sum())
    p2_gen_p = float(binomtest(p2_gen_w, p2_gen_w + p2_gen_l, 0.5, alternative="greater").pvalue) if (p2_gen_w + p2_gen_l) > 0 else 1.0

    # Paired control comparisons (H096c)
    p1_dr_w = int((p_all["p1_dist_ratio_bip"].values > ab_all["p1_dist_ratio_bip"].values).sum())
    p1_sq_w = int((p_all["p1_squares"].values > ab_all["p1_squares"].values).sum())
    p1_rms_w = int((p_all["p1_rms_kappa"].values < ab_all["p1_rms_kappa"].values).sum())
    ret_w = int((p_all["edge_retention"].values > ab_all["edge_retention"].values).sum())
    ret_l = int((p_all["edge_retention"].values < ab_all["edge_retention"].values).sum())
    ret_p = float(binomtest(ret_w, ret_w + ret_l, 0.5, alternative="greater").pvalue) if (ret_w + ret_l) > 0 else 1.0

    hebb_sq_w = int((p_all["squares"].values > hb_all["squares"].values).sum())
    hebb_bip_w = int((p_all["is_bipartite"].values.astype(int) > hb_all["is_bipartite"].values.astype(int)).sum())
    hebb_bip_p = float(binomtest(hebb_bip_w, 16, 0.5, alternative="greater").pvalue)

    paired = {
        "N48_p1_milp_mean": float(p48["p1_bal_cut"].mean()),
        "N48_p1_milp_bip_shuf_mean": float(p48["p1_bal_cut_bip_shuf"].mean()),
        "N48_p1_milp_wins_losses": [p1_cut_w, p1_cut_l],
        "N48_p1_milp_p": p1_cut_p,
        "N48_p2_milp_mean": float(p48["bal_cut"].mean()),
        "N48_p2_milp_min": int(p48["bal_cut"].min()),
        "N48_p2_milp_bip_shuf_mean": float(p48["bal_cut_bip_shuf"].mean()),
        "N48_p2_milp_gen_shuf_mean": float(p48["bal_cut_gen_shuf"].mean()),
        "N48_p2_milp_bip_wins_losses": [p2_bip_w, p2_bip_l],
        "N48_p2_milp_bip_p": p2_bip_p,
        "N48_p2_milp_gen_wins_losses": [p2_gen_w, p2_gen_l],
        "N48_p2_milp_gen_p": p2_gen_p,
        "vs_ablate_p1_dr_wins_of_16": p1_dr_w,
        "vs_ablate_p1_sq_wins_of_16": p1_sq_w,
        "vs_ablate_p1_rms_wins_of_16": p1_rms_w,
        "vs_ablate_ret_wins_losses": [ret_w, ret_l],
        "vs_ablate_ret_p": ret_p,
        "vs_hebb_sq_wins_of_16": hebb_sq_w,
        "vs_hebb_bip_wins_of_16": hebb_bip_w,
        "vs_hebb_bip_p": hebb_bip_p,
    }

    a48, a64 = aggs["af_plaq_local_N48"], aggs["af_plaq_local_N64"]
    b48, b64 = aggs["af_ablate_b0_N48"], aggs["af_ablate_b0_N64"]
    h48, h64 = aggs["hebb_pos_plaq_N48"], aggs["hebb_pos_plaq_N64"]

    # Gate H096a
    c_96a = {
        "dense_w0_and_binary_collapse_16_16": bool(
            (p_all["w0_min"] >= 0.4 - 1e-12).all()
            and (p_all["w0_max"] <= 0.6 + 1e-12).all()
            and a48["p1_max_nonbin_max"] <= 1e-9
            and a64["p1_max_nonbin_max"] <= 1e-9
        ),
        "p1_conn_bip_notri_mag0_16_16": bool(
            a48["p1_connected_count"] == 8 and a64["p1_connected_count"] == 8
            and a48["p1_bipartite_count"] == 8 and a64["p1_bipartite_count"] == 8
            and a48["p1_triangles_total"] == 0 and a64["p1_triangles_total"] == 0
            and a48["p1_mag0_count"] == 8 and a64["p1_mag0_count"] == 8
        ),
        "p1_md_and_sq_gt_bip_shuf_16_16": bool(
            a48["p1_md_gt_bip_count"] == 8 and a64["p1_md_gt_bip_count"] == 8
            and a48["p1_sq_gt_bip_count"] == 8 and a64["p1_sq_gt_bip_count"] == 8
        ),
        "p1_dr_bip_thresholds_and_growth": bool(
            a48["p1_dist_ratio_bip_mean"] >= 1.06
            and a64["p1_dist_ratio_bip_mean"] >= 1.08
            and a64["p1_dist_ratio_bip_mean"] > a48["p1_dist_ratio_bip_mean"]
            and a64["p1_mean_dist_mean"] > a48["p1_mean_dist_mean"]
        ),
        "p1_plaquette_and_curvature": bool(
            a48["p1_squares_mean"] >= 42.0 and a64["p1_squares_mean"] >= 56.0
            and a48["p1_rms_kappa_mean"] <= 0.22 and a64["p1_rms_kappa_mean"] <= 0.23
        ),
        "p1_exact_milp_opt_16_16": p1_opt_all,
        "p1_exact_milp_lt_bip_shuf_ge7_p05": bool(
            paired["N48_p1_milp_mean"] < paired["N48_p1_milp_bip_shuf_mean"]
            and p1_cut_w >= 7 and p1_cut_p < 0.05
        ),
    }

    # Gate H096b
    c_96b = {
        "local_conn_bip_notri_3conn_16_16": bool(
            a48["single_component_count"] == 8 and a64["single_component_count"] == 8
            and a48["bipartite_count"] == 8 and a64["bipartite_count"] == 8
            and a48["triangles_total"] == 0 and a64["triangles_total"] == 0
            and a48["n_3connected"] == 8 and a64["n_3connected"] == 8
        ),
        "deg4_flatness_and_squares": bool(
            a48["frac_d4_mean"] >= 0.85 and a64["frac_d4_mean"] >= 0.85
            and a48["rms_kappa_mean"] <= 0.145 and a64["rms_kappa_mean"] <= 0.165
            and a48["squares_mean"] >= 44.0 and a64["squares_mean"] >= 55.0
        ),
        "edge_retention_non_erasure": bool(
            a48["edge_retention_mean"] >= 0.50 and a64["edge_retention_mean"] >= 0.45
            and a48["edge_retention_min"] >= 0.35 and a64["edge_retention_min"] >= 0.35
        ),
        "w0_memory_survival_16_16": bool(
            a48["w0_mem_pos_count"] == 8 and a64["w0_mem_pos_count"] == 8
            and float(p_all["w0_on_A_mean"].mean()) >= 0.520
        ),
        "metric_diam_lam2_vs_both_shufs_16_16": bool(
            a48["md_gt_bip_count"] == 8 and a64["md_gt_bip_count"] == 8
            and a48["md_gt_gen_count"] == 8 and a64["md_gt_gen_count"] == 8
            and a48["diam_gt_bip_count"] == 8 and a64["diam_gt_bip_count"] == 8
            and a48["diam_gt_gen_count"] == 8 and a64["diam_gt_gen_count"] == 8
            and a48["lam2_lt_bip_count"] == 8 and a64["lam2_lt_bip_count"] == 8
            and a48["lam2_lt_gen_count"] == 8 and a64["lam2_lt_gen_count"] == 8
        ),
        "dist_ratio_and_lam2_size_scaling": bool(
            a48["dist_ratio_bip_mean"] >= 1.09 and a64["dist_ratio_bip_mean"] >= 1.12
            and a64["dist_ratio_bip_mean"] > a48["dist_ratio_bip_mean"]
            and a64["mean_dist_mean"] > a48["mean_dist_mean"]
            and a64["lambda2_mean"] < a48["lambda2_mean"]
        ),
        "exact_milp_opt_32_32_N48": p2_opt_all,
        "exact_milp_non_pinched_ge10_N48": bool(paired["N48_p2_milp_min"] >= 10),
        "exact_milp_lt_both_shufs_N48": bool(
            paired["N48_p2_milp_mean"] < paired["N48_p2_milp_bip_shuf_mean"]
            and paired["N48_p2_milp_mean"] < paired["N48_p2_milp_gen_shuf_mean"]
            and p2_bip_w >= 7 and p2_bip_p < 0.05
            and p2_gen_w >= 7 and p2_gen_p < 0.05
        ),
        "intrinsic_2d_reeb_and_ds": bool(
            a48["d_s_loc_15_mean"] >= 1.72 and a48["reeb_1width_mean"] >= 5.25
            and a64["d_s_loc_15_mean"] >= 1.82 and a64["reeb_1width_mean"] >= 5.50
        ),
    }

    # Gate H096c
    c_96c = {
        "ablate_b0_p1_nonlocal_reproduced": bool(
            b48["p1_dist_ratio_bip_mean"] <= 1.02 and b64["p1_dist_ratio_bip_mean"] <= 1.02
        ),
        "plaq_beats_ablate_p1_16_16": bool(
            p1_dr_w == 16 and p1_sq_w == 16 and p1_rms_w == 16
        ),
        "plaq_beats_ablate_retention": bool(
            a48["edge_retention_mean"] > b48["edge_retention_mean"]
            and a64["edge_retention_mean"] > b64["edge_retention_mean"]
            and ret_w >= 13 and ret_p < 0.01
        ),
        "hebb_zero_bipartite_all_triangles": bool(
            h48["bipartite_count"] == 0 and h64["bipartite_count"] == 0
            and h48["triangles_pos_count"] == 8 and h64["triangles_pos_count"] == 8
        ),
        "af_beats_hebb_squares_16_16": bool(hebb_sq_w == 16),
    }

    gates = {
        "H096a_continuous_phase1_spatial_locality_and_hypercube_collapse": {"passed": all(c_96a.values()), "checks": c_96a},
        "H096b_strictly_local_phase2_retention_exact_milp_and_2d_scaling": {"passed": all(c_96b.values()), "checks": c_96b},
        "H096c_causal_necessity_of_plaquette_term_and_af_spin_sign": {"passed": all(c_96c.values()), "checks": c_96c},
    }
    return aggs, paired, gates


def warmup_numba() -> None:
    """Single-process JIT warmup to populate on-disk cache before spawning 4 workers."""
    A = np.zeros((6, 6), dtype=np.int8)
    A[0, 1] = A[1, 0] = 1
    A[1, 2] = A[2, 1] = 1
    S = np.ones((1, 6), dtype=np.int8)
    A2, adj, deg, kmat, sk2, sc, _ = _compute_full_state_fast(A)
    _run_stage_strictly_local_numba(
        S, A, A2, adj, deg, kmat, sk2, sc,
        -28.0, P2_ALPHA, P2_GAMMA, P2_ETA, 0.2, 10, 4, 0.1, 0.2, np.uint64(42),
    )


def build_tasks() -> tuple[list[dict], dict[str, np.ndarray]]:
    """Deterministically build all 48 paired tasks from SeedSequence([66066, 131])."""
    master_ss = np.random.SeedSequence(list(SEED_STREAM))
    pair_streams = master_ss.spawn(len(N_LIST) * N_SEEDS)
    tasks: list[dict] = []
    init_arrays: dict[str, np.ndarray] = {}
    p_idx = 0
    for n in N_LIST:
        for seed in range(N_SEEDS):
            p_ss = pair_streams[p_idx]
            p_idx += 1
            init_ss, *arm_streams = p_ss.spawn(1 + 6 * len(ARMS))
            rng_init = np.random.default_rng(init_ss)
            W0, S0 = make_all_to_all_start(n, rng_init)
            init_arrays[f"W0_N{n}_s{seed}"] = W0.astype(np.float32)
            init_arrays[f"S0_N{n}_s{seed}"] = S0.astype(np.int8)
            for a_i, (arm_name, J1, alpha1, eta1, beta1, J2) in enumerate(ARMS):
                base = 6 * a_i
                tasks.append({
                    "arm": arm_name, "n": n, "seed": seed,
                    "J1": J1, "alpha1": alpha1, "eta1": eta1, "beta1": beta1, "J2": J2,
                    "W0": W0, "S0": S0,
                    "p1_ss": arm_streams[base + 0],
                    "p2_ss": arm_streams[base + 1],
                    "sh1_bip_ss": arm_streams[base + 2],
                    "sh1_gen_ss": arm_streams[base + 3],
                    "sh2_bip_ss": arm_streams[base + 4],
                    "sh2_gen_ss": arm_streams[base + 5],
                    "record_movie": bool(n == 48 and seed == 0),
                })
    return tasks, init_arrays


def main() -> None:
    t_start = time.perf_counter()
    warmup_numba()
    t_jit = time.perf_counter() - t_start
    print(f"EXP-066 Numba warmup done in {t_jit:.1f}s. Launching 48 simulations on {MAX_WORKERS} workers...", flush=True)

    tasks, init_arrays = build_tasks()
    rows: list[dict] = []
    npz_data: dict[str, np.ndarray] = dict(init_arrays)
    milp_queue: list[tuple[int, str, np.ndarray, np.ndarray, dict[str, np.ndarray]]] = []
    movie_data: dict = {"n": 48, "seed": 0, "arms": {}}

    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        for row, A, S, A1, S1, milp_shufs, mframes in ex.map(run_single_simulation, tasks):
            idx = len(rows)
            rows.append(row)
            k = f"{row['arm']}_N{row['n']}_s{row['seed']}"
            npz_data[f"A_{k}"] = A.astype(np.int8)
            npz_data[f"S_{k}"] = S.astype(np.int8)
            npz_data[f"A1_{k}"] = A1.astype(np.int8)
            npz_data[f"S1_{k}"] = S1.astype(np.int8)
            if milp_shufs:
                for sk, sarr in milp_shufs.items():
                    npz_data[f"MILP_{k}_{sk}"] = sarr.astype(np.int8)
                milp_queue.append((idx, k, A1, A, milp_shufs))
            if mframes is not None:
                movie_data["arms"][row["arm"]] = {"frames": mframes}
            print(
                f"  {k:22s} | p1={row['p1_seconds']:4.1f}s p2={row['p2_seconds']:4.1f}s "
                f"nb={row['p1_max_nonbin']:.0e} |M|={row['p1_abs_mag']} "
                f"P1: sq={row['p1_squares']:2d}({row['p1_sq_bip_shuf']:4.1f}) rms={row['p1_rms_kappa']:.3f} drB={row['p1_dist_ratio_bip']:.3f} | "
                f"P2: ret={100*row['edge_retention']:4.1f}% W0={row['w0_on_A_mean']:.3f}/{row['w0_off_A_mean']:.3f} "
                f"fd4={row['frac_d4']:.2f} rms={row['rms_kappa']:.3f} sq={row['squares']:2d} tri={row['triangles']:2d} "
                f"nc={row['node_connectivity']} rw={row['reeb_1width']} ds={row['d_s_loc_15']:.2f} "
                f"lam={row['lambda2']:.2f}/{row['lambda2_bip_shuf']:.2f} drB={row['dist_ratio_bip']:.3f}",
                flush=True,
            )

    t_sim = time.perf_counter() - t_start - t_jit
    print(f"\nSimulations done in {t_sim:.1f}s. Running {len(milp_queue) * 6} sequential zero-contention symmetric N=48 MILPs (tl={MILP_TIME_LIMIT:.0f}s)...", flush=True)

    t_milp0 = time.perf_counter()
    for idx, k, A1, A, msh in milp_queue:
        c1, lb1, o1 = exact_min_bisection_opt(A1, time_limit=MILP_TIME_LIMIT)
        c1b, _, o1b = exact_min_bisection_opt(msh["sh1_bip_0"], time_limit=MILP_TIME_LIMIT)
        c2, lb2, o2 = exact_min_bisection_opt(A, time_limit=MILP_TIME_LIMIT)
        c2b0, _, o2b0 = exact_min_bisection_opt(msh["sh2_bip_0"], time_limit=MILP_TIME_LIMIT)
        c2b1, _, o2b1 = exact_min_bisection_opt(msh["sh2_bip_1"], time_limit=MILP_TIME_LIMIT)
        c2g, _, o2g = exact_min_bisection_opt(msh["sh2_gen_0"], time_limit=MILP_TIME_LIMIT)
        r = rows[idx]
        r["p1_bal_cut"] = int(c1)
        r["p1_bal_cut_lb"] = int(lb1)
        r["p1_bal_cut_opt"] = bool(o1)
        r["p1_bal_cut_bip_shuf"] = float(c1b)
        r["p1_bal_cut_bip_shuf_opt"] = bool(o1b)
        r["bal_cut"] = int(c2)
        r["bal_cut_lb"] = int(lb2)
        r["bal_cut_opt"] = bool(o2)
        r["bal_cut_bip_shuf"] = float(0.5 * (c2b0 + c2b1))
        r["bal_cut_bip_shuf_opt"] = bool(o2b0 and o2b1)
        r["bal_cut_gen_shuf"] = float(c2g)
        r["bal_cut_gen_shuf_opt"] = bool(o2g)
        print(
            f"  MILP {k:22s} | A1={c1}(lb={lb1},opt={o1}) vs bip={c1b}(opt={o1b}) | "
            f"A={c2}(lb={lb2},opt={o2}) vs bip={0.5*(c2b0+c2b1):.1f}({c2b0},{c2b1},opt={o2b0 and o2b1}) vs gen={c2g}(opt={o2g})",
            flush=True,
        )
    t_milp = time.perf_counter() - t_milp0
    runtime_s = time.perf_counter() - t_start

    df = pd.DataFrame(rows)
    aggs, paired, gates = evaluate_gates(df)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_data)
    (OUT_DIR / "movie_data.json").write_text(json.dumps(movie_data, separators=(",", ":")), encoding="utf-8")

    summary = {
        "experiment": "EXP-066",
        "seed_stream": list(SEED_STREAM),
        "runtime_seconds": round(runtime_s, 2),
        "jit_seconds": round(t_jit, 2),
        "sim_seconds": round(t_sim, 2),
        "milp_seconds": round(t_milp, 2),
        "max_workers": MAX_WORKERS,
        "milp_time_limit_symmetric": MILP_TIME_LIMIT,
        "n_runs": len(rows),
        "aggregates": aggs,
        "paired_tests": paired,
        "gates": gates,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\nEXP-066 completed in {runtime_s:.1f}s (jit={t_jit:.1f}s, sim={t_sim:.1f}s, milp={t_milp:.1f}s).", flush=True)
    for gname, gval in gates.items():
        print(f"  {gname}: {'PASS' if gval['passed'] else 'FAIL'} -> {gval['checks']}", flush=True)


if __name__ == "__main__":
    main()
