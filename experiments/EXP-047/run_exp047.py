"""EXP-047 (H084a / H084b / H084c): Unified Coordinate-Free Emergence
(METRIC + SCALE + REVERSIBLE CAUSALITY) on Single-Rule Self-Crystallized EXP-046 Flat 2D Manifolds.

Pre-registered strictly before code in experiments/EXP-047/SPECIFICATION.md.
Fresh disjoint seed stream: np.random.SeedSequence([47047, 101]).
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
import pandas as pd
from numba import njit
from scipy.stats import norm, spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from emergence.compute import full_speed
from emergence.layout3d import positions
from emergence.provenance import collect_provenance, save_json

OUT_DIR = ROOT / "results" / "EXP-047"
BETA_PART_A = 0.28
BETA_2D_CRIT = 0.5 * math.log(1.0 + math.sqrt(2.0))   # 0.4406867935...
BETA_RRG4_CRIT = math.atanh(1.0 / 3.0)                # 0.3465735903...
SEED_ROOT = [47047, 101]
BOOT_SEED = 47047101
N_BOOT = 2000


# ---------------------------------------------------------------------------
# 1. Graph Helpers (General-Degree CSR + Bipartite RRG-4 Generator)
# ---------------------------------------------------------------------------

def adj_to_csr(adj: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Convert binary symmetric (n, n) adjacency matrix to sorted CSR arrays."""
    n = adj.shape[0]
    ptr = np.zeros(n + 1, dtype=np.int32)
    nbrs: list[int] = []
    for u in range(n):
        row = np.flatnonzero(adj[u]).astype(np.int32)
        ptr[u] = len(nbrs)
        nbrs.extend(row.tolist())
    ptr[n] = len(nbrs)
    return ptr, np.asarray(nbrs, dtype=np.int32)


def permute_adj(adj: np.ndarray, perm: np.ndarray) -> np.ndarray:
    """True numeric-order rebuild of adjacency matrix under vertex relabeling u -> perm[u]."""
    n = adj.shape[0]
    out = np.zeros((n, n), dtype=np.uint8)
    iu, ju = np.nonzero(adj)
    out[perm[iu], perm[ju]] = 1
    return out


def unpermute_adjacency(adj_perm: np.ndarray, perm: np.ndarray) -> np.ndarray:
    """Undo u -> perm[u]: original pair (u, v) lives at (perm[u], perm[v])."""
    return adj_perm[np.ix_(perm, perm)]


def all_pairs_dist(adj: np.ndarray) -> np.ndarray:
    n = adj.shape[0]
    dist = np.full((n, n), -1, dtype=np.int32)
    nbrs = [np.flatnonzero(adj[u]).tolist() for u in range(n)]
    for src in range(n):
        dist[src, src] = 0
        q = deque([src])
        while q:
            u = q.popleft()
            du = int(dist[src, u])
            for v in nbrs[u]:
                if dist[src, v] == -1:
                    dist[src, v] = du + 1
                    q.append(v)
    if np.any(dist < 0):
        raise ValueError("Disconnected graph encountered")
    return dist


def bfs_bipartition(adj: np.ndarray) -> np.ndarray | None:
    n = adj.shape[0]
    color = np.full(n, -1, dtype=np.int8)
    nbrs = [np.flatnonzero(adj[u]).tolist() for u in range(n)]
    color[0] = 0
    q = deque([0])
    while q:
        u = q.popleft()
        cu = int(color[u])
        for v in nbrs[u]:
            if color[v] == -1:
                color[v] = 1 - cu
                q.append(v)
            elif color[v] == cu:
                return None
    if np.any(color < 0):
        raise ValueError("Disconnected graph encountered")
    return color


def make_random_bipartite_4reg_adj(n: int, rng: np.random.Generator) -> np.ndarray:
    """Generate simple connected 4-regular bipartite graph on n vertices via rejection sampling."""
    half = n // 2
    assert n % 2 == 0 and half >= 5
    left_stubs = np.repeat(np.arange(half, dtype=np.int32), 4)
    right_stubs = np.repeat(np.arange(half, n, dtype=np.int32), 4)
    for _ in range(10000):
        r_shuf = right_stubs[rng.permutation(len(right_stubs))]
        adj = np.zeros((n, n), dtype=np.uint8)
        simple = True
        for u, v in zip(left_stubs.tolist(), r_shuf.tolist()):
            if adj[u, v]:
                simple = False
                break
            adj[u, v] = 1
            adj[v, u] = 1
        if not simple:
            continue
        seen = {0}
        q = deque([0])
        while q:
            cur = q.popleft()
            for w in np.flatnonzero(adj[cur]).tolist():
                if w not in seen:
                    seen.add(w)
                    q.append(w)
        if len(seen) == n:
            return adj
    raise RuntimeError(f"Failed to sample simple connected 4-regular bipartite graph at n={n}")


