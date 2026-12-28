"""EXP-058: Unified Coordinate-Free Reality Probe (Space + Locality + Time + Particles)
on all 47 self-grown emergent flat 2D surfaces (EXP-046/048/050/054), 6 canonical fixed
flat grids, and 47 paired bipartite 4-regular shuffled random controls.

Strictly coordinate-free reversible laws defined solely from the unweighted adjacency matrix A:
  1. ISPG: Intrinsic Square-Link Port-Matched Elastic Gas (T_+ = R o K on 4N directed ports)
  2. CF-Q2R: Coordinate-Free Energy-Conserving Bipartite Q2R (U = F_{V1} o F_{V0} on N vertices)
Plus 100%-active Random-Matched Port Gas (R-PG) on shuffled controls to rule out
reflection-trapping confounds.
"""

from __future__ import annotations

from collections import deque
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import binomtest

import surface as a01_surface

# The three fixed-point-free matchings of {0, 1, 2, 3}: i -> i ^ s (s = 1, 2, 3)
_PAIR_TEMPLATES = (
    (1, 0, 3, 2),
    (2, 3, 0, 1),
    (3, 2, 1, 0),
)
_LOCAL_OCC_ENTROPY = np.array([0.0, 2.0, math.log2(6.0), 2.0, 0.0], dtype=np.float64)


# ---------------------------------------------------------------------------
# Coordinate-Free Dynamical Kernels (ONLY adjacency matrix A -- ZERO coords!)
# ---------------------------------------------------------------------------

def build_ispg_ports(A: np.ndarray) -> dict[str, np.ndarray]:
    """Construct intrinsic ISPG port tables purely from unweighted adjacency matrix A.

    Assumes simple undirected 4-regular graph (or general simple graph for unit tests).
    """
    n = int(A.shape[0])
    A_int = (A > 0).astype(np.int64)
    A2 = A_int @ A_int
    nbrs = [np.flatnonzero(A_int[v]).tolist() for v in range(n)]
    degs = np.array([len(nb) for nb in nbrs], dtype=np.int64)

    arc_u: list[int] = []
    arc_v: list[int] = []
    arc_idx: dict[tuple[int, int], int] = {}
    offsets = np.zeros(n + 1, dtype=np.int64)
    for v in range(n):
        offsets[v] = len(arc_u)
        for u in nbrs[v]:
            arc_idx[(u, v)] = len(arc_u)
            arc_u.append(u)
            arc_v.append(v)
    offsets[n] = len(arc_u)

    m_ports = len(arc_u)
    owner = np.array(arc_v, dtype=np.int64)
    tail = np.array(arc_u, dtype=np.int64)
    rev = np.array([arc_idx[(arc_v[i], arc_u[i])] for i in range(m_ports)], dtype=np.int64)
    pair = np.arange(m_ports, dtype=np.int64)
    active = np.zeros(n, dtype=np.bool_)
    p0_local = np.zeros(n, dtype=np.int64)

    for v in range(n):
        if degs[v] != 4:
            continue
        nb = nbrs[v]
        costs = []
        for tmpl in _PAIR_TEMPLATES:
            c = 0
            for i in range(4):
                j = tmpl[i]
                if i < j:
                    c += int(A2[nb[i], nb[j]]) - 1
            costs.append(c)
        c_min = min(costs)
        if costs.count(c_min) == 1:
            active[v] = True
            tmpl = _PAIR_TEMPLATES[costs.index(c_min)]
            p0_local[v] = tmpl[0]
            base = int(offsets[v])
            for i in range(4):
                pair[base + i] = base + tmpl[i]

    return {
        "n": np.int64(n),
        "m_ports": np.int64(m_ports),
        "owner": owner,
        "tail": tail,
        "rev": rev,
        "pair": pair,
        "active": active,
        "p0_local": p0_local,
        "offsets": offsets,
    }


