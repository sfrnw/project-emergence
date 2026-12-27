"""EXP-022 (H070a / H070b / H070c): Unified Coordinate-Free Emergence —
Blind Spin-Correlation Metric Recovery, Double Critical Crossover (2D Ising vs Bethe RRG-4),
and Coordinate-Free Bijective Bipartite Graph Automaton Light Cones & Loschmidt Echo
directly on Archived EXP-017 Crystallized Surfaces (Zero Supplied Coordinates).

Pre-registered at commit 155327b (experiments/EXP-022/SPECIFICATION.md).
Fresh disjoint seed stream: np.random.SeedSequence([22022, 45]).
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections import deque
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
from numba import njit
import pandas as pd
from scipy.stats import norm, spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.compute import full_speed
from emergence.layout3d import packed, positions
from emergence.provenance import collect_provenance, save_json

OUT_DIR = ROOT / "results" / "EXP-022"
BETA_2D_CRIT = 0.5 * math.log(1.0 + math.sqrt(2.0))  # 0.4406867935...
BETA_RRG4_CRIT = math.atanh(1.0 / 3.0)               # 0.3465735903...
BETA_SUBCRIT = 0.26


# ---------------------------------------------------------------------------
# 1. Graph Loading, Bipartite 2-Coloring & Degree-Matched Bipartite RRG-4 Control
# ---------------------------------------------------------------------------

def make_random_bipartite_4reg(n: int, rng: np.random.Generator) -> np.ndarray:
    """Generate a simple, connected, 4-regular bipartite graph on n vertices (even n >= 10)
    by uniform configuration-model rejection sampling (zero coordinates).
    Returns adjacency table nb of shape (n, 4) with sorted neighbor indices.
    """
    half = n // 2
    assert n % 2 == 0 and half >= 5
    left_stubs = np.repeat(np.arange(half, dtype=np.int32), 4)
    right_stubs = np.repeat(np.arange(half, n, dtype=np.int32), 4)

    for _ in range(5000):
        perm = rng.permutation(len(right_stubs))
        r_shuf = right_stubs[perm]
        adj: list[set[int]] = [set() for _ in range(n)]
        simple = True
        for u, v in zip(left_stubs.tolist(), r_shuf.tolist()):
            if v in adj[u]:
                simple = False
                break
            adj[u].add(v)
            adj[v].add(u)
        if not simple:
            continue
        # Check connectivity via BFS
        seen = {0}
        q = deque([0])
        while q:
            cur = q.popleft()
            for w in adj[cur]:
                if w not in seen:
                    seen.add(w)
                    q.append(w)
        if len(seen) == n:
            nb = np.empty((n, 4), dtype=np.int32)
            for u in range(n):
                nb[u] = sorted(adj[u])
            return nb
    raise RuntimeError(f"Failed to sample simple connected 4-regular bipartite graph at n={n}")


def bfs_bipartition_and_dist(nb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute BFS 2-coloring (0/1) and all-pairs shortest-path distance matrix purely from adjacency."""
    n = nb.shape[0]
    color = np.full(n, -1, dtype=np.int8)
    color[0] = 0
    q = deque([0])
    while q:
        u = q.popleft()
        cu = int(color[u])
        for v in nb[u].tolist():
            if color[v] == -1:
                color[v] = 1 - cu
                q.append(v)
            elif color[v] == cu:
                raise ValueError("Graph is not bipartite!")
    assert np.all(color >= 0), "Graph is disconnected!"

    dist = np.full((n, n), -1, dtype=np.int32)
    for src in range(n):
        dist[src, src] = 0
        q = deque([src])
        while q:
            u = q.popleft()
            du = int(dist[src, u])
            for v in nb[u].tolist():
                if dist[src, v] == -1:
                    dist[src, v] = du + 1
                    q.append(v)
    return color, dist


def permute_nb(nb: np.ndarray, perm: np.ndarray) -> np.ndarray:
    """Relabel vertex u -> perm[u] and sort each vertex's neighbor list (true numeric rebuild)."""
    n = nb.shape[0]
    new_nb = np.empty_like(nb)
    for u in range(n):
        nu = int(perm[u])
        new_nb[nu] = np.sort(perm[nb[u]])
    return new_nb


