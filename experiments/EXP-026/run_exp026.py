"""EXP-026: High-q Paramagnetic Co-Evolving Spin-Graph Hamiltonians.

Crosses the q = Omega(ln N) combinatorial graph entropy barrier diagnosed in
EXP-024 while remaining strictly inside the paramagnetic phase (|J| = 0.25 <
beta_c(RRG-4) = 0.3466, zero single-domain freezing), using an exact
Rao-Blackwellized Block-Gibbs spin-edge sampler (heat-bath spin sweeps +
single-edge Block-Gibbs toggles + symmetric 2-edge Block-Gibbs switches) with
exact detailed balance for the single-rule soft-degree Hamiltonian:

    H(S, A) = -J sum_{alpha=1}^q sum_{i<j} A_ij S_i^(alpha) S_j^(alpha)
              + mu sum_{i<j} A_ij
              + lam sum_i (d_i - 4)^2
              + kappa sum_{i<j} max(0, cn(i, j) - 2),

with exact paramagnetic 1-edge chemical potential mu = q * ln cosh(|J|),
lam = 16.0, q = 384, ZERO hard degree-4, ZERO hard bipartition, ZERO explicit
square counting, and ZERO coordinates.

Pre-registered in experiments/EXP-026/SPECIFICATION.md (commit f226279).
Fresh disjoint seed stream: np.random.SeedSequence([26026, 51]).
"""

from __future__ import annotations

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

OUT_DIR = ROOT / "results" / "EXP-026"

Q_SPINS = 384
N_LIST = (32, 48)
N_SEEDS = 8
RAMP_STAGES = 10
SWEEPS_PER_RAMP = 100
EQ_SWEEPS = 1400
J_START = 0.10
J_END = 0.25
LAM_VAL = 16.0
BOOT_REPS = 2000

ARMS: list[tuple[str, float, float, float]] = [
    ("ferro_q384", +J_END, LAM_VAL, 0.0),
    ("antiferro_q384", -J_END, LAM_VAL, 0.0),
    ("antiferro_q384_cn2", -J_END, LAM_VAL, 6.0),
    ("null_q0_cn2", 0.0, LAM_VAL, 6.0),
]


def brute_force_energy(
    S: np.ndarray, A: np.ndarray, J: float, mu: float, lam: float, kappa: float
) -> float:
    """Exact reference Hamiltonian H(S, A) at beta = 1.0."""
    A_i = A.astype(np.int64)
    S_f = S.astype(np.float64)
    e_spin = -0.5 * J * float(np.sum((S_f @ A_i) * S_f))
    m_edges = int(A_i.sum()) // 2
    e_mu = mu * float(m_edges)
    deg = A_i.sum(axis=1)
    e_deg = lam * float(np.sum((deg - 4) ** 2))
    cn = A_i @ A_i
    np.fill_diagonal(cn, 0)
    e_cn = 0.5 * kappa * float(np.sum(np.maximum(0, cn - 2)))
    return e_spin + e_mu + e_deg + e_cn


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
def _delta_cn_single(A: np.ndarray, cn: np.ndarray, i: int, j: int, delta: int) -> int:
    n = A.shape[0]
    cn_change = 0
    for w in range(n):
        if w == i or w == j:
            continue
        if A[j, w] != 0:
            old_c = cn[i, w]
            new_c = old_c + delta
            old_ex = old_c - 2 if old_c > 2 else 0
            new_ex = new_c - 2 if new_c > 2 else 0
            cn_change += new_ex - old_ex
        if A[i, w] != 0:
            old_c = cn[j, w]
            new_c = old_c + delta
            old_ex = old_c - 2 if old_c > 2 else 0
            new_ex = new_c - 2 if new_c > 2 else 0
            cn_change += new_ex - old_ex
    return cn_change


@njit(cache=False)
def _add_edge_structs(
    A: np.ndarray,
    deg: np.ndarray,
    cn: np.ndarray,
    nbr: np.ndarray,
    nbr_pos: np.ndarray,
    edge_u: np.ndarray,
    edge_v: np.ndarray,
    edge_pos: np.ndarray,
    n_edges: int,
    i: int,
    j: int,
) -> tuple[int, int]:
    """Add edge (i, j) (must currently be 0), returning (new_n_edges, cn_excess_delta)."""
    if i > j:
        tmp = i
        i = j
        j = tmp
    cn_d = _delta_cn_single(A, cn, i, j, 1)
    n = A.shape[0]
    A[i, j] = 1
    A[j, i] = 1
    for w in range(n):
        if w == i or w == j:
            continue
        if A[j, w] != 0:
            cn[i, w] += 1
            cn[w, i] += 1
        if A[i, w] != 0:
            cn[j, w] += 1
            cn[w, j] += 1
    di = deg[i]
    nbr[i, di] = j
    nbr_pos[i, j] = di
    deg[i] = di + 1

    dj = deg[j]
    nbr[j, dj] = i
    nbr_pos[j, i] = dj
    deg[j] = dj + 1

    edge_u[n_edges] = i
    edge_v[n_edges] = j
    edge_pos[i, j] = n_edges
    edge_pos[j, i] = n_edges
    return n_edges + 1, cn_d


