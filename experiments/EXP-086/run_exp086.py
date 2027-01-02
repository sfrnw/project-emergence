"""EXP-086: Breaking the N = 256 Shortcut-Torus Scaling Wall via L1 V-Funnel Ricci Flatness
(SCALE 2/4 -> 3/4 Adjudication; 128 Unselected Networks + Full 3-Rule Spin Universality).

Author: Aleksandr Safronov, in collaboration with AI.
Pre-registered in experiments/EXP-086/SPECIFICATION.md (commit da21e60).
Companion Lean 4.37.1 module:
  mathematics/lean/EmergenceProofs/L1RicciFunnelGap.lean (8 kernel-verified statements; 142 across 24 modules).
Fresh unseen evaluation seed stream: np.random.SeedSequence([86086, 521]).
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
os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(os.environ.get("TEMP", "C:/Temp")) / "numba_cache_exp086"))

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(ROOT / "experiments" / "EXP-073"),
    str(ROOT / "experiments" / "EXP-072"),
    str(ROOT / "experiments" / "EXP-048"),
    str(ROOT / "research" / "astra" / "A01"),
    str(ROOT / "reports" / "verification"),
    str(ROOT / "src"),
]

import networkx as nx
from numba import njit
import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.stats import binomtest

from emergence.fast_growth import _around, _detour, _include, _proper4, _square_sides, _write
import run_exp048 as law
from run_exp048 import (
    _exact_orc_edge_lazy_ultra as curvature,
    _is_connected_fast as connected,
    _list_non_bridges_fast as non_bridges,
    _rng_next,
    _rng_u01,
    _toggle_fast as toggle,
)
import run_exp072 as spins
import run_exp073 as r73
import surface as a01_surface

OUT_DIR = ROOT / "results" / "EXP-086"
SEED_STREAM = (86086, 521)
SIZES = (64, 100, 144, 256)
SPIN_SIZES = (64, 144, 256)
N_SEEDS = 8
BUDGET_PER_NODE = 160_000
MAX_WORKERS = 6

# Frozen Hamiltonian couplings (identical to EXP-048/075/085)
H_J = -3.0
H_GAMMA = 10.0
H_LAM = 7.5
H_ETA = 2.0

# Frozen L2 ramp fractions (exact EXP-085 schedule at matched 160k*N budget)
L2_RAMP_FRACS: tuple[tuple[float, float], ...] = (
    (0.43, 0.50),
    (0.37, 0.25),
    (0.31, 0.17),
    (0.25, 0.08),
)

# Lean 4 universal flat-2D distance floors (FlatSurfaceDistanceBound.lean)
LEAN_FLOOR = {64: 238.0 / 63.0, 100: 469.0 / 99.0, 144: 808.0 / 143.0, 256: 1925.0 / 255.0}

# Canonical lattice shapes (identical to EXP-085)
TORUS_SHAPES = {64: (8, 8), 100: (10, 10), 144: (12, 12), 256: (16, 16)}
DIAMOND_3D_SHAPES = {64: (2, 4, 4), 144: (3, 4, 6), 256: (4, 4, 8)}
SLAB_2D_SHAPES = {64: (2, 4, 4), 144: (2, 6, 6), 256: (2, 8, 8)}

# Spin universality protocol (exact EXP-072 / EXP-085)
T_GRID = r73.T
BURN = 6_000
SWEEPS = 60_000
BLOCKS = 8
LATTICE_REPEATS = 4
RULE_NAMES = ("ising", "majority", "three_state")


@njit(cache=True)
def _phi(k: float, l1_mode: bool) -> float:
    return abs(k) if l1_mode else k * k


@njit(cache=True)
def _change_phi(A, A2, adj, deg, kmat, near, count, seen, stamp, start, limit, aff_u, aff_v, aff_k, l1_mode):
    n_aff, rest = 0, 0.0
    for idx in range(count):
        a = near[idx]
        for j in range(deg[a]):
            b = adj[a, j]
            x, y = (a, b) if a < b else (b, a)
            if seen[x, y] != stamp:
                seen[x, y] = stamp
                aff_u[n_aff], aff_v[n_aff] = x, y
                rest += _phi(kmat[x, y], l1_mode)
                n_aff += 1
    total = start
    if total - rest > limit:
        return total, n_aff, False
    for i in range(n_aff):
        x, y = aff_u[i], aff_v[i]
        old = _phi(kmat[x, y], l1_mode)
        nk = curvature(A, A2, adj, deg, x, y)
        new = _phi(nk, l1_mode)
        total += new - old
        rest -= old
        aff_k[i] = nk
        if new != 0.0 and total - rest > limit:
            return total, n_aff, False
    return total, n_aff, True


@njit(cache=True)
def _change4_phi(A, A2, adj, deg, kmat, count, start, limit, aff_u, aff_v, aff_k, l1_mode):
    rest = 0.0
    for i in range(count):
        rest += _phi(kmat[aff_u[i], aff_v[i]], l1_mode)
    total = start
    if total - rest > limit:
        return total, count, False
    for i in range(count):
        x, y = aff_u[i], aff_v[i]
        old = _phi(kmat[x, y], l1_mode)
        nk = curvature(A, A2, adj, deg, x, y)
        new = _phi(nk, l1_mode)
        total += new - old
        rest -= old
        aff_k[i] = nk
        if new != 0.0 and total - rest > limit:
            return total, count, False
    return total, count, True


@njit(cache=True)
def run_l1_or_l2(
    S, A, A2, adj, deg, kmat, sum_phi, sum_cong,
    J_val, gamma, lam, eta, T, n_steps, p_add_del, p_local, seed, l1_mode, stop_on_flat,
):
    """Exact detailed-balance MCMC kernel for H_L1 (sum |kappa|) or H_L2 (sum kappa^2)."""
    n = A.shape[0]
    inv_T = 1.0 / T
    state = np.uint64(seed)
    stamp = 0
    sign = S[0]
    proper = _proper4(sign, adj, deg)
    mark = np.zeros(n, dtype=np.int32)
    near = np.empty(n, dtype=np.int32)
    seen = np.zeros((n, n), dtype=np.int32)
    aff_u = np.empty(n * n, dtype=np.int32)
    aff_v = np.empty(n * n, dtype=np.int32)
    aff_k = np.empty(n * n, dtype=np.float64)
    links = 0
    for i in range(n):
        links += deg[i]
    links //= 2
    slack = 1e-9

    for step_index in range(n_steps):
        state, move = _rng_u01(state)
        if move < p_add_del:
            a_cnt = n * (n - 1) // 2 - links
            nb_u, nb_v, b_cur = non_bridges(adj, deg)
            if a_cnt == 0 and b_cur == 0:
                continue
            if a_cnt == 0:
                add = False; p_add = 0.0
            elif b_cur == 0:
                add = True; p_add = 1.0
            else:
                p_add = 0.5
                state, r = _rng_u01(state)
                add = r < 0.5
            stamp += 1
            state, rp = _rng_next(state)
            if add:
                left, u = int(np.int64(rp % np.uint64(a_cnt))), 0
                while True:
                    free = n - 1 - u
                    for k in range(deg[u]):
                        free -= adj[u, k] > u
                    if left < free:
                        break
                    left -= free
                    u += 1
                v = u
                while True:
                    v += 1
                    if A[u, v] == 0:
                        if left == 0:
                            break
                        left -= 1
                step = 1
            else:
                pick = int(np.int64(rp % np.uint64(b_cur)))
                u, v, step = int(nb_u[pick]), int(nb_v[pick]), -1
            count = _around(adj, deg, (np.int64(u), np.int64(v)), near, mark, stamp, True)
            du, dv = deg[u], deg[v]
            spin = -step * J_val * float(sign[u] * sign[v])
            degree = lam * float((du + step - 4) ** 2 - (du - 4) ** 2 + (dv + step - 4) ** 2 - (dv - 4) ** 2)
            d_cong = toggle(A, A2, adj, deg, u, v, step)
            fixed = spin + degree + eta * float(d_cong)
            after, peek = _rng_u01(state)
            most = math.log(2.0 * max(a_cnt, b_cur))
            limit = (T * (most - math.log(max(peek, 1e-300))) - fixed) / gamma + slack
            limit = max(limit, (T * most - fixed) / gamma + slack)
            start = 0.0 if add else -_phi(kmat[u, v], l1_mode)
            d_phi, n_aff, full = _change_phi(
                A, A2, adj, deg, kmat, near, count, seen, stamp, start, limit, aff_u, aff_v, aff_k, l1_mode,
            )
            accept = False
            if full:
                _, _, b_new = non_bridges(adj, deg)
                if add:
                    ratio = ((1.0 if a_cnt == 1 else 0.5) * float(a_cnt)) / (p_add * float(b_new))
                else:
                    ratio = ((1.0 if b_cur == 1 else 0.5) * float(b_cur)) / ((1.0 - p_add) * float(a_cnt + 1))
                dH = fixed + gamma * d_phi
                la = -dH * inv_T + math.log(ratio)
                accept = la >= 0.0
                if not accept:
                    state = after
                    accept = math.log(max(peek, 1e-300)) < la
            else:
                state = after
            if accept:
                sum_cong += d_cong
                sum_phi += d_phi
                links += step
                if not add:
                    kmat[u, v] = kmat[v, u] = 0.0
                _write(kmat, aff_u, aff_v, aff_k, n_aff)
                proper = _proper4(sign, adj, deg)
                if stop_on_flat and sum_cong == 0 and sum_phi < 1e-8 and proper:
                    return sum_phi, sum_cong, step_index + 1, 1, state
            else:
                toggle(A, A2, adj, deg, u, v, -step)
            continue

        state, r_loc = _rng_u01(state)
        if r_loc < p_local:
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
            a, b = adj[z, ia], adj[z, ib]
            da, db = deg[a], deg[b]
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
            u, v, x, y = int(a), int(c), int(d), int(b)
        else:
            if links < 2:
                continue
            # Uniform random pair of distinct edges (exact symmetric 2-switch proposal!)
            # Pick edge e1 and edge e2 uniformly among all links via endpoint sampling?
            # Wait: uniform vertex -> uniform neighbor has degree bias; use exact uniform edge selection!
            state, r1 = _rng_next(state)
            e1 = int(np.int64(r1 % np.uint64(links)))
            state, r2 = _rng_next(state)
            e2 = int(np.int64(r2 % np.uint64(links - 1)))
            if e2 >= e1:
                e2 += 1
            u = v = x = y = -1
            cnt = 0
            for uu in range(n):
                duu = deg[uu]
                for k in range(duu):
                    vv = adj[uu, k]
                    if uu < vv:
                        if cnt == e1:
                            u, v = uu, int(vv)
                        elif cnt == e2:
                            x, y = uu, int(vv)
                        cnt += 1
            state, r_or = _rng_next(state)
            if (r_or & np.uint64(1)) != np.uint64(0):
                x, y = y, x
            if u == x or u == y or v == x or v == y or A[u, x] != 0 or A[v, y] != 0:
                continue

        stamp += 1
        local4 = proper and sign[u] != sign[x]
        if local4:
            count = _include(u, x, seen, stamp, aff_u, aff_v, 0)
            count = _include(v, y, seen, stamp, aff_u, aff_v, count)
            count = _square_sides(A, adj, u, v, seen, stamp, aff_u, aff_v, count)
            count = _square_sides(A, adj, x, y, seen, stamp, aff_u, aff_v, count)
        else:
            count = _around(adj, deg, (np.int64(u), np.int64(v), np.int64(x), np.int64(y)), near, mark, stamp, False)
        d_cong = toggle(A, A2, adj, deg, u, v, -1)
        d_cong += toggle(A, A2, adj, deg, x, y, -1)
        d_cong += toggle(A, A2, adj, deg, u, x, 1)
        d_cong += toggle(A, A2, adj, deg, v, y, 1)
        accept = False
        if (_detour(A, A2, adj, deg, u, v) and _detour(A, A2, adj, deg, x, y)) or connected(adj, deg):
            spin = -J_val * float(sign[u] * sign[x] + sign[v] * sign[y] - sign[u] * sign[v] - sign[x] * sign[y])
            fixed = spin + eta * float(d_cong)
            after, peek = _rng_u01(state)
            limit = (-T * math.log(max(peek, 1e-300)) - fixed) / gamma + slack
            start = -_phi(kmat[u, v], l1_mode) - _phi(kmat[x, y], l1_mode)
            if local4:
                count = _square_sides(A, adj, u, x, seen, stamp, aff_u, aff_v, count)
                count = _square_sides(A, adj, v, y, seen, stamp, aff_u, aff_v, count)
                d_phi, n_aff, full = _change4_phi(A, A2, adj, deg, kmat, count, start, limit, aff_u, aff_v, aff_k, l1_mode)
            else:
                d_phi, n_aff, full = _change_phi(A, A2, adj, deg, kmat, near, count, seen, stamp, start, limit, aff_u, aff_v, aff_k, l1_mode)
            if full:
                dH = fixed + gamma * d_phi
                accept = dH <= 0.0
                if not accept:
                    state = after
                    accept = peek < math.exp(-dH * inv_T)
            else:
                state = after
        if accept:
            sum_cong += d_cong
            sum_phi += d_phi
            kmat[u, v] = kmat[v, u] = kmat[x, y] = kmat[y, x] = 0.0
            _write(kmat, aff_u, aff_v, aff_k, n_aff)
            proper = local4 or _proper4(sign, adj, deg)
            if stop_on_flat and sum_cong == 0 and sum_phi < 1e-8 and proper:
                return sum_phi, sum_cong, step_index + 1, 1, state
        else:
            toggle(A, A2, adj, deg, v, y, -1)
            toggle(A, A2, adj, deg, u, x, -1)
            toggle(A, A2, adj, deg, x, y, 1)
            toggle(A, A2, adj, deg, u, v, 1)
    return sum_phi, sum_cong, n_steps, 0, state


def total_energy(A: np.ndarray, S: np.ndarray, l1_mode: bool, J: float = H_J, gamma: float = H_GAMMA, lam: float = H_LAM, eta: float = H_ETA) -> tuple[float, float, int]:
    """Exact recomputed Hamiltonian H_L1 or H_L2, sum_phi, and sum_cong."""
    n = A.shape[0]
    _, _, deg, kmat, sk2, sc = law._compute_full_state(A)
    iu, iv = np.triu_indices(n, k=1)
    em = A[iu, iv] > 0
    s = S[0]
    spin_term = -J * float(np.sum((s[iu] * s[iv])[em]))
    deg_term = lam * float(np.sum((deg.astype(np.float64) - 4.0) ** 2))
    sum_phi = float(np.sum(np.abs(kmat[iu[em], iv[em]]))) if l1_mode else float(sk2)
    return float(spin_term + deg_term + gamma * sum_phi + eta * float(sc)), float(sum_phi), int(sc)


def warmup_kernels() -> None:
    A0 = np.zeros((6, 6), dtype=np.int8)
    for i in range(6):
        A0[i, (i + 1) % 6] = A0[(i + 1) % 6, i] = 1
    S0 = np.array([[1, -1, 1, -1, 1, -1]], dtype=np.int8)
    A2, adj, deg, kmat, sk2, sc = law._compute_full_state(A0)
    run_l1_or_l2(S0, A0, A2, adj, deg, kmat, 0.0, int(sc), H_J, H_GAMMA, H_LAM, H_ETA, 1.4, 10, 0.02, 0.9, np.uint64(1), True, True)
    run_l1_or_l2(S0, A0, A2, adj, deg, kmat, 0.0, int(sc), H_J, H_GAMMA, H_LAM, H_ETA, 0.43, 10, 0.02, 0.9, np.uint64(1), False, True)


def graph_metrics(A: np.ndarray) -> dict:
    n = int(A.shape[0])
    G = nx.from_numpy_array(A)
    is_conn = bool(nx.is_connected(G))
    is_bip = bool(nx.is_bipartite(G))
    _, _, deg, kmat, sk2, sc = law._compute_full_state(A)
    iu, iv = np.triu_indices(n, k=1)
    em = A[iu, iv] > 0
    ks = kmat[iu[em], iv[em]]
    m_edges = int(np.sum(em))
    n_curved = int(np.sum(np.abs(ks) >= 1e-9))
    flat_frac = float(1.0 - n_curved / max(1, m_edges))
    sum_l1 = float(np.sum(np.abs(ks)))
    frac_d4 = float(np.mean(deg == 4))
    d5_count = int(np.sum(deg >= 5))
    md = float(nx.average_shortest_path_length(G)) if is_conn else float("nan")
    diam = int(nx.diameter(G)) if is_conn else -1
    is_closed = False
    a01_key = ""
    if is_conn and is_bip and sc == 0 and sk2 < 1e-8 and frac_d4 == 1.0:
        try:
            a01_key = str(a01_surface.classify(G).key)
            is_closed = a01_key != ""
        except Exception:
            is_closed = False
    return {
        "m_edges": m_edges,
        "mean_dist": md,
        "diam": diam,
        "flat_frac": flat_frac,
        "n_curved": n_curved,
        "sum_l1": sum_l1,
        "sum_l2": float(sk2),
        "cong": int(sc),
        "frac_d4": frac_d4,
        "d5_count": d5_count,
        "is_connected": is_conn,
        "is_bipartite": is_bip,
        "is_closed": is_closed,
        "a01_key": a01_key,
    }


def make_bip_shortcut_torus(n: int, target_curved: int, rng: np.random.Generator) -> np.ndarray:
    """Defect-matched connected bipartite 4-regular torus matching target curved-edge count."""
    A = r73.torus(*TORUS_SHAPES[n]).astype(np.int8)
    if target_curved <= 0:
        return A
    G = nx.from_numpy_array(A)
    colors = nx.bipartite.color(G)
    s = np.array([1 if colors[i] == 0 else -1 for i in range(n)], dtype=np.int8)
    best_A = A.copy()
    best_err = abs(0 - target_curved)
    max_swaps = max(1, int(round(n * 0.6)))
    for _ in range(max_swaps):
        edges = list(G.edges())
        m = len(edges)
        moved = False
        for _att in range(250):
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
            G.remove_edge(u, v); G.remove_edge(x, y)
            G.add_edge(u, x); G.add_edge(v, y)
            if nx.is_connected(G):
                moved = True
                break
            G.remove_edge(u, x); G.remove_edge(v, y)
            G.add_edge(u, v); G.add_edge(x, y)
        if not moved:
            break
        A_cur = nx.to_numpy_array(G, dtype=np.int8)
        _, _, _, kmat, _, _ = law._compute_full_state(A_cur)
        iu, iv = np.triu_indices(n, k=1)
        nc = int(np.sum(np.abs(kmat[iu, iv][A_cur[iu, iv] > 0]) >= 1e-9))
        err = abs(nc - target_curved)
        if err < best_err:
            best_err = err
            best_A = A_cur.copy()
        if nc >= target_curved:
            break
    return best_A


def make_bip_shuffled_twin(A: np.ndarray, S: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Connected degree- and bipartition-preserving Maslov-Sneppen shuffled twin."""
    G = nx.from_numpy_array(A)
    s = S[0]
    was_bip = nx.is_bipartite(G)
    deg_in = A.sum(axis=1).copy()
    edges = list(G.edges())
    m = len(edges)
    swaps = 0
    attempts = 0
    while swaps < 10 * m and attempts < 50 * m:
        attempts += 1
        i = int(rng.integers(0, m))
        j = int(rng.integers(0, m - 1))
        if j >= i:
            j += 1
        u, v = edges[i]
        x, y = edges[j]
        if len({u, v, x, y}) < 4:
            continue
        if was_bip:
            if s[u] == s[x]:
                x, y = y, x
            if s[u] == s[x] or s[v] == s[y]:
                continue
        elif rng.random() < 0.5:
            x, y = y, x
        if G.has_edge(u, x) or G.has_edge(v, y):
            continue
        G.remove_edge(u, v); G.remove_edge(x, y)
        G.add_edge(u, x); G.add_edge(v, y)
        if nx.is_connected(G):
            edges[i] = (u, x); edges[j] = (v, y)
            swaps += 1
        else:
            G.remove_edge(u, x); G.remove_edge(v, y)
            G.add_edge(u, v); G.add_edge(x, y)
    A_out = nx.to_numpy_array(G, dtype=np.int8)
    assert np.array_equal(A_out.sum(axis=1), deg_in)
    assert nx.is_connected(nx.from_numpy_array(A_out))
    return A_out