def load_exp017_substrates(ss_rrg: np.random.SeedSequence) -> list[dict[str, Any]]:
    df = pd.read_csv(ROOT / "results" / "EXP-017" / "decisions.csv")
    npz = np.load(ROOT / "results" / "EXP-017" / "paths.npz")
    records: list[dict[str, Any]] = []

    # 59 archived coordinate-free crystallized flat surfaces (two-square, reached==True)
    surf_df = df[(df["rule"] == "two-square") & (df["reached"] == True)].sort_values(["n", "seed"])
    rrg_seeds = ss_rrg.spawn(len(surf_df))
    for idx, (_, row) in enumerate(surf_df.iterrows()):
        n = int(row["n"])
        seed = int(row["seed"])
        key = f"two-square_{n}_{seed}"
        nb_surf = np.sort(npz[key][-1].astype(np.int32), axis=1)
        records.append({
            "graph_id": key,
            "group": "surface",
            "family": str(row["family"]),
            "n": n,
            "width": int(row["width"]),
            "nb": nb_surf,
        })
        nb_rrg = make_random_bipartite_4reg(n, np.random.default_rng(rrg_seeds[idx]))
        records.append({
            "graph_id": f"rrg4_{n}_{seed}",
            "group": "rrg4",
            "family": "rrg4",
            "n": n,
            "width": 0,
            "nb": nb_rrg,
        })

    # 15 archived N=48 curvature-rule emergent chains
    chain_df = df[(df["rule"] == "curvature") & (df["n"] == 48) & (df["family"] == "chain")].sort_values("seed")
    for _, row in chain_df.iterrows():
        n = int(row["n"])
        seed = int(row["seed"])
        key = f"curvature_{n}_{seed}"
        nb_ch = np.sort(npz[key][-1].astype(np.int32), axis=1)
        records.append({
            "graph_id": key,
            "group": "chain",
            "family": "chain",
            "n": n,
            "width": 0,
            "nb": nb_ch,
        })

    return records


# ---------------------------------------------------------------------------
# 2. Fast Numba Wolff Cluster Ising Sampler & First-Zero Sokal T_eff
# ---------------------------------------------------------------------------

@njit
def _wolff_ising_samples_numba(
    nb: np.ndarray,
    beta: float,
    n_burn: int,
    n_samples: int,
    thin: int,
    seed_u64: np.uint64,
) -> np.ndarray:
    """Exact Wolff single-cluster MCMC on an arbitrary 4-regular graph (zero coordinates)."""
    n = nb.shape[0]
    p_add = 1.0 - math.exp(-2.0 * beta)

    # SplitMix64 -> xoshiro/LCG fast reproducible PRNG inside Numba
    state = seed_u64 if seed_u64 != np.uint64(0) else np.uint64(0x9E3779B97F4A7C15)

    def next_u64(s: np.uint64) -> tuple[np.uint64, np.uint64]:
        s = (s + np.uint64(0x9E3779B97F4A7C15))
        z = s
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        return s, z ^ (z >> np.uint64(31))

    spins = np.empty(n, dtype=np.int8)
    for i in range(n):
        state, r = next_u64(state)
        spins[i] = np.int8(1) if (r & np.uint64(1)) == np.uint64(1) else np.int8(-1)

    stack = np.empty(n, dtype=np.int32)
    in_cl = np.zeros(n, dtype=np.uint8)
    out = np.empty((n_samples, n), dtype=np.int8)

    total_updates = n_burn + n_samples * thin
    rec_idx = 0
    for step in range(total_updates):
        state, r = next_u64(state)
        root = int(r % np.uint64(n))
        s_root = spins[root]
        top = 0
        stack[top] = root
        top += 1
        in_cl[root] = 1
        cl_list_top = 0
        # Reuse in_cl marker + track visited via a second pass or flip immediately!
        # Wait: flipping immediately when pushed onto stack is exact Wolff!
        spins[root] = -s_root
        while top > 0:
            top -= 1
            u = stack[top]
            for j in range(4):
                v = nb[u, j]
                if spins[v] == s_root:
                    state, rv = next_u64(state)
                    u_f = float(rv >> np.uint64(11)) * (1.0 / 9007199254740992.0)
                    if u_f < p_add:
                        spins[v] = -s_root
                        stack[top] = v
                        top += 1

        if step >= n_burn and ((step - n_burn + 1) % thin == 0):
            for i in range(n):
                out[rec_idx, i] = spins[i]
            rec_idx += 1

    return out