@njit(cache=False)
def _rem_edge_structs(
    A: np.ndarray,
    deg: np.ndarray,
    cn: np.ndarray,
    nbr: np.ndarray,
    nbr_pos: np.ndarray,
    edge_u: np.ndarray,
    edge_v: np.ndarray,
    edge_pos: np.ndarray,
    n_edges: int,
    i: int,
    j: int,
) -> tuple[int, int]:
    """Remove edge (i, j) (must currently be 1), returning (new_n_edges, cn_excess_delta)."""
    if i > j:
        tmp = i
        i = j
        j = tmp
    cn_d = _delta_cn_single(A, cn, i, j, -1)
    n = A.shape[0]
    A[i, j] = 0
    A[j, i] = 0
    for w in range(n):
        if w == i or w == j:
            continue
        if A[j, w] != 0:
            cn[i, w] -= 1
            cn[w, i] -= 1
        if A[i, w] != 0:
            cn[j, w] -= 1
            cn[w, j] -= 1

    # Remove j from nbr[i]
    pi = nbr_pos[i, j]
    last_i = deg[i] - 1
    last_nb_i = nbr[i, last_i]
    nbr[i, pi] = last_nb_i
    nbr_pos[i, last_nb_i] = pi
    nbr_pos[i, j] = -1
    deg[i] = last_i

    # Remove i from nbr[j]
    pj = nbr_pos[j, i]
    last_j = deg[j] - 1
    last_nb_j = nbr[j, last_j]
    nbr[j, pj] = last_nb_j
    nbr_pos[j, last_nb_j] = pj
    nbr_pos[j, i] = -1
    deg[j] = last_j

    # Remove from edge list via swap-with-last
    pe = edge_pos[i, j]
    last_e = n_edges - 1
    lu = edge_u[last_e]
    lv = edge_v[last_e]
    edge_u[pe] = lu
    edge_v[pe] = lv
    edge_pos[lu, lv] = pe
    edge_pos[lv, lu] = pe
    edge_pos[i, j] = -1
    edge_pos[j, i] = -1
    return last_e, cn_d


@njit(cache=False)
def _exp_lookup(val_int: int, J: float, exp_tab: np.ndarray, offset: int) -> float:
    idx = val_int + offset
    if 0 <= idx < exp_tab.shape[0]:
        return exp_tab[idx]
    return math.exp(J * float(val_int))


@njit(cache=False)
def _tanh_lookup(val_int: int, J: float, tanh_tab: np.ndarray, offset: int) -> float:
    idx = val_int + offset
    if 0 <= idx < tanh_tab.shape[0]:
        return tanh_tab[idx]
    return math.tanh(J * float(val_int))