def grow_one(task: dict) -> dict:
    arm = str(task["arm"])  # "grown_L1" or "grown_L2"
    n = int(task["n"])
    seed_idx = int(task["seed_idx"])
    ckpt_dir = task.get("_ckpt_dir")
    key = f"{arm}_N{n}_s{seed_idx}"
    if ckpt_dir:
        cpath = Path(ckpt_dir) / f"grow_{key}.json"
        npath = Path(ckpt_dir) / f"grow_{key}.npz"
        if cpath.exists() and npath.exists():
            row = json.loads(cpath.read_text(encoding="utf-8"))
            with np.load(npath) as d:
                return {"key": key, "row": row, "A": d["A"], "S": d["S"]}

    t0 = time.perf_counter()
    # Paired initial connected ER graph and balanced signs shared by grown_L1 and grown_L2
    ss_init = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 100, n, seed_idx])
    rng_init = np.random.default_rng(ss_init)
    A = law.make_initial_connected_er(n, rng_init).astype(np.int8)
    signs = rng_init.permutation(np.repeat([-1, 1], n // 2)).astype(np.int8)
    S = signs[None]

    l1_mode = arm == "grown_L1"
    arm_id = 1 if l1_mode else 2
    ss_run = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 200, arm_id, n, seed_idx])
    state = np.uint64(int(np.random.default_rng(ss_run).integers(1, (1 << 63) - 1)))

    A2, adj, deg, kmat, sk2, sc = law._compute_full_state(A)
    iu, iv = np.triu_indices(n, k=1)
    em = A[iu, iv] > 0
    sum_phi = float(np.sum(np.abs(kmat[iu[em], iv[em]]))) if l1_mode else float(sk2)

    tot = BUDGET_PER_NODE * n
    hot_steps = max(20_000, int(round(0.05 * tot)))
    rem_tot = tot - hot_steps
    steps_done = hot_steps
    hit = 0

    if l1_mode:
        sum_phi, sc, _, _, state = run_l1_or_l2(
            S, A, A2, adj, deg, kmat, sum_phi, int(sc),
            H_J, H_GAMMA, H_LAM, H_ETA, 2.50, hot_steps, 0.04, 0.85, np.uint64(state), True, False,
        )
        main_st = int(round(0.75 * tot))
        cool_st = tot - hot_steps - main_st
        sum_phi, sc, d1, hit, state = run_l1_or_l2(
            S, A, A2, adj, deg, kmat, sum_phi, int(sc),
            H_J, H_GAMMA, H_LAM, H_ETA, 1.40, main_st, 0.012, 0.95, np.uint64(state), True, True,
        )
        steps_done += int(d1)
        if hit == 0 and cool_st > 0:
            sum_phi, sc, d2, hit, state = run_l1_or_l2(
                S, A, A2, adj, deg, kmat, sum_phi, int(sc),
                H_J, H_GAMMA, H_LAM, H_ETA, 1.15, cool_st, 0.008, 0.96, np.uint64(state), True, True,
            )
            steps_done += int(d2)
    else:
        sum_phi, sc, _, _, state = run_l1_or_l2(
            S, A, A2, adj, deg, kmat, sum_phi, int(sc),
            H_J, H_GAMMA, H_LAM, H_ETA, 1.20, hot_steps, 0.04, 0.85, np.uint64(state), False, False,
        )
        for temp, frac in L2_RAMP_FRACS:
            st_steps = int(round(rem_tot * frac))
            sum_phi, sc, dn, hit, state = run_l1_or_l2(
                S, A, A2, adj, deg, kmat, sum_phi, int(sc),
                H_J, H_GAMMA, H_LAM, H_ETA, float(temp), st_steps, 0.005, 0.96, np.uint64(state), False, True,
            )
            steps_done += int(dn)
            if hit == 1:
                break

    # Verify zero incremental drift
    H_fin, true_phi, true_sc = total_energy(A, S, l1_mode)
    inc_err = abs(float(sum_phi) - true_phi) + abs(int(sc) - true_sc)
    if inc_err >= 1e-8:
        raise RuntimeError(f"Incremental drift {inc_err:.3e} on {key}")

    m = graph_metrics(A)
    row = {
        "family": arm,
        "n": int(n),
        "seed_idx": int(seed_idx),
        "steps_done": int(steps_done),
        "H_final": float(H_fin),
        "inc_err": float(inc_err),
        "runtime_s": round(float(time.perf_counter() - t0), 2),
        **m,
    }
    A_out = A.astype(np.int8)
    S_out = S.astype(np.int8)
    if ckpt_dir:
        Path(ckpt_dir).mkdir(parents=True, exist_ok=True)
        tmp_n = Path(ckpt_dir) / f".tmp_grow_{key}.npz"
        tmp_j = Path(ckpt_dir) / f".tmp_grow_{key}.json"
        np.savez_compressed(tmp_n, A=A_out, S=S_out)
        tmp_j.write_text(json.dumps(row, sort_keys=True), encoding="utf-8")
        os.replace(tmp_n, Path(ckpt_dir) / f"grow_{key}.npz")
        os.replace(tmp_j, Path(ckpt_dir) / f"grow_{key}.json")
    return {"key": key, "row": row, "A": A_out, "S": S_out}