def first_zero_sokal_teff(series: np.ndarray) -> float:
    """Conservative first-zero Sokal effective sample size T_eff = T / (1 + 2 * sum_{k=1}^{k_0-1} rho_k)."""
    x = np.asarray(series, dtype=np.float64)
    T = len(x)
    xc = x - x.mean()
    var = float(np.dot(xc, xc))
    if var <= 1e-15:
        return 1.0
    max_lag = min(T // 4, 400)
    n_fft = 1 << (2 * T - 1).bit_length()
    fx = np.fft.rfft(xc, n=n_fft)
    acf = np.fft.irfft(fx * np.conjugate(fx), n=n_fft)[: max_lag + 1] / var
    tau = 1.0
    for lag in range(1, max_lag + 1):
        if acf[lag] <= 0.0:
            break
        tau += 2.0 * float(acf[lag])
    return float(T / max(tau, 1.0))


# ---------------------------------------------------------------------------
# 3. Part A: Blind Permutation-Equivariant Precision Graph & Metric Recovery
# ---------------------------------------------------------------------------

def blind_precision_bonferroni_graph(spins: np.ndarray, alpha: float = 0.05) -> np.ndarray:
    """Abstention-capable, exact vertex-permutation-equivariant inverse-covariance Bonferroni
    estimator with lag-1 Bartlett effective-sample adjustment.
    """
    T, N = spins.shape
    X = spins.astype(np.float64)
    X = X - X.mean(axis=0, keepdims=True)
    std = X.std(axis=0, ddof=1)
    std = np.where(std > 1e-12, std, 1.0)
    Z = X / std

    # Lag-1 autocorrelation per vertex -> conservative median Bartlett factor
    r1 = np.sum(Z[:-1] * Z[1:], axis=0) / max(T - 1, 1)
    r1_pos = np.clip(r1, 0.0, 0.95)
    bartlett_factor = float(np.mean((1.0 + r1_pos ** 2) / np.maximum(1.0 - r1_pos ** 2, 1e-6)))
    t_eff = max(float(T) / max(bartlett_factor, 1.0), float(N + 4))

    corr = (Z.T @ Z) / float(T - 1)
    np.fill_diagonal(corr, 1.0)
    # Tiny ridge 1e-6 only if ill-conditioned; here T=12000 >> N<=80 so corr is well-conditioned
    prec = np.linalg.inv(corr)
    diag = np.sqrt(np.maximum(np.diag(prec), 1e-15))
    pcorr = -prec / np.outer(diag, diag)
    np.fill_diagonal(pcorr, 0.0)
    pcorr = np.clip(pcorr, -0.999999, 0.999999)

    z_stat = math.sqrt(max(t_eff - N - 1.0, 1.0)) * np.arctanh(np.abs(pcorr))
    n_pairs = N * (N - 1) // 2
    z_crit = float(norm.isf(alpha / (2.0 * n_pairs)))
    adj = (z_stat > z_crit).astype(np.uint8)
    np.fill_diagonal(adj, 0)
    return np.maximum(adj, adj.T)


def evaluate_inferred_graph(adj_hat: np.ndarray, nb_true: np.ndarray, dist_true: np.ndarray) -> dict[str, Any]:
    n = nb_true.shape[0]
    adj_true = np.zeros((n, n), dtype=np.uint8)
    for u in range(n):
        for v in nb_true[u]:
            adj_true[u, v] = 1

    iu, ju = np.triu_indices(n, k=1)
    yt = adj_true[iu, ju]
    yp = adj_hat[iu, ju]
    tp = int(np.sum((yt == 1) & (yp == 1)))
    fp = int(np.sum((yt == 0) & (yp == 1)))
    fn = int(np.sum((yt == 1) & (yp == 0)))
    f1 = float(2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) > 0 else 0.0

    G_hat = nx.from_numpy_array(adj_hat)
    connected = nx.is_connected(G_hat)
    if connected:
        dist_hat = np.zeros((n, n), dtype=np.float64)
        for u, row in nx.all_pairs_shortest_path_length(G_hat):
            for v, d in row.items():
                dist_hat[u, v] = d
        rho_s = float(spearmanr(dist_true[iu, ju], dist_hat[iu, ju]).statistic)
        mean_d_hat = float(dist_hat[iu, ju].mean())
        diam_hat = int(dist_hat.max())
    else:
        rho_s = 0.0
        mean_d_hat = float("nan")
        diam_hat = -1

    return {
        "tp": tp, "fp": fp, "fn": fn, "f1": f1,
        "connected": bool(connected),
        "rho_s": rho_s,
        "mean_dist_hat": mean_d_hat,
        "diam_hat": diam_hat,
        "mean_dist_true": float(dist_true[iu, ju].mean()),
        "diam_true": int(dist_true.max()),
    }


# ---------------------------------------------------------------------------
# 4. Part C: Coordinate-Free Bijective Bipartite Graph Automaton
# ---------------------------------------------------------------------------

@njit
def _bipartite_ca_step_numba(state: np.ndarray, nb: np.ndarray, color: np.ndarray, active_color: int) -> np.ndarray:
    """Exact self-inverse involution on active_color vertices (0=A, 1=B):
    s_v' = s_v XOR 1[sum_{u in N(v)} s_u in {1, 2}] (nonlinear, 100% coordinate-free).
    """
    n = state.shape[0]
    out = state.copy()
    for v in range(n):
        if color[v] == active_color:
            s_nb = state[nb[v, 0]] + state[nb[v, 1]] + state[nb[v, 2]] + state[nb[v, 3]]
            if s_nb == 1 or s_nb == 2:
                out[v] = state[v] ^ np.uint8(1)
    return out


@njit
def evolve_bipartite_ca(state: np.ndarray, nb: np.ndarray, color: np.ndarray, n_steps: int, start_step: int, backward: bool) -> np.ndarray:
    curr = state.copy()
    for k in range(n_steps):
        s_idx = (start_step - k) if backward else (start_step + k)
        curr = _bipartite_ca_step_numba(curr, nb, color, s_idx & 1)
    return curr


@njit
def bipartite_ca_damage_profile(
    s0: np.ndarray,
    x0: int,
    nb: np.ndarray,
    color: np.ndarray,
    dist_from_x0: np.ndarray,
    T_max: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (r_max[T+1], mass[T+1]) for a 1-bit flip at vertex x0."""
    n = s0.shape[0]
    a = s0.copy()
    b = s0.copy()
    b[x0] ^= np.uint8(1)
    r_max = np.zeros(T_max + 1, dtype=np.int32)
    mass = np.zeros(T_max + 1, dtype=np.int32)
    for t in range(T_max + 1):
        rm = 0
        m = 0
        for v in range(n):
            if a[v] != b[v]:
                m += 1
                dv = dist_from_x0[v]
                if dv > rm:
                    rm = dv
        r_max[t] = rm
        mass[t] = m
        if t < T_max:
            a = _bipartite_ca_step_numba(a, nb, color, t & 1)
            b = _bipartite_ca_step_numba(b, nb, color, t & 1)
    return r_max, mass


def bootstrap_mean_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    mean = float(np.mean(arr))
    if len(arr) <= 1 or np.all(arr == arr[0]):
        return mean, mean, mean
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return mean, float(lo), float(hi)


# ---------------------------------------------------------------------------
# 5. Part D: Real-Data 3D Rotating Causal-Wave Animation Recording
# ---------------------------------------------------------------------------

def record_3d_causal_wave(surf_rec: dict[str, Any], rrg_rec: dict[str, Any]) -> dict[str, Any]:
    rng = np.random.default_rng(np.random.SeedSequence([22022, 45, 909]))
    out: dict[str, Any] = {"T_max": 14, "graphs": {}}
    for key, rec in [("surface_80", surf_rec), ("rrg4_80", rrg_rec)]:
        nb = rec["nb"]
        n = rec["n"]
        color, dist = bfs_bipartition_and_dist(nb)
        G = nx.Graph()
        edges = []
        for u in range(n):
            for v in nb[u].tolist():
                if u < v:
                    G.add_edge(u, v)
                    edges.append([u, v])
        pos_3d = packed(positions(G, rounds=300))
        s0 = (rng.random(n) < 0.50).astype(np.uint8)
        x0 = 0
        a = s0.copy()
        b = s0.copy()
        b[x0] ^= np.uint8(1)
        frames = []
        for t in range(15):
            dmg = [int(v) for v in range(n) if a[v] != b[v]]
            rmax = max((int(dist[x0, v]) for v in dmg), default=0)
            frames.append({"t": t, "damaged": dmg, "n_damaged": len(dmg), "r_max": rmax})
            if t < 14:
                a = _bipartite_ca_step_numba(a, nb, color, t & 1)
                b = _bipartite_ca_step_numba(b, nb, color, t & 1)
        out["graphs"][key] = {
            "graph_id": rec["graph_id"],
            "group": rec["group"],
            "n": n,
            "seed_vertex": x0,
            "positions": pos_3d,
            "edges": edges,
            "frames": frames,
        }
    return out


# ---------------------------------------------------------------------------
# 6. Main Entry Point & Pre-Registered 7-Gate Evaluation
# ---------------------------------------------------------------------------

def main() -> None:
    full_speed()
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ss = np.random.SeedSequence([22022, 45])
    ss_rrg, ss_a, ss_b, ss_c = ss.spawn(4)

    print("[EXP-022] Loading 59 archived EXP-017 crystallized surfaces, 15 chains & generating 59 matched RRG-4 controls...")
    graphs = load_exp017_substrates(ss_rrg)
    for g in graphs:
        g["color"], g["dist"] = bfs_bipartition_and_dist(g["nb"])

    # --- PART A: Blind Spin-Correlation Metric & Adjacency Recovery ---
    print(f"[EXP-022] Running Part A: Blind metric recovery on {len(graphs)} coordinate-free permuted graphs (T=12,000, beta={BETA_SUBCRIT})...")
    a_streams = ss_a.spawn(len(graphs))
    part_a_rows: list[dict[str, Any]] = []
    for idx, g in enumerate(graphs):
        rng = np.random.default_rng(a_streams[idx])
        n = g["n"]
        perm = rng.permutation(n).astype(np.int32)
        inv_perm = np.argsort(perm)
        nb_perm = permute_nb(g["nb"], perm)
        seed_u64 = np.uint64(rng.integers(1, 2**63 - 1))
        spins_perm = _wolff_ising_samples_numba(nb_perm, BETA_SUBCRIT, 200, 12000, 2, seed_u64)
        adj_hat_perm = blind_precision_bonferroni_graph(spins_perm, alpha=0.05)
        adj_hat = adj_hat_perm[np.ix_(inv_perm, inv_perm)]
        ev = evaluate_inferred_graph(adj_hat, g["nb"], g["dist"])
        part_a_rows.append({
            "graph_id": g["graph_id"], "group": g["group"], "family": g["family"], "n": n,
            **ev,
        })
    df_a = pd.DataFrame(part_a_rows)

    # --- PART B: Double Critical Crossover (2D Ising vs Bethe RRG-4) ---
    sc_graphs = [g for g in graphs if g["group"] in ("surface", "rrg4")]
    print(f"[EXP-022] Running Part B: Double critical crossover on {len(sc_graphs)} graphs x 2 couplings (236 Wolff chains)...")
    b_streams = ss_b.spawn(len(sc_graphs) * 2)
    part_b_rows: list[dict[str, Any]] = []
    b_idx = 0
    for g in sc_graphs:
        n = g["n"]
        for beta_name, beta_val in [("beta_2d", BETA_2D_CRIT), ("beta_rrg4", BETA_RRG4_CRIT)]:
            rng = np.random.default_rng(b_streams[b_idx])
            b_idx += 1
            seed_u64 = np.uint64(rng.integers(1, 2**63 - 1))
            spins = _wolff_ising_samples_numba(g["nb"], beta_val, 300, 8000, 3, seed_u64)
            m = spins.mean(axis=1, dtype=np.float64)
            abs_m = np.abs(m)
            m2 = float(np.mean(m ** 2))
            m4 = float(np.mean(m ** 4))
            m1 = float(np.mean(abs_m))
            u4 = float(1.0 - m4 / (3.0 * max(m2 * m2, 1e-18)))
            chi_full = float(n * beta_val * m2)
            chi_conn = float(n * beta_val * max(m2 - m1 * m1, 0.0))
            teff = first_zero_sokal_teff(abs_m)
            part_b_rows.append({
                "graph_id": g["graph_id"], "group": g["group"], "family": g["family"], "n": n,
                "beta_name": beta_name, "beta": beta_val,
                "teff_abs_m": teff, "abs_m": m1, "U4": u4, "chi_full": chi_full, "chi_conn": chi_conn,
            })
    df_b = pd.DataFrame(part_b_rows)

    # --- PART C: Coordinate-Free Bijective Bipartite Graph CA ---
    print(f"[EXP-022] Running Part C: Bijective bipartite graph CA on {len(graphs)} graphs x 16 seeds (2,128 runs)...")
    c_streams = ss_c.spawn(len(graphs))
    part_c_rows: list[dict[str, Any]] = []
    curve_c_rows: list[dict[str, Any]] = []
    n_ca_seeds = 16
    for idx, g in enumerate(graphs):
        rng = np.random.default_rng(c_streams[idx])
        n = g["n"]
        nb = g["nb"]
        color = g["color"]
        dist = g["dist"]

        tot_rev_err = 0
        tot_lc_viol = 0
        fdmg3_list = []
        t25_list = []
        hecho_list = []
        fout_list = []
        dmg_curve = np.zeros(17, dtype=np.float64)

        for _ in range(n_ca_seeds):
            s0 = (rng.random(n) < 0.50).astype(np.uint8)
            # Exact T=40 fwd->bwd and bwd->fwd reversibility
            s_f = evolve_bipartite_ca(s0, nb, color, 40, 0, False)
            s_r = evolve_bipartite_ca(s_f, nb, color, 40, 39, True)
            s_b = evolve_bipartite_ca(s0, nb, color, 40, -1, True)
            s_ret = evolve_bipartite_ca(s_b, nb, color, 40, -40, False)
            tot_rev_err += int(np.sum(s_r != s0)) + int(np.sum(s_ret != s0))

            # Geodesic light cone & spreading from random vertex x0 (T=16)
            x0 = int(rng.integers(0, n))
            rmax, mass = bipartite_ca_damage_profile(s0, x0, nb, color, dist[x0], 16)
            tot_lc_viol += int(np.sum(rmax > np.arange(17, dtype=np.int32)))
            frac = mass / float(n)
            dmg_curve += frac
            fdmg3_list.append(float(frac[3]))
            hit25 = np.nonzero(frac >= 0.25)[0]
            t25_list.append(float(hit25[0]) if hit25.size > 0 else 17.0)

            # 1-bit geodesic-ball Loschmidt echo (T=24)
            r0 = 1
            while int(np.sum(dist[x0] <= r0)) < (n // 4):
                r0 += 1
            ball_mask = (dist[x0] <= r0)
            s_ball = ball_mask.astype(np.uint8)
            n_ball = int(s_ball.sum())
            s_mid = evolve_bipartite_ca(s_ball, nb, color, 24, 0, False)
            s_ex = evolve_bipartite_ca(s_mid, nb, color, 24, 23, True)
            tot_rev_err += int(np.sum(s_ex != s_ball))
            flip_v = int(rng.integers(0, n))
            s_mid_p = s_mid.copy()
            s_mid_p[flip_v] ^= np.uint8(1)
            s_ec = evolve_bipartite_ca(s_mid_p, nb, color, 24, 23, True)
            hecho_list.append(float(np.mean(s_ec != s_ball)))
            fout_list.append(float(s_ec[~ball_mask].sum() / max(n_ball, 1)))

        dmg_curve /= float(n_ca_seeds)
        part_c_rows.append({
            "graph_id": g["graph_id"], "group": g["group"], "family": g["family"], "n": n,
            "total_rev_errors": tot_rev_err,
            "total_lc_violations": tot_lc_viol,
            "f_dmg_t3": float(np.mean(fdmg3_list)),
            "t_25": float(np.mean(t25_list)),
            "echo_hamming": float(np.mean(hecho_list)),
            "echo_f_out": float(np.mean(fout_list)),
        })
        for t in range(17):
            curve_c_rows.append({"graph_id": g["graph_id"], "group": g["group"], "n": n, "t": t, "dmg_frac": float(dmg_curve[t])})

    df_c = pd.DataFrame(part_c_rows)
    df_c_curves = pd.DataFrame(curve_c_rows)

    # --- PART D: 3D Rotating Real-Data Causal Wave ---
    print("[EXP-022] Computing 3D stress-majorized embeddings and recording N=80 real-data causal wave...")
    surf80 = next(g for g in graphs if g["graph_id"] == "two-square_80_6001")
    rrg80 = next(g for g in graphs if g["graph_id"] == "rrg4_80_6001")
    wave_3d = record_3d_causal_wave(surf80, rrg80)

    # --- AGGREGATION & PRE-REGISTERED 7-GATE EVALUATION ---
    boot_rng = np.random.default_rng(np.random.SeedSequence([22022, 45, 777]))

    def agg_group(df_in: pd.DataFrame, cols: list[str], by_cols: list[str]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for keys, grp in df_in.groupby(by_cols):
            k_str = "_".join(str(k) for k in (keys if isinstance(keys, tuple) else (keys,)))
            rec: dict[str, Any] = {"n_graphs": int(len(grp))}
            for col in cols:
                m, lo, hi = bootstrap_mean_ci(grp[col].to_numpy(), boot_rng)
                rec[f"{col}_mean"] = m
                rec[f"{col}_ci95"] = [lo, hi]
                rec[f"{col}_min"] = float(grp[col].min())
                rec[f"{col}_max"] = float(grp[col].max())
            out[k_str] = rec
        return out

    sum_a = agg_group(df_a, ["f1", "rho_s", "mean_dist_hat", "diam_hat"], ["group", "n"])
    sum_b = agg_group(df_b, ["teff_abs_m", "abs_m", "U4", "chi_full", "chi_conn"], ["group", "beta_name", "n"])
    sum_c = agg_group(df_c, ["f_dmg_t3", "t_25", "echo_hamming", "echo_f_out"], ["group", "n"])

    # H070a Gates
    g1 = (
        all(sum_a[f"surface_{n}"]["f1_mean"] >= 0.97 and sum_a[f"surface_{n}"]["rho_s_mean"] >= 0.96 for n in (36, 48, 64, 80))
        and float(df_a[df_a["group"] == "surface"]["f1"].mean()) >= 0.98
        and float(df_a[df_a["group"] == "surface"]["rho_s"].mean()) >= 0.97
    )
    g2 = (
        all(sum_a[f"surface_{n}"]["mean_dist_hat_ci95"][0] > sum_a[f"rrg4_{n}"]["mean_dist_hat_ci95"][1] for n in (36, 48, 64))
        and sum_a["surface_80"]["mean_dist_hat_min"] > sum_a["rrg4_80"]["mean_dist_hat_max"]
        and sum_a["rrg4_48"]["mean_dist_hat_ci95"][1] < sum_a["surface_48"]["mean_dist_hat_ci95"][0]
        and sum_a["surface_48"]["mean_dist_hat_ci95"][1] < sum_a["chain_48"]["mean_dist_hat_ci95"][0]
    )
    h070a_pass = bool(g1 and g2)

    # H070b Gates
    min_teff = float(df_b["teff_abs_m"].min())
    g3 = bool(min_teff >= 100.0)
    chi_s = [sum_b[f"surface_beta_2d_{n}"]["chi_conn_mean"] for n in (36, 48, 64, 80)]
    g4 = (
        all(0.55 <= sum_b[f"surface_beta_2d_{n}"]["U4_mean"] <= 0.645 for n in (64, 80))
        and all(sum_b[f"rrg4_beta_2d_{n}"]["U4_mean"] >= 0.650 for n in (64, 80))
        and all(sum_b[f"surface_beta_2d_{n}"]["U4_ci95"][1] < sum_b[f"rrg4_beta_2d_{n}"]["U4_ci95"][0] for n in (36, 48, 64))
        and all(chi_s[i] < chi_s[i + 1] for i in range(3))
        and sum_b["surface_beta_2d_64"]["chi_conn_mean"] >= 2.5 * sum_b["rrg4_beta_2d_64"]["chi_conn_mean"]
        and sum_b["surface_beta_2d_64"]["chi_conn_ci95"][0] > sum_b["rrg4_beta_2d_64"]["chi_conn_ci95"][1]
        and sum_b["surface_beta_2d_80"]["chi_conn_mean"] >= 2.5 * sum_b["rrg4_beta_2d_80"]["chi_conn_mean"]
        and sum_b["surface_beta_2d_80"]["chi_conn_min"] > sum_b["rrg4_beta_2d_80"]["chi_conn_max"]
        and all((sum_b[f"surface_beta_2d_{n}"]["U4_mean"] - sum_b[f"surface_beta_rrg4_{n}"]["U4_mean"]) >= 0.25 for n in (64, 80))
        and all(sum_b[f"surface_beta_rrg4_{n}"]["U4_ci95"][1] < sum_b[f"rrg4_beta_rrg4_{n}"]["U4_ci95"][0] for n in (36, 48, 64))
        and all(0.22 <= sum_b[f"rrg4_beta_rrg4_{n}"]["U4_mean"] <= 0.46 for n in (64, 80))
    )
    h070b_pass = bool(g3 and g4)

    # H070c Gates
    tot_rev_all = int(df_c["total_rev_errors"].sum())
    tot_lc_all = int(df_c["total_lc_violations"].sum())
    g5 = (tot_rev_all == 0) and (tot_lc_all == 0)
    g6 = (
        sum_c["surface_64"]["f_dmg_t3_ci95"][1] < sum_c["rrg4_64"]["f_dmg_t3_ci95"][0]
        and sum_c["surface_64"]["t_25_ci95"][0] > sum_c["rrg4_64"]["t_25_ci95"][1]
        and sum_c["surface_80"]["f_dmg_t3_max"] < sum_c["rrg4_80"]["f_dmg_t3_min"]
        and sum_c["surface_80"]["t_25_mean"] > sum_c["rrg4_80"]["t_25_mean"]
        and sum_c["chain_48"]["f_dmg_t3_ci95"][1] < sum_c["surface_48"]["f_dmg_t3_ci95"][0]
        and sum_c["surface_48"]["f_dmg_t3_ci95"][1] < sum_c["rrg4_48"]["f_dmg_t3_ci95"][0]
    )
    g7 = all(
        sum_c[f"surface_{n}"]["echo_hamming_mean"] >= 0.25 and sum_c[f"surface_{n}"]["echo_f_out_mean"] >= 0.40
        for n in (36, 48, 64, 80)
    )
    h070c_pass = bool(g5 and g6 and g7)

    elapsed = round(time.perf_counter() - t0, 2)
    summary = {
        "experiment": "EXP-022",
        "elapsed_seconds": elapsed,
        "n_graphs": {"surface": 59, "rrg4": 59, "chain": 15, "total": len(graphs)},
        "min_wolff_teff_all_236": min_teff,
        "total_ca_rev_errors": tot_rev_all,
        "total_ca_lc_violations": tot_lc_all,
        "part_a_metric": sum_a,
        "part_b_criticality": sum_b,
        "part_c_causal_ca": sum_c,
        "gates": {
            "H070a_g1_blind_graph_and_geodesic_recovery": g1,
            "H070a_g2_blind_geometric_hierarchy": g2,
            "H070a_pass": h070a_pass,
            "H070b_g3_equilibration_certificate": g3,
            "H070b_g4_double_critical_crossover": g4,
            "H070b_pass": h070b_pass,
            "H070c_g5_exact_graph_reversibility_and_lightcone": g5,
            "H070c_g6_surface_slower_causal_cone_than_rrg": g6,
            "H070c_g7_coordinate_free_loschmidt_echo": g7,
            "H070c_pass": h070c_pass,
        },
    }

    df_a.to_csv(OUT_DIR / "part_a_metric_recovery.csv", index=False)
    df_b.to_csv(OUT_DIR / "part_b_criticality.csv", index=False)
    df_c.to_csv(OUT_DIR / "part_c_causal_ca.csv", index=False)
    df_c_curves.groupby(["group", "n", "t"])["dmg_frac"].mean().reset_index().to_csv(OUT_DIR / "part_c_damage_curves.csv", index=False)
    (OUT_DIR / "causal_wave_3d_data.json").write_text(json.dumps(wave_3d, separators=(",", ":")), encoding="utf-8")
    save_json(OUT_DIR / "summary.json", summary)
    save_json(OUT_DIR / "provenance.json", collect_provenance({"experiment": "EXP-022", "seed_root": [22022, 45]}))

    print(f"\n[EXP-022] Completed in {elapsed:.2f}s. min_teff={min_teff:.1f}, rev_err={tot_rev_all}, lc_viol={tot_lc_all}")
    print("\n--- Part A (Blind Metric Recovery) ---")
    for k in ["surface_36", "rrg4_36", "surface_48", "rrg4_48", "chain_48", "surface_64", "rrg4_64", "surface_80", "rrg4_80"]:
        r = sum_a[k]
        print(f"  {k:12s}: F1={r['f1_mean']:.4f}, rho_S={r['rho_s_mean']:.4f}, d_hat={r['mean_dist_hat_mean']:.3f} [{r['mean_dist_hat_ci95'][0]:.3f},{r['mean_dist_hat_ci95'][1]:.3f}]")
    print("\n--- Part B (Double Critical Crossover) ---")
    for bname in ("beta_rrg4", "beta_2d"):
        print(f"  {bname}:")
        for n in (36, 48, 64, 80):
            rs = sum_b[f"surface_{bname}_{n}"]
            rr = sum_b[f"rrg4_{bname}_{n}"]
            print(f"    N={n:2d}: Surf U4={rs['U4_mean']:.4f} chi_c={rs['chi_conn_mean']:6.3f} | RRG4 U4={rr['U4_mean']:.4f} chi_c={rr['chi_conn_mean']:6.3f}")
    print("\n--- Part C (Bijective Graph CA) ---")
    for k in ["surface_48", "rrg4_48", "chain_48", "surface_64", "rrg4_64", "surface_80", "rrg4_80"]:
        r = sum_c[k]
        print(f"  {k:12s}: f_dmg(3)={r['f_dmg_t3_mean']:.4f}, t_25={r['t_25_mean']:.2f}, H_echo={r['echo_hamming_mean']:.4f}, f_out={r['echo_f_out_mean']:.4f}")
    print("\n--- Gates ---")
    print(json.dumps(summary["gates"], indent=2))


if __name__ == "__main__":
    main()