def load_substrates(ss_rrg: np.random.SeedSequence) -> list[dict[str, Any]]:
    df = pd.read_csv(ROOT / "results" / "EXP-046" / "runs.csv")
    z = np.load(ROOT / "results" / "EXP-046" / "final_graphs.npz")
    records: list[dict[str, Any]] = []

    for _, row in df.sort_values(["arm", "n", "seed"]).iterrows():
        arm = str(row["arm"])
        n = int(row["n"])
        seed = int(row["seed"])
        key = f"{arm}_N{n}_s{seed}"
        adj = z[f"A_{key}"].astype(np.uint8)
        perf = bool(row["perfect_flat_surface"])
        if arm == "local_zsw_8w_eta20":
            group = "exp046_crystal" if perf else "exp046_defect"
        elif arm == "no_spin_8w_null":
            group = "exp046_null_j0"
        else:
            raise ValueError(f"Unexpected arm: {arm}")
        records.append(
            {
                "graph_id": key,
                "group": group,
                "n": n,
                "seed": seed,
                "adj": adj,
                "a01_class": str(row.get("a01_class", "")),
            }
        )

    rrg_seeds = ss_rrg.spawn(24)
    r_idx = 0
    for n in (36, 48):
        for s in range(12):
            adj_r = make_random_bipartite_4reg_adj(n, np.random.default_rng(rrg_seeds[r_idx]))
            r_idx += 1
            records.append(
                {
                    "graph_id": f"matched_bip_rrg4_N{n}_s{s}",
                    "group": "matched_bip_rrg4",
                    "n": n,
                    "seed": s,
                    "adj": adj_r,
                    "a01_class": "rrg4",
                }
            )

    for g in records:
        g["dist"] = all_pairs_dist(g["adj"])
        g["color"] = bfs_bipartition(g["adj"])
        g["ptr"], g["nbr"] = adj_to_csr(g["adj"])
    return records


# ---------------------------------------------------------------------------
# 2. Numba Kernels: Local AF Heat-Bath (Part A), General-Degree FM Wolff (Part B),
#    and Coordinate-Free Bijective Bipartite Graph CA (Part C)
# ---------------------------------------------------------------------------

@njit
def _splitmix64(state: np.uint64) -> tuple[np.uint64, np.uint64]:
    state = state + np.uint64(0x9E3779B97F4A7C15)
    z = state
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return state, z ^ (z >> np.uint64(31))


@njit
def _af_heatbath_samples_numba(
    ptr: np.ndarray,
    nbr: np.ndarray,
    beta: float,
    n_burn_sweeps: int,
    n_samples: int,
    thin_sweeps: int,
    seed_u64: np.uint64,
) -> np.ndarray:
    """Strictly local uniform-site Antiferromagnetic Heat-Bath MCMC (J = -1):
    P(s_i = +1 | neighbors) = 1 / (1 + exp(+2 * beta * sum_{j in N(i)} s_j)).
    Exact detailed balance on any arbitrary-degree graph (zero coordinates, zero bipartition).
    """
    n = ptr.shape[0] - 1
    state = seed_u64 if seed_u64 != np.uint64(0) else np.uint64(0x9E3779B97F4A7C15)
    spins = np.empty(n, dtype=np.int8)
    for i in range(n):
        state, r = _splitmix64(state)
        spins[i] = np.int8(1) if (r & np.uint64(1)) == np.uint64(1) else np.int8(-1)

    out = np.empty((n_samples, n), dtype=np.int8)
    total_sweeps = n_burn_sweeps + n_samples * thin_sweeps
    rec = 0
    for sw in range(total_sweeps):
        for _ in range(n):
            state, r = _splitmix64(state)
            u = int(r % np.uint64(n))
            h = 0
            for idx in range(ptr[u], ptr[u + 1]):
                h += int(spins[nbr[idx]])
            # J = -1 => H_u = + s_u * h => P(s_u = +1) = 1 / (1 + exp(2 * beta * h))
            p_plus = 1.0 / (1.0 + math.exp(2.0 * beta * float(h)))
            state, rv = _splitmix64(state)
            u_f = float(rv >> np.uint64(11)) * (1.0 / 9007199254740992.0)
            spins[u] = np.int8(1) if u_f < p_plus else np.int8(-1)
        if sw >= n_burn_sweeps and ((sw - n_burn_sweeps + 1) % thin_sweeps == 0):
            for i in range(n):
                out[rec, i] = spins[i]
            rec += 1
    return out