def measure_spin_one(task: dict) -> dict:
    key = str(task["key"])
    ckpt_dir = task.get("_ckpt_dir")
    if ckpt_dir:
        mpath = Path(ckpt_dir) / f"spin_{key}.npy"
        if mpath.exists():
            return {"key": key, "moments": np.load(mpath)}
    A = task["A"]
    seeds = task["seeds"]
    net = spins.pack(A)
    moments = np.array(
        [[spins.chain(*net, r, spins.K[r] * t, BURN, SWEEPS, BLOCKS, np.uint64(seeds[r, i]))
          for i, t in enumerate(T_GRID)] for r in range(3)],
        dtype=np.float64,
    )
    if ckpt_dir:
        Path(ckpt_dir).mkdir(parents=True, exist_ok=True)
        tmp_m = Path(ckpt_dir) / f".tmp_spin_{key}.npy"
        np.save(tmp_m, moments)
        os.replace(tmp_m, Path(ckpt_dir) / f"spin_{key}.npy")
    return {"key": key, "moments": moments}


def ols_distance_slope(means_by_size: dict[int, float], sizes: tuple[int, ...] = SIZES) -> float:
    xs = np.log(np.array(sizes, dtype=np.float64))
    ys = np.log(np.array([means_by_size[n] for n in sizes], dtype=np.float64))
    xc = xs - np.mean(xs)
    return float(np.sum(xc * ys) / np.sum(xc * xc))


