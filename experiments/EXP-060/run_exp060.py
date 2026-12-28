"""EXP-060: Emergent Spatial 2D Locality Directly From Dense Noisy All-to-All Continuous Weights
(N = 36, 48; n = 8 Paired Dense All-to-All Starts; 3 Arms = 48 Runs).

Unified coordinate-free, target-degree-free, connectivity-free, S_N-equivariant functional on
(S, W) in {-1, +1}^N x [0, 1]^{N x N} (symmetric, zero diagonal):

    H_cont(S, W) = -J sum_{i<j} W_ij S_i S_j
                   + alpha sum_i sum_{j<k, j,k!=i} W_ij W_ik
                   + eta sum_{u<v} max(0, (W^2)_uv - 2)^2
                   + tau sum_{i<j} W_ij (1 - W_ij)
                   + gamma sum_{e in E(A(W))} kappa_OR^{(1/2)}(e; A(W))^2.

Initial condition: dense noisy all-to-all W_ij(0) ~ Uniform(0.4, 0.6) on ALL N(N-1)/2 pairs
(ZERO initial sparsity, ZERO coordinates, ZERO pre-seeded lattice, ZERO target-4 integer,
ZERO hard connectivity guard, ZERO tie-breaking priority list).

Pre-registered in experiments/EXP-060/SPECIFICATION.md (commit a5a4af7).
Companion Proposed Theorem: mathematics/proofs/all_to_all_emergent_locality_theorem.md.
Fresh disjoint seed stream: np.random.SeedSequence([60060, 127]).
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
os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(os.environ.get("TEMP", "C:/Temp")) / "numba_cache_exp060"))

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

OUT_DIR = ROOT / "results" / "EXP-060"
SEED_STREAM = (60060, 127)
N_LIST = (36, 48)
N_SEEDS = 8
MAX_WORKERS = 4
SPIN_PICKS_PER_STEP = 4
WOLFF_EVERY = 80
SHUF_REPS = 10

# (arm_name, J, alpha, gamma, eta, tau)
ARMS: list[tuple[str, float, float, float, float, float]] = [
    ("af_info_ricci", -98.0, 14.0, 10.0, 2.0, 20.0),
    ("hebb_pos_ricci", +98.0, 14.0, 10.0, 2.0, 20.0),
    ("hebb_pos_pure", +98.0, 14.0, 0.0, 2.0, 20.0),
]


def build_phase2_schedule(n: int) -> list[tuple[str, float, int, float, float]]:
    """Exact pre-registered Phase 2 schedule from SPECIFICATION.md (a5a4af7)."""
    sched: list[tuple[str, float, int, float, float]] = [
        ("eq1", 10.0, 3000, 0.55, 0.30),
        ("eq2", 4.50, 4000, 0.55, 0.30),
        ("eq3", 2.00, 5000, 0.50, 0.35),
        ("eq4", 1.10, 6000, 0.35, 0.50),
        ("eq5", 0.72, 8000, 0.20, 0.70),
    ]
    if n == 36:
        peaks = [0.66, 0.62, 0.58, 0.54, 0.51, 0.48]
        g_steps = 12000
    elif n == 48:
        peaks = [0.66, 0.63, 0.60, 0.57, 0.54, 0.51, 0.48]
        g_steps = 14000
    else:
        raise ValueError(f"Unsupported N={n}")
    for wi, hi in enumerate(peaks, start=1):
        sched.append((f"w{wi}_hi", float(hi), 6000, 0.02, 0.88))
        for gi, tg in enumerate([0.46, 0.38, 0.30, 0.24], start=1):
            sched.append((f"w{wi}_g{gi}", float(tg), g_steps, 0.005, 0.960))
    sched.extend([
        ("q1", 0.12, 6000, 0.002, 0.968),
        ("q2", 0.04, 4000, 0.002, 0.968),
    ])
    return sched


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


def energy_phase1(
    S: np.ndarray, W: np.ndarray, J: float, alpha: float, eta: float, tau: float
) -> float:
    """Exact continuous Phase-1 energy functional E_phase1(S, W) on W in [0, 1]^{N x N}."""
    n = W.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    s0 = S[0].astype(np.float64)
    ws = W[iu, iv]
    e_spin = float(-J * np.sum(ws * s0[iu] * s0[iv]))
    d = W.sum(axis=1)
    e_wedge = float(0.5 * alpha * np.sum(d * d - np.sum(W * W, axis=1)))
    W2 = W @ W
    ex = np.maximum(0.0, W2[iu, iv] - 2.0)
    e_cong = float(eta * np.sum(ex * ex))
    e_bin = float(tau * np.sum(ws * (1.0 - ws)))
    return float(e_spin + e_wedge + e_cong + e_bin)


def grad_W_phase1(
    S: np.ndarray, W: np.ndarray, J: float, alpha: float, eta: float, tau: float
) -> np.ndarray:
    """Exact analytical gradient d E_phase1 / d W_ij (for i != j, symmetric, zero diagonal)
    with respect to unordered pair variables W_ij (i < j).
    """
    s0 = S[0].astype(np.float64)
    d = W.sum(axis=1)
    W2 = W @ W
    C = np.maximum(0.0, W2 - 2.0)
    np.fill_diagonal(C, 0.0)
    CW = C @ W
    grad = (
        -J * np.outer(s0, s0)
        + alpha * (d[:, None] + d[None, :] - 2.0 * W)
        + 2.0 * eta * (CW + CW.T)
        + tau * (1.0 - 2.0 * W)
    )
    np.fill_diagonal(grad, 0.0)
    return grad


def continuous_phase1(
    W0: np.ndarray,
    S0: np.ndarray,
    J: float,
    alpha: float,
    eta: float,
    tau: float,
    rng: np.random.Generator | None,
    n_sweeps: int = 80,
    record_snaps: bool = False,
) -> tuple[np.ndarray, np.ndarray, float, list[tuple[str, np.ndarray, np.ndarray]]]:
    """Continuous all-to-all self-pruning on [0, 1]^{N(N-1)/2} -> exact binary hypercube {0, 1}.
    If rng is None, spins S are held fixed (deterministic pure gradient flow for unit tests).
    """
    n = W0.shape[0]
    W = W0.copy().astype(np.float64)
    np.fill_diagonal(W, 0.0)
    S = S0.copy().astype(np.int8)
    snaps: list[tuple[str, np.ndarray, np.ndarray]] = []
    if record_snaps:
        snaps.append(("p1_init_all2all", W.copy(), S.copy()))

    for sw in range(n_sweeps):
        frac = sw / max(1, n_sweeps - 1)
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

        lr = 0.012 * (1.0 - 0.55 * frac)
        for _g in range(5):
            grad = grad_W_phase1(S, W, J, alpha, eta, tau)
            gmax = float(np.max(np.abs(grad)))
            if gmax > 0.0:
                step = lr if gmax * lr <= 0.10 else 0.10 / gmax
                W = np.clip(W - step * grad, 0.0, 1.0)
                W = 0.5 * (W + W.T)
                np.fill_diagonal(W, 0.0)

        if record_snaps and sw in (4, 14, 34):
            snaps.append((f"p1_sw{sw + 1}", W.copy(), S.copy()))

    for _p in range(60):
        iu, iv = np.triu_indices(n, k=1)
        if float(np.max(np.minimum(W[iu, iv], 1.0 - W[iu, iv]))) < 1e-12:
            break
        mask_f = (W > 0.0) & (W < 1.0)
        if not np.any(mask_f):
            break
        grad = grad_W_phase1(S, W, J, alpha, eta, tau)
        gmax = float(np.max(np.abs(grad[mask_f])))
        if gmax <= 0.0:
            break
        step = 0.015 if gmax * 0.015 <= 0.06 else 0.06 / gmax
        W = np.clip(W - step * grad * mask_f, 0.0, 1.0)
        W = 0.5 * (W + W.T)
        np.fill_diagonal(W, 0.0)

    iu, iv = np.triu_indices(n, k=1)
    max_nonbin = float(np.max(np.minimum(W[iu, iv], 1.0 - W[iu, iv])))
    if record_snaps:
        snaps.append(("p1_binary", W.copy(), S.copy()))
    return W, S, max_nonbin, snaps


# ---- Self-contained cached Numba kernels (ZERO target-degree integer, ZERO connectivity guard) ----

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


@njit(cache=True)
def _exact_orc_edge_birkhoff_or_thm19(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray, u: int, v: int
) -> float:
    """Exact alpha=1/2 Ollivier-Ricci curvature with:
      1. Zero-alloc Birkhoff fast path for equal degrees 1 <= du == dv <= 4,
      2. Edge-local Theorem 19 O(du*dv) exact closed-form for mixed/high degree matching edges,
      3. Full integer MCF fallback.
    """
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
                k = _exact_orc_edge_birkhoff_or_thm19(A, A2, adj, deg, i, j)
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
def _eval_local_orc_delta_fast(
    A: np.ndarray, A2: np.ndarray, adj: np.ndarray, deg: np.ndarray,
    kmat: np.ndarray, u_list: np.ndarray, n_u: int, seen_e: np.ndarray,
    stamp: int, rem_u: np.ndarray, rem_v: np.ndarray, n_rem: int,
    aff_u: np.ndarray, aff_v: np.ndarray, aff_k: np.ndarray,
) -> tuple[float, int]:
    n_aff = 0
    d_k2 = 0.0
    for r in range(n_rem):
        ru = rem_u[r]
        rv = rem_v[r]
        ok = kmat[ru, rv]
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
                nk = _exact_orc_edge_birkhoff_or_thm19(A, A2, adj, deg, a, b)
                ok = kmat[a, b]
                d_k2 += nk * nk - ok * ok
                aff_u[n_aff] = a
                aff_v[n_aff] = b
                aff_k[n_aff] = nk
                n_aff += 1
    return d_k2, n_aff


@njit(cache=True)
def _wolff_fast(
    S: np.ndarray, adj: np.ndarray, deg: np.ndarray, J: float, T: float, state: np.uint64
) -> np.uint64:
    q = S.shape[0]
    n = deg.shape[0]
    p_add = 1.0 - math.exp(-2.0 * abs(J) / T)
    in_cluster = np.zeros(n, dtype=np.int8)
    queue = np.empty(n, dtype=np.int32)
    for al in range(q):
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
            su = S[al, u]
            du = deg[u]
            for idx in range(du):
                v = adj[u, idx]
                if in_cluster[v] == 0 and (su * S[al, v] == -1):
                    state, u01 = _rng_u01(state)
                    if u01 < p_add:
                        in_cluster[v] = 1
                        queue[tail] = v
                        tail += 1
        for k in range(tail):
            S[al, queue[k]] = -S[al, queue[k]]
    return state


@njit(cache=True)
def _run_stage_exact_shortcircuit(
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
) -> tuple[float, int, int, np.uint64]:
    """Exact-detailed-balance unconstrained 3-move kernel for the zero-target-degree
    wedge-Ricci-spin Hamiltonian with exact zero-approximation lazy-curvature lower-bound
    short-circuiting. ZERO target-degree integer, ZERO global connectivity guard.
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
    cand_u = np.empty(m_max, dtype=np.int32)
    cand_v = np.empty(m_max, dtype=np.int32)
    aff_u = np.empty(m_max, dtype=np.int32)
    aff_v = np.empty(m_max, dtype=np.int32)
    aff_k = np.empty(m_max, dtype=np.float64)
    p_cut_local = p_add_del + p_local_sw

    for step_idx in range(n_steps):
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
                d_spin = -J * float(S[0, u] * S[0, v]) if J != 0.0 else 0.0
                d_wedge = alpha_w * float(deg[u] + deg[v])
                m_new = m_edges + 1
                p_del_new = 1.0 if (m_max - m_new) == 0 else 0.5
                log_h = math.log((p_del_new * float(a_cnt)) / (p_add_cur * float(m_new)))
                state, u01 = _rng_u01(state)
                dH_lb0 = d_spin + d_wedge - eta * float(sum_cong) - gamma * max(0.0, sum_k2)
                log_ub0 = -dH_lb0 * inv_T + log_h
                if log_ub0 < 0.0 and u01 >= math.exp(log_ub0):
                    continue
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
                d_cong = _toggle_fast(A, A2, adj, deg, u, v, 1)
                if gamma != 0.0:
                    dH_lb1 = d_spin + d_wedge + eta * float(d_cong) - gamma * max(0.0, sum_k2)
                    log_ub1 = -dH_lb1 * inv_T + log_h
                    if log_ub1 < 0.0 and u01 >= math.exp(log_ub1):
                        _toggle_fast(A, A2, adj, deg, u, v, -1)
                        continue
                    d_k2, n_aff = _eval_local_orc_delta_fast(
                        A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 0, aff_u, aff_v, aff_k
                    )
                else:
                    d_k2 = 0.0
                    n_aff = 0
                dH = d_spin + d_wedge + gamma * d_k2 + eta * float(d_cong)
                log_acc = -dH * inv_T + log_h
                if log_acc >= 0.0 or u01 < math.exp(log_acc):
                    m_edges = m_new
                    sum_cong += d_cong
                    if gamma != 0.0:
                        sum_k2 += d_k2
                        for idx in range(n_aff):
                            ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                            kmat[ai, bi] = ki; kmat[bi, ai] = ki
                else:
                    _toggle_fast(A, A2, adj, deg, u, v, -1)
            else:
                ec = 0
                for i in range(n):
                    for j in range(i + 1, n):
                        if A[i, j] != 0:
                            cand_u[ec] = i
                            cand_v[ec] = j
                            ec += 1
                state, rp = _rng_next(state)
                pk = int(np.int64(rp % np.uint64(ec)))
                u = cand_u[pk]
                v = cand_v[pk]
                d_spin = J * float(S[0, u] * S[0, v]) if J != 0.0 else 0.0
                d_wedge = -alpha_w * float((deg[u] - 1) + (deg[v] - 1))
                m_new = m_edges - 1
                a_new = m_max - m_new
                p_add_new = 1.0 if m_new == 0 else 0.5
                log_h = math.log((p_add_new * float(m_edges)) / (p_del_cur * float(a_new)))
                state, u01 = _rng_u01(state)
                dH_lb0 = d_spin + d_wedge - eta * float(sum_cong) - gamma * max(0.0, sum_k2)
                log_ub0 = -dH_lb0 * inv_T + log_h
                if log_ub0 < 0.0 and u01 >= math.exp(log_ub0):
                    continue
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
                d_cong = _toggle_fast(A, A2, adj, deg, u, v, -1)
                if gamma != 0.0:
                    dH_lb1 = d_spin + d_wedge + eta * float(d_cong) - gamma * max(0.0, sum_k2)
                    log_ub1 = -dH_lb1 * inv_T + log_h
                    if log_ub1 < 0.0 and u01 >= math.exp(log_ub1):
                        _toggle_fast(A, A2, adj, deg, u, v, 1)
                        continue
                    rem_u[0] = u; rem_v[0] = v
                    d_k2, n_aff = _eval_local_orc_delta_fast(
                        A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 1, aff_u, aff_v, aff_k
                    )
                else:
                    d_k2 = 0.0
                    n_aff = 0
                dH = d_spin + d_wedge + gamma * d_k2 + eta * float(d_cong)
                log_acc = -dH * inv_T + log_h
                if log_acc >= 0.0 or u01 < math.exp(log_acc):
                    m_edges = m_new
                    sum_cong += d_cong
                    if gamma != 0.0:
                        sum_k2 += d_k2
                        kmat[u, v] = 0.0; kmat[v, u] = 0.0
                        for idx in range(n_aff):
                            ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                            kmat[ai, bi] = ki; kmat[bi, ai] = ki
                else:
                    _toggle_fast(A, A2, adj, deg, u, v, 1)
        elif u_move < p_cut_local:
            state, rz = _rng_next(state)
            z = int(np.int64(rz % np.uint64(n)))
            dz = deg[z]
            if dz < 2:
                continue
            state, r1 = _rng_next(state)
            ia = int(np.int64(r1 % np.uint64(dz)))
            state, r2 = _rng_next(state)
            ib = int(np.int64(r2 % np.uint64(dz - 1)))
            if ib >= ia:
                ib += 1
            a = adj[z, ia]; b = adj[z, ib]
            da = deg[a]; db = deg[b]
            if da < 2 or db < 2:
                continue
            state, r3 = _rng_next(state)
            ic = int(np.int64(r3 % np.uint64(da - 1)))
            c = adj[a, ic]
            if c == z:
                c = adj[a, da - 1]
            state, r4 = _rng_next(state)
            id_ = int(np.int64(r4 % np.uint64(db - 1)))
            d = adj[b, id_]
            if d == z:
                d = adj[b, db - 1]
            if c == b or d == a or c == d or A[a, d] != 0 or A[b, c] != 0:
                continue
            u, v, x, y = a, c, b, d
            d_spin = -J * float(S[0, u] * S[0, y] + S[0, x] * S[0, v] - S[0, u] * S[0, v] - S[0, x] * S[0, y]) if J != 0.0 else 0.0
            state, u01 = _rng_u01(state)
            dH_lb0 = d_spin - eta * float(sum_cong) - gamma * max(0.0, sum_k2)
            if dH_lb0 > 0.0 and u01 >= math.exp(-dH_lb0 * inv_T):
                continue
            stamp += 1
            n_u = 0
            for end in (u, v, x, y):
                if in_U[end] != stamp:
                    in_U[end] = stamp; u_list[n_u] = end; n_u += 1
                de = deg[end]
                for k in range(de):
                    w = adj[end, k]
                    if in_U[w] != stamp:
                        in_U[w] = stamp; u_list[n_u] = w; n_u += 1
            old_loc_k2 = 0.0
            if gamma != 0.0:
                stamp_lb = stamp
                for idx in range(n_u):
                    xx = u_list[idx]; dxx = deg[xx]
                    for j in range(dxx):
                        yy = adj[xx, j]
                        aa = xx if xx < yy else yy
                        bb = yy if xx < yy else xx
                        if seen_e[aa, bb] != stamp_lb:
                            seen_e[aa, bb] = stamp_lb
                            kv = kmat[aa, bb]
                            old_loc_k2 += kv * kv
            d_cong = _toggle_fast(A, A2, adj, deg, u, v, -1)
            d_cong += _toggle_fast(A, A2, adj, deg, x, y, -1)
            d_cong += _toggle_fast(A, A2, adj, deg, u, y, 1)
            d_cong += _toggle_fast(A, A2, adj, deg, x, v, 1)
            if gamma != 0.0:
                dH_lb1 = d_spin + eta * float(d_cong) - gamma * old_loc_k2
                if dH_lb1 > 0.0 and u01 >= math.exp(-dH_lb1 * inv_T):
                    _toggle_fast(A, A2, adj, deg, x, v, -1)
                    _toggle_fast(A, A2, adj, deg, u, y, -1)
                    _toggle_fast(A, A2, adj, deg, x, y, 1)
                    _toggle_fast(A, A2, adj, deg, u, v, 1)
                    continue
                stamp += 1
                rem_u[0] = u; rem_v[0] = v; rem_u[1] = x; rem_v[1] = y
                d_k2, n_aff = _eval_local_orc_delta_fast(
                    A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 2, aff_u, aff_v, aff_k
                )
            else:
                d_k2 = 0.0
                n_aff = 0
            dH = d_spin + gamma * d_k2 + eta * float(d_cong)
            if dH <= 0.0 or u01 < math.exp(-dH * inv_T):
                sum_cong += d_cong
                if gamma != 0.0:
                    sum_k2 += d_k2
                    kmat[u, v] = 0.0; kmat[v, u] = 0.0; kmat[x, y] = 0.0; kmat[y, x] = 0.0
                    for idx in range(n_aff):
                        ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                        kmat[ai, bi] = ki; kmat[bi, ai] = ki
            else:
                _toggle_fast(A, A2, adj, deg, x, v, -1)
                _toggle_fast(A, A2, adj, deg, u, y, -1)
                _toggle_fast(A, A2, adj, deg, x, y, 1)
                _toggle_fast(A, A2, adj, deg, u, v, 1)
        else:
            if m_edges < 2:
                continue
            ec = 0
            for i in range(n):
                for j in range(i + 1, n):
                    if A[i, j] != 0:
                        cand_u[ec] = i; cand_v[ec] = j; ec += 1
            state, r1 = _rng_next(state)
            i1 = int(np.int64(r1 % np.uint64(ec)))
            state, r2 = _rng_next(state)
            i2 = int(np.int64(r2 % np.uint64(ec - 1)))
            if i2 >= i1:
                i2 += 1
            u = cand_u[i1]; v = cand_v[i1]; x = cand_u[i2]; y = cand_v[i2]
            state, r3 = _rng_next(state)
            if (r3 & np.uint64(1)) != np.uint64(0):
                x, y = y, x
            if u == x or u == y or v == x or v == y or A[u, x] != 0 or A[v, y] != 0:
                continue
            d_spin = -J * float(S[0, u] * S[0, x] + S[0, v] * S[0, y] - S[0, u] * S[0, v] - S[0, x] * S[0, y]) if J != 0.0 else 0.0
            state, u01 = _rng_u01(state)
            dH_lb0 = d_spin - eta * float(sum_cong) - gamma * max(0.0, sum_k2)
            if dH_lb0 > 0.0 and u01 >= math.exp(-dH_lb0 * inv_T):
                continue
            stamp += 1
            n_u = 0
            for end in (u, v, x, y):
                if in_U[end] != stamp:
                    in_U[end] = stamp; u_list[n_u] = end; n_u += 1
                de = deg[end]
                for k in range(de):
                    w = adj[end, k]
                    if in_U[w] != stamp:
                        in_U[w] = stamp; u_list[n_u] = w; n_u += 1
            old_loc_k2 = 0.0
            if gamma != 0.0:
                stamp_lb = stamp
                for idx in range(n_u):
                    xx = u_list[idx]; dxx = deg[xx]
                    for j in range(dxx):
                        yy = adj[xx, j]
                        aa = xx if xx < yy else yy
                        bb = yy if xx < yy else xx
                        if seen_e[aa, bb] != stamp_lb:
                            seen_e[aa, bb] = stamp_lb
                            kv = kmat[aa, bb]
                            old_loc_k2 += kv * kv
            d_cong = _toggle_fast(A, A2, adj, deg, u, v, -1)
            d_cong += _toggle_fast(A, A2, adj, deg, x, y, -1)
            d_cong += _toggle_fast(A, A2, adj, deg, u, x, 1)
            d_cong += _toggle_fast(A, A2, adj, deg, v, y, 1)
            if gamma != 0.0:
                dH_lb1 = d_spin + eta * float(d_cong) - gamma * old_loc_k2
                if dH_lb1 > 0.0 and u01 >= math.exp(-dH_lb1 * inv_T):
                    _toggle_fast(A, A2, adj, deg, v, y, -1)
                    _toggle_fast(A, A2, adj, deg, u, x, -1)
                    _toggle_fast(A, A2, adj, deg, x, y, 1)
                    _toggle_fast(A, A2, adj, deg, u, v, 1)
                    continue
                stamp += 1
                rem_u[0] = u; rem_v[0] = v; rem_u[1] = x; rem_v[1] = y
                d_k2, n_aff = _eval_local_orc_delta_fast(
                    A, A2, adj, deg, kmat, u_list, n_u, seen_e, stamp, rem_u, rem_v, 2, aff_u, aff_v, aff_k
                )
            else:
                d_k2 = 0.0
                n_aff = 0
            dH = d_spin + gamma * d_k2 + eta * float(d_cong)
            if dH <= 0.0 or u01 < math.exp(-dH * inv_T):
                sum_cong += d_cong
                if gamma != 0.0:
                    sum_k2 += d_k2
                    kmat[u, v] = 0.0; kmat[v, u] = 0.0; kmat[x, y] = 0.0; kmat[y, x] = 0.0
                    for idx in range(n_aff):
                        ai = aff_u[idx]; bi = aff_v[idx]; ki = aff_k[idx]
                        kmat[ai, bi] = ki; kmat[bi, ai] = ki
            else:
                _toggle_fast(A, A2, adj, deg, v, y, -1)
                _toggle_fast(A, A2, adj, deg, u, x, -1)
                _toggle_fast(A, A2, adj, deg, x, y, 1)
                _toggle_fast(A, A2, adj, deg, u, v, 1)

    return sum_k2, sum_cong, m_edges, state