@njit
def _wolff_fm_samples_numba(
    ptr: np.ndarray,
    nbr: np.ndarray,
    beta: float,
    n_burn: int,
    n_samples: int,
    thin: int,
    seed_u64: np.uint64,
) -> np.ndarray:
    """Exact general-degree Ferromagnetic Wolff single-cluster MCMC (J = +1).
    Gauge-isomorphic to AF Wolff on every bipartite graph; unfrustrated on non-bipartite controls.
    """
    n = ptr.shape[0] - 1
    p_add = 1.0 - math.exp(-2.0 * beta)
    state = seed_u64 if seed_u64 != np.uint64(0) else np.uint64(0x9E3779B97F4A7C15)
    spins = np.empty(n, dtype=np.int8)
    for i in range(n):
        state, r = _splitmix64(state)
        spins[i] = np.int8(1) if (r & np.uint64(1)) == np.uint64(1) else np.int8(-1)

    stack = np.empty(n, dtype=np.int32)
    out = np.empty((n_samples, n), dtype=np.int8)
    total_updates = n_burn + n_samples * thin
    rec = 0
    for step in range(total_updates):
        state, r = _splitmix64(state)
        root = int(r % np.uint64(n))
        s_root = spins[root]
        spins[root] = -s_root
        top = 0
        stack[top] = root
        top += 1
        while top > 0:
            top -= 1
            u = stack[top]
            for idx in range(ptr[u], ptr[u + 1]):
                v = nbr[idx]
                if spins[v] == s_root:
                    state, rv = _splitmix64(state)
                    u_f = float(rv >> np.uint64(11)) * (1.0 / 9007199254740992.0)
                    if u_f < p_add:
                        spins[v] = -s_root
                        stack[top] = v
                        top += 1
        if step >= n_burn and ((step - n_burn + 1) % thin == 0):
            for i in range(n):
                out[rec, i] = spins[i]
            rec += 1
    return out


@njit
def _bipartite_ca_step_numba(state: np.ndarray, nb4: np.ndarray, color: np.ndarray, active_color: int) -> np.ndarray:
    """Exact self-inverse involution on active_color vertices (0=A, 1=B):
    s_v' = s_v XOR 1[sum_{u in N(v)} s_u in {1, 2}] (nonlinear, 100% coordinate-free).
    """
    n = state.shape[0]
    out = state.copy()
    for v in range(n):
        if color[v] == active_color:
            s_nb = state[nb4[v, 0]] + state[nb4[v, 1]] + state[nb4[v, 2]] + state[nb4[v, 3]]
            if s_nb == 1 or s_nb == 2:
                out[v] = state[v] ^ np.uint8(1)
    return out


@njit
def evolve_bipartite_ca(
    state: np.ndarray, nb4: np.ndarray, color: np.ndarray, n_steps: int, start_step: int, backward: bool
) -> np.ndarray:
    curr = state.copy()
    for k in range(n_steps):
        s_idx = (start_step - k) if backward else (start_step + k)
        curr = _bipartite_ca_step_numba(curr, nb4, color, s_idx & 1)
    return curr


@njit
def bipartite_ca_damage_profile(
    s0: np.ndarray, x0: int, nb4: np.ndarray, color: np.ndarray, dist_from_x0: np.ndarray, t_max: int
) -> tuple[np.ndarray, np.ndarray]:
    n = s0.shape[0]
    a = s0.copy()
    b = s0.copy()
    b[x0] ^= np.uint8(1)
    r_max = np.zeros(t_max + 1, dtype=np.int32)
    mass = np.zeros(t_max + 1, dtype=np.int32)
    for t in range(t_max + 1):
        rm = 0
        m = 0
        for i in range(n):
            if a[i] != b[i]:
                m += 1
                if dist_from_x0[i] > rm:
                    rm = dist_from_x0[i]
        r_max[t] = rm
        mass[t] = m
        if t < t_max:
            a = _bipartite_ca_step_numba(a, nb4, color, t & 1)
            b = _bipartite_ca_step_numba(b, nb4, color, t & 1)
    return r_max, mass


# ---------------------------------------------------------------------------
# 3. Statistical & Evaluation Utilities
# ---------------------------------------------------------------------------

def first_zero_sokal_teff(series: np.ndarray) -> float:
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