def bootstrap_distance_slopes(by_size: dict[int, np.ndarray], seed: int, n_boot: int = 20_000) -> dict:
    rng = np.random.default_rng(seed)
    xs = np.log(np.array(SIZES, dtype=np.float64))
    xc = xs - np.mean(xs)
    denom = float(np.sum(xc * xc))
    bm = {}
    for n in SIZES:
        arr = np.asarray(by_size[n], dtype=np.float64)
        idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
        bm[n] = np.mean(arr[idx], axis=1)
    ys = np.stack([np.log(bm[n]) for n in SIZES], axis=1)
    ols_b = np.sum(ys * xc[None, :], axis=1) / denom
    s_top_b = (np.log(bm[256]) - np.log(bm[144])) / math.log(256.0 / 144.0)
    pm = {n: float(np.mean(by_size[n])) for n in SIZES}
    return {
        "ols": {"point": ols_distance_slope(pm), "ci95": [float(np.percentile(ols_b, 2.5)), float(np.percentile(ols_b, 97.5))]},
        "s_144_256": {
            "point": float(math.log(pm[256] / pm[144]) / math.log(256.0 / 144.0)),
            "ci95": [float(np.percentile(s_top_b, 2.5)), float(np.percentile(s_top_b, 97.5))],
        },
    }