# ---- Exact Metric & Geometry Evaluators ----

def count_triangles_and_squares(A: np.ndarray) -> tuple[int, int]:
    Af = A.astype(np.int64)
    A2 = Af @ Af
    A3 = A2 @ Af
    tri = int(np.trace(A3) // 6)
    iu, iv = np.triu_indices(A.shape[0], k=1)
    cn = A2[iu, iv]
    sq = int(np.sum(cn * (cn - 1) // 2) // 2)
    return tri, sq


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
    for t in (6, 12, 15, 20):
        pt = float(np.mean(lazy ** t))
        pt1 = float(np.mean(lazy ** (t + 1)))
        out[f"d_s_loc_{t}"] = float(-2.0 * (math.log(pt1) - math.log(pt)) / (math.log(t + 1) - math.log(t)))
    return out


def compute_reeb_1width(G: nx.Graph) -> int:
    """Exact discrete Urysohn / Reeb 1-width (distance <= 2 layer-component diameter)."""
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


def exact_min_bisection_opt(A: np.ndarray, time_limit: float = 8.0) -> tuple[int, int, bool]:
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


def eval_degree_matched_shuffled_webs(
    G: nx.Graph, rng: np.random.Generator, n_reps: int = SHUF_REPS, n_milp_reps: int = 2, milp_tl: float = 6.0
) -> dict[str, float]:
    """Generate connected degree-matched configuration-model shuffled random webs and measure
    diameter, mean shortest-path distance, squares, and exact HiGHS MILP min-bisection.
    """
    if not nx.is_connected(G):
        return {
            "diam_shuf": float("nan"), "mean_dist_shuf": float("nan"),
            "sq_shuf": float("nan"), "bal_cut_shuf_ub": float("nan"),
            "bal_cut_shuf_lb": float("nan"),
        }
    edges_orig = list(G.edges())
    m = len(edges_orig)
    diams, dists, sqs, cuts_ub, cuts_lb = [], [], [], [], []
    for rep in range(n_reps):
        H = G.copy()
        elist = list(edges_orig)
        for _ in range(12 * m):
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
            if H.has_edge(u, x) or H.has_edge(v, y):
                continue
            H.remove_edge(u, v); H.remove_edge(x, y)
            H.add_edge(u, x); H.add_edge(v, y)
            if nx.is_connected(H):
                elist[i1] = (u, x); elist[i2] = (v, y)
            else:
                H.remove_edge(u, x); H.remove_edge(v, y)
                H.add_edge(u, v); H.add_edge(x, y)
        diams.append(float(nx.diameter(H)))
        dists.append(float(nx.average_shortest_path_length(H)))
        Ah = nx.to_numpy_array(H, dtype=np.int8)
        _, sq_h = count_triangles_and_squares(Ah)
        sqs.append(float(sq_h))
        if rep < n_milp_reps:
            pr_s, lb_s, _ = exact_min_bisection_opt(Ah, time_limit=milp_tl)
            cuts_ub.append(float(pr_s))
            cuts_lb.append(float(lb_s))
    return {
        "diam_shuf": float(np.mean(diams)),
        "mean_dist_shuf": float(np.mean(dists)),
        "sq_shuf": float(np.mean(sqs)),
        "bal_cut_shuf_ub": float(np.mean(cuts_ub)) if cuts_ub else float("nan"),
        "bal_cut_shuf_lb": float(np.mean(cuts_lb)) if cuts_lb else float("nan"),
    }


def total_discrete_energy(
    A: np.ndarray, S: np.ndarray, J: float, alpha: float, gamma: float, eta: float
) -> tuple[float, float, int, int]:
    """Exact from-scratch discrete energy matching H_cont(S, A) on binary A in {0, 1}."""
    A2, _, deg, _, sum_k2, sum_cong, m_edges = _compute_full_state_fast(A)
    iu, iv = np.triu_indices(A.shape[0], k=1)
    em = A[iu, iv] != 0
    eu, ev = iu[em], iv[em]
    e_spin = float(-J * np.sum(S[0, eu].astype(np.int64) * S[0, ev].astype(np.int64))) if len(eu) > 0 else 0.0
    e_wedge = float(0.5 * alpha * np.sum(deg.astype(np.int64) * (deg.astype(np.int64) - 1)))
    H = float(e_spin + e_wedge + gamma * sum_k2 + eta * float(sum_cong))
    return H, float(sum_k2), int(sum_cong), int(m_edges)


def _snapshot_movie_frame(stage_label: str, W_or_A: np.ndarray, S: np.ndarray, is_continuous: bool) -> dict:
    n = W_or_A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    if is_continuous:
        ws = W_or_A[iu, iv]
        active = ws >= 0.15
        eu, ev, ew = iu[active], iv[active], ws[active]
        # For dense all-to-all continuous layout, place nodes on a 3D Fibonacci sphere if very dense,
        # else spring layout on live graph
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
            "edge_flat": [False] * len(eu),
            "spin0": [int(x) for x in S[0]],
            "mean_deg": round(float(W_or_A.sum(axis=1).mean()), 3),
            "frac_flat": 0.0,
            "rms_kappa": 0.0,
            "squares": 0,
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
        return {
            "stage": stage_label,
            "is_continuous": False,
            "positions": pts,
            "edges": [[int(u), int(v)] for u, v in zip(eu, ev)],
            "weights": [1.0] * len(eu),
            "edge_flat": [bool(abs(kv) < 1e-9) for kv in ks],
            "spin0": [int(x) for x in S[0]],
            "mean_deg": round(float(A.sum(axis=1).mean()), 3),
            "frac_flat": round(float(np.mean(np.abs(ks) < 1e-9)) if len(ks) > 0 else 0.0, 4),
            "rms_kappa": round(float(math.sqrt(max(0.0, sk2) / max(1, me))), 4),
            "squares": int(sq),
            "max_nonbin": 0.0,
        }


def run_single_job(task: dict) -> tuple[dict, np.ndarray, np.ndarray, np.ndarray, list[dict] | None]:
    arm = str(task["arm"])
    n = int(task["n"])
    seed = int(task["seed"])
    J = float(task["J"])
    alpha = float(task["alpha"])
    gamma = float(task["gamma"])
    eta = float(task["eta"])
    tau = float(task["tau"])
    W0 = task["W0"]
    S0 = task["S0"]
    record_movie = bool(task["record_movie"])

    # Verify strictly dense all-to-all continuous initial state W0 in [0.4, 0.6]
    iu, iv = np.triu_indices(n, k=1)
    w0_vals = W0[iu, iv]
    w0_min = float(np.min(w0_vals))
    w0_max = float(np.max(w0_vals))
    w0_all_in_range = bool(w0_min >= 0.4 - 1e-12 and w0_max <= 0.6 + 1e-12)
    assert w0_all_in_range, f"Initial W0 not in [0.4, 0.6]: [{w0_min}, {w0_max}]"

    rng = np.random.default_rng(task["mc_ss"])
    t0 = time.perf_counter()

    # Phase 1: Continuous all-to-all self-pruning on [0, 1]^{N(N-1)/2} -> {0, 1}
    W1, S1, max_nonbin, p1_snaps = continuous_phase1(
        W0, S0, J, alpha, eta, tau, rng, n_sweeps=80, record_snaps=record_movie
    )
    t_p1 = time.perf_counter() - t0
    A1 = (W1 >= 0.5).astype(np.int8)
    G1 = nx.from_numpy_array(A1)
    p1_bipartite = bool(nx.is_bipartite(G1))
    p1_connected = bool(nx.is_connected(G1))
    p1_mean_deg = float(A1.sum(axis=1).mean())
    p1_tri, p1_sq = count_triangles_and_squares(A1)

    movie_frames: list[dict] | None = [] if record_movie else None
    if record_movie and movie_frames is not None:
        for lbl, W_sn, S_sn in p1_snaps:
            movie_frames.append(_snapshot_movie_frame(lbl, W_sn, S_sn, is_continuous=(lbl != "p1_binary")))

    # Phase 2: Exact-detailed-balance self-wiring on H_cont|_{0,1} (NO reset!)
    A = A1.copy()
    S = S1.copy()
    A2, adj, deg, kmat, sum_k2, sum_cong, m_edges = _compute_full_state_fast(A)
    st_u64 = np.uint64(int(rng.integers(1, (1 << 63) - 1, dtype=np.uint64)))
    wolff = WOLFF_EVERY if J < 0.0 else 0
    sched = build_phase2_schedule(n)
    snap_labels = {"eq5", "w2_g4", "w4_g4", "w6_g4", "q2"}

    for lbl, T, n_st, p_ad, p_loc in sched:
        sum_k2, sum_cong, m_edges, st_u64 = _run_stage_exact_shortcircuit(
            S, A, A2, adj, deg, kmat, sum_k2, sum_cong, m_edges,
            J, alpha, gamma, eta, float(T), int(n_st),
            SPIN_PICKS_PER_STEP, wolff, float(p_ad), float(p_loc), np.uint64(st_u64),
        )
        if record_movie and movie_frames is not None and lbl in snap_labels:
            movie_frames.append(_snapshot_movie_frame(f"p2_{lbl}", A, S, is_continuous=False))

    t_p2 = time.perf_counter() - t0 - t_p1

    # Exact from-scratch recomputation (zero drift check)
    H_fin, true_k2, true_sc, true_m = total_discrete_energy(A, S, J, alpha, gamma, eta)
    assert true_sc == sum_cong and true_m == m_edges, f"State drift: sc {sum_cong} vs {true_sc}, m {m_edges} vs {true_m}"
    if gamma != 0.0:
        assert abs(sum_k2 - true_k2) < 1e-8, f"k2 drift {sum_k2} vs {true_k2}"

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

    # Spin-blind and perfect flat 2D manifold classification
    spin_blind_flat, orientable = classify_flat_surface_strict(A)
    a01_key = ""
    a01_shape = ""
    perf_flat = False
    if spin_blind_flat:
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
        except Exception:
            a01_key = ""
        perf_flat = bool(is_conn and is_bip and frac_d4 == 1.0 and rms_k < 1e-9 and true_sc == 0 and a01_key != "")

    # Intrinsic locality & 2D geometry metrics
    diam = int(nx.diameter(G)) if is_conn else -1
    mean_dist = float(nx.average_shortest_path_length(G)) if is_conn else float("nan")
    reeb_1w = int(compute_reeb_1width(G)) if is_conn else 0
    spec = exact_local_spectral_dims(A) if true_m > 0 else {"d_s_loc_15": 0.0}
    n_conn = int(nx.node_connectivity(G)) if is_conn else 0
    is_3conn = bool(n_conn >= 3)
    L_mat = nx.laplacian_matrix(G).toarray().astype(np.float64)
    lam2 = float(np.linalg.eigvalsh(L_mat)[1]) if n > 1 else 0.0

    # Exact HiGHS MILP min-bisection (unpack in EXACT order: primal_ub, dual_lb, is_opt!)
    milp_tl = 8.0 if arm == "af_info_ricci" else 4.0
    bal_cut_ub, bal_cut_lb, bal_cut_opt = exact_min_bisection_opt(A, time_limit=milp_tl)

    # Paired degree-matched configuration-model shuffled random webs
    shuf_rng = np.random.default_rng(task["shuf_ss"])
    n_milp_shuf = 2 if arm == "af_info_ricci" else 1
    sh = eval_degree_matched_shuffled_webs(
        G, shuf_rng, n_reps=SHUF_REPS, n_milp_reps=n_milp_shuf, milp_tl=6.0 if arm == "af_info_ricci" else 3.0
    )
    dist_ratio = float(mean_dist / sh["mean_dist_shuf"]) if (is_conn and sh["mean_dist_shuf"] > 0) else float("nan")
    diam_diff = float(diam - sh["diam_shuf"]) if is_conn else float("nan")
    cut_reduction = float(sh["bal_cut_shuf_ub"] - bal_cut_ub) if (bal_cut_ub >= 0 and not math.isnan(sh["bal_cut_shuf_ub"])) else float("nan")

    row = {
        "arm": arm,
        "n": n,
        "seed": seed,
        "J": J,
        "alpha": alpha,
        "gamma": gamma,
        "eta": eta,
        "tau": tau,
        "w0_min": w0_min,
        "w0_max": w0_max,
        "p1_max_nonbin": max_nonbin,
        "p1_bipartite": p1_bipartite,
        "p1_connected": p1_connected,
        "p1_mean_deg": p1_mean_deg,
        "p1_triangles": p1_tri,
        "p1_squares": p1_sq,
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
        "spin_blind_flat_surface": bool(spin_blind_flat),
        "perfect_flat_surface": bool(perf_flat),
        "a01_key": a01_key,
        "a01_shape": a01_shape,
        "is_3connected": is_3conn,
        "node_connectivity": n_conn,
        "lambda2": lam2,
        "diam": diam,
        "diam_shuf": sh["diam_shuf"],
        "diam_diff": diam_diff,
        "mean_dist": mean_dist,
        "mean_dist_shuf": sh["mean_dist_shuf"],
        "dist_ratio": dist_ratio,
        "sq_shuf": sh["sq_shuf"],
        "bal_cut_primal_ub": int(bal_cut_ub),
        "bal_cut_dual_lb": int(bal_cut_lb),
        "bal_cut_opt": bool(bal_cut_opt),
        "bal_cut_shuf_ub": sh["bal_cut_shuf_ub"],
        "bal_cut_shuf_lb": sh["bal_cut_shuf_lb"],
        "cut_reduction": cut_reduction,
        "d_s_loc_15": float(spec["d_s_loc_15"]),
        "reeb_1width": reeb_1w,
        "p1_seconds": round(t_p1, 3),
        "p2_seconds": round(t_p2, 3),
    }
    return row, A, S, A1, movie_frames


def evaluate_gates(df: pd.DataFrame) -> tuple[dict, dict, dict]:
    """Compute exact aggregates, paired exact tests, and pre-registered H092a/b/c gates."""
    aggs: dict[str, dict] = {}
    for arm_name, *_ in ARMS:
        for n in N_LIST:
            sub = df[(df["arm"] == arm_name) & (df["n"] == n)].sort_values("seed")
            key = f"{arm_name}_N{n}"
            aggs[key] = {
                "n_seeds": int(len(sub)),
                "p1_max_nonbin_max": float(sub["p1_max_nonbin"].max()),
                "p1_bipartite_count": int(sub["p1_bipartite"].sum()),
                "single_component_count": int(sub["is_connected"].sum()),
                "bipartite_count": int(sub["is_bipartite"].sum()),
                "triangles_total": int(sub["triangles"].sum()),
                "triangles_pos_count": int((sub["triangles"] > 0).sum()),
                "deg4_exact_count": int((sub["frac_d4"] == 1.0).sum()),
                "mean_deg": float(sub["mean_deg"].mean()),
                "rms_kappa_mean": float(sub["rms_kappa"].mean()),
                "frac_flat_edges_mean": float(sub["frac_flat_edges"].mean()),
                "squares_mean": float(sub["squares"].mean()),
                "sq_shuf_mean": float(sub["sq_shuf"].mean()),
                "perfect_flat_surface_count": int(sub["perfect_flat_surface"].sum()),
                "spin_blind_flat_surface_count": int(sub["spin_blind_flat_surface"].sum()),
                "n_3connected": int(sub["is_3connected"].sum()),
                "diam_mean": float(sub["diam"].mean()),
                "diam_shuf_mean": float(sub["diam_shuf"].mean()),
                "diam_gt_shuf_count": int((sub["diam"] > sub["diam_shuf"]).sum()),
                "mean_dist_mean": float(sub["mean_dist"].mean()),
                "mean_dist_shuf_mean": float(sub["mean_dist_shuf"].mean()),
                "mean_dist_gt_shuf_count": int((sub["mean_dist"] > sub["mean_dist_shuf"]).sum()),
                "dist_ratio_mean": float(sub["dist_ratio"].mean()),
                "bal_cut_primal_ub_mean": float(sub["bal_cut_primal_ub"].mean()),
                "bal_cut_primal_ub_min": int(sub["bal_cut_primal_ub"].min()),
                "bal_cut_dual_lb_min": int(sub["bal_cut_dual_lb"].min()),
                "bal_cut_shuf_ub_mean": float(sub["bal_cut_shuf_ub"].mean()),
                "bal_cut_lt_shuf_count": int((sub["bal_cut_primal_ub"] < sub["bal_cut_shuf_ub"]).sum()),
                "d_s_loc_15_mean": float(sub["d_s_loc_15"].mean()),
                "reeb_1width_mean": float(sub["reeb_1width"].mean()),
            }

    # Exact paired tests
    af36 = df[(df["arm"] == "af_info_ricci") & (df["n"] == 36)].sort_values("seed")
    af48 = df[(df["arm"] == "af_info_ricci") & (df["n"] == 48)].sort_values("seed")
    hr36 = df[(df["arm"] == "hebb_pos_ricci") & (df["n"] == 36)].sort_values("seed")
    hr48 = df[(df["arm"] == "hebb_pos_ricci") & (df["n"] == 48)].sort_values("seed")
    hp36 = df[(df["arm"] == "hebb_pos_pure") & (df["n"] == 36)].sort_values("seed")
    hp48 = df[(df["arm"] == "hebb_pos_pure") & (df["n"] == 48)].sort_values("seed")

    af_all = pd.concat([af36, af48], ignore_index=True)
    hr_all = pd.concat([hr36, hr48], ignore_index=True)

    # Spin-blind flat surface discordant pairs (AF vs Hebb_ricci)
    n10_36 = int(np.sum(af36["spin_blind_flat_surface"].values & (~hr36["spin_blind_flat_surface"].values)))
    n01_36 = int(np.sum((~af36["spin_blind_flat_surface"].values) & hr36["spin_blind_flat_surface"].values))
    n10_48 = int(np.sum(af48["spin_blind_flat_surface"].values & (~hr48["spin_blind_flat_surface"].values)))
    n01_48 = int(np.sum((~af48["spin_blind_flat_surface"].values) & hr48["spin_blind_flat_surface"].values))
    n10_pool = n10_36 + n10_48
    n01_pool = n01_36 + n01_48
    p_flat_pool = float(binomtest(n10_pool, n10_pool + n01_pool, 0.5, alternative="greater").pvalue) if (n10_pool + n01_pool) > 0 else 1.0

    # Cut reduction paired sign test (AF emergent < shuffled)
    cut_wins = int(np.sum(af_all["bal_cut_primal_ub"].values < af_all["bal_cut_shuf_ub"].values))
    cut_losses = int(np.sum(af_all["bal_cut_primal_ub"].values > af_all["bal_cut_shuf_ub"].values))
    p_cut_red = float(binomtest(cut_wins, cut_wins + cut_losses, 0.5, alternative="greater").pvalue) if (cut_wins + cut_losses) > 0 else 1.0

    # AF vs Hebb_pure paired wins on mean_dist & squares
    md_wins_36 = int(np.sum(af36["mean_dist"].values > hp36["mean_dist"].values))
    md_wins_48 = int(np.sum(af48["mean_dist"].values > hp48["mean_dist"].values))
    sq_wins_36 = int(np.sum(af36["squares"].values > hp36["squares"].values))
    sq_wins_48 = int(np.sum(af48["squares"].values > hp48["squares"].values))

    paired = {
        "flat_af_vs_hebb_ricci_n10_n01_N36": [n10_36, n01_36],
        "flat_af_vs_hebb_ricci_n10_n01_N48": [n10_48, n01_48],
        "flat_af_vs_hebb_ricci_pooled_p": p_flat_pool,
        "cut_af_lt_shuf_wins_losses_pooled": [cut_wins, cut_losses],
        "cut_af_lt_shuf_pooled_p": p_cut_red,
        "af_vs_hebb_pure_md_wins_N36": md_wins_36,
        "af_vs_hebb_pure_md_wins_N48": md_wins_48,
        "af_vs_hebb_pure_sq_wins_N36": sq_wins_36,
        "af_vs_hebb_pure_sq_wins_N48": sq_wins_48,
    }

    a36, a48 = aggs["af_info_ricci_N36"], aggs["af_info_ricci_N48"]
    r36, r48 = aggs["hebb_pos_ricci_N36"], aggs["hebb_pos_ricci_N48"]
    p36, p48 = aggs["hebb_pos_pure_N36"], aggs["hebb_pos_pure_N48"]

    # Gate H092a
    c_92a = {
        "all_w0_dense_in_04_06": bool((df[df["arm"] == "af_info_ricci"]["w0_min"] >= 0.4 - 1e-12).all() and (df[df["arm"] == "af_info_ricci"]["w0_max"] <= 0.6 + 1e-12).all()),
        "p1_exact_binary_16_16": bool(a36["p1_max_nonbin_max"] <= 1e-9 and a48["p1_max_nonbin_max"] <= 1e-9),
        "p1_bipartite_16_16": bool(a36["p1_bipartite_count"] == 8 and a48["p1_bipartite_count"] == 8),
        "conn_bip_notri_N36": bool(a36["single_component_count"] == 8 and a36["bipartite_count"] == 8 and a36["triangles_total"] == 0),
        "conn_bip_notri_N48": bool(a48["single_component_count"] == 8 and a48["bipartite_count"] == 8 and a48["triangles_total"] == 0),
        "deg4_reg_N36": bool(a36["deg4_exact_count"] >= 7 and 3.98 <= a36["mean_deg"] <= 4.02),
        "deg4_reg_N48": bool(a48["deg4_exact_count"] >= 7 and 3.98 <= a48["mean_deg"] <= 4.02),
        "flat_yield_N36": bool(a36["perfect_flat_surface_count"] >= 4 and a36["rms_kappa_mean"] <= 0.055 and a36["squares_mean"] >= 34.0),
        "flat_yield_N48": bool(a48["perfect_flat_surface_count"] >= 2 and a48["rms_kappa_mean"] <= 0.075 and a48["squares_mean"] >= 44.0),
    }

    # Gate H092b
    c_92b = {
        "md_gt_shuf_16_16": bool(a36["mean_dist_gt_shuf_count"] == 8 and a48["mean_dist_gt_shuf_count"] == 8),
        "diam_gt_shuf_16_16": bool(a36["diam_gt_shuf_count"] == 8 and a48["diam_gt_shuf_count"] == 8),
        "dist_ratio_thresholds": bool(a36["dist_ratio_mean"] >= 1.10 and a48["dist_ratio_mean"] >= 1.16),
        "size_scaling_growth": bool(a48["dist_ratio_mean"] > a36["dist_ratio_mean"] and a48["mean_dist_mean"] > a36["mean_dist_mean"]),
        "non_pinched_3conn_milp_N36": bool(a36["n_3connected"] == 8 and a36["bal_cut_dual_lb_min"] >= 6 and a36["bal_cut_primal_ub_min"] >= 10),
        "non_pinched_3conn_milp_N48": bool(a48["n_3connected"] == 8 and a48["bal_cut_dual_lb_min"] >= 8 and a48["bal_cut_primal_ub_min"] >= 10),
        "cut_lt_shuf_means": bool(a36["bal_cut_primal_ub_mean"] < a36["bal_cut_shuf_ub_mean"] and a48["bal_cut_primal_ub_mean"] < a48["bal_cut_shuf_ub_mean"]),
        "cut_lt_shuf_pooled_ge12_p05": bool(cut_wins >= 12 and p_cut_red < 0.05),
        "intrinsic_2d_N48": bool(a48["d_s_loc_15_mean"] >= 1.72 and a48["reeb_1width_mean"] >= 5.50),
    }

    # Gate H092c
    c_92c = {
        "hebb_ricci_zero_flat_bip": bool(
            r36["perfect_flat_surface_count"] == 0 and r48["perfect_flat_surface_count"] == 0
            and r36["bipartite_count"] == 0 and r48["bipartite_count"] == 0
            and r36["triangles_pos_count"] == 8 and r48["triangles_pos_count"] == 8
        ),
        "af_beats_hebb_ricci_spin_blind": bool(n10_36 > n01_36 and n10_48 > n01_48 and p_flat_pool < 0.01),
        "af_beats_hebb_ricci_rms_sq": bool(
            a36["rms_kappa_mean"] < r36["rms_kappa_mean"] and a48["rms_kappa_mean"] < r48["rms_kappa_mean"]
            and a36["squares_mean"] > r36["squares_mean"] and a48["squares_mean"] > r48["squares_mean"]
        ),
        "hebb_pure_expander": bool(
            p36["perfect_flat_surface_count"] == 0 and p48["perfect_flat_surface_count"] == 0
            and p36["bipartite_count"] == 0 and p48["bipartite_count"] == 0
            and p36["dist_ratio_mean"] <= 1.04 and p48["dist_ratio_mean"] <= 1.04
        ),
        "af_beats_hebb_pure_md_sq_16_16": bool(
            md_wins_36 == 8 and md_wins_48 == 8 and sq_wins_36 == 8 and sq_wins_48 == 8
        ),
    }

    gates = {
        "H092a_all_to_all_continuous_to_2d_manifold_emergence": {"passed": all(c_92a.values()), "checks": c_92a},
        "H092b_spatial_locality_separation_vs_shuffled_webs": {"passed": all(c_92b.values()), "checks": c_92b},
        "H092c_causal_necessity_vs_hebbian_positive_controls": {"passed": all(c_92c.values()), "checks": c_92c},
    }
    return aggs, paired, gates


def warmup_numba() -> None:
    """Single-process JIT warmup to populate on-disk cache before spawning 4 workers."""
    A = np.zeros((6, 6), dtype=np.int8)
    A[0, 1] = A[1, 0] = 1
    S = np.ones((1, 6), dtype=np.int8)
    A2, adj, deg, kmat, sk2, sc, me = _compute_full_state_fast(A)
    _run_stage_exact_shortcircuit(
        S, A, A2, adj, deg, kmat, sk2, sc, me,
        -98.0, 14.0, 10.0, 2.0, 1.0, 10, 4, 80, 0.2, 0.7, np.uint64(42),
    )


def build_tasks() -> tuple[list[dict], dict[str, np.ndarray]]:
    """Deterministically build all 48 paired tasks from SeedSequence([60060, 127])."""
    master_ss = np.random.SeedSequence(list(SEED_STREAM))
    pair_streams = master_ss.spawn(len(N_LIST) * N_SEEDS)
    tasks: list[dict] = []
    init_arrays: dict[str, np.ndarray] = {}
    p_idx = 0
    for n in N_LIST:
        for seed in range(N_SEEDS):
            p_ss = pair_streams[p_idx]
            p_idx += 1
            init_ss, *arm_streams = p_ss.spawn(1 + 2 * len(ARMS))
            rng_init = np.random.default_rng(init_ss)
            W0, S0 = make_all_to_all_start(n, rng_init)
            init_arrays[f"W0_N{n}_s{seed}"] = W0.astype(np.float32)
            init_arrays[f"S0_N{n}_s{seed}"] = S0.astype(np.int8)
            for a_i, (arm_name, J, alpha, gamma, eta, tau) in enumerate(ARMS):
                mc_ss = arm_streams[2 * a_i]
                shuf_ss = arm_streams[2 * a_i + 1]
                tasks.append({
                    "arm": arm_name, "n": n, "seed": seed,
                    "J": J, "alpha": alpha, "gamma": gamma, "eta": eta, "tau": tau,
                    "W0": W0, "S0": S0,
                    "mc_ss": mc_ss, "shuf_ss": shuf_ss,
                    "record_movie": bool(n == 48 and seed == 0),
                })
    return tasks, init_arrays


def main() -> None:
    t_start = time.perf_counter()
    warmup_numba()
    t_jit = time.perf_counter() - t_start
    print(f"EXP-060 Numba warmup done in {t_jit:.1f}s. Launching 48 jobs on {MAX_WORKERS} workers...", flush=True)

    tasks, init_arrays = build_tasks()
    rows: list[dict] = []
    npz_data: dict[str, np.ndarray] = dict(init_arrays)
    movie_data: dict = {"n": 48, "seed": 0, "arms": {}}

    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        for row, A, S, A1, mframes in ex.map(run_single_job, tasks):
            rows.append(row)
            k = f"{row['arm']}_N{row['n']}_s{row['seed']}"
            npz_data[f"A_{k}"] = A.astype(np.int8)
            npz_data[f"S_{k}"] = S.astype(np.int8)
            npz_data[f"A1_{k}"] = A1.astype(np.int8)
            if mframes is not None:
                movie_data["arms"][row["arm"]] = {"frames": mframes}
            print(
                f"  {k:24s} | p1={row['p1_seconds']:4.1f}s p2={row['p2_seconds']:4.1f}s "
                f"nb={row['p1_max_nonbin']:.0e} bip={str(row['is_bipartite']):5s} "
                f"flat={str(row['perfect_flat_surface']):5s}({row['a01_key']:14s}) "
                f"rms={row['rms_kappa']:.4f} sq={row['squares']:2d} tri={row['triangles']:2d} | "
                f"dm={row['diam']}/{row['diam_shuf']:.1f} md={row['mean_dist']:.3f}/{row['mean_dist_shuf']:.3f}({row['dist_ratio']:.2f}x) "
                f"cut={row['bal_cut_primal_ub']:2d}(lb={row['bal_cut_dual_lb']:2d})/{row['bal_cut_shuf_ub']:4.1f} "
                f"rw={row['reeb_1width']} ds={row['d_s_loc_15']:.2f}",
                flush=True,
            )

    runtime_s = time.perf_counter() - t_start
    df = pd.DataFrame(rows)
    aggs, paired, gates = evaluate_gates(df)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **npz_data)
    (OUT_DIR / "movie_data.json").write_text(json.dumps(movie_data, separators=(",", ":")), encoding="utf-8")

    summary = {
        "experiment": "EXP-060",
        "seed_stream": list(SEED_STREAM),
        "runtime_seconds": round(runtime_s, 2),
        "jit_seconds": round(t_jit, 2),
        "max_workers": MAX_WORKERS,
        "n_runs": len(rows),
        "aggregates": aggs,
        "paired_tests": paired,
        "gates": gates,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\nEXP-060 completed in {runtime_s:.1f}s (48 runs, {MAX_WORKERS} workers).", flush=True)
    for gname, gval in gates.items():
        print(f"  {gname}: {'PASS' if gval['passed'] else 'FAIL'} -> {gval['checks']}", flush=True)


if __name__ == "__main__":
    main()
