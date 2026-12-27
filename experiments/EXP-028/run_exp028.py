"""EXP-028: Stress-Testing the December 2026 Coherence-Curvature Model (arXiv:2511.13423v3)
and Testing Exact Ollivier-Ricci Flatness Without Hard Degree, Bipartition, or Square Rules.

Implements an exact, integer-scaled, bit-for-bit vertex-permutation-invariant 1-Wasserstein
min-cost-flow Ollivier-Ricci curvature solver (alpha_ORC = 0.5) in Numba and compares four
pre-registered arms at N = 32 and N = 48 (8 fresh seeds/cell = 64 runs):
  1. ccm_lamas_no_hastings : Faithful exact-LP reproduction of Lamas (2026) protocol
  2. ccm_lamas_exact_mh    : Same CCM Hamiltonian with exact Hastings ratio restored
  3. ccm_lamas_zero_curv   : Same no-Hastings protocol with gamma = 0 (zero curvature)
  4. ricci_flat_exact_mh   : Exact detailed-balance Ollivier-Ricci flatness + soft degree-4

Pre-registered in experiments/EXP-028/SPECIFICATION.md (commit 97ac77d).
Fresh disjoint seed stream: np.random.SeedSequence([28028, 53]).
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

OUT_DIR = ROOT / "results" / "EXP-028"

N_LIST = (32, 48)
N_SEEDS = 8
CCM_STEPS = 2500
CCM_T0 = 1.0
CCM_K0 = 250.0
CCM_ALPHA = 1.0
CCM_BETA = 0.0091
CCM_GAMMA = 0.15

FLAT_STAGES = 10
FLAT_STEPS_PER_STAGE = 400
FLAT_T_START = 2.0
FLAT_T_END = 0.05
FLAT_GAMMA = 12.0
FLAT_LAM = 4.0
BOOT_REPS = 2000

ARM_NAMES = (
    "ccm_lamas_no_hastings",
    "ccm_lamas_exact_mh",
    "ccm_lamas_zero_curv",
    "ricci_flat_exact_mh",
)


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
    """Exact Tarjan iterative/recursive-free bridge finder returning all non-bridge edges (u < v)."""
    n = A.shape[0]
    max_e = n * (n - 1) // 2
    nb_u = np.empty(max_e, dtype=np.int32)
    nb_v = np.empty(max_e, dtype=np.int32)

    # Iterative Tarjan bridge DFS
    disc = np.full(n, -1, dtype=np.int32)
    low = np.zeros(n, dtype=np.int32)
    parent = np.full(n, -1, dtype=np.int32)
    is_bridge = np.zeros((n, n), dtype=np.int8)

    # Explicit DFS stack: (node, next_neighbor_idx)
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
            # Find next neighbor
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
    """Exact 1-Wasserstein Ollivier-Ricci curvature kappa(u, v) for unweighted edge (u, v)
    with lazy idleness alpha_ORC = 0.5 via exact integer-scaled min-cost max-flow.

    Bit-for-bit vertex-permutation invariant (zero floating-point rounding drift in solver).
    """
    n = A.shape[0]
    du = int(deg[u])
    dv = int(deg[v])
    scale = 2 * du * dv

    # Build net integer mass = scale * (mu_u - mu_v) on N[u] union N[v]
    # Collect supply (L) and demand (R) nodes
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

    # Fast exact O(1) path for 1x1 transport (e.g., K_N or identical-neighborhood edges!)
    if nl == 1 and nr == 1:
        x = L_nodes[0]
        y = R_nodes[0]
        if A[x, y] != 0:
            c = 1
        elif A2[x, y] > 0:
            c = 2
        else:
            c = 3
        return 1.0 - float(L_sup[0] * c) / float(scale)

    # Build residual min-cost flow graph:
    # 0 = SRC, 1..nl = L, nl+1..nl+nr = R, nl+nr+1 = SNK
    V = nl + nr + 2
    SRC = 0
    SNK = V - 1
    cap = np.zeros((V, V), dtype=np.int64)
    cost = np.zeros((V, V), dtype=np.int32)

    for a in range(nl):
        ia = 1 + a
        cap[SRC, ia] = L_sup[a]
        cost[SRC, ia] = 0
        cost[ia, SRC] = 0
        xa = L_nodes[a]
        for b in range(nr):
            ib = 1 + nl + b
            yb = R_nodes[b]
            if A[xa, yb] != 0:
                c = 1
            elif A2[xa, yb] > 0:
                c = 2
            else:
                c = 3
            mcap = L_sup[a] if L_sup[a] < R_dem[b] else R_dem[b]
            cap[ia, ib] = mcap
            cost[ia, ib] = c
            cost[ib, ia] = -c

    for b in range(nr):
        ib = 1 + nl + b
        cap[ib, SNK] = R_dem[b]
        cost[ib, SNK] = 0
        cost[SNK, ib] = 0

    # Successive shortest augmenting paths via SPFA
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

        # Find bottleneck integer flow
        flow = np.int64(1000000000000000)
        cur = SNK
        while cur != SRC:
            p = prev[cur]
            if cap[p, cur] < flow:
                flow = cap[p, cur]
            cur = p

        # Augment
        cur = SNK
        while cur != SRC:
            p = prev[cur]
            cap[p, cur] -= flow
            cap[cur, p] += flow
            cur = p

        total_cost += flow * np.int64(dist[SNK])

    return 1.0 - float(total_cost) / float(scale)


@njit(cache=False)
def _all_edge_orc_numba(A: np.ndarray) -> tuple[float, float, float, int]:
    """Compute exact (sum_v R_O(v), sum_e kappa_e, sum_e kappa_e^2, n_edges) in Numba."""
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

    v_sum = np.zeros(n, dtype=np.float64)
    sum_k = 0.0
    sum_k2 = 0.0
    m = 0
    for i in range(n):
        for j in range(i + 1, n):
            if A_i[i, j] != 0:
                k = _exact_orc_edge_int_mcf(A_i, A2, deg, i, j)
                v_sum[i] += k
                v_sum[j] += k
                sum_k += k
                sum_k2 += k * k
                m += 1

    sum_ro = 0.0
    for i in range(n):
        if deg[i] > 0:
            sum_ro += v_sum[i] / float(deg[i])
    return sum_ro, sum_k, sum_k2, m


def fiedler_value(A: np.ndarray) -> float:
    deg = A.sum(axis=1).astype(np.float64)
    L = np.diag(deg) - A.astype(np.float64)
    evals = np.linalg.eigvalsh(L)
    return float(evals[1])


def eval_ccm_energy(A: np.ndarray, alpha: float, beta: float, gamma: float) -> tuple[float, float, float, float, int]:
    lam2 = fiedler_value(A)
    if gamma != 0.0:
        sum_ro, sum_k, sum_k2, m = _all_edge_orc_numba(A)
    else:
        m = int(A.sum()) // 2
        sum_ro = 0.0
        sum_k = 0.0
        sum_k2 = 0.0
    H = -alpha * lam2 + beta * float(m) + gamma * sum_ro
    return H, lam2, sum_ro, sum_k2, m


def eval_flat_energy(A: np.ndarray, gamma_flat: float, lam_deg: float) -> tuple[float, float, float, int]:
    sum_ro, sum_k, sum_k2, m = _all_edge_orc_numba(A)
    deg = A.sum(axis=1).astype(np.float64)
    e_deg = lam_deg * float(np.sum((deg - 4.0) ** 2))
    return gamma_flat * sum_k2 + e_deg, sum_ro, sum_k2, m


def random_prufer_tree(n: int, rng: np.random.Generator) -> np.ndarray:
    """Uniformly random labeled tree on n vertices via Prufer sequence (as in arXiv:2511.13423v3)."""
    seq = rng.integers(0, n, size=n - 2).tolist()
    G = nx.from_prufer_sequence(seq)
    A = nx.to_numpy_array(G, nodelist=range(n), dtype=np.int8)
    return A


def exact_connected_add_del_step(
    A: np.ndarray,
    H_cur: float,
    T: float,
    energy_fn,
    rng: np.random.Generator,
    use_hastings: bool,
) -> tuple[float, bool]:
    """Perform one connected single-edge add/delete step (with or without exact Hastings ratio)."""
    n = A.shape[0]
    m_max = n * (n - 1) // 2
    m = int(A.sum()) // 2
    a_cur = m_max - m

    # Exact non-bridge edges
    nb_u, nb_v, b_cur = _list_non_bridges_numba(A)

    if b_cur == 0:
        p_add_cur = 1.0
        do_add = True
    elif a_cur == 0:
        p_add_cur = 0.0
        do_add = False
    else:
        p_add_cur = 0.5
        do_add = bool(rng.random() < 0.5)
    p_del_cur = 1.0 - p_add_cur

    if do_add:
        # Uniform non-edge
        iu, iv = np.triu_indices(n, k=1)
        non_mask = A[iu, iv] == 0
        cand_u = iu[non_mask]
        cand_v = iv[non_mask]
        pick = int(rng.integers(0, len(cand_u)))
        u, v = int(cand_u[pick]), int(cand_v[pick])
        A[u, v] = A[v, u] = 1

        H_new = energy_fn(A)
        dH = H_new - H_cur
        log_hast = 0.0
        if use_hastings:
            _, _, b_new = _list_non_bridges_numba(A)
            a_new = a_cur - 1
            p_del_new = 1.0 if a_new == 0 else 0.5
            # q(G'->G) / q(G->G') = (p_del_new / b_new) / (p_add_cur / a_cur)
            log_hast = math.log((p_del_new * float(a_cur)) / (p_add_cur * float(b_new)))

        log_acc = log_hast - dH / T
        if log_acc >= 0.0 or rng.random() < math.exp(log_acc):
            return H_new, True
        else:
            A[u, v] = A[v, u] = 0
            return H_cur, False
    else:
        # Uniform non-bridge edge deletion
        pick = int(rng.integers(0, b_cur))
        u, v = int(nb_u[pick]), int(nb_v[pick])
        A[u, v] = A[v, u] = 0

        H_new = energy_fn(A)
        dH = H_new - H_cur
        log_hast = 0.0
        if use_hastings:
            _, _, b_new = _list_non_bridges_numba(A)
            a_new = a_cur + 1
            p_add_new = 1.0 if b_new == 0 else 0.5
            # q(G'->G) / q(G->G') = (p_add_new / a_new) / (p_del_cur / b_cur)
            log_hast = math.log((p_add_new * float(b_cur)) / (p_del_cur * float(a_new)))

        log_acc = log_hast - dH / T
        if log_acc >= 0.0 or rng.random() < math.exp(log_acc):
            return H_new, True
        else:
            A[u, v] = A[v, u] = 1
            return H_cur, False


def exact_connected_switch_step(
    A: np.ndarray,
    H_cur: float,
    T: float,
    energy_fn,
    rng: np.random.Generator,
) -> tuple[float, bool]:
    """Symmetric connected 2-edge switch (u,v),(x,y) -> (u,x),(v,y) preserving connectivity."""
    n = A.shape[0]
    iu, iv = np.triu_indices(n, k=1)
    emask = A[iu, iv] != 0
    eu = iu[emask]
    ev = iv[emask]
    m = len(eu)
    if m < 2:
        return H_cur, False

    i1 = int(rng.integers(0, m))
    i2 = int(rng.integers(0, m - 1))
    if i2 >= i1:
        i2 += 1
    u, v = int(eu[i1]), int(ev[i1])
    x, y = int(eu[i2]), int(ev[i2])
    if rng.random() < 0.5:
        x, y = y, x
    if u == x or u == y or v == x or v == y:
        return H_cur, False
    if A[u, x] != 0 or A[v, y] != 0:
        return H_cur, False

    A[u, v] = A[v, u] = 0
    A[x, y] = A[y, x] = 0
    A[u, x] = A[x, u] = 1
    A[v, y] = A[y, v] = 1

    if not _is_connected_numba(A):
        A[u, x] = A[x, u] = 0
        A[v, y] = A[y, v] = 0
        A[u, v] = A[v, u] = 1
        A[x, y] = A[y, x] = 1
        return H_cur, False

    H_new = energy_fn(A)
    dH = H_new - H_cur
    if dH <= 0.0 or rng.random() < math.exp(-dH / T):
        return H_new, True
    else:
        A[u, x] = A[x, u] = 0
        A[v, y] = A[y, v] = 0
        A[u, v] = A[v, u] = 1
        A[x, y] = A[y, x] = 1
        return H_cur, False


def count_triangles_and_squares(A: np.ndarray) -> tuple[int, int]:
    A_i = A.astype(np.int64)
    A2 = A_i @ A_i
    n_tri = int(np.sum(A_i * A2)) // 6
    cn = A2.copy()
    np.fill_diagonal(cn, 0)
    n_sq = int(np.sum(cn * (cn - 1) // 2)) // 4
    return n_tri, n_sq


def exact_spectral_dimension(A: np.ndarray, t_min: int = 2, t_max: int = 16) -> float:
    """Exact matrix-power lazy-walk spectral dimension on t in [t_min, t_max].

    Uses P = 0.5 * (I + D^{-1} A) so all eigenvalues are in [0, 1] (zero bipartite
    even/odd oscillation, zero Monte Carlo walk variance).
    """
    n = A.shape[0]
    deg = A.sum(axis=1).astype(np.float64)
    # Symmetric similarity transform: D^{1/2} P D^{-1/2} = 0.5 * (I + D^{-1/2} A D^{-1/2})
    inv_sqrt = 1.0 / np.sqrt(deg)
    M = 0.5 * (np.eye(n) + (inv_sqrt[:, None] * A.astype(np.float64)) * inv_sqrt[None, :])
    evals = np.clip(np.linalg.eigvalsh(M), 0.0, 1.0)
    ts = np.arange(t_min, t_max + 1, dtype=np.float64)
    # P_ret(t) = (1/N) * sum_i lambda_i^t
    p_ret = np.array([float(np.mean(evals ** t)) for t in ts], dtype=np.float64)
    slope = float(np.polyfit(np.log(ts), np.log(p_ret), 1)[0])
    return -2.0 * slope


def exact_hausdorff_dimension(G: nx.Graph) -> tuple[float, float, int]:
    """All-vertex exact average geodesic ball-volume Hausdorff dimension, mean_dist, and diam."""
    n = G.number_of_nodes()
    dist_mat = np.zeros((n, n), dtype=np.int32)
    for u, lengths in nx.all_pairs_shortest_path_length(G):
        for v, d in lengths.items():
            dist_mat[u, v] = d
    diam = int(dist_mat.max())
    mean_dist = float(dist_mat.sum()) / float(n * (n - 1))
    r_max = max(2, diam // 2)
    r_max = min(r_max, diam)
    rs = np.arange(1, r_max + 1, dtype=np.float64)
    vols = np.array([float(np.mean(np.sum(dist_mat <= r, axis=1))) for r in rs], dtype=np.float64)
    if len(rs) >= 2:
        d_h = float(np.polyfit(np.log(rs), np.log(vols), 1)[0])
    else:
        d_h = float("nan")
    return d_h, mean_dist, diam


def rewire_connected_degree_preserving(
    G: nx.Graph, rng: np.random.Generator, n_rewires: int = 5
) -> float:
    n = G.number_of_nodes()
    m = G.number_of_edges()
    if n <= 3 or m <= n - 1 or m >= n * (n - 1) // 2 - 1:
        return float(nx.average_shortest_path_length(G))
    base = nx.convert_node_labels_to_integers(G)
    vals: list[float] = []
    for _ in range(n_rewires):
        H = base.copy()
        edges = list(H.edges())
        n_tries = min(12 * m, 2500)
        for _t in range(n_tries):
            i1 = int(rng.integers(0, m))
            i2 = int(rng.integers(0, m - 1))
            if i2 >= i1:
                i2 += 1
            u, v = edges[i1]
            x, y = edges[i2]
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
                edges[i1] = (u, x)
                edges[i2] = (v, y)
            else:
                H.remove_edge(u, x)
                H.remove_edge(v, y)
                H.add_edge(u, v)
                H.add_edge(x, y)
        vals.append(float(nx.average_shortest_path_length(H)))
    return float(np.mean(vals))


def _run_single_job(
    job: tuple[int, str, int, np.random.SeedSequence]
) -> tuple[dict, str, np.ndarray, tuple[str, dict] | None]:
    full_speed()
    n, arm_name, seed_idx, child_ss = job
    rng = np.random.default_rng(child_ss)
    A = random_prufer_tree(n, rng)

    record_movie = (
        n == 32
        and seed_idx == 0
        and arm_name in ("ccm_lamas_no_hastings", "ccm_lamas_exact_mh", "ricci_flat_exact_mh")
    )
    frames: list[dict] = []
    prev_pos: np.ndarray | None = None

    def _snap(stage_label: str, step_num: int, T_val: float) -> None:
        nonlocal prev_pos
        G_s = nx.from_numpy_array(A)
        pos = positions(G_s, before=prev_pos, rounds=180)
        prev_pos = pos
        iu, iv = np.triu_indices(n, k=1)
        mask = A[iu, iv] != 0
        edges_list = [[int(u), int(v)] for u, v in zip(iu[mask], iv[mask])]
        _, sum_k, sum_k2, m_s = _all_edge_orc_numba(A)
        d_s_val = exact_spectral_dimension(A)
        _, md_s, _ = exact_hausdorff_dimension(G_s)
        frames.append(
            {
                "stage": stage_label,
                "step": int(step_num),
                "T": round(float(T_val), 3),
                "positions": packed(pos),
                "edges": edges_list,
                "mean_deg": round(2.0 * m_s / float(n), 2),
                "mean_kappa": round(sum_k / float(m_s), 3) if m_s > 0 else 0.0,
                "rms_kappa": round(math.sqrt(sum_k2 / float(m_s)), 3) if m_s > 0 else 0.0,
                "mean_dist": round(md_s, 2),
                "d_s": round(d_s_val, 2),
            }
        )

    if record_movie:
        _snap("init", 0, CCM_T0 if arm_name.startswith("ccm") else FLAT_T_START)

    acc_count = 0
    total_steps = 0

    if arm_name in ("ccm_lamas_no_hastings", "ccm_lamas_exact_mh", "ccm_lamas_zero_curv"):
        gamma_use = 0.0 if arm_name == "ccm_lamas_zero_curv" else CCM_GAMMA
        use_hast = arm_name == "ccm_lamas_exact_mh"

        def _efn(A_arr: np.ndarray) -> float:
            return eval_ccm_energy(A_arr, CCM_ALPHA, CCM_BETA, gamma_use)[0]

        H_cur = _efn(A)
        snap_steps = {100, 300, 600, 1000, 1400, 1800, 2200, CCM_STEPS}
        for k in range(1, CCM_STEPS + 1):
            T = CCM_T0 / (1.0 + float(k) / CCM_K0)
            H_cur, acc = exact_connected_add_del_step(A, H_cur, T, _efn, rng, use_hast)
            if acc:
                acc_count += 1
            total_steps += 1
            if record_movie and k in snap_steps:
                _snap(f"k={k}", k, T)
    else:
        # ricci_flat_exact_mh
        def _efn_flat(A_arr: np.ndarray) -> float:
            return eval_flat_energy(A_arr, FLAT_GAMMA, FLAT_LAM)[0]

        H_cur = _efn_flat(A)
        temps = np.geomspace(FLAT_T_START, FLAT_T_END, FLAT_STAGES)
        snap_stages = {0, 1, 3, 4, 6, 7, 8, 9}
        for st_idx, T in enumerate(temps):
            for _ in range(FLAT_STEPS_PER_STAGE):
                if rng.random() < 0.5:
                    H_cur, acc = exact_connected_add_del_step(A, H_cur, float(T), _efn_flat, rng, True)
                else:
                    H_cur, acc = exact_connected_switch_step(A, H_cur, float(T), _efn_flat, rng)
                if acc:
                    acc_count += 1
                total_steps += 1
            if record_movie and st_idx in snap_stages:
                _snap(f"s{st_idx+1}", total_steps, float(T))

    assert _is_connected_numba(A), "Connectivity violated!"

    # Measure all observables using exact LP ORC
    H_ccm, lam2, sum_ro, sum_k2, m = eval_ccm_energy(A, CCM_ALPHA, CCM_BETA, CCM_GAMMA)
    _, sum_k, _, _ = _all_edge_orc_numba(A)
    H_flat, _, _, _ = eval_flat_energy(A, FLAT_GAMMA, FLAT_LAM)

    deg = A.sum(axis=1)
    mean_deg = float(np.mean(deg))
    frac_deg4 = float(np.mean(deg == 4))
    edge_density = 2.0 * float(m) / float(n * (n - 1))
    mean_kappa = sum_k / float(m) if m > 0 else 0.0
    rms_kappa = math.sqrt(sum_k2 / float(m)) if m > 0 else 0.0

    n_tri, n_sq = count_triangles_and_squares(A)
    G = nx.from_numpy_array(A)
    is_bip = bool(nx.is_bipartite(G))
    d_s = exact_spectral_dimension(A)
    d_h, mean_dist, diam = exact_hausdorff_dimension(G)
    rew_dist = rewire_connected_degree_preserving(G, rng, n_rewires=5)
    dist_ratio = mean_dist / rew_dist if rew_dist > 0.0 else 1.0

    row = {
        "arm": arm_name,
        "n": int(n),
        "seed": int(seed_idx),
        "n_edges": int(m),
        "mean_deg": mean_deg,
        "frac_deg4": frac_deg4,
        "edge_density": edge_density,
        "lambda_2": lam2,
        "H_ccm": H_ccm,
        "H_flat": H_flat,
        "sum_R_O": sum_ro,
        "mean_kappa": mean_kappa,
        "rms_kappa": rms_kappa,
        "triangles": int(n_tri),
        "triangles_per_n": n_tri / float(n),
        "squares": int(n_sq),
        "squares_per_n": n_sq / float(n),
        "odd_cycle_free": is_bip,
        "mean_dist": mean_dist,
        "diam": diam,
        "rewired_mean_dist": rew_dist,
        "dist_ratio_vs_rewired": dist_ratio,
        "d_s": d_s,
        "d_h": d_h,
        "acc_rate": acc_count / float(total_steps),
    }
    key = f"{arm_name}_N{n}_s{seed_idx}"
    movie_payload = (arm_name, {"frames": frames}) if record_movie else None
    return row, key, A.astype(np.uint8), movie_payload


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

    master_ss = np.random.SeedSequence([28028, 53])
    total_runs = len(N_LIST) * len(ARM_NAMES) * N_SEEDS
    child_streams = master_ss.spawn(total_runs + 2)
    boot_rng = np.random.default_rng(child_streams[-1])

    jobs = []
    s_idx = 0
    for n in N_LIST:
        for arm_name in ARM_NAMES:
            for seed_idx in range(N_SEEDS):
                jobs.append((n, arm_name, seed_idx, child_streams[s_idx]))
                s_idx += 1

    n_workers = min(8, os.cpu_count() or 4)
    print(f"Running {len(jobs)} EXP-028 jobs across {n_workers} worker processes...", flush=True)

    rows: list[dict] = []
    saved_arrays: dict[str, np.ndarray] = {}
    movie_data: dict[str, dict] = {
        "meta": {
            "experiment": "EXP-028",
            "n": 32,
            "seed": 0,
            "note": "3D vertex coordinates computed solely from graph shortest-path distances via stress majorization (for drawing only; zero coordinates enter any Hamiltonian).",
        },
        "arms": {},
    }

    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        for done_idx, (row, key, A_u8, movie_payload) in enumerate(pool.map(_run_single_job, jobs), start=1):
            rows.append(row)
            saved_arrays[f"A_{key}"] = A_u8
            if movie_payload is not None:
                movie_data["arms"][movie_payload[0]] = movie_payload[1]
            if done_idx % 16 == 0 or done_idx == len(jobs):
                print(f"  Completed {done_idx}/{len(jobs)} jobs ({time.perf_counter() - t0:.1f}s)", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "runs.csv", index=False)
    np.savez_compressed(OUT_DIR / "final_graphs.npz", **saved_arrays)
    with open(OUT_DIR / "ccm_movie_data.json", "w", encoding="utf-8") as f:
        json.dump(movie_data, f, separators=(",", ":"))

    agg: dict[str, dict[str, dict]] = {}
    ci_cols = [
        "mean_deg",
        "frac_deg4",
        "edge_density",
        "lambda_2",
        "H_ccm",
        "H_flat",
        "mean_kappa",
        "rms_kappa",
        "triangles_per_n",
        "squares_per_n",
        "mean_dist",
        "diam",
        "dist_ratio_vs_rewired",
        "d_s",
        "d_h",
        "acc_rate",
    ]
    for arm_name in ARM_NAMES:
        agg[arm_name] = {}
        for n in N_LIST:
            sub = df[(df["arm"] == arm_name) & (df["n"] == n)]
            cell: dict[str, object] = {
                "n_runs": int(len(sub)),
                "bipartite_count": int(sub["odd_cycle_free"].sum()),
            }
            for col in ci_cols:
                m, lo, hi = bootstrap_ci(sub[col].to_numpy(), boot_rng)
                cell[col] = {
                    "mean": None if math.isnan(m) else m,
                    "ci_lo": None if math.isnan(lo) else lo,
                    "ci_hi": None if math.isnan(hi) else hi,
                }
            agg[arm_name][str(n)] = cell

    # Evaluate pre-registered gates verbatim from SPECIFICATION.md
    gates: dict[str, dict] = {}

    # H074a_g1_hastings_dense_collapse
    g1_ok = True
    g1_det = {}
    deg_floors = {"32": 12.0, "48": 18.0}
    for n_str in ("32", "48"):
        ex = agg["ccm_lamas_exact_mh"][n_str]
        nh = agg["ccm_lamas_no_hastings"][n_str]
        c_deg = (
            ex["mean_deg"]["mean"] >= deg_floors[n_str]
            and nh["mean_deg"]["mean"] <= 7.0
            and ex["mean_deg"]["ci_lo"] > nh["mean_deg"]["ci_hi"]
        )
        c_en = ex["H_ccm"]["ci_hi"] < nh["H_ccm"]["ci_lo"]
        ok_n = bool(c_deg and c_en)
        g1_ok = g1_ok and ok_n
        g1_det[f"N{n_str}"] = {
            "pass": ok_n,
            "deg_ok": bool(c_deg),
            "en_ok": bool(c_en),
            "exact_deg": ex["mean_deg"]["mean"],
            "nohast_deg": nh["mean_deg"]["mean"],
            "exact_H_ccm": ex["H_ccm"]["mean"],
            "nohast_H_ccm": nh["H_ccm"]["mean"],
        }
    gates["H074a_g1_hastings_dense_collapse"] = {"pass": g1_ok, "details": g1_det}

    # H074b_g2_lamas_no_spatial_extension
    g2_ok = True
    g2_det = {}
    for n_str in ("32", "48"):
        nh = agg["ccm_lamas_no_hastings"][n_str]
        zc = agg["ccm_lamas_zero_curv"][n_str]
        rel_dist = abs(nh["mean_dist"]["mean"] - zc["mean_dist"]["mean"]) / zc["mean_dist"]["mean"]
        c_ratio = nh["dist_ratio_vs_rewired"]["mean"] <= 1.05
        c_curv = nh["mean_kappa"]["mean"] <= -0.05
        c_ablat = rel_dist <= 0.10
        ok_n = bool(c_ratio and c_curv and c_ablat)
        g2_ok = g2_ok and ok_n
        g2_det[f"N{n_str}"] = {
            "pass": ok_n,
            "ratio_ok": bool(c_ratio),
            "curv_ok": bool(c_curv),
            "ablat_ok": bool(c_ablat),
            "dist_ratio": nh["dist_ratio_vs_rewired"]["mean"],
            "mean_kappa": nh["mean_kappa"]["mean"],
            "rel_dist_vs_zero_curv": rel_dist,
        }
    gates["H074b_g2_lamas_no_spatial_extension"] = {"pass": g2_ok, "details": g2_det}

    # H074c_g3_ricci_flat_convergence
    g3_ok = True
    g3_det = {}
    for n_str in ("32", "48"):
        fl = agg["ricci_flat_exact_mh"][n_str]
        nh = agg["ccm_lamas_no_hastings"][n_str]
        c_rms = fl["rms_kappa"]["mean"] <= 0.12 and fl["rms_kappa"]["ci_hi"] < nh["rms_kappa"]["ci_lo"]
        c_deg = 3.60 <= fl["mean_deg"]["mean"] <= 4.40
        ok_n = bool(c_rms and c_deg)
        g3_ok = g3_ok and ok_n
        g3_det[f"N{n_str}"] = {
            "pass": ok_n,
            "rms_ok": bool(c_rms),
            "deg_ok": bool(c_deg),
            "flat_rms_kappa": fl["rms_kappa"]["mean"],
            "nohast_rms_kappa": nh["rms_kappa"]["mean"],
            "flat_mean_deg": fl["mean_deg"]["mean"],
        }
    gates["H074c_g3_ricci_flat_convergence"] = {"pass": g3_ok, "details": g3_det}

    # H074c_g4_emergent_spatial_extension
    g4_ok = True
    g4_det = {}
    for n_str in ("32", "48"):
        fl = agg["ricci_flat_exact_mh"][n_str]
        nh = agg["ccm_lamas_no_hastings"][n_str]
        c_ratio = fl["dist_ratio_vs_rewired"]["mean"] >= 1.15 and fl["dist_ratio_vs_rewired"]["ci_lo"] > 1.10
        c_abs = fl["mean_dist"]["ci_lo"] > nh["mean_dist"]["ci_hi"]
        c_ds = True if n_str == "32" else (fl["d_s"]["mean"] >= 1.50)
        ok_n = bool(c_ratio and c_abs and c_ds)
        g4_ok = g4_ok and ok_n
        g4_det[f"N{n_str}"] = {
            "pass": ok_n,
            "ratio_ok": bool(c_ratio),
            "abs_ok": bool(c_abs),
            "ds_ok": bool(c_ds),
            "dist_ratio": fl["dist_ratio_vs_rewired"]["mean"],
            "dist_ratio_ci_lo": fl["dist_ratio_vs_rewired"]["ci_lo"],
            "flat_mean_dist": fl["mean_dist"]["mean"],
            "nohast_mean_dist": nh["mean_dist"]["mean"],
            "flat_d_s": fl["d_s"]["mean"],
            "flat_d_h": fl["d_h"]["mean"],
        }
    gates["H074c_g4_emergent_spatial_extension"] = {"pass": g4_ok, "details": g4_det}

    hypotheses = {
        "H074a": "OBSERVED" if g1_ok else "REFUTED",
        "H074b": "OBSERVED" if g2_ok else "REFUTED",
        "H074c": "OBSERVED" if (g3_ok and g4_ok) else "REFUTED",
    }

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-028",
        "seed_stream": [28028, 53],
        "runtime_seconds": round(elapsed, 2),
        "config": {
            "n_list": list(N_LIST),
            "n_seeds": N_SEEDS,
            "ccm_steps": CCM_STEPS,
            "ccm_alpha": CCM_ALPHA,
            "ccm_beta": CCM_BETA,
            "ccm_gamma": CCM_GAMMA,
            "flat_stages": FLAT_STAGES,
            "flat_steps_per_stage": FLAT_STEPS_PER_STAGE,
            "flat_gamma": FLAT_GAMMA,
            "flat_lam": FLAT_LAM,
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

    print(f"EXP-028 complete in {elapsed:.2f}s | Gates: {summary['gates_passed']}/{summary['gates_total']}")
    print("Hypotheses:", json.dumps(hypotheses))
    for arm_name in ARM_NAMES:
        for n_str in ("32", "48"):
            c = agg[arm_name][n_str]
            print(
                f"  {arm_name:22s} N={n_str} | deg={c['mean_deg']['mean']:5.2f} "
                f"H_ccm={c['H_ccm']['mean']:+6.2f} k={c['mean_kappa']['mean']:+.3f} "
                f"rms_k={c['rms_kappa']['mean']:.3f} dist={c['mean_dist']['mean']:.2f} "
                f"ratio={c['dist_ratio_vs_rewired']['mean']:.3f} ds={c['d_s']['mean']:.2f} dh={c['d_h']['mean']:.2f} "
                f"tri/N={c['triangles_per_n']['mean']:.2f} sq/N={c['squares_per_n']['mean']:.2f}"
            )


if __name__ == "__main__":
    main()