def bootstrap_paired_deltas(a_by_size: dict[int, np.ndarray], b_by_size: dict[int, np.ndarray], seed: int, n_boot: int = 20_000) -> dict:
    rng = np.random.default_rng(seed)
    xs = np.log(np.array(SIZES, dtype=np.float64))
    xc = xs - np.mean(xs)
    denom = float(np.sum(xc * xc))
    ya, yb = [], []
    for n in SIZES:
        aa, bb = np.asarray(a_by_size[n], dtype=np.float64), np.asarray(b_by_size[n], dtype=np.float64)
        idx = rng.integers(0, len(aa), size=(n_boot, len(aa)))
        ya.append(np.log(np.mean(aa[idx], axis=1)))
        yb.append(np.log(np.mean(bb[idx], axis=1)))
    ya_m = np.stack(ya, axis=1)
    yb_m = np.stack(yb, axis=1)
    d_ols = np.sum((ya_m - yb_m) * xc[None, :], axis=1) / denom
    d_top = (ya_m[:, 3] - ya_m[:, 2] - (yb_m[:, 3] - yb_m[:, 2])) / math.log(256.0 / 144.0)
    pm_a = {n: float(np.mean(a_by_size[n])) for n in SIZES}
    pm_b = {n: float(np.mean(b_by_size[n])) for n in SIZES}
    pt_ols = ols_distance_slope(pm_a) - ols_distance_slope(pm_b)
    pt_top = (math.log(pm_a[256] / pm_a[144]) - math.log(pm_b[256] / pm_b[144])) / math.log(256.0 / 144.0)
    return {
        "ols_delta": {"point": float(pt_ols), "ci95": [float(np.percentile(d_ols, 2.5)), float(np.percentile(d_ols, 97.5))]},
        "s_144_256_delta": {"point": float(pt_top), "ci95": [float(np.percentile(d_top, 2.5)), float(np.percentile(d_top, 97.5))]},
    }


def pchip_crossing_single(U0: np.ndarray, X0: np.ndarray, U1: np.ndarray, X1: np.ndarray, ratio: float) -> tuple[float, float, float]:
    """Exact shape-preserving PCHIP Binder crossing (t*, y, U*) free of quartic Runge ringing."""
    gap = U1 - U0
    p_u0 = PchipInterpolator(T_GRID, U0)
    p_u1 = PchipInterpolator(T_GRID, U1)
    p_x0 = PchipInterpolator(T_GRID, X0)
    p_x1 = PchipInterpolator(T_GRID, X1)
    # Find unique upward crossing (gap goes from < 0 to >= 0)
    crossings = []
    for i in range(len(T_GRID) - 1):
        if gap[i] < 0.0 and gap[i + 1] >= 0.0:
            lo, hi = float(T_GRID[i]), float(T_GRID[i + 1])
            for _ in range(52):
                mid = 0.5 * (lo + hi)
                if float(p_u1(mid) - p_u0(mid)) < 0.0:
                    lo = mid
                else:
                    hi = mid
            crossings.append(0.5 * (lo + hi))
    if len(crossings) != 1:
        return float("nan"), float("nan"), float("nan")
    tc = crossings[0]
    u_star = 0.5 * (float(p_u0(tc)) + float(p_u1(tc)))
    y_val = (float(p_x1(tc)) - float(p_x0(tc))) / math.log(ratio)
    return float(tc), float(y_val), float(u_star)


def spin_pair_pchip_summary(m0: np.ndarray, m1: np.ndarray, n0: int, n1: int, seed: int, rounds: int = 4_000, do_boot: bool = True) -> dict:
    U0_all, X0_all = spins.curves(m0, n0)  # shape (K, 3, len(T))
    U1_all, X1_all = spins.curves(m1, n1)
    ratio = float(n1) / float(n0)
    out = {}
    rng = np.random.default_rng(seed)
    k0, k1 = len(U0_all), len(U1_all)
    w0 = rng.multinomial(k0, np.full(k0, 1.0 / k0), rounds) / float(k0) if do_boot else None
    w1 = rng.multinomial(k1, np.full(k1, 1.0 / k1), rounds) / float(k1) if do_boot else None
    for ri, rname in enumerate(RULE_NAMES):
        tc, yv, uv = pchip_crossing_single(
            U0_all[:, ri].mean(axis=0), X0_all[:, ri].mean(axis=0),
            U1_all[:, ri].mean(axis=0), X1_all[:, ri].mean(axis=0), ratio,
        )
        entry = {"t_star": tc, "y": yv, "U_star": uv}
        if do_boot:
            yb = np.empty(rounds, dtype=np.float64)
            ub = np.empty(rounds, dtype=np.float64)
            u0_r = w0 @ U0_all[:, ri]
            x0_r = w0 @ X0_all[:, ri]
            u1_r = w1 @ U1_all[:, ri]
            x1_r = w1 @ X1_all[:, ri]
            for b in range(rounds):
                _, yb[b], ub[b] = pchip_crossing_single(u0_r[b], x0_r[b], u1_r[b], x1_r[b], ratio)
            entry["y_ci95"] = [float(np.nanpercentile(yb, 2.5)), float(np.nanpercentile(yb, 97.5))]
            entry["U_ci95"] = [float(np.nanpercentile(ub, 2.5)), float(np.nanpercentile(ub, 97.5))]
            entry["nan_frac"] = float(np.isnan(yb).mean())
        out[rname] = entry
    return out