def blind_precision_bonferroni_graph(spins: np.ndarray, alpha: float = 0.05) -> np.ndarray:
    """Abstention-capable, vertex-permutation-equivariant inverse-covariance Bonferroni estimator."""
    T, N = spins.shape
    X = spins.astype(np.float64)
    X = X - X.mean(axis=0, keepdims=True)
    std = X.std(axis=0, ddof=1)
    std = np.where(std > 1e-12, std, 1.0)
    Z = X / std

    r1 = np.sum(Z[:-1] * Z[1:], axis=0) / max(T - 1, 1)
    r1_pos = np.clip(r1, 0.0, 0.95)
    bartlett_factor = float(np.mean((1.0 + r1_pos ** 2) / np.maximum(1.0 - r1_pos ** 2, 1e-6)))
    t_eff = max(float(T) / max(bartlett_factor, 1.0), float(N + 4))

    corr = (Z.T @ Z) / float(T - 1)
    np.fill_diagonal(corr, 1.0)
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


def evaluate_inferred_graph(adj_hat: np.ndarray, adj_true: np.ndarray, dist_true: np.ndarray) -> dict[str, Any]:
    n = adj_true.shape[0]
    iu, ju = np.triu_indices(n, k=1)
    yt = adj_true[iu, ju]
    yp = adj_hat[iu, ju]
    tp = int(np.sum((yt == 1) & (yp == 1)))
    fp = int(np.sum((yt == 0) & (yp == 1)))
    fn = int(np.sum((yt == 1) & (yp == 0)))
    f1 = float(2 * tp / (2 * tp + fp + fn)) if (2 * tp + fp + fn) > 0 else 0.0
    recall = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
    precision = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0

    G_hat = nx.from_numpy_array(adj_hat)
    connected = nx.is_connected(G_hat)
    if connected:
        dist_hat = all_pairs_dist(adj_hat).astype(np.float64)
        rho_s = float(spearmanr(dist_true[iu, ju], dist_hat[iu, ju]).statistic)
        mean_d_hat = float(dist_hat[iu, ju].mean())
        diam_hat = int(dist_hat.max())
    else:
        rho_s = 0.0
        mean_d_hat = float("nan")
        diam_hat = -1

    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "f1": f1,
        "recall": recall,
        "precision": precision,
        "connected": bool(connected),
        "rho_s": rho_s,
        "mean_dist_hat": mean_d_hat,
        "diam_hat": diam_hat,
        "mean_dist_true": float(dist_true[iu, ju].mean()),
        "diam_true": int(dist_true.max()),
    }