def make_random_active_pair(n: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Construct a 100%-active random fixed-point-free port matching (R-PG control)."""
    choices = rng.integers(0, 3, size=n)
    pair = np.empty(4 * n, dtype=np.int64)
    p0_local = np.empty(n, dtype=np.int64)
    for v in range(n):
        tmpl = _PAIR_TEMPLATES[int(choices[v])]
        p0_local[v] = tmpl[0]
        base = 4 * v
        for i in range(4):
            pair[base + i] = base + tmpl[i]
    active = np.ones(n, dtype=np.bool_)
    return pair, active, p0_local


def ispg_apply_K_batch(
    X: np.ndarray,
    pair: np.ndarray,
    active: np.ndarray,
    p0_local: np.ndarray,
    scatter: bool = True,
) -> np.ndarray:
    """Apply local elastic collision involution K to batch X of shape (B, 4*N)."""
    B, M = X.shape
    n = active.shape[0]
    dst = X[:, pair].copy()
    if not scatter:
        return dst
    X4 = X.reshape(B, n, 4)
    D4 = dst.reshape(B, n, 4)
    occ = X4.sum(axis=2)
    v_idx = np.arange(n)
    opp_eq = X4[:, v_idx, 0] == X4[:, v_idx, p0_local]
    trig = active[None, :] & (occ == 2) & opp_eq
    if np.any(trig):
        bi, vi = np.where(trig)
        D4[bi, vi, :] = 1 - X4[bi, vi, :]
    return dst


def ispg_step_batch(
    X: np.ndarray,
    rev: np.ndarray,
    pair: np.ndarray,
    active: np.ndarray,
    p0_local: np.ndarray,
    backward: bool = False,
    scatter: bool = True,
) -> np.ndarray:
    """One forward (T_+ = R o K) or backward (T_- = K o R) ISPG tick on 4-regular batch X."""
    if backward:
        src = X[:, rev]
        return ispg_apply_K_batch(src, pair, active, p0_local, scatter=scatter)
    after_k = ispg_apply_K_batch(X, pair, active, p0_local, scatter=scatter)
    return after_k[:, rev]


def ispg_step_general(
    x: np.ndarray,
    ports: dict[str, np.ndarray],
    backward: bool = False,
    scatter: bool = True,
) -> np.ndarray:
    """Single-configuration ISPG step working on ANY simple graph (arbitrary degrees)."""
    rev = ports["rev"]
    pair = ports["pair"]
    active = ports["active"]
    offsets = ports["offsets"]
    src = x[rev] if backward else x
    dst = src[pair].copy()
    if scatter:
        n = int(ports["n"])
        for v in range(n):
            if not active[v]:
                continue
            b = int(offsets[v])
            s0, s1, s2, s3 = int(src[b]), int(src[b + 1]), int(src[b + 2]), int(src[b + 3])
            if s0 + s1 + s2 + s3 == 2 and s0 == int(src[pair[b]]):
                dst[b] = 1 - s0
                dst[b + 1] = 1 - s1
                dst[b + 2] = 1 - s2
                dst[b + 3] = 1 - s3
    return dst if backward else dst[rev]


def ispg_entropy_batch(X: np.ndarray) -> np.ndarray:
    """Coarse-grained local vertex-occupancy entropy in bits per port, shape (B,)."""
    B, M = X.shape
    n = M // 4
    occ = X.reshape(B, n, 4).sum(axis=2)
    return _LOCAL_OCC_ENTROPY[occ].sum(axis=1) / float(M)


def bfs_bipartition_and_dist(A: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute intrinsic BFS bipartition (anchored at 0) and exact all-pairs graph distance."""
    n = int(A.shape[0])
    nbrs = [np.flatnonzero(A[u]).tolist() for u in range(n)]
    color = np.full(n, -1, dtype=np.int8)
    color[0] = 0
    q = deque([0])
    while q:
        u = q.popleft()
        for v in nbrs[u]:
            if color[v] == -1:
                color[v] = 1 - color[u]
                q.append(v)
            elif color[v] == color[u]:
                raise ValueError("Graph is not bipartite")
    if np.any(color < 0):
        raise ValueError("Graph is disconnected")
    dist = np.full((n, n), -1, dtype=np.int32)
    for s in range(n):
        dist[s, s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            du = int(dist[s, u])
            for v in nbrs[u]:
                if dist[s, v] == -1:
                    dist[s, v] = du + 1
                    q.append(v)
    return color, dist


def q2r_half_step_batch(S: np.ndarray, A_u8: np.ndarray, sub_mask: np.ndarray) -> np.ndarray:
    """One coordinate-free bipartite Q2R half-step on batch S of shape (B, N).

    sub_mask can be (N,) or (B, N) boolean selecting the active sublattice.
    """
    nb_sum = S.astype(np.int16) @ A_u8.astype(np.int16)
    flip = sub_mask & (nb_sum == 2)
    return S ^ flip.astype(np.uint8)


def ising_bond_energy_batch(S: np.ndarray, A_u8: np.ndarray) -> np.ndarray:
    """Exact Ising bond energy E = -sum_{{u,v} in E} s_u s_v with s_v = 2*S_v - 1."""
    spins = (2 * S.astype(np.int32) - 1)
    # 0.5 * sum_u s_u (A s)_u
    return -0.5 * np.sum(spins * (spins @ A_u8.astype(np.int32)), axis=1)


# ---------------------------------------------------------------------------
# Intrinsic Topological & Coherent-Excitation Probes (Zero Coordinates)
# ---------------------------------------------------------------------------

def geodesic_orbits_and_currents(ports: dict[str, np.ndarray]) -> tuple[list[np.ndarray], list[np.ndarray], np.ndarray]:
    """Decompose h = R o pair into paired opposite directed geodesic cycles (gamma, gamma_bar)."""
    rev = ports["rev"]
    pair = ports["pair"]
    hop = rev[pair]
    m_ports = int(ports["m_ports"])
    seen = np.zeros(m_ports, dtype=np.bool_)
    arc_to_geo = np.full(m_ports, -1, dtype=np.int64)
    gammas: list[np.ndarray] = []
    gbars: list[np.ndarray] = []
    gid = 0
    for i in range(m_ports):
        if seen[i]:
            continue
        cyc = []
        j = i
        while not seen[j]:
            seen[j] = True
            cyc.append(j)
            j = int(hop[j])
        cyc_arr = np.array(cyc, dtype=np.int64)
        rev_arr = rev[cyc_arr]
        if np.any(seen[rev_arr]):
            # Happens only on inactive (reflected) graphs where gamma == gamma_bar
            arc_to_geo[cyc_arr] = gid
            gid += 1
            continue
        seen[rev_arr] = True
        arc_to_geo[cyc_arr] = gid
        arc_to_geo[rev_arr] = gid
        gammas.append(cyc_arr)
        gbars.append(rev_arr)
        gid += 1
    return gammas, gbars, arc_to_geo


def intrinsic_orientability_and_foliation(A: np.ndarray, ports: dict[str, np.ndarray]) -> dict[str, object]:
    """Compute intrinsic local C_4-link orientability and geodesic-intersection graph F(G)."""
    n = int(A.shape[0])
    active = ports["active"]
    if not bool(np.all(active)):
        return {
            "orientable_intrinsic": False,
            "n_geodesics": 0,
            "F_bip": False,
            "self_cross": -1,
        }

    # Build local opposite & corner tables purely from A
    nbrs = [set(np.flatnonzero(A[v]).tolist()) for v in range(n)]
    opp: list[dict[int, int]] = [{} for _ in range(n)]
    corner: list[dict[tuple[int, int], int]] = [{} for _ in range(n)]
    for u in range(n):
        nb = sorted(nbrs[u])
        for i in range(4):
            for j in range(i + 1, 4):
                v, w = nb[i], nb[j]
                cn = (nbrs[v] & nbrs[w]) - {u}
                if len(cn) == 1:
                    z = next(iter(cn))
                    corner[u][(v, w)] = z
                    corner[u][(w, v)] = z
                elif len(cn) == 0:
                    opp[u][v] = w
                    opp[u][w] = v
                else:
                    return {"orientable_intrinsic": False, "n_geodesics": 0, "F_bip": False, "self_cross": -1}
        if len(opp[u]) != 4:
            return {"orientable_intrinsic": False, "n_geodesics": 0, "F_bip": False, "self_cross": -1}

    # BFS propagation of local cyclic orientation (n0, n1, n2, n3)
    nb0 = sorted(nbrs[0])
    v0 = nb0[0]
    w0 = next(t for t in nb0 if (v0, t) in corner[0])
    orient: dict[int, tuple[int, int, int, int]] = {0: (v0, w0, opp[0][v0], opp[0][w0])}
    q = deque([0])
    orientable = True
    while q and orientable:
        u = q.popleft()
        cyc = orient[u]
        for idx_k in range(4):
            v = cyc[idx_k]
            left_nb = cyc[(idx_k + 1) % 4]
            right_nb = cyc[(idx_k + 3) % 4]
            # Transport (v, left_nb, opp_v, right_nb) across u -> v
            e_v = opp[v][u]
            n_v = corner[u][(v, left_nb)]
            w_v = u
            s_v = corner[u][(v, right_nb)]
            trans = (e_v, n_v, w_v, s_v)
            if v not in orient:
                orient[v] = trans
                q.append(v)
            else:
                # Check cyclic equivalence
                saved = orient[v]
                pos = saved.index(trans[0])
                if saved[(pos + 1) % 4] != trans[1]:
                    orientable = False
                    break

    # Geodesic-intersection graph F(G)
    gammas, _, arc_to_geo = geodesic_orbits_and_currents(ports)
    n_geo = len(gammas)
    FG = nx.Graph()
    FG.add_nodes_from(range(n_geo))
    self_cross = 0
    pair = ports["pair"]
    for v in range(n):
        b = 4 * v
        g0 = int(arc_to_geo[b])
        p_opp = int(pair[b])
        orth = next(b + k for k in range(1, 4) if b + k != p_opp)
        g1 = int(arc_to_geo[orth])
        if g0 == g1:
            self_cross += 1
        FG.add_edge(g0, g1)
    f_bip = bool(nx.is_bipartite(FG)) and (self_cross == 0)
    return {
        "orientable_intrinsic": bool(orientable),
        "n_geodesics": int(n_geo),
        "F_bip": bool(f_bip),
        "self_cross": int(self_cross),
    }


def enumerate_4cycles(A: np.ndarray, cap: int = 250) -> list[tuple[int, int, int, int]]:
    """Enumerate distinct 4-cycles (u, v1, w, v2) with u < w and v1 < v2 purely from A."""
    n = int(A.shape[0])
    A_int = (A > 0).astype(np.int64)
    cycles: list[tuple[int, int, int, int]] = []
    seen: set[frozenset[int]] = set()
    for u in range(n):
        nu = np.flatnonzero(A_int[u])
        for w in range(u + 1, n):
            cn = nu[A_int[w, nu] == 1]
            if len(cn) < 2:
                continue
            for i in range(len(cn)):
                for j in range(i + 1, len(cn)):
                    v1, v2 = int(cn[i]), int(cn[j])
                    key = frozenset((u, v1, w, v2))
                    if key not in seen:
                        seen.add(key)
                        cycles.append((u, v1, w, v2))
                        if len(cycles) >= cap:
                            return cycles
    return cycles


def test_q2r_breathers(A_u8: np.ndarray, color: np.ndarray, cycles: list[tuple[int, int, int, int]]) -> tuple[int, float]:
    """Test exact 24-half-step (4 full 6-half-step periods) zero-leakage localization on all 4-cycles."""
    if not cycles:
        return 0, 0.0
    n = int(A_u8.shape[0])
    B = len(cycles)
    S0 = np.zeros((B, n), dtype=np.uint8)
    Q_mask = np.zeros((B, n), dtype=np.bool_)
    for bi, (u, v1, w, v2) in enumerate(cycles):
        S0[bi, [u, v1, w, v2]] = 1
        Q_mask[bi, [u, v1, w, v2]] = True
    v0_mask = (color == 0)
    v1_mask = ~v0_mask
    S = S0.copy()
    survived = np.ones(B, dtype=np.bool_)
    for t in range(24):
        m = v0_mask if (t % 2 == 0) else v1_mask
        S = q2r_half_step_batch(S, A_u8, m)
        leaked = np.any(S & (~Q_mask), axis=1)
        survived &= ~leaked
        if (t + 1) % 6 == 0:
            survived &= np.all(S == S0, axis=1)
    return B, float(survived.mean())


def parallel_soliton_and_mobius_probe(
    A: np.ndarray,
    ports: dict[str, np.ndarray],
    dist: np.ndarray,
    pair: np.ndarray,
    active: np.ndarray,
    p0_local: np.ndarray,
    is_surface: bool,
) -> dict[str, float]:
    """Evaluate 2-particle parallel plaquette solitons (t=1..12) and exact Mobius holonomy (up to 2N)."""
    n = int(A.shape[0])
    rev = ports["rev"]
    owner = ports["owner"]
    tail = ports["tail"]
    hop = rev[pair]
    nbrs = [set(np.flatnonzero(A[v]).tolist()) for v in range(n)]
    arc_idx = {(int(tail[i]), int(owner[i])): i for i in range(4 * n)}

    p1_list: list[int] = []
    p2_list: list[int] = []
    if is_surface:
        # Exhaustive 8N ordered parallel plaquette pairs (u'->u, v'->v) for every 4-cycle (u',u,v,v')
        for u in range(n):
            nb_u = sorted(nbrs[u])
            for u_prev in nb_u:
                for v in nb_u:
                    if v == u_prev:
                        continue
                    cn = (nbrs[u_prev] & nbrs[v]) - {u}
                    if len(cn) == 1:
                        v_prev = next(iter(cn))
                        p1_list.append(arc_idx[(u_prev, u)])
                        p2_list.append(arc_idx[(v_prev, v)])
    else:
        # For non-surface controls: launch 2-particle adjacent non-collinear port pairs across every edge
        for u in range(n):
            for v in sorted(nbrs[u]):
                # Non-backtracking incoming ports into u (not from v) and into v (not from u)
                pu_cands = [arc_idx[(w, u)] for w in sorted(nbrs[u]) if w != v]
                pv_cands = [arc_idx[(w, v)] for w in sorted(nbrs[v]) if w != u]
                # Prefer square partner if one happens to exist, else first non-collinear pair
                for pu in pu_cands[:2]:
                    u_prev = int(tail[pu])
                    matched = [pv for pv in pv_cands if int(tail[pv]) in nbrs[u_prev]]
                    pv = matched[0] if matched else pv_cands[0]
                    p1_list.append(pu)
                    p2_list.append(pv)

    n_pairs = len(p1_list)
    p1_arr = np.array(p1_list, dtype=np.int64)
    p2_arr = np.array(p2_list, dtype=np.int64)

    # Full interacting 2-particle simulation over t=1..12 (verifying zero collisions on flat surfaces!)
    X = np.zeros((n_pairs, 4 * n), dtype=np.uint8)
    idx_b = np.arange(n_pairs)
    X[idx_b, p1_arr] = 1
    X[idx_b, p2_arr] = 1
    coh_t4 = 0.0
    coh_t12 = 0.0
    collisions = 0
    a1 = p1_arr.copy()
    a2 = p2_arr.copy()
    for t in range(1, 13):
        X = ispg_step_batch(X, rev, pair, active, p0_local, backward=False, scatter=True)
        a1 = hop[a1]
        a2 = hop[a2]
        # Check if interacting X differs from free (a1, a2) -> collision happened
        # Check occupied vertices of X
        # Fast exact check: are the two 1-bits of X still at a1 and a2?
        same_free = (X[idx_b, a1] == 1) & (X[idx_b, a2] == 1) & (a1 != a2)
        if not bool(np.all(same_free)):
            collisions += int(np.sum(~same_free))
        # Compute distance between the two particles in X (when no collision: owner[a1], owner[a2])
        if t in (4, 12):
            d_list = np.empty(n_pairs, dtype=np.int32)
            for bi in range(n_pairs):
                occ_ports = np.flatnonzero(X[bi])
                if len(occ_ports) == 2:
                    d_list[bi] = dist[owner[occ_ports[0]], owner[occ_ports[1]]]
                else:
                    d_list[bi] = 0
            cval = float(np.mean(d_list == 1))
            if t == 4:
                coh_t4 = cval
            else:
                coh_t12 = cval

    # Exact Mobius return-period & swap holonomy on flat surfaces (up to 2N ticks)
    n_double = 0
    n_swap = 0
    if is_surface:
        a1 = p1_arr.copy()
        a2 = p2_arr.copy()
        t_single = np.full(n_pairs, -1, dtype=np.int64)
        t_pair = np.full(n_pairs, -1, dtype=np.int64)
        swapped = np.zeros(n_pairs, dtype=np.bool_)
        for t in range(1, 2 * n + 1):
            a1 = hop[a1]
            a2 = hop[a2]
            hit_s = (t_single == -1) & (a1 == p1_arr)
            t_single[hit_s] = t
            swapped |= (a1 == p2_arr) & (a2 == p1_arr)
            hit_p = (t_pair == -1) & (a1 == p1_arr) & (a2 == p2_arr)
            t_pair[hit_p] = t
            if bool(np.all(t_pair > 0)):
                break
        n_double = int(np.sum(t_pair == 2 * t_single))
        n_swap = int(np.sum(swapped))
        mobius_frac = float(np.mean((t_pair == 2 * t_single) | swapped))
    else:
        mobius_frac = 0.0

    return {
        "n_pairs": float(n_pairs),
        "pair_coh_t4": float(coh_t4),
        "pair_coh_t12": float(coh_t12),
        "pair_collisions": float(collisions),
        "period_2x_count": float(n_double),
        "swapped_count": float(n_swap),
        "mobius_frac": float(mobius_frac),
    }


# ---------------------------------------------------------------------------
# Graph Corpus Builders (Archived Self-Grown Surfaces, Canonical, & Controls)
# ---------------------------------------------------------------------------

def build_canonical_surface(kind: str, params: tuple[int, int, int]) -> np.ndarray:
    """Build canonical flat unit-square surface from A01 Deck normal form (benchmark only)."""
    dk = a01_surface.Deck(kind, params)

    def canonical(pt: tuple[int, int]) -> tuple[int, int]:
        if kind == "torus":
            return a01_surface.reduce_point(pt, dk.translations)
        if kind == "axial":
            p, q, k = params
            x, y = pt
            m, rx = divmod(x, p)
            if m % 2:
                y = k - y
            return (rx, y % q)
        p, q, _ = params
        x, y = pt
        u, v = x + y, x - y
        m, ru = divmod(u, p)
        if m % 2:
            v = -v + p
        return (ru, v % (2 * q))

    verts = {canonical((0, 0)): 0}
    G = nx.Graph()
    q_bfs = deque([(0, 0)])
    while q_bfs:
        x, y = q_bfs.popleft()
        u = verts[canonical((x, y))]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = canonical((x + dx, y + dy))
            if c not in verts:
                verts[c] = len(verts)
                q_bfs.append((x + dx, y + dy))
            G.add_edge(u, verts[c])
    assert a01_surface.classify(G) == dk
    return nx.to_numpy_array(G, nodelist=range(len(G)), dtype=np.uint8)


def sample_bip_rrg4(n: int, rng: np.random.Generator) -> np.ndarray:
    """Sample a simple connected bipartite 4-regular graph via bipartite configuration model."""
    half = n // 2
    left = np.repeat(np.arange(half, dtype=np.int64), 4)
    right = np.repeat(np.arange(half, n, dtype=np.int64), 4)
    while True:
        perm_r = rng.permutation(right)
        A = np.zeros((n, n), dtype=np.uint8)
        ok = True
        for u, v in zip(left, perm_r):
            if A[u, v]:
                ok = False
                break
            A[u, v] = 1
            A[v, u] = 1
        if not ok:
            continue
        # Connectivity check via BFS
        vis = np.zeros(n, dtype=np.bool_)
        vis[0] = True
        q = deque([0])
        cnt = 1
        while q:
            u = q.popleft()
            for v in np.flatnonzero(A[u]):
                if not vis[v]:
                    vis[v] = True
                    cnt += 1
                    q.append(int(v))
        if cnt == n:
            return A


def collect_archived_surfaces() -> list[dict[str, object]]:
    """Collect 100% of archived self-grown flat 2D surfaces across EXP-046/048/050/054."""
    items: list[dict[str, object]] = []
    for exp in ("EXP-046", "EXP-048", "EXP-050", "EXP-054"):
        npz = np.load(ROOT / "results" / exp / "final_graphs.npz")
        for key in sorted(npz.files):
            if not key.startswith("A_"):
                continue
            A = (npz[key] > 0).astype(np.uint8)
            G = nx.from_numpy_array(A)
            try:
                dk = a01_surface.classify(G)
            except Exception:
                continue
            items.append({
                "graph_id": f"{exp}__{key[2:]}",
                "cohort": "emergent_surface",
                "source_exp": exp,
                "n": int(A.shape[0]),
                "deck_kind": str(dk.kind),
                "deck_key": str(dk.key),
                "deck_params": tuple(int(x) for x in dk.params),
                "systole": int(dk.systole),
                "A": A,
            })
    return items


# ---------------------------------------------------------------------------
# Per-Graph Full 4-Pillar Evaluation Worker
# ---------------------------------------------------------------------------

def evaluate_one_graph(task: tuple[dict[str, object], np.random.SeedSequence]) -> dict[str, object]:
    meta, ss = task
    rng = np.random.default_rng(ss)
    A = np.asarray(meta["A"], dtype=np.uint8)
    n = int(A.shape[0])
    cohort = str(meta["cohort"])
    is_surface = cohort in ("emergent_surface", "canonical_grid")
    ports = build_ispg_ports(A)
    color, dist = bfs_bipartition_and_dist(A)

    rev = ports["rev"]
    pair = ports["pair"]
    active = ports["active"]
    p0_local = ports["p0_local"]
    owner = ports["owner"]

    # Optional 100%-active random matching for controls (R-PG)
    if cohort == "bip_rrg4_ctrl":
        rpg_pair, rpg_active, rpg_p0 = make_random_active_pair(n, rng)
    else:
        rpg_pair, rpg_active, rpg_p0 = pair, active, p0_local

    # ---------------- PILLAR 1: Exact Reversibility, Conservation, Permutation Equivariance ----------------
    T_rev = 24
    # 1a. ISPG reversibility, momentum-inversion R T_+^24 R = T_-^24, mass & geodesic currents
    X0 = (rng.random((4, 4 * n)) < 0.5).astype(np.uint8)
    gammas, gbars, _ = geodesic_orbits_and_currents(ports)
    init_mass = X0.sum(axis=1)
    init_curr = [X0[:, g].sum(axis=1, dtype=np.int64) - X0[:, gb].sum(axis=1, dtype=np.int64) for g, gb in zip(gammas, gbars)]

    Xf = X0.copy()
    ispg_mass_err = 0
    ispg_curr_err = 0
    for _ in range(T_rev):
        Xf = ispg_step_batch(Xf, rev, pair, active, p0_local, backward=False, scatter=True)
        ispg_mass_err += int(np.sum(Xf.sum(axis=1) != init_mass))
        if is_surface:
            for c0, g, gb in zip(init_curr, gammas, gbars):
                c1 = Xf[:, g].sum(axis=1, dtype=np.int64) - Xf[:, gb].sum(axis=1, dtype=np.int64)
                ispg_curr_err += int(np.sum(c1 != c0))
    Xb = Xf.copy()
    for _ in range(T_rev):
        Xb = ispg_step_batch(Xb, rev, pair, active, p0_local, backward=True, scatter=True)
    ispg_rev_err = int(np.sum(Xb != X0))

    # Momentum-inversion time-reversal symmetry: R T_+^24 R(X0) == T_-^24(X0)
    X_tr = X0[:, rev].copy()
    X_inv = X0.copy()
    for _ in range(T_rev):
        X_tr = ispg_step_batch(X_tr, rev, pair, active, p0_local, backward=False, scatter=True)
        X_inv = ispg_step_batch(X_inv, rev, pair, active, p0_local, backward=True, scatter=True)
    X_tr = X_tr[:, rev]
    ispg_time_rev_err = int(np.sum(X_tr != X_inv))

    # 1b. ISPG exact permutation equivariance under random vertex permutation Pi in S_N
    perm = rng.permutation(n)
    A_perm = A[np.ix_(perm, perm)]
    # Note: A_perm[i, j] = A[perm[i], perm[j]], so old vertex u maps to new vertex inv_perm[u]
    inv_perm = np.argsort(perm)
    ports_p = build_ispg_ports(A_perm)
    arc_p_idx = {(int(ports_p["tail"][i]), int(ports_p["owner"][i])): i for i in range(4 * n)}
    port_map = np.array(
        [arc_p_idx[(int(inv_perm[ports["tail"][i]]), int(inv_perm[ports["owner"][i]]))] for i in range(4 * n)],
        dtype=np.int64,
    )
    X0_p = np.empty_like(X0)
    X0_p[:, port_map] = X0
    Xf_p = X0_p.copy()
    for _ in range(8):
        Xf_p = ispg_step_batch(Xf_p, ports_p["rev"], ports_p["pair"], ports_p["active"], ports_p["p0_local"], False, True)
    Xf_orig = X0.copy()
    for _ in range(8):
        Xf_orig = ispg_step_batch(Xf_orig, rev, pair, active, p0_local, False, True)
    Xf_expected = np.empty_like(Xf_orig)
    Xf_expected[:, port_map] = Xf_orig
    ispg_perm_err = int(np.sum(Xf_p != Xf_expected))

    # 1c. CF-Q2R reversibility, Ising bond-energy conservation, and permutation equivariance
    S0 = (rng.random((4, n)) < 0.5).astype(np.uint8)
    v0_m = (color == 0)
    v1_m = ~v0_m
    E0 = ising_bond_energy_batch(S0, A)
    Sf = S0.copy()
    q2r_energy_err = 0
    for t in range(T_rev):
        Sf = q2r_half_step_batch(Sf, A, v0_m if (t % 2 == 0) else v1_m)
        q2r_energy_err += int(np.sum(ising_bond_energy_batch(Sf, A) != E0))
    Sb = Sf.copy()
    for t in range(T_rev - 1, -1, -1):
        Sb = q2r_half_step_batch(Sb, A, v0_m if (t % 2 == 0) else v1_m)
    q2r_rev_err = int(np.sum(Sb != S0))

    # Q2R permutation equivariance (anchoring starting sublattice intrinsically to source vertex 0 -> inv_perm[0])
    color_p, _ = bfs_bipartition_and_dist(A_perm)
    anchor_p = int(inv_perm[0])
    v0_p = (color_p == color_p[anchor_p])
    v1_p = ~v0_p
    S0_p = np.empty_like(S0)
    S0_p[:, inv_perm] = S0
    Sf_p = S0_p.copy()
    Sf_o = S0.copy()
    for t in range(8):
        Sf_p = q2r_half_step_batch(Sf_p, A_perm, v0_p if (t % 2 == 0) else v1_p)
        Sf_o = q2r_half_step_batch(Sf_o, A, v0_m if (t % 2 == 0) else v1_m)
    Sf_exp = np.empty_like(Sf_o)
    Sf_exp[:, inv_perm] = Sf_o
    q2r_perm_err = int(np.sum(Sf_p != Sf_exp))

    # ---------------- PILLAR 2: Emergent Time-Asymmetry & Loschmidt Echo Amplification ----------------
    n_trials = 16
    T_echo = 16
    src_echo = rng.integers(0, n, size=n_trials)
    X_disk = np.zeros((n_trials, 4 * n), dtype=np.uint8)
    for ti in range(n_trials):
        disk_mask = dist[int(src_echo[ti]), owner] <= 2
        X_disk[ti, disk_mask] = (rng.random(int(disk_mask.sum())) < 0.75).astype(np.uint8)

    def _run_port_echo(pr: np.ndarray, act: np.ndarray, p0l: np.ndarray) -> tuple[float, float, float, float, float]:
        ent0 = ispg_entropy_batch(X_disk)
        Xf_d = X_disk.copy()
        Xf_free = X_disk.copy()
        for _ in range(T_echo):
            Xf_d = ispg_step_batch(Xf_d, rev, pr, act, p0l, backward=False, scatter=True)
            Xf_free = ispg_step_batch(Xf_free, rev, pr, act, p0l, backward=False, scatter=False)
        dS_fwd = float(np.mean(ispg_entropy_batch(Xf_d) - ent0))
        Xp = Xf_d.copy()
        Xp_free = Xf_free.copy()
        idx_t = np.arange(n_trials)
        flip_ports = 4 * src_echo
        Xp[idx_t, flip_ports] ^= 1
        Xp_free[idx_t, flip_ports] ^= 1
        Xu = Xf_d.copy()
        for _ in range(T_echo):
            Xu = ispg_step_batch(Xu, rev, pr, act, p0l, backward=True, scatter=True)
            Xp = ispg_step_batch(Xp, rev, pr, act, p0l, backward=True, scatter=True)
            Xp_free = ispg_step_batch(Xp_free, rev, pr, act, p0l, backward=True, scatter=False)
        assert np.array_equal(Xu, X_disk), "ISPG disk unperturbed rewind failed"
        echo_bits = float(np.mean(np.sum(Xp != X_disk, axis=1)))
        free_bits = float(np.mean(np.sum(Xp_free != X_disk, axis=1)))
        echo_ham = echo_bits / float(4 * n)
        dS_echo = float(np.mean(ispg_entropy_batch(Xp) - ent0))
        return dS_fwd, echo_bits, echo_ham, dS_echo, free_bits

    ispg_dS_fwd, ispg_echo_bits, ispg_echo_ham, ispg_dS_echo, ispg_free_bits = _run_port_echo(pair, active, p0_local)
    if cohort == "bip_rrg4_ctrl":
        rpg_dS_fwd, rpg_echo_bits, rpg_echo_ham, rpg_dS_echo, _ = _run_port_echo(rpg_pair, rpg_active, rpg_p0)
    else:
        rpg_dS_fwd, rpg_echo_bits, rpg_echo_ham, rpg_dS_echo = ispg_dS_fwd, ispg_echo_bits, ispg_echo_ham, ispg_dS_echo

    # CF-Q2R Loschmidt echo (anchored at src_echo per trial)
    S_ec = (rng.random((n_trials, n)) < 0.5).astype(np.uint8)
    sub0_ec = (color[None, :] == color[src_echo, None])
    sub1_ec = ~sub0_ec
    Sf_ec = S_ec.copy()
    for t in range(T_echo):
        Sf_ec = q2r_half_step_batch(Sf_ec, A, sub0_ec if (t % 2 == 0) else sub1_ec)
    Su_ec = Sf_ec.copy()
    Sp_ec = Sf_ec.copy()
    Sp_ec[np.arange(n_trials), src_echo] ^= 1
    for t in range(T_echo - 1, -1, -1):
        m = sub0_ec if (t % 2 == 0) else sub1_ec
        Su_ec = q2r_half_step_batch(Su_ec, A, m)
        Sp_ec = q2r_half_step_batch(Sp_ec, A, m)
    q2r_echo_unpert_err = int(np.sum(Su_ec != S_ec))
    q2r_echo_ham = float(np.mean(Sp_ec != S_ec))

    # ---------------- PILLAR 3: Strict Discrete Lieb-Robinson Cone vs Small-World Flood ----------------
    T_cone = 12
    src_cone = rng.integers(0, n, size=n_trials)
    # 3a. CF-Q2R causal cone
    Sq_a = (rng.random((n_trials, n)) < 0.5).astype(np.uint8)
    Sq_b = Sq_a.copy()
    Sq_b[np.arange(n_trials), src_cone] ^= 1
    sub0_c = (color[None, :] == color[src_cone, None])
    sub1_c = ~sub0_c
    q2r_lc_viol = 0
    q2r_dmg_curve = np.zeros(T_cone + 1, dtype=np.float64)
    q2r_rad_curve = np.zeros(T_cone + 1, dtype=np.float64)
    q2r_dmg_curve[0] = 1.0 / n
    q2r_t25_trials = np.full(n_trials, T_cone + 1, dtype=np.float64)
    for t in range(1, T_cone + 1):
        m = sub0_c if ((t - 1) % 2 == 0) else sub1_c
        Sq_a = q2r_half_step_batch(Sq_a, A, m)
        Sq_b = q2r_half_step_batch(Sq_b, A, m)
        diff = Sq_a != Sq_b
        fracs = diff.mean(axis=1)
        q2r_dmg_curve[t] = float(fracs.mean())
        hit25 = (q2r_t25_trials > T_cone) & (fracs >= 0.25)
        q2r_t25_trials[hit25] = float(t)
        rad_sum = 0.0
        for ti in range(n_trials):
            dv = np.flatnonzero(diff[ti])
            if len(dv) > 0:
                rmax = int(dist[int(src_cone[ti]), dv].max())
                rad_sum += rmax
                if rmax > t:
                    q2r_lc_viol += 1
        q2r_rad_curve[t] = rad_sum / n_trials

    # 3b. ISPG (and R-PG on controls) causal cone on dense density=0.50 background
    Xp_base = (rng.random((n_trials, 4 * n)) < 0.5).astype(np.uint8)

    def _run_port_cone(pr: np.ndarray, act: np.ndarray, p0l: np.ndarray) -> tuple[int, np.ndarray, np.ndarray]:
        Xa = Xp_base.copy()
        Xb = Xp_base.copy()
        Xb[np.arange(n_trials), 4 * src_cone] ^= 1
        lc_v = 0
        d_curve = np.zeros(T_cone + 1, dtype=np.float64)
        r_curve = np.zeros(T_cone + 1, dtype=np.float64)
        d_curve[0] = 1.0 / n
        for t in range(1, T_cone + 1):
            Xa = ispg_step_batch(Xa, rev, pr, act, p0l, backward=False, scatter=True)
            Xb = ispg_step_batch(Xb, rev, pr, act, p0l, backward=False, scatter=True)
            diff_v = (Xa != Xb).reshape(n_trials, n, 4).any(axis=2)
            d_curve[t] = float(diff_v.mean())
            rsum = 0.0
            for ti in range(n_trials):
                dv = np.flatnonzero(diff_v[ti])
                if len(dv) > 0:
                    rmax = int(dist[int(src_cone[ti]), dv].max())
                    rsum += rmax
                    if rmax > t:
                        lc_v += 1
            r_curve[t] = rsum / n_trials
        return lc_v, d_curve, r_curve

    ispg_lc_viol, ispg_dmg_curve, ispg_rad_curve = _run_port_cone(pair, active, p0_local)
    if cohort == "bip_rrg4_ctrl":
        rpg_lc_viol, rpg_dmg_curve, rpg_rad_curve = _run_port_cone(rpg_pair, rpg_active, rpg_p0)
    else:
        rpg_lc_viol, rpg_dmg_curve, rpg_rad_curve = ispg_lc_viol, ispg_dmg_curve, ispg_rad_curve

    # ---------------- PILLAR 4: Localized Coherent Excitations & Topological Holonomy ----------------
    # 4a. Single-particle ballistic displacement r_1(t) for t = 1, 2, 3
    def _single_particle_r(pr: np.ndarray) -> tuple[float, float, float, float]:
        hop = rev[pr]
        walk = np.arange(4 * n, dtype=np.int64)
        rs = []
        for _ in range(3):
            walk = hop[walk]
            rs.append(float(dist[owner, owner[walk]].mean()))
        return rs[0], rs[1], rs[2], rs[2] / 3.0

    r1_1, r1_2, r1_3, ispg_E3 = _single_particle_r(pair)
    if cohort == "bip_rrg4_ctrl":
        _, _, _, rpg_E3 = _single_particle_r(rpg_pair)
    else:
        rpg_E3 = ispg_E3

    # 4b. Coherent 2-particle parallel plaquette solitons + Mobius holonomy
    sol_ispg = parallel_soliton_and_mobius_probe(A, ports, dist, pair, active, p0_local, is_surface)
    if cohort == "bip_rrg4_ctrl":
        sol_rpg = parallel_soliton_and_mobius_probe(A, ports, dist, rpg_pair, rpg_active, rpg_p0, False)
    else:
        sol_rpg = sol_ispg

    # 4c. CF-Q2R localized 4-cycle breathers
    cycles4 = enumerate_4cycles(A, cap=250)
    n_4cycles, breather_surv = test_q2r_breathers(A, color, cycles4)

    # 4d. Intrinsic topological trichotomy (zero coordinates!)
    topo = intrinsic_orientability_and_foliation(A, ports)
    if not is_surface:
        intrinsic_class = "non_surface"
        mobius_expected = 0.0
    else:
        if topo["orientable_intrinsic"] and topo["F_bip"] and topo["self_cross"] == 0 and sol_ispg["mobius_frac"] == 0.0:
            intrinsic_class = "torus"
        elif (not topo["orientable_intrinsic"]) and topo["F_bip"] and topo["self_cross"] == 0 and sol_ispg["mobius_frac"] > 0.0:
            intrinsic_class = "axial"
        elif (not topo["orientable_intrinsic"]) and (not topo["F_bip"]) and topo["self_cross"] >= 1 and sol_ispg["mobius_frac"] == 0.0:
            intrinsic_class = "diagonal"
        else:
            intrinsic_class = "anomalous"
        dk_kind = str(meta["deck_kind"])
        dk_params = meta["deck_params"]
        mobius_expected = (1.0 / float(dk_params[1])) if dk_kind == "axial" else 0.0

    row = {
        "graph_id": str(meta["graph_id"]),
        "cohort": cohort,
        "source_exp": str(meta["source_exp"]),
        "n": n,
        "deck_kind": str(meta["deck_kind"]),
        "deck_key": str(meta["deck_key"]),
        "systole": int(meta["systole"]),
        "diameter": int(dist.max()),
        "mean_dist": float(dist[np.triu_indices(n, k=1)].mean()),
        "active_frac": float(active.mean()),
        # Pillar 1
        "ispg_rev_err": ispg_rev_err,
        "ispg_time_rev_err": ispg_time_rev_err,
        "ispg_mass_err": ispg_mass_err,
        "ispg_curr_err": ispg_curr_err,
        "ispg_perm_err": ispg_perm_err,
        "q2r_rev_err": q2r_rev_err,
        "q2r_energy_err": q2r_energy_err,
        "q2r_perm_err": q2r_perm_err,
        # Pillar 2
        "ispg_dS_fwd": ispg_dS_fwd,
        "ispg_echo_bits": ispg_echo_bits,
        "ispg_echo_hamming": ispg_echo_ham,
        "ispg_dS_echo": ispg_dS_echo,
        "ispg_free_echo_bits": ispg_free_bits,
        "rpg_dS_fwd": rpg_dS_fwd,
        "rpg_echo_bits": rpg_echo_bits,
        "rpg_dS_echo": rpg_dS_echo,
        "q2r_echo_unpert_err": q2r_echo_unpert_err,
        "q2r_echo_hamming": q2r_echo_ham,
        # Pillar 3
        "q2r_lc_viol": q2r_lc_viol,
        "q2r_dmg_t4": float(q2r_dmg_curve[4]),
        "q2r_dmg_t6": float(q2r_dmg_curve[6]),
        "q2r_t25": float(q2r_t25_trials.mean()),
        "ispg_lc_viol": ispg_lc_viol,
        "ispg_dmg_t4": float(ispg_dmg_curve[4]),
        "ispg_dmg_t6": float(ispg_dmg_curve[6]),
        "ispg_dmg_t8": float(ispg_dmg_curve[8]),
        "rpg_lc_viol": rpg_lc_viol,
        "rpg_dmg_t4": float(rpg_dmg_curve[4]),
        "rpg_dmg_t6": float(rpg_dmg_curve[6]),
        "rpg_dmg_t8": float(rpg_dmg_curve[8]),
        # Pillar 4
        "ispg_r1_t1": r1_1,
        "ispg_r1_t2": r1_2,
        "ispg_r1_t3": r1_3,
        "ispg_E3": ispg_E3,
        "rpg_E3": rpg_E3,
        "pair_coh_t4": sol_ispg["pair_coh_t4"],
        "pair_coh_t12": sol_ispg["pair_coh_t12"],
        "pair_collisions": int(sol_ispg["pair_collisions"]),
        "rpg_pair_coh_t4": sol_rpg["pair_coh_t4"],
        "rpg_pair_coh_t12": sol_rpg["pair_coh_t12"],
        "n_4cycles": n_4cycles,
        "breather_4cycle_survival": breather_surv,
        "orientable_intrinsic": bool(topo["orientable_intrinsic"]),
        "n_geodesics": int(topo["n_geodesics"]),
        "F_bip": bool(topo["F_bip"]),
        "self_cross": int(topo["self_cross"]),
        "period_2x_count": int(sol_ispg["period_2x_count"]),
        "swapped_count": int(sol_ispg["swapped_count"]),
        "mobius_frac": sol_ispg["mobius_frac"],
        "mobius_expected": mobius_expected,
        "intrinsic_class": intrinsic_class,
        "trichotomy_match": bool(intrinsic_class == str(meta["deck_kind"])) if is_surface else True,
    }
    curves = {
        "q2r_dmg": q2r_dmg_curve,
        "q2r_rad": q2r_rad_curve,
        "ispg_dmg": ispg_dmg_curve,
        "ispg_rad": ispg_rad_curve,
        "rpg_dmg": rpg_dmg_curve,
        "rpg_rad": rpg_rad_curve,
    }
    return {"row": row, "curves": curves, "rpg_pair": rpg_pair if cohort == "bip_rrg4_ctrl" else None}


# ---------------------------------------------------------------------------
# Real-Data 2x2 Movie Trace Builder (N = 64 Torus, Axial Klein, Diag Klein, Ctrl)
# ---------------------------------------------------------------------------

def _spectral_3d_layout(A: np.ndarray) -> list[list[float]]:
    """Purely visual 3D spectral embedding of A (never enters any dynamics!)."""
    n = A.shape[0]
    deg = A.sum(axis=1).astype(np.float64)
    L = np.diag(deg) - A.astype(np.float64)
    _, vecs = np.linalg.eigh(L)
    pts = vecs[:, 1:4].copy()
    # Normalize
    pts -= pts.mean(axis=0, keepdims=True)
    rmax = float(np.max(np.linalg.norm(pts, axis=1)))
    if rmax > 1e-9:
        pts /= rmax
    return [[round(float(x), 4) for x in row] for row in pts]


def build_movie_trace(
    selected: list[tuple[str, str, np.ndarray, np.ndarray | None, bool]],
    ss: np.random.SeedSequence,
) -> dict[str, object]:
    """Generate bit-exact real-data traces for the 4-panel N=64 unified reality GIF."""
    rng = np.random.default_rng(ss)
    panels = {}
    for key, label, A, rpg_pair_opt, is_surf in selected:
        n = int(A.shape[0])
        ports = build_ispg_ports(A)
        color, dist = bfs_bipartition_and_dist(A)
        rev = ports["rev"]
        owner = ports["owner"]
        tail = ports["tail"]
        if is_surf:
            pair = ports["pair"]
            active = ports["active"]
            p0_local = ports["p0_local"]
        else:
            assert rpg_pair_opt is not None
            pair = rpg_pair_opt
            active = np.ones(n, dtype=np.bool_)
            p0_local = np.array([int(pair[4 * v] - 4 * v) for v in range(n)], dtype=np.int64)

        # 1. CF-Q2R Lieb-Robinson causal wave from src = 0 (12 half-steps)
        s0 = (rng.random(n) < 0.5).astype(np.uint8)
        src = 0
        sub0 = (color == color[src])
        sub1 = ~sub0
        sa = s0.copy()[None, :]
        sb = s0.copy()[None, :]
        sb[0, src] ^= 1
        q2r_frames = []
        for t in range(13):
            diff = (sa[0] != sb[0]).astype(np.uint8).tolist()
            q2r_frames.append({"t": t, "diff": diff, "mass": int(sum(diff))})
            if t < 12:
                m = sub0 if (t % 2 == 0) else sub1
                sa = q2r_half_step_batch(sa, A, m)
                sb = q2r_half_step_batch(sb, A, m)

        # 2. 2-particle parallel soliton trajectory (12 ticks)
        nbrs = [sorted(np.flatnonzero(A[v]).tolist()) for v in range(n)]
        arc_idx = {(int(tail[i]), int(owner[i])): i for i in range(4 * n)}
        p1, p2 = 0, 1
        found = False
        if is_surf:
            for u in range(n):
                for u_prev in nbrs[u]:
                    for v in nbrs[u]:
                        if v == u_prev:
                            continue
                        cn = (set(nbrs[u_prev]) & set(nbrs[v])) - {u}
                        if len(cn) == 1:
                            v_prev = next(iter(cn))
                            p1 = arc_idx[(u_prev, u)]
                            p2 = arc_idx[(v_prev, v)]
                            found = True
                            break
                    if found:
                        break
                if found:
                    break
        else:
            u = 0
            v = nbrs[u][0]
            u_prev = next(w for w in nbrs[u] if w != v)
            v_prev = next(w for w in nbrs[v] if w != u)
            p1 = arc_idx[(u_prev, u)]
            p2 = arc_idx[(v_prev, v)]

        X_sol = np.zeros((1, 4 * n), dtype=np.uint8)
        X_sol[0, p1] = 1
        X_sol[0, p2] = 1
        sol_frames = []
        for t in range(13):
            occ = np.flatnonzero(X_sol[0])
            u_t, v_t = int(owner[occ[0]]), int(owner[occ[1]])
            sol_frames.append({"t": t, "u": u_t, "v": v_t, "dist": int(dist[u_t, v_t])})
            if t < 12:
                X_sol = ispg_step_batch(X_sol, rev, pair, active, p0_local, backward=False, scatter=True)

        edges = [[int(u), int(v)] for u in range(n) for v in nbrs[u] if u < v]
        panels[key] = {
            "label": label,
            "n": n,
            "is_surface": is_surf,
            "src": src,
            "s0": s0.tolist(),
            "p1": int(p1),
            "p2": int(p2),
            "pair": pair.tolist(),
            "edges": edges,
            "positions": _spectral_3d_layout(A),
            "q2r_frames": q2r_frames,
            "sol_frames": sol_frames,
        }
    return {"panels": panels}


# ---------------------------------------------------------------------------
# Bootstrap, Paired Tests, & Gate Evaluation
# ---------------------------------------------------------------------------

def _boot_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> list[float]:
    arr = np.asarray(vals, dtype=np.float64)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return [float(lo), float(hi)]


def _paired_sign_p(a: np.ndarray, b: np.ndarray, alternative: str) -> tuple[int, int, float]:
    diff = a - b
    pos = int(np.sum(diff > 1e-12))
    neg = int(np.sum(diff < -1e-12))
    tot = pos + neg
    if tot == 0:
        return pos, neg, 1.0
    p = float(binomtest(pos, tot, 0.5, alternative=alternative).pvalue)
    return pos, neg, p


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-058"
    res_dir.mkdir(parents=True, exist_ok=True)

    master_ss = np.random.SeedSequence([58058, 121])
    ss_ctrl, ss_eval, ss_boot, ss_movie = master_ss.spawn(4)

    # 1. Assemble all 100 graphs
    emergent = collect_archived_surfaces()
    assert len(emergent) == 47, f"Expected 47 self-grown surfaces, found {len(emergent)}"

    canonical_specs = [
        ("torus", (6, 0, 6)),
        ("torus", (6, 0, 8)),
        ("torus", (8, 0, 8)),
        ("axial", (6, 6, 0)),
        ("axial", (8, 6, 0)),
        ("diagonal", (8, 8, 0)),
    ]
    canonical: list[dict[str, object]] = []
    for kind, params in canonical_specs:
        A_c = build_canonical_surface(kind, params)
        dk = a01_surface.Deck(kind, params)
        canonical.append({
            "graph_id": f"canon__{dk.key}",
            "cohort": "canonical_grid",
            "source_exp": "canonical",
            "n": int(A_c.shape[0]),
            "deck_kind": kind,
            "deck_key": dk.key,
            "deck_params": params,
            "systole": int(dk.systole),
            "A": A_c,
        })

    ctrl_rng = np.random.default_rng(ss_ctrl)
    controls: list[dict[str, object]] = []
    ctrl_npz: dict[str, np.ndarray] = {}
    for idx, em in enumerate(emergent):
        n_c = int(em["n"])
        A_r = sample_bip_rrg4(n_c, ctrl_rng)
        gid = f"ctrl_{idx:02d}_N{n_c}__{em['graph_id']}"
        ctrl_npz[f"A_{gid}"] = A_r
        controls.append({
            "graph_id": gid,
            "cohort": "bip_rrg4_ctrl",
            "source_exp": str(em["source_exp"]),
            "n": n_c,
            "deck_kind": "non_surface",
            "deck_key": "bip_rrg4",
            "deck_params": (0, 0, 0),
            "systole": 0,
            "A": A_r,
        })

    all_graphs = emergent + canonical + controls
    assert len(all_graphs) == 100
    eval_seeds = ss_eval.spawn(len(all_graphs))

    # 2. Execute all 4 pillars across 100 graphs (capped at max_workers=4)
    rows: list[dict[str, object]] = []
    curves_npz: dict[str, np.ndarray] = {}
    rpg_pairs: dict[str, np.ndarray] = {}
    with ProcessPoolExecutor(max_workers=4) as ex:
        for res in ex.map(evaluate_one_graph, zip(all_graphs, eval_seeds)):
            row = res["row"]
            gid = str(row["graph_id"])
            rows.append(row)
            for ck, arr in res["curves"].items():
                curves_npz[f"{ck}__{gid}"] = arr
            if res["rpg_pair"] is not None:
                rpg_pairs[gid] = res["rpg_pair"]
                ctrl_npz[f"rpg_pair_{gid}"] = res["rpg_pair"]

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "runs.csv", index=False)
    np.savez_compressed(res_dir / "ctrl_graphs.npz", **ctrl_npz)
    np.savez_compressed(res_dir / "curves.npz", **curves_npz)

    # 3. Aggregates, paired sign tests, bootstrap CIs, & pre-registered H091a/b/c gates
    boot_rng = np.random.default_rng(ss_boot)
    em_df = df[df["cohort"] == "emergent_surface"].reset_index(drop=True)
    ca_df = df[df["cohort"] == "canonical_grid"].reset_index(drop=True)
    ct_df = df[df["cohort"] == "bip_rrg4_ctrl"].reset_index(drop=True)
    surf_all = pd.concat([em_df, ca_df], ignore_index=True)

    # Paired tests (47 emergent surfaces vs 47 paired bip_rrg4_ctrl in exact index order)
    pos_echo, neg_echo, p_echo = _paired_sign_p(em_df["ispg_echo_bits"].to_numpy(), ct_df["ispg_echo_bits"].to_numpy(), "greater")
    pos_d4, neg_d4, p_d4 = _paired_sign_p(ct_df["q2r_dmg_t4"].to_numpy(), em_df["q2r_dmg_t4"].to_numpy(), "greater")
    pos_t25, neg_t25, p_t25 = _paired_sign_p(em_df["q2r_t25"].to_numpy(), ct_df["q2r_t25"].to_numpy(), "greater")
    pos_coh, neg_coh, p_coh = _paired_sign_p(em_df["pair_coh_t12"].to_numpy(), ct_df["rpg_pair_coh_t12"].to_numpy(), "greater")
    pos_br, neg_br, p_br = _paired_sign_p(em_df["breather_4cycle_survival"].to_numpy(), ct_df["breather_4cycle_survival"].to_numpy(), "greater")

    # Pooled CIs for q2r_dmg_t4
    em_d4_ci = _boot_ci(em_df["q2r_dmg_t4"].to_numpy(), boot_rng)
    ct_d4_ci = _boot_ci(ct_df["q2r_dmg_t4"].to_numpy(), boot_rng)
    em_t25_ci = _boot_ci(em_df["q2r_t25"].to_numpy(), boot_rng)
    ct_t25_ci = _boot_ci(ct_df["q2r_t25"].to_numpy(), boot_rng)

    # Per-size breakdown
    by_size: dict[str, dict[str, float]] = {}
    for cohort_name, sub_all in (("emergent_surface", em_df), ("canonical_grid", ca_df), ("bip_rrg4_ctrl", ct_df)):
        for n_val in (36, 48, 64):
            sub = sub_all[sub_all["n"] == n_val]
            by_size[f"{cohort_name}_N{n_val}"] = {
                "count": int(len(sub)),
                "active_frac_mean": float(sub["active_frac"].mean()),
                "ispg_dS_fwd_mean": float(sub["ispg_dS_fwd"].mean()),
                "ispg_echo_bits_mean": float(sub["ispg_echo_bits"].mean()),
                "ispg_dS_echo_mean": float(sub["ispg_dS_echo"].mean()),
                "rpg_echo_bits_mean": float(sub["rpg_echo_bits"].mean()),
                "q2r_echo_hamming_mean": float(sub["q2r_echo_hamming"].mean()),
                "q2r_dmg_t4_mean": float(sub["q2r_dmg_t4"].mean()),
                "q2r_t25_mean": float(sub["q2r_t25"].mean()),
                "ispg_dmg_t6_mean": float(sub["ispg_dmg_t6"].mean()),
                "rpg_dmg_t6_mean": float(sub["rpg_dmg_t6"].mean()),
                "ispg_E3_mean": float(sub["ispg_E3"].mean()),
                "rpg_E3_mean": float(sub["rpg_E3"].mean()),
                "pair_coh_t4_mean": float(sub["pair_coh_t4"].mean()),
                "pair_coh_t12_mean": float(sub["pair_coh_t12"].mean()),
                "rpg_pair_coh_t4_mean": float(sub["rpg_pair_coh_t4"].mean()),
                "rpg_pair_coh_t12_mean": float(sub["rpg_pair_coh_t12"].mean()),
                "breather_survival_mean": float(sub["breather_4cycle_survival"].mean()),
            }

    # Orientable torus vs non-orientable Klein bottle (axial & diagonal) breakdown on self-grown surfaces
    by_topology: dict[str, dict[str, float]] = {}
    for tk in ("torus", "axial", "diagonal"):
        sub = em_df[em_df["deck_kind"] == tk]
        by_topology[tk] = {
            "count": int(len(sub)),
            "orientable_count": int(sub["orientable_intrinsic"].sum()),
            "F_bip_count": int(sub["F_bip"].sum()),
            "self_cross_min": int(sub["self_cross"].min()),
            "self_cross_max": int(sub["self_cross"].max()),
            "mobius_frac_mean": float(sub["mobius_frac"].mean()),
            "mobius_max_err": float(np.max(np.abs(sub["mobius_frac"] - sub["mobius_expected"]))),
            "ispg_dS_fwd_mean": float(sub["ispg_dS_fwd"].mean()),
            "ispg_echo_bits_mean": float(sub["ispg_echo_bits"].mean()),
            "ispg_dS_echo_mean": float(sub["ispg_dS_echo"].mean()),
            "q2r_echo_hamming_mean": float(sub["q2r_echo_hamming"].mean()),
            "q2r_dmg_t4_mean": float(sub["q2r_dmg_t4"].mean()),
            "q2r_t25_mean": float(sub["q2r_t25"].mean()),
            "pair_coh_t12_mean": float(sub["pair_coh_t12"].mean()),
            "breather_survival_mean": float(sub["breather_4cycle_survival"].mean()),
        }

    # Evaluate pre-registered gates H091a, H091b, H091c
    # H091a
    h091a_1 = bool(
        int(df["ispg_rev_err"].sum()) == 0
        and int(df["ispg_time_rev_err"].sum()) == 0
        and int(df["q2r_rev_err"].sum()) == 0
    )
    h091a_2 = bool(int(df["ispg_perm_err"].sum()) == 0 and int(df["q2r_perm_err"].sum()) == 0)
    h091a_3 = bool(
        int(em_df["ispg_mass_err"].sum()) == 0
        and int(em_df["ispg_curr_err"].sum()) == 0
        and int(df["q2r_energy_err"].sum()) == 0
    )
    h091a_4 = bool(
        all(
            by_size[f"emergent_surface_N{nv}"]["ispg_dS_fwd_mean"] >= 0.06
            and by_size[f"emergent_surface_N{nv}"]["ispg_echo_bits_mean"] >= 8.0
            and by_size[f"emergent_surface_N{nv}"]["ispg_dS_echo_mean"] >= 0.025
            for nv in (36, 48, 64)
        )
        and bool(np.allclose(em_df["ispg_free_echo_bits"].to_numpy(), 1.0))
    )
    h091a_5 = bool(pos_echo >= 45 and p_echo < 1e-6)
    h091a_6 = bool(
        int(em_df["q2r_echo_unpert_err"].sum()) == 0
        and all(by_size[f"emergent_surface_N{nv}"]["q2r_echo_hamming_mean"] >= 0.35 for nv in (36, 48, 64))
    )
    h091a_pass = bool(h091a_1 and h091a_2 and h091a_3 and h091a_4 and h091a_5 and h091a_6)

    # H091b
    h091b_1 = bool(
        int(df["q2r_lc_viol"].sum()) == 0
        and int(df["ispg_lc_viol"].sum()) == 0
        and int(df["rpg_lc_viol"].sum()) == 0
    )
    h091b_2 = bool(
        all(by_size[f"emergent_surface_N{nv}"]["q2r_dmg_t4_mean"] < by_size[f"bip_rrg4_ctrl_N{nv}"]["q2r_dmg_t4_mean"] for nv in (36, 48, 64))
        and p_d4 < 1e-4
        and em_d4_ci[1] < ct_d4_ci[0]
    )
    h091b_3 = bool(
        all(by_size[f"emergent_surface_N{nv}"]["q2r_t25_mean"] > by_size[f"bip_rrg4_ctrl_N{nv}"]["q2r_t25_mean"] for nv in (36, 48, 64))
        and p_t25 < 1e-4
    )
    h091b_4 = bool(
        by_size["emergent_surface_N36"]["q2r_dmg_t4_mean"]
        > by_size["emergent_surface_N48"]["q2r_dmg_t4_mean"]
        > by_size["emergent_surface_N64"]["q2r_dmg_t4_mean"]
    )
    h091b_5 = bool(bool(np.allclose(em_df["ispg_E3"].to_numpy(), 1.0)))
    h091b_pass = bool(h091b_1 and h091b_2 and h091b_3 and h091b_4 and h091b_5)

    # H091c
    h091c_1 = bool(
        bool(np.allclose(em_df["active_frac"].to_numpy(), 1.0))
        and bool(np.allclose(em_df["pair_coh_t12"].to_numpy(), 1.0))
        and int(em_df["pair_collisions"].sum()) == 0
    )
    h091c_2 = bool(
        float(ct_df["active_frac"].mean()) < 0.35
        and float(ct_df["ispg_E3"].mean()) < 0.55
        and float(ct_df["rpg_E3"].mean()) < 0.96
        and float(ct_df["rpg_pair_coh_t4"].mean()) < 0.35
        and float(ct_df["rpg_pair_coh_t12"].mean()) < 0.30
        and pos_coh == 47
        and p_coh < 1e-13
    )
    h091c_3 = bool(bool(np.allclose(em_df["breather_4cycle_survival"].to_numpy(), 1.0)) and p_br < 1e-6)
    tor_all = surf_all[surf_all["deck_kind"] == "torus"]
    ax_all = surf_all[surf_all["deck_kind"] == "axial"]
    dg_all = surf_all[surf_all["deck_kind"] == "diagonal"]
    h091c_4 = bool(
        len(tor_all) == 19
        and len(ax_all) == 10
        and len(dg_all) == 24
        and bool(np.all(tor_all["orientable_intrinsic"]))
        and bool(np.all(tor_all["F_bip"]))
        and int(tor_all["self_cross"].sum()) == 0
        and float(tor_all["mobius_frac"].max()) == 0.0
        and bool(np.all(~ax_all["orientable_intrinsic"]))
        and bool(np.all(ax_all["F_bip"]))
        and int(ax_all["self_cross"].sum()) == 0
        and float(np.max(np.abs(ax_all["mobius_frac"] - ax_all["mobius_expected"]))) < 1e-12
        and float(ax_all["mobius_frac"].min()) > 0.0
        and bool(np.all(~dg_all["orientable_intrinsic"]))
        and bool(np.all(~dg_all["F_bip"]))
        and int(dg_all["self_cross"].min()) >= 1
        and float(dg_all["mobius_frac"].max()) == 0.0
    )
    h091c_5 = bool(
        bool(np.allclose(ca_df["active_frac"].to_numpy(), 1.0))
        and bool(np.allclose(ca_df["ispg_E3"].to_numpy(), 1.0))
        and bool(np.allclose(ca_df["pair_coh_t12"].to_numpy(), 1.0))
        and bool(np.allclose(ca_df["breather_4cycle_survival"].to_numpy(), 1.0))
        and int(ca_df["ispg_rev_err"].sum()) == 0
        and int(ca_df["q2r_rev_err"].sum()) == 0
    )
    h091c_pass = bool(h091c_1 and h091c_2 and h091c_3 and h091c_4 and h091c_5)

    # 4. Build real-data 4-panel N=64 movie trace (Torus, Axial Klein, Diagonal Klein, Paired Ctrl)
    n64_tor = next(m for m in emergent if m["n"] == 64 and m["deck_kind"] == "torus")
    n64_ax = next(m for m in emergent if m["n"] == 64 and m["deck_kind"] == "axial")
    n64_dg = next(m for m in emergent if m["n"] == 64 and m["deck_kind"] == "diagonal")
    n64_ct = next(m for m in controls if m["n"] == 64)
    movie_data = build_movie_trace(
        [
            ("torus_N64", f"Self-Grown Torus ({n64_tor['deck_key']})", n64_tor["A"], None, True),
            ("axial_N64", f"Self-Grown Axial Klein ({n64_ax['deck_key']})", n64_ax["A"], None, True),
            ("diag_N64", f"Self-Grown Diagonal Klein ({n64_dg['deck_key']})", n64_dg["A"], None, True),
            ("ctrl_N64", "Paired Shuffled Bip-RRG4 (N=64, 100%-Active)", n64_ct["A"], rpg_pairs[str(n64_ct["graph_id"])], False),
        ],
        ss_movie,
    )
    movie_data["source_graph_ids"] = {
        "torus_N64": str(n64_tor["graph_id"]),
        "axial_N64": str(n64_ax["graph_id"]),
        "diag_N64": str(n64_dg["graph_id"]),
        "ctrl_N64": str(n64_ct["graph_id"]),
    }
    (res_dir / "wave_movie_data.json").write_text(json.dumps(movie_data, separators=(",", ":")), encoding="utf-8")

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-058",
        "seed_sequence": [58058, 121],
        "runtime_sec": round(elapsed, 2),
        "corpus": {
            "total_graphs": 100,
            "emergent_surface": 47,
            "canonical_grid": 6,
            "bip_rrg4_ctrl": 47,
            "emergent_by_topology": {
                "torus": int(len(em_df[em_df["deck_kind"] == "torus"])),
                "axial": int(len(em_df[em_df["deck_kind"] == "axial"])),
                "diagonal": int(len(em_df[em_df["deck_kind"] == "diagonal"])),
            },
        },
        "by_size": by_size,
        "by_topology": by_topology,
        "pooled_bootstrap_ci95": {
            "emergent_q2r_dmg_t4": em_d4_ci,
            "ctrl_q2r_dmg_t4": ct_d4_ci,
            "emergent_q2r_t25": em_t25_ci,
            "ctrl_q2r_t25": ct_t25_ci,
        },
        "paired_tests": {
            "ispg_echo_bits_gt_ctrl": {"pos": pos_echo, "neg": neg_echo, "p": p_echo},
            "q2r_dmg_t4_lt_ctrl": {"pos": pos_d4, "neg": neg_d4, "p": p_d4},
            "q2r_t25_gt_ctrl": {"pos": pos_t25, "neg": neg_t25, "p": p_t25},
            "pair_coh_t12_gt_rpg": {"pos": pos_coh, "neg": neg_coh, "p": p_coh},
            "breather_surv_gt_ctrl": {"pos": pos_br, "neg": neg_br, "p": p_br},
        },
        "gates": {
            "H091a_reversibility_equivariance_echo": {
                "passed": h091a_pass,
                "subchecks": {
                    "s1_exact_reversibility_and_time_rev": h091a_1,
                    "s2_exact_permutation_equivariance": h091a_2,
                    "s3_exact_conservation_laws": h091a_3,
                    "s4_ispg_disk_entropy_and_echo_amp": h091a_4,
                    "s5_ispg_echo_activation_vs_ctrl": h091a_5,
                    "s6_q2r_echo_amplification": h091a_6,
                },
            },
            "H091b_lieb_robinson_locality": {
                "passed": h091b_pass,
                "subchecks": {
                    "s1_zero_lightcone_violations": h091b_1,
                    "s2_q2r_early_flood_suppression": h091b_2,
                    "s3_q2r_t25_delay": h091b_3,
                    "s4_2d_finite_size_scaling": h091b_4,
                    "s5_unit_speed_ballistic_front": h091b_5,
                },
            },
            "H091c_particles_and_topology": {
                "passed": h091c_pass,
                "subchecks": {
                    "s1_dispersionless_2p_solitons": h091c_1,
                    "s2_random_web_packet_collapse": h091c_2,
                    "s3_q2r_square_breathers": h091c_3,
                    "s4_exact_3way_holonomy_trichotomy": h091c_4,
                    "s5_canonical_benchmark_fidelity": h091c_5,
                },
            },
        },
    }
    (res_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(
        f"EXP-058 completed 100/100 graphs in {elapsed:.1f}s | "
        f"H091a={h091a_pass} | H091b={h091b_pass} | H091c={h091c_pass}"
    )


if __name__ == "__main__":
    main()