def evaluate_exp086(df: pd.DataFrame, spin_moments: dict[str, dict[int, np.ndarray]]) -> dict:
    def by_size(fam: str, col: str = "mean_dist") -> dict[int, np.ndarray]:
        return {
            n: df[(df["family"] == fam) & (df["n"] == n)].sort_values("seed_idx")[col].to_numpy(dtype=np.float64)
            for n in SIZES
            if len(df[(df["family"] == fam) & (df["n"] == n)]) > 0
        }

    fam_summary: dict[str, dict] = {}
    for fam in ("grown_L1", "grown_L2", "shortcut_torus_L1", "shuffled_twin_L1", "flat_torus", "slab_2d", "diamond_3d"):
        fam_summary[fam] = {}
        for n in SIZES:
            sub = df[(df["family"] == fam) & (df["n"] == n)]
            if len(sub) == 0:
                continue
            fam_summary[fam][str(n)] = {
                "count": int(len(sub)),
                "mean_dist": float(sub["mean_dist"].mean()),
                "mean_dist_min": float(sub["mean_dist"].min()),
                "mean_dist_max": float(sub["mean_dist"].max()),
                "above_lean_floor": int((sub["mean_dist"] >= LEAN_FLOOR[n] - 1e-12).sum()),
                "flat_frac": float(sub["flat_frac"].mean()),
                "d5_mean": float(sub["d5_count"].mean()),
                "d5_zero_count": int((sub["d5_count"] == 0).sum()),
                "closed_count": int(sub["is_closed"].sum()),
                "connected_count": int(sub["is_connected"].sum()),
                "bipartite_count": int(sub["is_bipartite"].sum()),
            }

    dist_slopes = {
        "grown_L1": bootstrap_distance_slopes(by_size("grown_L1"), 860861),
        "grown_L2": bootstrap_distance_slopes(by_size("grown_L2"), 860862),
        "shortcut_torus_L1": bootstrap_distance_slopes(by_size("shortcut_torus_L1"), 860863),
        "shuffled_twin_L1": bootstrap_distance_slopes(by_size("shuffled_twin_L1"), 860864),
    }
    paired_deltas = bootstrap_paired_deltas(by_size("grown_L1"), by_size("grown_L2"), 860865)

    lattice_slopes = {}
    for fam, szs in (("flat_torus", SIZES), ("slab_2d", (64, 144, 256)), ("diamond_3d", (64, 144, 256))):
        sm = {n: float(df[(df["family"] == fam) & (df["n"] == n)]["mean_dist"].mean()) for n in szs}
        lattice_slopes[fam] = {
            "ols": ols_distance_slope(sm, szs),
            "s_144_256": float(math.log(sm[256] / sm[144]) / math.log(256.0 / 144.0)),
        }

    # Paired comparisons L1 vs L2
    d_l1 = df[df["family"] == "grown_L1"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    d_l2 = df[df["family"] == "grown_L2"].sort_values(["n", "seed_idx"]).reset_index(drop=True)
    assert len(d_l1) == len(d_l2) == 32
    d_l1_256 = d_l1[d_l1["n"] == 256].reset_index(drop=True)
    d_l2_256 = d_l2[d_l2["n"] == 256].reset_index(drop=True)

    fl_wins_256 = int((d_l1_256["flat_frac"].to_numpy() > d_l2_256["flat_frac"].to_numpy()).sum())
    fl_wins_all = int((d_l1["flat_frac"].to_numpy() > d_l2["flat_frac"].to_numpy()).sum())
    md_wins_256 = int((d_l1_256["mean_dist"].to_numpy() > d_l2_256["mean_dist"].to_numpy()).sum())
    paired_tests = {
        "flat_L1_gt_L2_N256": {"wins": fl_wins_256, "n": 8, "p_one_sided": float(binomtest(fl_wins_256, 8, 0.5, alternative="greater").pvalue)},
        "flat_L1_gt_L2_pooled": {"wins": fl_wins_all, "n": 32, "p_one_sided": float(binomtest(fl_wins_all, 32, 0.5, alternative="greater").pvalue)},
        "dist_L1_gt_L2_N256": {"wins": md_wins_256, "n": 8, "p_one_sided": float(binomtest(md_wins_256, 8, 0.5, alternative="greater").pvalue)},
    }

    # Spin universality (PCHIP)
    spin_summary: dict[str, dict] = {}
    s_seed = 860900
    for fam in ("grown_L1", "grown_L2", "shortcut_torus_L1", "shuffled_twin_L1", "flat_torus", "slab_2d", "diamond_3d"):
        spin_summary[fam] = {}
        is_lat = fam in ("flat_torus", "slab_2d", "diamond_3d")
        for plbl, (n0, n1) in (("64_144", (64, 144)), ("144_256", (144, 256))):
            s_seed += 1
            spin_summary[fam][plbl] = spin_pair_pchip_summary(
                spin_moments[fam][n0], spin_moments[fam][n1], n0, n1, seed=s_seed, do_boot=(not is_lat),
            )

    # --- H122a ---
    f1_256 = fam_summary["grown_L1"]["256"]
    f2_256 = fam_summary["grown_L2"]["256"]
    h122a = {
        "s1_flatness_256": bool(
            f1_256["flat_frac"] >= 0.92
            and (f1_256["flat_frac"] - f2_256["flat_frac"]) >= 0.10
            and fl_wins_256 == 8
            and fl_wins_all >= 30
        ),
        "s2_hub_elimination": bool(
            f1_256["d5_mean"] <= 0.5
            and f1_256["d5_zero_count"] >= 6
            and bool(d_l1["is_connected"].all())
            and bool(d_l1["is_bipartite"].all())
        ),
        "s3_distance_lift_over_L2": bool(
            md_wins_256 == 8
            and f1_256["mean_dist"] >= 6.95
            and (f1_256["mean_dist"] - f2_256["mean_dist"]) >= 0.50
        ),
    }

    # --- H122b ---
    g1_sl = dist_slopes["grown_L1"]
    g2_sl = dist_slopes["grown_L2"]
    tw_sl = dist_slopes["shuffled_twin_L1"]
    d3_ols = lattice_slopes["diamond_3d"]["ols"]
    h122b = {
        "s1_ols_slope_beats_rivals": bool(
            g1_sl["ols"]["point"] >= 0.40
            and g1_sl["ols"]["ci95"][0] > d3_ols
            and g1_sl["ols"]["ci95"][0] > g2_sl["ols"]["point"]
            and g1_sl["ols"]["ci95"][0] > tw_sl["ols"]["point"]
            and paired_deltas["ols_delta"]["point"] >= 0.06
            and paired_deltas["ols_delta"]["ci95"][0] > 0.0
        ),
        "s2_top_decade_and_floor": bool(
            fam_summary["grown_L1"]["64"]["mean_dist"] >= LEAN_FLOOR[64]
            and fam_summary["grown_L1"]["100"]["mean_dist"] >= LEAN_FLOOR[100]
            and fam_summary["grown_L1"]["144"]["mean_dist"] >= LEAN_FLOOR[144]
            and paired_deltas["s_144_256_delta"]["ci95"][0] > 0.0
        ),
    }

    # --- H122c ---
    def _in_band(entry: dict) -> bool:
        return (
            not math.isnan(entry["y"])
            and not math.isnan(entry["U_star"])
            and abs(entry["y"] - 0.875) <= 0.06
            and abs(entry["U_star"] - 0.611) <= 0.05
        )

    s1_64_144 = all(_in_band(spin_summary["grown_L1"]["64_144"][r]) for r in RULE_NAMES)
    s2_144_256 = True
    for r in RULE_NAMES:
        g1 = spin_summary["grown_L1"]["144_256"][r]
        g2 = spin_summary["grown_L2"]["144_256"][r]
        d3 = spin_summary["diamond_3d"]["144_256"][r]
        tw = spin_summary["shuffled_twin_L1"]["144_256"][r]
        if not _in_band(g1):
            s2_144_256 = False
            break
        if math.isnan(g2["y"]) or math.isnan(g2["U_star"]):
            s2_144_256 = False
            break
        ok_lift = (g1["y"] - g2["y"]) >= 0.04 and (g1["U_star"] - g2["U_star"]) >= 0.04
        ok_sep = (
            (math.isnan(d3["y"]) or g1["y_ci95"][0] > d3["y"])
            and (math.isnan(tw["y"]) or g1["y_ci95"][0] > tw["y"])
            and (math.isnan(d3["U_star"]) or g1["U_ci95"][0] > d3["U_star"])
            and (math.isnan(tw["U_star"]) or g1["U_ci95"][0] > tw["U_star"])
        )
        if not (ok_lift and ok_sep):
            s2_144_256 = False
            break

    h122c = {
        "s1_three_rule_2d_band_64_144": bool(s1_64_144),
        "s2_three_rule_256_rescue": bool(s2_144_256),
    }

    gates = {
        "H122a_L1_cures_256_flatness_and_hub_collapse": {"passed": all(h122a.values()), "passed_count": int(sum(h122a.values())), "total_count": len(h122a), "checks": h122a},
        "H122b_unselected_2d_distance_scaling_256": {"passed": all(h122b.values()), "passed_count": int(sum(h122b.values())), "total_count": len(h122b), "checks": h122b},
        "H122c_three_rule_spin_universality_rescue": {"passed": all(h122c.values()), "passed_count": int(sum(h122c.values())), "total_count": len(h122c), "checks": h122c},
    }
    return {
        "family_size_summary": fam_summary,
        "distance_slopes": dist_slopes,
        "paired_slope_deltas": paired_deltas,
        "lattice_distance_slopes": lattice_slopes,
        "paired_tests": paired_tests,
        "spin_universality": spin_summary,
        "gates": gates,
    }


def _sha256_arr(arr: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()


def run_single_replay_json(arm: str, n: int, seed_idx: int) -> None:
    warmup_kernels()
    res = grow_one({"arm": arm, "n": n, "seed_idx": seed_idx, "_ckpt_dir": None})
    payload = {
        "row": res["row"],
        "hashes": {"A": _sha256_arr(res["A"]), "S": _sha256_arr(res["S"])},
    }
    print(json.dumps(payload), flush=True)


def run_reanalyze() -> None:
    df = pd.read_csv(OUT_DIR / "runs.csv")
    sm_npz = np.load(OUT_DIR / "spin_moments.npz")
    spin_moments: dict[str, dict[int, np.ndarray]] = {}
    for k in sm_npz.files:
        fam, n_str = k.rsplit("_N", 1)
        spin_moments.setdefault(fam, {})[int(n_str)] = sm_npz[k]
    old = json.loads((OUT_DIR / "summary.json").read_text(encoding="utf-8"))
    ev = evaluate_exp086(df, spin_moments)
    old.update(ev)
    (OUT_DIR / "summary.json").write_text(json.dumps(old, indent=2), encoding="utf-8")
    for gname, gval in ev["gates"].items():
        print(f"  {gname}: {'PASS' if gval['passed'] else 'FAIL'} ({gval['passed_count']}/{gval['total_count']})", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="EXP-086 L1 vs L2 Ricci Flatness Scaling (N = 64..256)")
    parser.add_argument("--workers", type=int, default=MAX_WORKERS)
    parser.add_argument("--single-run-json", action="store_true")
    parser.add_argument("--arm", type=str, default="grown_L1")
    parser.add_argument("--n", type=int, default=64)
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
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ckpt_dir = str(OUT_DIR / "_ckpt")
    print(f"EXP-086 kernels ready in {t_jit:.1f}s. Growing 64 paired networks (32 L1 + 32 L2) on {args.workers} workers...", flush=True)

    # Launch largest sizes first for optimal worker load balancing
    grow_tasks = [
        {"arm": arm, "n": n, "seed_idx": s, "_ckpt_dir": ckpt_dir}
        for n in reversed(SIZES)
        for arm in ("grown_L1", "grown_L2")
        for s in range(N_SEEDS)
    ]
    grown_res: dict[str, dict] = {}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(grow_one, t) for t in grow_tasks]
        for fut in as_completed(futs):
            r = fut.result()
            grown_res[r["key"]] = r
            row = r["row"]
            print(
                f"[GROW {len(grown_res):2d}/64] {row['family']:8s} N={row['n']:3d} s={row['seed_idx']} "
                f"({row['runtime_s']:5.1f}s) | d={row['mean_dist']:.3f} (flr={LEAN_FLOOR[row['n']]:.3f}) "
                f"flat={row['flat_frac']:.3f} d5={row['d5_count']} cl={int(row['is_closed'])} {row['a01_key']}",
                flush=True,
            )

    # Build 64 matched rivals (32 shortcut_torus_L1 + 32 shuffled_twin_L1) + canonical lattices
    all_rows: list[dict] = [r["row"] for r in grown_res.values()]
    graph_archive: dict[str, np.ndarray] = {}
    for k, r in grown_res.items():
        graph_archive[f"A_{k}"] = r["A"]
        graph_archive[f"S_{k}"] = r["S"]

    rivals_A: dict[str, dict[int, list[np.ndarray]]] = {
        "grown_L1": {n: [] for n in SIZES},
        "grown_L2": {n: [] for n in SIZES},
        "shortcut_torus_L1": {n: [] for n in SIZES},
        "shuffled_twin_L1": {n: [] for n in SIZES},
        "flat_torus": {},
        "slab_2d": {},
        "diamond_3d": {},
    }

    for n in SIZES:
        for s in range(N_SEEDS):
            g1 = grown_res[f"grown_L1_N{n}_s{s}"]
            g2 = grown_res[f"grown_L2_N{n}_s{s}"]
            rivals_A["grown_L1"][n].append(g1["A"])
            rivals_A["grown_L2"][n].append(g2["A"])

            rng_st = np.random.default_rng(np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 300, n, s]))
            A_st = make_bip_shortcut_torus(n, int(g1["row"]["n_curved"]), rng_st)
            m_st = graph_metrics(A_st)
            all_rows.append({"family": "shortcut_torus_L1", "n": n, "seed_idx": s, "steps_done": 0, "H_final": float("nan"), "inc_err": 0.0, "runtime_s": 0.0, **m_st})
            graph_archive[f"A_shortcut_torus_L1_N{n}_s{s}"] = A_st
            rivals_A["shortcut_torus_L1"][n].append(A_st)

            rng_tw = np.random.default_rng(np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 400, n, s]))
            A_tw = make_bip_shuffled_twin(g1["A"], g1["S"], rng_tw)
            m_tw = graph_metrics(A_tw)
            all_rows.append({"family": "shuffled_twin_L1", "n": n, "seed_idx": s, "steps_done": 0, "H_final": float("nan"), "inc_err": 0.0, "runtime_s": 0.0, **m_tw})
            graph_archive[f"A_shuffled_twin_L1_N{n}_s{s}"] = A_tw
            rivals_A["shuffled_twin_L1"][n].append(A_tw)

    for n, shp in TORUS_SHAPES.items():
        A_t = r73.torus(*shp).astype(np.int8)
        all_rows.append({"family": "flat_torus", "n": n, "seed_idx": 0, "steps_done": 0, "H_final": float("nan"), "inc_err": 0.0, "runtime_s": 0.0, **graph_metrics(A_t)})
        rivals_A["flat_torus"][n] = [A_t] * LATTICE_REPEATS
    for n, shp in SLAB_2D_SHAPES.items():
        A_s = r73.diamond(*shp).astype(np.int8)
        all_rows.append({"family": "slab_2d", "n": n, "seed_idx": 0, "steps_done": 0, "H_final": float("nan"), "inc_err": 0.0, "runtime_s": 0.0, **graph_metrics(A_s)})
        rivals_A["slab_2d"][n] = [A_s] * LATTICE_REPEATS
    for n, shp in DIAMOND_3D_SHAPES.items():
        A_d = r73.diamond(*shp).astype(np.int8)
        all_rows.append({"family": "diamond_3d", "n": n, "seed_idx": 0, "steps_done": 0, "H_final": float("nan"), "inc_err": 0.0, "runtime_s": 0.0, **graph_metrics(A_d)})
        rivals_A["diamond_3d"][n] = [A_d] * LATTICE_REPEATS

    # Build all spin tasks (4 non-lattice families * 3 sizes * 8 seeds + 3 lattice families * 3 sizes * 4 repeats = 132 bundles)
    spin_tasks: list[dict] = []
    fam_codes = {"grown_L1": 1, "grown_L2": 2, "shortcut_torus_L1": 3, "shuffled_twin_L1": 4, "flat_torus": 5, "slab_2d": 6, "diamond_3d": 7}
    for fam in fam_codes:
        for n in SPIN_SIZES:
            for idx, A_mat in enumerate(rivals_A[fam][n]):
                ss_sp = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 500, fam_codes[fam], n, idx])
                seeds_mat = np.random.default_rng(ss_sp).integers(1, (1 << 63) - 1, size=(3, len(T_GRID)), dtype=np.uint64)
                spin_tasks.append({"key": f"{fam}_N{n}_i{idx}", "fam": fam, "n": n, "idx": idx, "A": A_mat, "seeds": seeds_mat, "_ckpt_dir": ckpt_dir})

    print(f"Running {len(spin_tasks)} three-rule spin bundles ({len(spin_tasks)*3*len(T_GRID)} chains) on {args.workers} workers...", flush=True)
    spin_out: dict[str, np.ndarray] = {}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(measure_spin_one, t) for t in spin_tasks]
        for fut in as_completed(futs):
            r = fut.result()
            spin_out[r["key"]] = r["moments"]
            if len(spin_out) % 24 == 0 or len(spin_out) == len(spin_tasks):
                print(f"  [SPIN {len(spin_out):3d}/{len(spin_tasks)}] done", flush=True)

    spin_moments: dict[str, dict[int, np.ndarray]] = {}
    spin_npz: dict[str, np.ndarray] = {}
    for fam in fam_codes:
        spin_moments[fam] = {}
        for n in SPIN_SIZES:
            k_cnt = len(rivals_A[fam][n])
            arr = np.stack([spin_out[f"{fam}_N{n}_i{i}"] for i in range(k_cnt)], axis=0)
            spin_moments[fam][n] = arr
            spin_npz[f"{fam}_N{n}"] = arr

    runtime_s = time.perf_counter() - t0
    df = pd.DataFrame(all_rows).sort_values(["family", "n", "seed_idx"]).reset_index(drop=True)
    ev = evaluate_exp086(df, spin_moments)

    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **graph_archive)
    np.savez_compressed(OUT_DIR / "spin_moments.npz", **spin_npz)

    summary = {
        "experiment": "EXP-086",
        "seed_stream": list(SEED_STREAM),
        "runtime_seconds": round(runtime_s, 2),
        "jit_seconds": round(t_jit, 2),
        "budget_per_node": BUDGET_PER_NODE,
        "n_seeds_per_size": N_SEEDS,
        "max_workers": int(args.workers),
        "n_grown": 64,
        "n_rivals": 64,
        "n_spin_bundles": len(spin_tasks),
        "n_spin_chains": len(spin_tasks) * 3 * len(T_GRID),
        **ev,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\nEXP-086 completed in {runtime_s:.1f}s.", flush=True)
    for gname, gval in ev["gates"].items():
        print(f"  {gname}: {'PASS' if gval['passed'] else 'FAIL'} ({gval['passed_count']}/{gval['total_count']}) -> {gval['checks']}", flush=True)


if __name__ == "__main__":
    main()