def bootstrap_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = N_BOOT) -> tuple[float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    arr = arr[np.isfinite(arr)]
    if len(arr) == 0:
        return (float("nan"), float("nan"))
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return (float(lo), float(hi))


def summarize_group(df: pd.DataFrame, cols: list[str], rng: np.random.Generator) -> dict[str, Any]:
    out: dict[str, Any] = {"count": int(len(df))}
    for c in cols:
        vals = df[c].to_numpy(dtype=np.float64)
        ci = bootstrap_ci(vals, rng)
        out[f"{c}_mean"] = float(np.nanmean(vals))
        out[f"{c}_ci95"] = [ci[0], ci[1]]
        out[f"{c}_min"] = float(np.nanmin(vals))
        out[f"{c}_max"] = float(np.nanmax(vals))
    return out


# ---------------------------------------------------------------------------
# 4. Main Experiment Runner
# ---------------------------------------------------------------------------

def main() -> None:
    full_speed()
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ss = np.random.SeedSequence(SEED_ROOT)
    ss_rrg, ss_a, ss_b, ss_c = ss.spawn(4)

    print("[EXP-047] Loading 48 archived EXP-046 graphs & generating 24 fresh matched bipartite RRG-4 controls...")
    graphs = load_substrates(ss_rrg)

    # Save freshly generated RRG-4 controls for 100% independent verification
    rrg_save = {g["graph_id"]: g["adj"] for g in graphs if g["group"] == "matched_bip_rrg4"}
    np.savez_compressed(OUT_DIR / "graphs_rrg4.npz", **rrg_save)

    # --- PART A: Blind Local AF Heat-Bath Metric Recovery ---
    print(f"[EXP-047] Part A: Blind AF heat-bath recovery on {len(graphs)} permuted graphs (beta={BETA_PART_A}, T=16000, thin=6)...")
    a_streams = ss_a.spawn(len(graphs))
    part_a_rows: list[dict[str, Any]] = []
    for idx, g in enumerate(graphs):
        rng = np.random.default_rng(a_streams[idx])
        n = g["n"]
        perm = rng.permutation(n).astype(np.int32)
        adj_perm = permute_adj(g["adj"], perm)
        ptr_p, nbr_p = adj_to_csr(adj_perm)
        seed_u64 = np.uint64(rng.integers(1, 2**63 - 1))
        spins_perm = _af_heatbath_samples_numba(ptr_p, nbr_p, BETA_PART_A, 400, 16000, 6, seed_u64)
        adj_hat_perm = blind_precision_bonferroni_graph(spins_perm, alpha=0.05)
        adj_hat = unpermute_adjacency(adj_hat_perm, perm)
        ev = evaluate_inferred_graph(adj_hat, g["adj"], g["dist"])
        part_a_rows.append(
            {
                "graph_id": g["graph_id"],
                "group": g["group"],
                "n": n,
                "seed": g["seed"],
                "a01_class": g["a01_class"],
                **ev,
            }
        )
    df_a = pd.DataFrame(part_a_rows)

    # --- PART B: Double Critical Crossover (2D Ising vs Bethe RRG-4) ---
    print(f"[EXP-047] Part B: Double critical crossover on {len(graphs)} graphs x 2 couplings (144 Wolff chains)...")
    b_streams = ss_b.spawn(len(graphs) * 2)
    part_b_rows: list[dict[str, Any]] = []
    b_idx = 0
    for g in graphs:
        n = g["n"]
        for beta_name, beta_val in (("beta_2d", BETA_2D_CRIT), ("beta_rrg4", BETA_RRG4_CRIT)):
            rng = np.random.default_rng(b_streams[b_idx])
            b_idx += 1
            seed_u64 = np.uint64(rng.integers(1, 2**63 - 1))
            spins = _wolff_fm_samples_numba(g["ptr"], g["nbr"], beta_val, 400, 10000, 3, seed_u64)
            m = spins.mean(axis=1, dtype=np.float64)
            abs_m = np.abs(m)
            m2 = float(np.mean(m ** 2))
            m4 = float(np.mean(m ** 4))
            m1 = float(np.mean(abs_m))
            u4 = float(1.0 - m4 / (3.0 * max(m2 * m2, 1e-18)))
            chi_full = float(n * beta_val * m2)
            chi_conn = float(n * beta_val * max(m2 - m1 * m1, 0.0))
            teff = first_zero_sokal_teff(abs_m)
            part_b_rows.append(
                {
                    "graph_id": g["graph_id"],
                    "group": g["group"],
                    "n": n,
                    "seed": g["seed"],
                    "a01_class": g["a01_class"],
                    "beta_name": beta_name,
                    "beta": beta_val,
                    "teff_abs_m": teff,
                    "abs_m": m1,
                    "U4": u4,
                    "chi_full": chi_full,
                    "chi_conn": chi_conn,
                }
            )
    df_b = pd.DataFrame(part_b_rows)

    # --- PART C: Coordinate-Free Bijective Bipartite Graph CA ---
    bip_graphs = [g for g in graphs if g["color"] is not None]
    assert len(bip_graphs) == 48, f"Expected 48 bipartite graphs, got {len(bip_graphs)}"
    print(f"[EXP-047] Part C: Bijective bipartite graph CA on {len(bip_graphs)} graphs x 16 seeds (768 runs)...")
    c_streams = ss_c.spawn(len(bip_graphs))
    part_c_rows: list[dict[str, Any]] = []
    curve_rows: list[dict[str, Any]] = []
    movie_traces: dict[str, Any] = {}
    n_ca_seeds = 16

    for idx, g in enumerate(bip_graphs):
        rng = np.random.default_rng(c_streams[idx])
        n = g["n"]
        nb4 = np.array([np.flatnonzero(g["adj"][u]) for u in range(n)], dtype=np.int32)
        assert nb4.shape == (n, 4), f"Non-4-regular bipartite graph {g['graph_id']}"
        color = g["color"]
        dist = g["dist"]

        tot_rev_err = 0
        tot_lc_viol = 0
        max_exact_out_dens = 0.0
        fdmg3_list: list[float] = []
        t25_list: list[float] = []
        hecho_list: list[float] = []
        out_dens_list: list[float] = []
        dmg_curve = np.zeros(17, dtype=np.float64)

        for s_i in range(n_ca_seeds):
            s0 = (rng.random(n) < 0.50).astype(np.uint8)
            s_f = evolve_bipartite_ca(s0, nb4, color, 40, 0, False)
            s_r = evolve_bipartite_ca(s_f, nb4, color, 40, 39, True)
            s_b = evolve_bipartite_ca(s0, nb4, color, 40, -1, True)
            s_ret = evolve_bipartite_ca(s_b, nb4, color, 40, -40, False)
            tot_rev_err += int(np.sum(s_r != s0)) + int(np.sum(s_ret != s0))

            x0 = int(rng.integers(0, n))
            rmax, mass = bipartite_ca_damage_profile(s0, x0, nb4, color, dist[x0], 16)
            for t in range(17):
                if int(rmax[t]) > t:
                    tot_lc_viol += 1
            frac = mass.astype(np.float64) / float(n)
            dmg_curve += frac / float(n_ca_seeds)
            fdmg3_list.append(float(frac[3]))
            hits = np.flatnonzero(frac >= 0.25)
            t25_list.append(float(hits[0]) if len(hits) > 0 else 17.0)

            # Capture exact seed-0 movie trace for the flagship N=48 compact crystal vs matched RRG-4
            if s_i == 0 and g["graph_id"] in ("local_zsw_8w_eta20_N48_s5", "matched_bip_rrg4_N48_s5"):
                a_cur = s0.copy()
                b_cur = s0.copy()
                b_cur[x0] ^= np.uint8(1)
                frames_diff = []
                for t in range(17):
                    diff = (a_cur != b_cur).astype(np.uint8)
                    frames_diff.append(
                        {
                            "t": t,
                            "diff": diff.tolist(),
                            "mass": int(diff.sum()),
                            "r_max": int(dist[x0, diff == 1].max()) if diff.sum() > 0 else 0,
                        }
                    )
                    if t < 16:
                        a_cur = _bipartite_ca_step_numba(a_cur, nb4, color, t & 1)
                        b_cur = _bipartite_ca_step_numba(b_cur, nb4, color, t & 1)
                G_nx = nx.from_numpy_array(g["adj"])
                movie_traces[g["graph_id"]] = {
                    "graph_id": g["graph_id"],
                    "group": g["group"],
                    "a01_class": g["a01_class"],
                    "n": n,
                    "x0": x0,
                    "s0": s0.tolist(),
                    "color": color.tolist(),
                    "edges": [[int(u), int(v)] for u, v in sorted(G_nx.edges())],
                    "positions": np.round(positions(G_nx), 5).tolist(),
                    "frames": frames_diff,
                }

            # Coordinate-free Loschmidt echo (t = 24) on geodesic ball d(x0, v) <= 2
            ball_mask = dist[x0] <= 2
            s_ball = ball_mask.astype(np.uint8)
            s_fwd = evolve_bipartite_ca(s_ball, nb4, color, 24, 0, False)
            s_ex = evolve_bipartite_ca(s_fwd, nb4, color, 24, 23, True)
            ex_out = float(s_ex[~ball_mask].mean()) if np.any(~ball_mask) else 0.0
            if ex_out > max_exact_out_dens:
                max_exact_out_dens = ex_out
            tot_rev_err += int(np.sum(s_ex != s_ball))

            s_pert = s_fwd.copy()
            s_pert[x0] ^= np.uint8(1)
            s_ec = evolve_bipartite_ca(s_pert, nb4, color, 24, 23, True)
            hecho_list.append(float(np.mean(s_ec != s_ball)))
            out_dens_list.append(float(s_ec[~ball_mask].mean()) if np.any(~ball_mask) else 0.0)

        part_c_rows.append(
            {
                "graph_id": g["graph_id"],
                "group": g["group"],
                "n": n,
                "seed": g["seed"],
                "a01_class": g["a01_class"],
                "total_rev_errors": tot_rev_err,
                "total_lc_violations": tot_lc_viol,
                "max_exact_out_density": max_exact_out_dens,
                "f_dmg_t3": float(np.mean(fdmg3_list)),
                "t_25": float(np.mean(t25_list)),
                "echo_hamming": float(np.mean(hecho_list)),
                "echo_out_density": float(np.mean(out_dens_list)),
            }
        )
        for t in range(17):
            curve_rows.append({"graph_id": g["graph_id"], "group": g["group"], "n": n, "t": t, "dmg_frac": float(dmg_curve[t])})

    df_c = pd.DataFrame(part_c_rows)
    df_c_curves = pd.DataFrame(curve_rows)

    # --- Aggregate & Evaluate Pre-Registered Gates (Deterministic Bootstrap RNG) ---
    boot_rng = np.random.default_rng(BOOT_SEED)
    groups_all = ("exp046_crystal", "exp046_defect", "exp046_null_j0", "matched_bip_rrg4")
    groups_bip = ("exp046_crystal", "exp046_defect", "matched_bip_rrg4")

    sum_a: dict[str, Any] = {}
    for grp in groups_all:
        for n in (36, 48):
            sub = df_a[(df_a["group"] == grp) & (df_a["n"] == n)]
            sum_a[f"{grp}_{n}"] = summarize_group(sub, ["f1", "recall", "precision", "rho_s", "mean_dist_hat", "mean_dist_true"], boot_rng)
            sum_a[f"{grp}_{n}"]["connected_count"] = int(sub["connected"].sum())

    sum_b: dict[str, Any] = {}
    for grp in groups_all:
        for bname in ("beta_2d", "beta_rrg4"):
            for n in (36, 48):
                sub = df_b[(df_b["group"] == grp) & (df_b["beta_name"] == bname) & (df_b["n"] == n)]
                sum_b[f"{grp}_{bname}_{n}"] = summarize_group(sub, ["teff_abs_m", "abs_m", "U4", "chi_full", "chi_conn"], boot_rng)

    sum_c: dict[str, Any] = {}
    for grp in groups_bip:
        for n in (36, 48):
            sub = df_c[(df_c["group"] == grp) & (df_c["n"] == n)]
            sum_c[f"{grp}_{n}"] = summarize_group(sub, ["f_dmg_t3", "t_25", "echo_hamming", "echo_out_density"], boot_rng)

    # Gate H084a
    cryst_a = df_a[df_a["group"] == "exp046_crystal"]
    overall_cryst_recall = float(cryst_a["tp"].sum() / max(cryst_a["tp"].sum() + cryst_a["fn"].sum(), 1))
    g1 = bool(
        all(sum_a[f"exp046_crystal_{n}"]["f1_mean"] >= 0.97 for n in (36, 48))
        and all(sum_a[f"exp046_crystal_{n}"]["rho_s_mean"] >= 0.97 for n in (36, 48))
        and int(cryst_a["connected"].sum()) == 15
        and overall_cryst_recall >= 0.995
    )
    g2 = bool(
        all(sum_a[f"exp046_crystal_{n}"]["mean_dist_hat_ci95"][0] > sum_a[f"matched_bip_rrg4_{n}"]["mean_dist_hat_ci95"][1] for n in (36, 48))
        and all(sum_a[f"exp046_crystal_{n}"]["mean_dist_hat_ci95"][0] > sum_a[f"exp046_null_j0_{n}"]["mean_dist_hat_ci95"][1] for n in (36, 48))
        and sum_a["exp046_crystal_48"]["mean_dist_hat_ci95"][0] > sum_a["exp046_crystal_36"]["mean_dist_hat_ci95"][1]
    )
    h084a_pass = bool(g1 and g2)

    # Gate H084b
    min_teff = float(df_b["teff_abs_m"].min())
    g3 = bool(min_teff >= 100.0 and len(df_b) == 144)
    chi_ratio_48 = sum_b["exp046_crystal_beta_2d_48"]["chi_conn_mean"] / sum_b["matched_bip_rrg4_beta_2d_48"]["chi_conn_mean"]
    g4 = bool(
        all(0.57 <= sum_b[f"exp046_crystal_beta_2d_{n}"]["U4_mean"] <= 0.635 for n in (36, 48))
        and all(sum_b[f"exp046_crystal_beta_2d_{n}"]["U4_mean"] < sum_b[f"matched_bip_rrg4_beta_2d_{n}"]["U4_mean"] for n in (36, 48))
        and sum_b["exp046_crystal_beta_2d_48"]["U4_ci95"][1] < sum_b["matched_bip_rrg4_beta_2d_48"]["U4_ci95"][0]
        and sum_b["exp046_crystal_beta_2d_48"]["chi_conn_ci95"][0] > sum_b["exp046_crystal_beta_2d_36"]["chi_conn_ci95"][1]
        and all(sum_b[f"exp046_crystal_beta_2d_{n}"]["chi_conn_ci95"][0] > sum_b[f"matched_bip_rrg4_beta_2d_{n}"]["chi_conn_ci95"][1] for n in (36, 48))
        and all(sum_b[f"exp046_crystal_beta_2d_{n}"]["chi_conn_ci95"][0] > sum_b[f"exp046_null_j0_beta_2d_{n}"]["chi_conn_ci95"][1] for n in (36, 48))
        and chi_ratio_48 >= 1.35
        and (sum_b["exp046_crystal_beta_2d_36"]["U4_mean"] - sum_b["exp046_crystal_beta_rrg4_36"]["U4_mean"]) >= 0.16
        and (sum_b["exp046_crystal_beta_2d_48"]["U4_mean"] - sum_b["exp046_crystal_beta_rrg4_48"]["U4_mean"]) >= 0.20
        and sum_b["exp046_crystal_beta_rrg4_48"]["U4_ci95"][1] < sum_b["matched_bip_rrg4_beta_rrg4_48"]["U4_ci95"][0]
    )
    h084b_pass = bool(g3 and g4)

    # Gate H084c
    tot_rev_all = int(df_c["total_rev_errors"].sum())
    tot_lc_all = int(df_c["total_lc_violations"].sum())
    max_ex_out = float(df_c[df_c["group"] == "exp046_crystal"]["max_exact_out_density"].max())
    g5 = bool(tot_rev_all == 0 and tot_lc_all == 0 and len(df_c) == 48)
    g6 = bool(
        sum_c["exp046_crystal_48"]["f_dmg_t3_ci95"][1] < sum_c["matched_bip_rrg4_48"]["f_dmg_t3_ci95"][0]
        and sum_c["exp046_crystal_48"]["t_25_ci95"][0] > sum_c["matched_bip_rrg4_48"]["t_25_ci95"][1]
        and sum_c["exp046_crystal_36"]["f_dmg_t3_mean"] < sum_c["matched_bip_rrg4_36"]["f_dmg_t3_mean"]
        and sum_c["exp046_crystal_36"]["t_25_mean"] > sum_c["matched_bip_rrg4_36"]["t_25_mean"]
        and sum_c["exp046_crystal_48"]["t_25_ci95"][0] > sum_c["exp046_crystal_36"]["t_25_ci95"][1]
    )
    g7 = bool(
        max_ex_out == 0.0
        and all(
            sum_c[f"exp046_crystal_{n}"]["echo_hamming_mean"] >= 0.35
            and sum_c[f"exp046_crystal_{n}"]["echo_out_density_mean"] >= 0.35
            for n in (36, 48)
        )
    )
    h084c_pass = bool(g5 and g6 and g7)

    elapsed = round(time.perf_counter() - t0, 2)
    summary = {
        "experiment": "EXP-047",
        "seed_root": SEED_ROOT,
        "boot_seed": BOOT_SEED,
        "elapsed_seconds": elapsed,
        "n_graphs": {
            "exp046_crystal": 15,
            "exp046_defect": 9,
            "exp046_null_j0": 24,
            "matched_bip_rrg4": 24,
            "total": len(graphs),
        },
        "overall_crystal_f1": float(cryst_a["f1"].mean()),
        "overall_crystal_recall": overall_cryst_recall,
        "overall_crystal_rho_s": float(cryst_a["rho_s"].mean()),
        "min_wolff_teff_all_144": min_teff,
        "chi_conn_ratio_48_crystal_vs_rrg4": float(chi_ratio_48),
        "total_ca_rev_errors": tot_rev_all,
        "total_ca_lc_violations": tot_lc_all,
        "max_exact_out_density_crystal": max_ex_out,
        "part_a_metric": sum_a,
        "part_b_criticality": sum_b,
        "part_c_causal_ca": sum_c,
        "gates": {
            "H084a_g1_blind_recovery": g1,
            "H084a_g2_blind_geometric_separation": g2,
            "H084a_pass": h084a_pass,
            "H084b_g3_equilibration": g3,
            "H084b_g4_double_crossover": g4,
            "H084b_pass": h084b_pass,
            "H084c_g5_exact_reversibility_and_lightcone": g5,
            "H084c_g6_causal_cone_separation": g6,
            "H084c_g7_loschmidt_echo": g7,
            "H084c_pass": h084c_pass,
            "all_3_gates_pass": bool(h084a_pass and h084b_pass and h084c_pass),
        },
    }

    df_a.to_csv(OUT_DIR / "part_a_metric.csv", index=False)
    df_b.to_csv(OUT_DIR / "part_b_criticality.csv", index=False)
    df_c.to_csv(OUT_DIR / "part_c_causal_ca.csv", index=False)
    df_c_curves.groupby(["group", "n", "t"])["dmg_frac"].mean().reset_index().to_csv(OUT_DIR / "part_c_damage_curves.csv", index=False)
    save_json(OUT_DIR / "wave_movie_data.json", {"experiment": "EXP-047", "traces": movie_traces})
    save_json(OUT_DIR / "summary.json", summary)
    save_json(OUT_DIR / "provenance.json", collect_provenance({"experiment": "EXP-047", "seed_root": SEED_ROOT}))

    print(
        f"\n[EXP-047] Completed in {elapsed:.2f}s | crystal F1={summary['overall_crystal_f1']:.4f}, "
        f"recall={overall_cryst_recall:.4f}, rho_S={summary['overall_crystal_rho_s']:.4f} | "
        f"min_teff={min_teff:.1f} | chi48_ratio={chi_ratio_48:.3f} | rev_err={tot_rev_all}, lc_viol={tot_lc_all}"
    )
    print(json.dumps(summary["gates"], indent=2))


if __name__ == "__main__":
    main()