@njit(cache=False)
def _build_tables(J: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # exp_tab[k + 256] = exp(J * k) for k in [-256, 255]
    exp_tab = np.empty(512, dtype=np.float64)
    for idx in range(512):
        exp_tab[idx] = math.exp(J * float(idx - 256))
    # tanh_tab[k + 128] = tanh(J * k) for k in [-128, 127]
    tanh_tab = np.empty(256, dtype=np.float64)
    for idx in range(256):
        tanh_tab[idx] = math.tanh(J * float(idx - 128))
    # hb_prob[h + 128] = 1 / (1 + exp(-2 * J * h)) = P(S_i = +1 | h)
    hb_prob = np.empty(256, dtype=np.float64)
    for idx in range(256):
        x = 2.0 * J * float(idx - 128)
        if x >= 0.0:
            hb_prob[idx] = 1.0 / (1.0 + math.exp(-x))
        else:
            ex = math.exp(x)
            hb_prob[idx] = ex / (1.0 + ex)
    return exp_tab, tanh_tab, hb_prob


@njit(cache=False)
def _block_gibbs_single_edge_logratio(
    S: np.ndarray,
    nbr: np.ndarray,
    deg: np.ndarray,
    J: float,
    tanh_tab: np.ndarray,
    i: int,
    j: int,
    delta: int,
) -> float:
    """Exact log ratio sum_alpha ln[z_new^(alpha) / z_old^(alpha)] - delta * q * ln cosh(J)
    for toggling edge (i, j) while integrating out (S_i, S_j) across all q copies."""
    if J == 0.0:
        return 0.0
    q = S.shape[0]
    tJ = math.tanh(J)
    di = deg[i]
    dj = deg[j]
    total = 0.0
    for alpha in range(q):
        hi = 0
        for m in range(di):
            k = nbr[i, m]
            if k != j:
                hi += S[alpha, k]
        hj = 0
        for m in range(dj):
            k = nbr[j, m]
            if k != i:
                hj += S[alpha, k]
        ti = _tanh_lookup(hi, J, tanh_tab, 128)
        tj = _tanh_lookup(hj, J, tanh_tab, 128)
        total += math.log(1.0 + tJ * ti * tj)
    return float(delta) * total


@njit(cache=False)
def _resample_pair_spins(
    S: np.ndarray,
    nbr: np.ndarray,
    deg: np.ndarray,
    J: float,
    exp_tab: np.ndarray,
    i: int,
    j: int,
    a_new: int,
    state: np.uint64,
) -> np.uint64:
    """Exact 4-state conditional Gibbs draw of (S_i^(alpha), S_j^(alpha)) given A_new and S_{-{i,j}}."""
    q = S.shape[0]
    di = deg[i]
    dj = deg[j]
    for alpha in range(q):
        hi = 0
        for m in range(di):
            k = nbr[i, m]
            if k != j:
                hi += S[alpha, k]
        hj = 0
        for m in range(dj):
            k = nbr[j, m]
            if k != i:
                hj += S[alpha, k]
        w0 = _exp_lookup(-hi - hj + a_new, J, exp_tab, 256)  # (-1, -1)
        w1 = _exp_lookup(-hi + hj - a_new, J, exp_tab, 256)  # (-1, +1)
        w2 = _exp_lookup(hi - hj - a_new, J, exp_tab, 256)   # (+1, -1)
        w3 = _exp_lookup(hi + hj + a_new, J, exp_tab, 256)   # (+1, +1)
        z = w0 + w1 + w2 + w3
        state, u = _rng_u01(state)
        r = u * z
        if r < w0:
            S[alpha, i] = -1
            S[alpha, j] = -1
        elif r < w0 + w1:
            S[alpha, i] = -1
            S[alpha, j] = 1
        elif r < w0 + w1 + w2:
            S[alpha, i] = 1
            S[alpha, j] = -1
        else:
            S[alpha, i] = 1
            S[alpha, j] = 1
    return state


@njit(cache=False)
def _block_gibbs_switch_logratio(
    S: np.ndarray,
    A: np.ndarray,
    nbr: np.ndarray,
    deg: np.ndarray,
    J: float,
    exp_tab: np.ndarray,
    u: int,
    v: int,
    x: int,
    y: int,
) -> float:
    """Exact 16-state log ratio sum_alpha ln[z_new^(alpha) / z_old^(alpha)]
    for 2-edge switch (u,v),(x,y) -> (u,x),(v,y) integrating out (S_u,S_v,S_x,S_y)."""
    if J == 0.0:
        return 0.0
    q = S.shape[0]
    du = deg[u]
    dv = deg[v]
    dx = deg[x]
    dy = deg[y]
    a_uy = int(A[u, y])
    a_vx = int(A[v, x])

    total = 0.0
    for alpha in range(q):
        hu = 0
        for m in range(du):
            k = nbr[u, m]
            if k != v and k != x and k != y:
                hu += S[alpha, k]
        hv = 0
        for m in range(dv):
            k = nbr[v, m]
            if k != u and k != x and k != y:
                hv += S[alpha, k]
        hx = 0
        for m in range(dx):
            k = nbr[x, m]
            if k != u and k != v and k != y:
                hx += S[alpha, k]
        hy = 0
        for m in range(dy):
            k = nbr[y, m]
            if k != u and k != v and k != x:
                hy += S[alpha, k]

        z_old = 0.0
        z_new = 0.0
        for mask in range(16):
            su = 1 if (mask & 1) != 0 else -1
            sv = 1 if (mask & 2) != 0 else -1
            sx = 1 if (mask & 4) != 0 else -1
            sy = 1 if (mask & 8) != 0 else -1
            base = hu * su + hv * sv + hx * sx + hy * sy + a_uy * su * sy + a_vx * sv * sx
            z_old += _exp_lookup(base + su * sv + sx * sy, J, exp_tab, 256)
            z_new += _exp_lookup(base + su * sx + sv * sy, J, exp_tab, 256)
        total += math.log(z_new / z_old)
    return total


@njit(cache=False)
def _resample_quad_spins(
    S: np.ndarray,
    A: np.ndarray,
    nbr: np.ndarray,
    deg: np.ndarray,
    J: float,
    exp_tab: np.ndarray,
    u: int,
    v: int,
    x: int,
    y: int,
    state: np.uint64,
) -> np.uint64:
    """Exact 16-state conditional Gibbs draw of (S_u,S_v,S_x,S_y) after switch (u,x),(v,y) active."""
    q = S.shape[0]
    du = deg[u]
    dv = deg[v]
    dx = deg[x]
    dy = deg[y]
    a_uy = int(A[u, y])
    a_vx = int(A[v, x])
    w = np.empty(16, dtype=np.float64)

    for alpha in range(q):
        hu = 0
        for m in range(du):
            k = nbr[u, m]
            if k != v and k != x and k != y:
                hu += S[alpha, k]
        hv = 0
        for m in range(dv):
            k = nbr[v, m]
            if k != u and k != x and k != y:
                hv += S[alpha, k]
        hx = 0
        for m in range(dx):
            k = nbr[x, m]
            if k != u and k != v and k != y:
                hx += S[alpha, k]
        hy = 0
        for m in range(dy):
            k = nbr[y, m]
            if k != u and k != v and k != x:
                hy += S[alpha, k]

        z = 0.0
        for mask in range(16):
            su = 1 if (mask & 1) != 0 else -1
            sv = 1 if (mask & 2) != 0 else -1
            sx = 1 if (mask & 4) != 0 else -1
            sy = 1 if (mask & 8) != 0 else -1
            e_int = hu * su + hv * sv + hx * sx + hy * sy + su * sx + sv * sy + a_uy * su * sy + a_vx * sv * sx
            val = _exp_lookup(e_int, J, exp_tab, 256)
            w[mask] = val
            z += val
        state, u01 = _rng_u01(state)
        r = u01 * z
        acc = 0.0
        chosen = 15
        for mask in range(16):
            acc += w[mask]
            if r < acc:
                chosen = mask
                break
        S[alpha, u] = 1 if (chosen & 1) != 0 else -1
        S[alpha, v] = 1 if (chosen & 2) != 0 else -1
        S[alpha, x] = 1 if (chosen & 4) != 0 else -1
        S[alpha, y] = 1 if (chosen & 8) != 0 else -1
    return state


@njit(cache=False)
def _run_sweeps_numba(
    S: np.ndarray,
    A: np.ndarray,
    deg: np.ndarray,
    cn: np.ndarray,
    nbr: np.ndarray,
    nbr_pos: np.ndarray,
    edge_u: np.ndarray,
    edge_v: np.ndarray,
    edge_pos: np.ndarray,
    n_edges: int,
    J: float,
    lam: float,
    kappa: float,
    n_sweeps: int,
    seed_u64: np.uint64,
) -> tuple[int, int, int, int, int, np.uint64]:
    """Run n_sweeps of exact 3-move Rao-Blackwellized Block-Gibbs dynamics.

    Returns (new_n_edges, edge_props, edge_acc, sw_props, sw_acc, new_state).
    """
    q = S.shape[0]
    n = A.shape[0]
    exp_tab, tanh_tab, hb_prob = _build_tables(J)
    state = seed_u64
    if state == np.uint64(0):
        state = np.uint64(0x9E3779B97F4A7C15)

    edge_props = 0
    edge_acc = 0
    sw_props = 0
    sw_acc = 0

    for _sw in range(n_sweeps):
        # 1. Exact heat-bath spin sweep over all q copies x n vertices
        if J != 0.0:
            for i in range(n):
                di = deg[i]
                for alpha in range(q):
                    h = 0
                    for m in range(di):
                        h += S[alpha, nbr[i, m]]
                    idx = h + 128
                    if 0 <= idx < 256:
                        p_plus = hb_prob[idx]
                    else:
                        p_plus = 1.0 / (1.0 + math.exp(-2.0 * J * float(h)))
                    state, u01 = _rng_u01(state)
                    S[alpha, i] = 1 if u01 < p_plus else -1

        # 2. N single-edge Rao-Blackwellized Block-Gibbs toggles (soft degrees!)
        for _e in range(n):
            state, r1 = _rng_next(state)
            i = np.int64(r1 % np.uint64(n))
            state, r2 = _rng_next(state)
            j = np.int64(r2 % np.uint64(n - 1))
            if j >= i:
                j += 1
            if i > j:
                tmp = i
                i = j
                j = tmp

            delta = 1 if A[i, j] == 0 else -1
            di = deg[i]
            dj = deg[j]
            d_deg = lam * float(
                (di + delta - 4) * (di + delta - 4)
                - (di - 4) * (di - 4)
                + (dj + delta - 4) * (dj + delta - 4)
                - (dj - 4) * (dj - 4)
            )
            d_cn = kappa * float(_delta_cn_single(A, cn, i, j, delta)) if kappa != 0.0 else 0.0
            log_spin = _block_gibbs_single_edge_logratio(S, nbr, deg, J, tanh_tab, i, j, delta)
            log_alpha = log_spin - d_deg - d_cn

            edge_props += 1
            accept = False
            if log_alpha >= 0.0:
                accept = True
            else:
                state, u01 = _rng_u01(state)
                if u01 < math.exp(log_alpha):
                    accept = True
            if accept:
                if delta == 1:
                    n_edges, _ = _add_edge_structs(
                        A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, i, j
                    )
                else:
                    n_edges, _ = _rem_edge_structs(
                        A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, i, j
                    )
                if J != 0.0:
                    state = _resample_pair_spins(
                        S, nbr, deg, J, exp_tab, i, j, 1 if delta == 1 else 0, state
                    )
                edge_acc += 1

        # 3. 2*N symmetric 2-edge Rao-Blackwellized Block-Gibbs switches
        for _s in range(2 * n):
            if n_edges < 2:
                break
            state, r1 = _rng_next(state)
            e1 = np.int64(r1 % np.uint64(n_edges))
            state, r2 = _rng_next(state)
            e2 = np.int64(r2 % np.uint64(n_edges - 1))
            if e2 >= e1:
                e2 += 1
            u = int(edge_u[e1])
            v = int(edge_v[e1])
            x = int(edge_u[e2])
            y = int(edge_v[e2])
            state, r3 = _rng_next(state)
            if (r3 & np.uint64(1)) != np.uint64(0):
                tmp = x
                x = y
                y = tmp
            if u == x or u == y or v == x or v == y:
                continue
            if A[u, x] != 0 or A[v, y] != 0:
                continue

            sw_props += 1
            log_spin = _block_gibbs_switch_logratio(S, A, nbr, deg, J, exp_tab, u, v, x, y)

            # Exact sequential cn delta via temporary apply & conditional revert
            n_edges, d1 = _rem_edge_structs(
                A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, u, v
            )
            n_edges, d2 = _rem_edge_structs(
                A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, x, y
            )
            n_edges, d3 = _add_edge_structs(
                A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, u, x
            )
            n_edges, d4 = _add_edge_structs(
                A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, v, y
            )
            d_cn = kappa * float(d1 + d2 + d3 + d4) if kappa != 0.0 else 0.0
            log_alpha = log_spin - d_cn

            accept = False
            if log_alpha >= 0.0:
                accept = True
            else:
                state, u01 = _rng_u01(state)
                if u01 < math.exp(log_alpha):
                    accept = True

            if accept:
                if J != 0.0:
                    state = _resample_quad_spins(S, A, nbr, deg, J, exp_tab, u, v, x, y, state)
                sw_acc += 1
            else:
                # Exact reverse undo
                n_edges, _ = _rem_edge_structs(
                    A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, v, y
                )
                n_edges, _ = _rem_edge_structs(
                    A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, u, x
                )
                n_edges, _ = _add_edge_structs(
                    A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, x, y
                )
                n_edges, _ = _add_edge_structs(
                    A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, u, v
                )

    return n_edges, edge_props, edge_acc, sw_props, sw_acc, state


def init_graph_structs(A_init: np.ndarray) -> tuple:
    n = A_init.shape[0]
    max_e = n * (n - 1) // 2
    A = np.zeros((n, n), dtype=np.int8)
    deg = np.zeros(n, dtype=np.int32)
    cn = np.zeros((n, n), dtype=np.int32)
    nbr = np.full((n, n), -1, dtype=np.int32)
    nbr_pos = np.full((n, n), -1, dtype=np.int32)
    edge_u = np.zeros(max_e, dtype=np.int32)
    edge_v = np.zeros(max_e, dtype=np.int32)
    edge_pos = np.full((n, n), -1, dtype=np.int32)
    n_edges = 0
    for i in range(n):
        for j in range(i + 1, n):
            if A_init[i, j] != 0:
                n_edges, _ = _add_edge_structs(
                    A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges, i, j
                )
    return A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges


def count_triangles_and_squares(A: np.ndarray) -> tuple[int, int]:
    A_i = A.astype(np.int64)
    A2 = A_i @ A_i
    n_tri = int(np.sum(A_i * A2)) // 6
    cn = A2.copy()
    np.fill_diagonal(cn, 0)
    n_sq = int(np.sum(cn * (cn - 1) // 2)) // 4
    return n_tri, n_sq


def rewire_connected_degree_preserving(
    G_lcc: nx.Graph, rng: np.random.Generator, n_rewires: int = 5, bipartite_only: bool = False
) -> float:
    n = G_lcc.number_of_nodes()
    m = G_lcc.number_of_edges()
    if n <= 3 or m <= n - 1:
        return float(nx.average_shortest_path_length(G_lcc)) if n > 1 else 0.0

    base = nx.convert_node_labels_to_integers(G_lcc)
    color = nx.bipartite.color(base) if bipartite_only else None

    vals: list[float] = []
    for _ in range(n_rewires):
        H = base.copy()
        if bipartite_only and color is not None:
            edges = [(u, v) if color[u] == 0 else (v, u) for u, v in H.edges()]
        else:
            edges = list(H.edges())
        n_tries = 12 * m
        for _t in range(n_tries):
            idx1 = int(rng.integers(0, m))
            idx2 = int(rng.integers(0, m - 1))
            if idx2 >= idx1:
                idx2 += 1
            u, v = edges[idx1]
            x, y = edges[idx2]
            if bipartite_only:
                # u, x in color 0; v, y in color 1 -> new edges (u, y) and (x, v) stay bipartite!
                if u == x or v == y:
                    continue
                if H.has_edge(u, y) or H.has_edge(x, v):
                    continue
                H.remove_edge(u, v)
                H.remove_edge(x, y)
                H.add_edge(u, y)
                H.add_edge(x, v)
                if nx.is_connected(H):
                    edges[idx1] = (u, y)
                    edges[idx2] = (x, v)
                else:
                    H.remove_edge(u, y)
                    H.remove_edge(x, v)
                    H.add_edge(u, v)
                    H.add_edge(x, y)
            else:
                if rng.random() < 0.5:
                    x, y = y, x
                if u == x or v == y or u == y or v == x:
                    continue
                if H.has_edge(u, x) or H.has_edge(v, y):
                    continue
                H.remove_edge(u, v)
                H.remove_edge(x, y)
                H.add_edge(u, x)
                H.add_edge(v, y)
                if nx.is_connected(H):
                    edges[idx1] = (u, x)
                    edges[idx2] = (v, y)
                else:
                    H.remove_edge(u, x)
                    H.remove_edge(v, y)
                    H.add_edge(u, v)
                    H.add_edge(x, y)
        vals.append(float(nx.average_shortest_path_length(H)))
    return float(np.mean(vals))


def measure_graph_state(
    S: np.ndarray, A: np.ndarray, J: float, rng_rewire: np.random.Generator
) -> dict[str, float | int | bool]:
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    m = G.number_of_edges()
    deg = A.sum(axis=1)
    n_tri, n_sq = count_triangles_and_squares(A)
    is_bip = bool(nx.is_bipartite(G))

    comps = list(nx.connected_components(G))
    n_comp = len(comps)
    comp_sizes = sorted((len(c) for c in comps), reverse=True)
    lcc_nodes = max(comps, key=len)
    n_lcc = len(lcc_nodes)
    lcc_frac = n_lcc / float(n)
    frac_deg4 = float(np.mean(deg == 4))

    A_i = A.astype(np.int64)
    cn = A_i @ A_i
    np.fill_diagonal(cn, 0)
    iu, iv = np.triu_indices(n, k=1)
    cn_u = cn[iu, iv]
    cn_excess_pairs = int(np.sum(cn_u > 2))
    cn_pos = cn_u[cn_u > 0]
    frac_cn_in_02 = float(np.mean(cn_pos == 2)) if len(cn_pos) > 0 else 0.0

    G_lcc = G.subgraph(lcc_nodes).copy()
    if n_lcc > 1:
        mean_dist_lcc = float(nx.average_shortest_path_length(G_lcc))
        diam_lcc = int(nx.diameter(G_lcc))
        rew_dist = rewire_connected_degree_preserving(G_lcc, rng_rewire, n_rewires=5, bipartite_only=False)
        dist_ratio = mean_dist_lcc / rew_dist if rew_dist > 0.0 else 1.0
        if nx.is_bipartite(G_lcc):
            rew_bip = rewire_connected_degree_preserving(G_lcc, rng_rewire, n_rewires=5, bipartite_only=True)
            dist_ratio_bip = mean_dist_lcc / rew_bip if rew_bip > 0.0 else 1.0
        else:
            dist_ratio_bip = float("nan")
    else:
        mean_dist_lcc = 0.0
        diam_lcc = 0
        rew_dist = 0.0
        dist_ratio = 1.0
        dist_ratio_bip = float("nan")

    # Mean |magnetization| across the q spin copies (verifies paramagnetic non-freezing!)
    mean_abs_mag = float(np.mean(np.abs(np.mean(S, axis=1))))

    return {
        "n_edges": int(m),
        "mean_deg": float(np.mean(deg)),
        "frac_deg4": frac_deg4,
        "triangles": int(n_tri),
        "triangles_per_n": n_tri / float(n),
        "squares": int(n_sq),
        "squares_per_n": n_sq / float(n),
        "odd_cycle_free": is_bip,
        "n_components": int(n_comp),
        "max_comp_size": int(n_lcc),
        "lcc_frac": lcc_frac,
        "comp_sizes": ",".join(str(x) for x in comp_sizes),
        "cn_excess_pairs": cn_excess_pairs,
        "frac_cn_in_02": frac_cn_in_02,
        "mean_dist_lcc": mean_dist_lcc,
        "diam_lcc": diam_lcc,
        "dist_ratio_vs_rewired": dist_ratio,
        "dist_ratio_vs_bipartite_rewired": dist_ratio_bip,
        "mean_abs_mag": mean_abs_mag,
    }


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
        A[u, v] = 1
        A[v, u] = 1
    return A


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

    master_ss = np.random.SeedSequence([26026, 51])
    total_runs = len(N_LIST) * len(ARMS) * N_SEEDS
    child_streams = master_ss.spawn(total_runs + 2)
    boot_rng = np.random.default_rng(child_streams[-1])

    j_ramp = np.linspace(J_START, J_END, RAMP_STAGES)

    # Warm up Numba JIT
    A_w0 = np.zeros((6, 6), dtype=np.int8)
    A_w0[0, 1] = A_w0[1, 0] = 1
    A_w0[2, 3] = A_w0[3, 2] = 1
    A_w, deg_w, cn_w, nbr_w, nbrp_w, eu_w, ev_w, ep_w, ne_w = init_graph_structs(A_w0)
    S_w = np.ones((8, 6), dtype=np.int8)
    _run_sweeps_numba(S_w, A_w, deg_w, cn_w, nbr_w, nbrp_w, eu_w, ev_w, ep_w, ne_w, -0.25, 16.0, 6.0, 2, np.uint64(123))

    rows: list[dict] = []
    saved_arrays: dict[str, np.ndarray] = {}
    movie_data: dict[str, dict] = {
        "meta": {
            "experiment": "EXP-026",
            "n": 32,
            "seed": 0,
            "q_spins": Q_SPINS,
            "j_end": J_END,
            "lam": LAM_VAL,
            "note": "3D vertex coordinates computed solely from graph shortest-path distances via stress majorization (for drawing only; zero coordinates enter the Hamiltonian).",
        },
        "arms": {},
    }

    stream_idx = 0
    for n in N_LIST:
        for arm_name, J_target, lam, kappa in ARMS:
            sign_J = 0.0 if J_target == 0.0 else (1.0 if J_target > 0.0 else -1.0)
            for seed_idx in range(N_SEEDS):
                rng = np.random.default_rng(child_streams[stream_idx])
                stream_idx += 1

                A0 = make_initial_connected_er(n, rng)
                A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges = init_graph_structs(A0)
                S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(Q_SPINS, n))

                record_movie = (
                    n == 32
                    and seed_idx == 0
                    and arm_name in ("ferro_q384", "antiferro_q384", "antiferro_q384_cn2")
                )
                frames: list[dict] = []
                prev_pos: np.ndarray | None = None

                def _snap(stage_label: str, j_val: float, sweep_num: int) -> None:
                    nonlocal prev_pos
                    G_s = nx.from_numpy_array(A)
                    pos = positions(G_s, before=prev_pos, rounds=180)
                    prev_pos = pos
                    iu, iv = np.triu_indices(n, k=1)
                    mask = A[iu, iv] != 0
                    edges_list = [[int(u), int(v)] for u, v in zip(iu[mask], iv[mask])]
                    n_tri_s, n_sq_s = count_triangles_and_squares(A)
                    comps_s = list(nx.connected_components(G_s))
                    comp_id = [0] * n
                    for cid, comp in enumerate(sorted(comps_s, key=len, reverse=True)):
                        for v_id in comp:
                            comp_id[v_id] = cid
                    lcc_s = max(comps_s, key=len)
                    frames.append(
                        {
                            "stage": stage_label,
                            "J": round(float(j_val), 3),
                            "sweep": int(sweep_num),
                            "positions": packed(pos),
                            "edges": edges_list,
                            "comp_id": comp_id,
                            "triangles_per_n": round(n_tri_s / float(n), 3),
                            "squares_per_n": round(n_sq_s / float(n), 3),
                            "lcc_frac": round(len(lcc_s) / float(n), 3),
                            "n_components": int(len(comps_s)),
                            "is_bipartite": bool(nx.is_bipartite(G_s)),
                        }
                    )

                if record_movie:
                    _snap("init", 0.0, 0)

                state_u64 = np.uint64(int(rng.integers(1, 2**63 - 1)))
                tot_ep = tot_ea = tot_sp = tot_sa = 0
                sweeps_done = 0

                # Ramp stages
                for st_idx, j_mag in enumerate(j_ramp):
                    j_cur = sign_J * float(j_mag)
                    n_edges, ep, ea, sp, sa, state_u64 = _run_sweeps_numba(
                        S, A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges,
                        j_cur, lam, kappa, SWEEPS_PER_RAMP, np.uint64(state_u64)
                    )
                    tot_ep += ep
                    tot_ea += ea
                    tot_sp += sp
                    tot_sa += sa
                    sweeps_done += SWEEPS_PER_RAMP
                    if record_movie and st_idx in (1, 4, 7, 9):
                        _snap(f"ramp{st_idx+1}", j_cur, sweeps_done)

                # Equilibrium sweeps in 4 chunks (so we can record movie milestones cleanly)
                eq_chunks = [350, 350, 350, 350]
                last_sw_acc = 0.0
                for c_idx, n_sw in enumerate(eq_chunks):
                    n_edges, ep, ea, sp, sa, state_u64 = _run_sweeps_numba(
                        S, A, deg, cn, nbr, nbr_pos, edge_u, edge_v, edge_pos, n_edges,
                        J_target, lam, kappa, n_sw, np.uint64(state_u64)
                    )
                    tot_ep += ep
                    tot_ea += ea
                    tot_sp += sp
                    tot_sa += sa
                    sweeps_done += n_sw
                    last_sw_acc = sa / float(sp) if sp > 0 else 0.0
                    if record_movie:
                        _snap(f"eq{c_idx+1}", J_target, sweeps_done)

                # Exact structural invariant checks
                cn_exact = A.astype(np.int32) @ A.astype(np.int32)
                np.fill_diagonal(cn_exact, 0)
                assert np.array_equal(cn, cn_exact), "cn drift!"
                assert np.array_equal(deg, A.sum(axis=1)), "deg drift!"
                assert int(A.sum()) // 2 == n_edges, "n_edges drift!"

                mu_final = Q_SPINS * math.log(math.cosh(abs(J_target))) if J_target != 0.0 else 0.0
                energy = brute_force_energy(S, A, J_target, mu_final, lam, kappa)
                metrics = measure_graph_state(S, A, J_target, rng)

                row = {
                    "arm": arm_name,
                    "n": int(n),
                    "seed": int(seed_idx),
                    "J": float(J_target),
                    "mu": float(mu_final),
                    "lam": float(lam),
                    "kappa": float(kappa),
                    "final_energy": float(energy),
                    "edge_acc_rate": tot_ea / float(tot_ep) if tot_ep > 0 else 0.0,
                    "switch_acc_rate": tot_sa / float(tot_sp) if tot_sp > 0 else 0.0,
                    "switch_acc_rate_final": last_sw_acc,
                    **metrics,
                }
                rows.append(row)

                key = f"{arm_name}_N{n}_s{seed_idx}"
                saved_arrays[f"A_{key}"] = A.astype(np.uint8)
                # Save first 16 spin copies for lightweight raw spin verification + full mean_abs_mag
                saved_arrays[f"S16_{key}"] = S[:16].astype(np.int8)

                if record_movie:
                    movie_data["arms"][arm_name] = {
                        "J": J_target,
                        "lam": lam,
                        "kappa": kappa,
                        "frames": frames,
                    }

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **saved_arrays)
    with open(OUT_DIR / "coevolving_movie_data.json", "w", encoding="utf-8") as f:
        json.dump(movie_data, f, separators=(",", ":"))

    agg: dict[str, dict[str, dict]] = {}
    ci_cols = [
        "triangles_per_n",
        "squares_per_n",
        "lcc_frac",
        "n_components",
        "max_comp_size",
        "frac_deg4",
        "mean_deg",
        "cn_excess_pairs",
        "frac_cn_in_02",
        "mean_dist_lcc",
        "diam_lcc",
        "dist_ratio_vs_rewired",
        "dist_ratio_vs_bipartite_rewired",
        "mean_abs_mag",
        "switch_acc_rate_final",
    ]
    for arm_name, _, _, _ in ARMS:
        agg[arm_name] = {}
        for n in N_LIST:
            sub = df[(df["arm"] == arm_name) & (df["n"] == n)]
            cell: dict[str, object] = {
                "n_runs": int(len(sub)),
                "bipartite_count": int(sub["odd_cycle_free"].sum()),
                "bipartite_frac": float(sub["odd_cycle_free"].mean()),
            }
            for col in ci_cols:
                m, lo, hi = bootstrap_ci(sub[col].to_numpy(), boot_rng)
                cell[col] = {
                    "mean": None if math.isnan(m) else m,
                    "ci_lo": None if math.isnan(lo) else lo,
                    "ci_hi": None if math.isnan(hi) else hi,
                }
            agg[arm_name][str(n)] = cell

    # Evaluate pre-registered pass/fail gates verbatim from SPECIFICATION.md
    gates: dict[str, dict] = {}

    # H073a_g1_ferro_k5_collapse
    g1_ok = True
    g1_det = {}
    for n_str in ("32", "48"):
        fc = agg["ferro_q384"][n_str]
        nc = agg["null_q0_cn2"][n_str]
        c_tri = fc["triangles_per_n"]["mean"] >= 1.20 and fc["triangles_per_n"]["ci_lo"] > nc["triangles_per_n"]["ci_hi"]
        c_nonbip = fc["bipartite_count"] == 0
        c_frag = (
            fc["lcc_frac"]["mean"] <= 0.45
            and nc["lcc_frac"]["mean"] >= 0.95
            and fc["lcc_frac"]["ci_hi"] < nc["lcc_frac"]["ci_lo"]
        )
        c_deg = 3.75 <= fc["mean_deg"]["mean"] <= 4.25
        ok_n = bool(c_tri and c_nonbip and c_frag and c_deg)
        g1_ok = g1_ok and ok_n
        g1_det[f"N{n_str}"] = {
            "pass": ok_n,
            "tri_ok": bool(c_tri),
            "nonbip_ok": bool(c_nonbip),
            "frag_ok": bool(c_frag),
            "deg_ok": bool(c_deg),
            "tri": fc["triangles_per_n"]["mean"],
            "lcc": fc["lcc_frac"]["mean"],
            "mean_deg": fc["mean_deg"]["mean"],
        }
    gates["H073a_g1_ferro_k5_collapse"] = {"pass": g1_ok, "details": g1_det}

    # H073b_g2_antiferro_triangle_free
    g2_ok = True
    g2_det = {}
    for n_str in ("32", "48"):
        afc = agg["antiferro_q384"][n_str]
        fc = agg["ferro_q384"][n_str]
        nc = agg["null_q0_cn2"][n_str]
        c_tri = (
            afc["triangles_per_n"]["mean"] <= 0.02
            and afc["triangles_per_n"]["ci_hi"] < nc["triangles_per_n"]["ci_lo"]
            and afc["triangles_per_n"]["ci_hi"] < fc["triangles_per_n"]["ci_lo"]
        )
        c_bip = afc["bipartite_count"] >= 6 and fc["bipartite_count"] == 0 and nc["bipartite_count"] <= 1
        ok_n = bool(c_tri and c_bip)
        g2_ok = g2_ok and ok_n
        g2_det[f"N{n_str}"] = {
            "pass": ok_n,
            "tri_ok": bool(c_tri),
            "bip_ok": bool(c_bip),
            "af_tri": afc["triangles_per_n"]["mean"],
            "af_bip": afc["bipartite_count"],
            "null_bip": nc["bipartite_count"],
        }
    gates["H073b_g2_antiferro_triangle_free"] = {"pass": g2_ok, "details": g2_det}

    # H073b_g3_antiferro_k44_collapse
    g3_ok = True
    g3_det = {}
    for n_str in ("32", "48"):
        afc = agg["antiferro_q384"][n_str]
        nc = agg["null_q0_cn2"][n_str]
        sq_ratio = (
            afc["squares_per_n"]["mean"] / nc["squares_per_n"]["mean"]
            if nc["squares_per_n"]["mean"] > 0.0
            else float("inf")
        )
        c_sq = (
            afc["squares_per_n"]["mean"] >= 2.50
            and sq_ratio >= 5.0
            and afc["squares_per_n"]["ci_lo"] > nc["squares_per_n"]["ci_hi"]
        )
        c_frag = (
            afc["lcc_frac"]["mean"] <= 0.45
            and afc["lcc_frac"]["ci_hi"] < nc["lcc_frac"]["ci_lo"]
        )
        c_deg = 3.75 <= afc["mean_deg"]["mean"] <= 4.25
        ok_n = bool(c_sq and c_frag and c_deg)
        g3_ok = g3_ok and ok_n
        g3_det[f"N{n_str}"] = {
            "pass": ok_n,
            "sq_ok": bool(c_sq),
            "frag_ok": bool(c_frag),
            "deg_ok": bool(c_deg),
            "af_sq": afc["squares_per_n"]["mean"],
            "null_sq": nc["squares_per_n"]["mean"],
            "sq_ratio": sq_ratio,
            "af_lcc": afc["lcc_frac"]["mean"],
            "mean_deg": afc["mean_deg"]["mean"],
        }
    gates["H073b_g3_antiferro_k44_collapse"] = {"pass": g3_ok, "details": g3_det}

    # H073c_g4_spin_induced_square_condensation
    g4_ok = True
    g4_det = {}
    for n_str in ("32", "48"):
        cnc = agg["antiferro_q384_cn2"][n_str]
        afc = agg["antiferro_q384"][n_str]
        nc = agg["null_q0_cn2"][n_str]
        sq_ratio_null = (
            cnc["squares_per_n"]["mean"] / nc["squares_per_n"]["mean"]
            if nc["squares_per_n"]["mean"] > 0.0
            else float("inf")
        )
        c_tri = cnc["triangles_per_n"]["mean"] <= 0.02
        c_cn = cnc["cn_excess_pairs"]["mean"] <= 0.50
        c_sq = (
            cnc["squares_per_n"]["mean"] >= 1.00
            and sq_ratio_null >= 3.0
            and cnc["squares_per_n"]["ci_lo"] > nc["squares_per_n"]["ci_hi"]
            and cnc["squares_per_n"]["ci_hi"] < afc["squares_per_n"]["ci_lo"]
        )
        ok_n = bool(c_tri and c_cn and c_sq)
        g4_ok = g4_ok and ok_n
        g4_det[f"N{n_str}"] = {
            "pass": ok_n,
            "tri_ok": bool(c_tri),
            "cn_ok": bool(c_cn),
            "sq_ok": bool(c_sq),
            "cn2_sq": cnc["squares_per_n"]["mean"],
            "null_sq": nc["squares_per_n"]["mean"],
            "af_sq": afc["squares_per_n"]["mean"],
            "sq_ratio_null": sq_ratio_null,
            "cn_excess": cnc["cn_excess_pairs"]["mean"],
        }
    gates["H073c_g4_spin_induced_square_condensation"] = {"pass": g4_ok, "details": g4_det}

    # H073c_g5_theorem3_island_fragmentation (evaluated at N=48)
    cnc48 = agg["antiferro_q384_cn2"]["48"]
    nc48 = agg["null_q0_cn2"]["48"]
    g5_ok = bool(
        cnc48["lcc_frac"]["mean"] <= 0.65
        and nc48["lcc_frac"]["mean"] >= 0.95
        and cnc48["lcc_frac"]["ci_hi"] < nc48["lcc_frac"]["ci_lo"]
    )
    gates["H073c_g5_theorem3_island_fragmentation"] = {
        "pass": g5_ok,
        "details": {
            "N48": {
                "pass": g5_ok,
                "cn2_lcc": cnc48["lcc_frac"]["mean"],
                "cn2_lcc_ci_hi": cnc48["lcc_frac"]["ci_hi"],
                "null_lcc": nc48["lcc_frac"]["mean"],
                "null_lcc_ci_lo": nc48["lcc_frac"]["ci_lo"],
                "cn2_max_comp": cnc48["max_comp_size"]["mean"],
                "cn2_frac_cn_in_02": cnc48["frac_cn_in_02"]["mean"],
                "cn2_dist_ratio_bip": cnc48["dist_ratio_vs_bipartite_rewired"]["mean"],
            }
        },
    }

    hypotheses = {
        "H073a": "OBSERVED" if g1_ok else "REFUTED",
        "H073b": "OBSERVED" if (g2_ok and g3_ok) else "REFUTED",
        "H073c": "OBSERVED" if (g4_ok and g5_ok) else "REFUTED",
    }

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-026",
        "seed_stream": [26026, 51],
        "runtime_seconds": round(elapsed, 2),
        "config": {
            "q_spins": Q_SPINS,
            "n_list": list(N_LIST),
            "n_seeds": N_SEEDS,
            "ramp_stages": RAMP_STAGES,
            "sweeps_per_ramp": SWEEPS_PER_RAMP,
            "eq_sweeps": EQ_SWEEPS,
            "j_start": J_START,
            "j_end": J_END,
            "lam": LAM_VAL,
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

    print(f"EXP-026 complete in {elapsed:.2f}s | Gates: {summary['gates_passed']}/{summary['gates_total']}")
    print("Hypotheses:", json.dumps(hypotheses))
    for arm_name, _, _, _ in ARMS:
        for n_str in ("32", "48"):
            c = agg[arm_name][n_str]
            db = c["dist_ratio_vs_bipartite_rewired"]["mean"]
            db_s = f"{db:.3f}" if db is not None else "  nan"
            print(
                f"  {arm_name:20s} N={n_str} | tri/N={c['triangles_per_n']['mean']:.3f} "
                f"sq/N={c['squares_per_n']['mean']:.3f} bip={c['bipartite_count']}/8 "
                f"lcc={c['lcc_frac']['mean']:.3f} (maxC={c['max_comp_size']['mean']:.1f}) "
                f"deg={c['mean_deg']['mean']:.2f} cn02={c['frac_cn_in_02']['mean']:.3f} "
                f"dr_bip={db_s} |m|={c['mean_abs_mag']['mean']:.3f} sw_acc={c['switch_acc_rate_final']['mean']:.3f}"
            )


if __name__ == "__main__":
    main()
