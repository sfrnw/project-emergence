"""Run EXP-001f (H043a & H043b): Multi-Lag Autocorrelation-Robust FWER Graph Recovery.

Pre-registered in experiments/EXP-001f/SPECIFICATION.md (commit df99cd3).
Compares legacy lag-1 Bartlett precision against:
  1. Politis-White Adaptive Flat-Top Multi-Lag Precision Bonferroni (flattop_pw_precision_bonf)
  2. Parameter-Free Circular-Shift Westfall-Young Max-Stat FWER (circular_shift_precision_fwer)
across 4 global nulls (iid, AR(1) phi=0.70, oscillatory AR(2), sticky noisy-HMM) and 6 graph regimes
(2 disconnected periodic Wolff Ising grids, 3 connected Wolff Ising topologies, and 1 temporally sticky
noisy-HMM coupled 2D Gaussian MRF).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import sys
import time
from typing import Any

import networkx as nx
import numpy as np
from numba import njit
import pandas as pd
from scipy.stats import norm, spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.agent_network import generate_graph, simulate_wolff_ising

OUT = ROOT / "results" / "EXP-001f"


# ---------------------------------------------------------------------------
# 1. Collision-Free Seed Schedule
# ---------------------------------------------------------------------------

def stream(regime_id: int, n: int, seed: int, slot: int) -> int:
    return int(np.random.SeedSequence([106, regime_id, n, seed, slot]).generate_state(1)[0])


def validate_seeds() -> int:
    configs = [
        (1, 64, 30),   # null_iid
        (2, 64, 30),   # null_ar1_phi70
        (3, 64, 30),   # null_ar2_osc
        (4, 64, 30),   # null_noisy_hmm
        (5, 32, 15),   # disjoint_2x_grid4x4
        (6, 64, 15),   # disjoint_4x_grid4x4
        (7, 64, 15),   # connected_ising_2d
        (8, 64, 15),   # connected_ising_tree
        (9, 64, 15),   # connected_ising_regular4
        (10, 64, 15),  # connected_gauss_hmm_2d
    ]
    vals = []
    for rid, n, n_seeds in configs:
        for s in range(n_seeds):
            for slot in (0, 1, 2):
                vals.append(stream(rid, n, s, slot))
    if min(vals) <= 60000 or len(vals) != len(set(vals)):
        raise ValueError("Seed collision or low seed detected in EXP-001f")
    return len(vals)


# ---------------------------------------------------------------------------
# 2. Precision Partial Correlation & Three Estimators (Zero Forced Edges)
# ---------------------------------------------------------------------------

def standardize_history(history: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    X = history.astype(np.float64)
    Xc = X - X.mean(axis=0, keepdims=True)
    std = np.std(Xc, axis=0)
    valid = std > 1e-12
    Xs = np.zeros_like(Xc)
    Xs[:, valid] = Xc[:, valid] / std[None, valid]
    return Xs, valid


def partial_corr_from_standardized(Xs: np.ndarray, valid: np.ndarray, ridge: float = 1e-4) -> np.ndarray:
    T, N = Xs.shape
    corr = (Xs.T @ Xs) / float(T)
    corr_reg = (1.0 - ridge) * corr + ridge * np.eye(N)
    prec = np.linalg.inv(corr_reg)
    d = np.sqrt(np.maximum(np.diag(prec), 1e-12))
    r_mat = -prec / np.outer(d, d)
    r_mat = 0.5 * (r_mat + r_mat.T)
    np.fill_diagonal(r_mat, 0.0)
    if not np.all(valid):
        r_mat[~valid, :] = 0.0
        r_mat[:, ~valid] = 0.0
    return r_mat


def _build_graph_from_mask(N: int, r_mat: np.ndarray, keep_triu: np.ndarray) -> nx.Graph:
    G = nx.Graph()
    G.add_nodes_from(range(N))
    iu, iv = np.triu_indices(N, 1)
    for u, v in zip(iu[keep_triu].tolist(), iv[keep_triu].tolist()):
        G.add_edge(u, v, weight=float(abs(r_mat[u, v])))
    return G


def reconstruct_bartlett_lag1_legacy(
    history: np.ndarray,
    alpha: float = 0.05,
    ridge: float = 1e-4,
) -> tuple[nx.Graph, dict[str, float]]:
    """Legacy EXP-001e lag-1 Bartlett Fisher-z Bonferroni precision estimator."""
    T, N = history.shape
    Xs, valid = standardize_history(history)
    r_mat = partial_corr_from_standardized(Xs, valid, ridge=ridge)

    cov1 = np.mean(Xs[:-1] * Xs[1:], axis=0)
    phi = np.clip(cov1, -0.95, 0.95)
    phi[~valid] = 0.0
    prod = np.clip(np.abs(np.outer(phi, phi)), 0.0, 0.95)
    vif = (1.0 + prod) / (1.0 - prod)

    t_eff = float(T) / vif
    dof = np.maximum(t_eff - float(N) - 1.0, 1.0)
    z_mat = np.sqrt(dof) * np.arctanh(np.clip(np.abs(r_mat), 0.0, 1.0 - 1e-12))
    n_pairs = N * (N - 1) // 2
    z_crit = float(norm.isf(alpha / (2.0 * max(n_pairs, 1))))

    iu, iv = np.triu_indices(N, 1)
    keep = z_mat[iu, iv] >= z_crit
    G = _build_graph_from_mask(N, r_mat, keep)
    meta = {
        "mean_vif": float(np.mean(vif[iu, iv])),
        "mean_bandwidth": 1.0,
        "threshold_stat": z_crit,
    }
    return G, meta


def sample_acf_fft(Xs: np.ndarray, max_lag: int) -> np.ndarray:
    """Exact biased (1/T) sample autocorrelation across lags 0..max_lag via zero-padded FFT."""
    T, N = Xs.shape
    n_fft = 1 << (2 * T - 1).bit_length()
    F = np.fft.rfft(Xs, n=n_fft, axis=0)
    acf = np.fft.irfft(F * np.conj(F), n=n_fft, axis=0)[: max_lag + 1] / float(T)
    return acf


@njit
def _politis_white_flattop_vif(acf: np.ndarray, T: int, max_lag: int) -> tuple[np.ndarray, np.ndarray]:
    """Politis-White (2004) adaptive flat-top kernel multi-lag pairwise VIF matrix."""
    N = acf.shape[1]
    c_T = 2.0 * math.sqrt(math.log(float(T)) / float(T))
    K_T = 5
    half_cap = max_lag // 2
    bw = np.zeros(N, dtype=np.int32)

    for i in range(N):
        m_hat = half_cap
        for m in range(0, half_cap - K_T + 1):
            all_small = True
            for k in range(1, K_T + 1):
                if abs(acf[m + k, i]) >= c_T:
                    all_small = False
                    break
            if all_small:
                m_hat = m
                break
        bw[i] = 2 * m_hat

    vif = np.ones((N, N), dtype=np.float64)
    for i in range(N):
        for j in range(i + 1, N):
            M = bw[i] if bw[i] >= bw[j] else bw[j]
            if M > max_lag:
                M = max_lag
            s = 1.0
            if M > 0:
                half_M = 0.5 * float(M)
                for lag in range(1, M + 1):
                    if lag <= half_M:
                        w = 1.0
                    else:
                        w = 2.0 * (1.0 - float(lag) / float(M))
                    if w > 0.0:
                        s += 2.0 * w * acf[lag, i] * acf[lag, j]
            if s < 1.0:
                s = 1.0
            vif[i, j] = s
            vif[j, i] = s
    return vif, bw


def reconstruct_flattop_pw_precision_bonf(
    history: np.ndarray,
    alpha: float = 0.05,
    ridge: float = 1e-4,
) -> tuple[nx.Graph, dict[str, float]]:
    """Politis-White adaptive flat-top multi-lag precision Bonferroni estimator (strictly permutation-equivariant)."""
    T, N = history.shape
    Xs, valid = standardize_history(history)
    r_mat = partial_corr_from_standardized(Xs, valid, ridge=ridge)

    max_lag = max(10, T // 10)
    acf = sample_acf_fft(Xs, max_lag=max_lag)
    vif, bw = _politis_white_flattop_vif(acf, T, max_lag)

    t_eff = float(T) / vif
    dof = np.maximum(t_eff - float(N) - 1.0, 1.0)
    z_mat = np.sqrt(dof) * np.arctanh(np.clip(np.abs(r_mat), 0.0, 1.0 - 1e-12))
    n_pairs = N * (N - 1) // 2
    z_crit = float(norm.isf(alpha / (2.0 * max(n_pairs, 1))))

    iu, iv = np.triu_indices(N, 1)
    keep = z_mat[iu, iv] >= z_crit
    G = _build_graph_from_mask(N, r_mat, keep)
    meta = {
        "mean_vif": float(np.mean(vif[iu, iv])),
        "mean_bandwidth": float(np.mean(bw)),
        "threshold_stat": z_crit,
    }
    return G, meta


@njit
def _circular_shift_columns(Xs: np.ndarray, shifts: np.ndarray, out: np.ndarray) -> None:
    T, N = Xs.shape
    for j in range(N):
        sh = shifts[j]
        for t in range(T):
            src = t - sh
            if src < 0:
                src += T
            out[t, j] = Xs[src, j]


def reconstruct_circular_shift_precision_fwer(
    history: np.ndarray,
    perm_seed: int,
    alpha: float = 0.05,
    ridge: float = 1e-4,
    n_shifts: int = 199,
) -> tuple[nx.Graph, dict[str, float]]:
    """Parameter-free circular-shift Westfall-Young max-stat FWER precision estimator."""
    T, N = history.shape
    Xs, valid = standardize_history(history)
    r_mat = partial_corr_from_standardized(Xs, valid, ridge=ridge)

    rng = np.random.default_rng(perm_seed)
    all_shifts = rng.integers(0, T, size=(n_shifts, N), dtype=np.int64)
    X_buf = np.empty_like(Xs)
    iu, iv = np.triu_indices(N, 1)
    eye_r = ridge * np.eye(N, dtype=np.float64)
    one_m_r = 1.0 - ridge
    inv_T = 1.0 / float(T)

    max_stats = np.empty(n_shifts, dtype=np.float64)
    for b in range(n_shifts):
        _circular_shift_columns(Xs, all_shifts[b], X_buf)
        corr = (X_buf.T @ X_buf) * inv_T
        corr_reg = one_m_r * corr + eye_r
        prec = np.linalg.inv(corr_reg)
        inv_d = 1.0 / np.sqrt(np.maximum(np.diag(prec), 1e-12))
        # Standardized partial correlation off-diagonals
        pcorr = np.abs(prec) * np.outer(inv_d, inv_d)
        if not np.all(valid):
            pcorr[~valid, :] = 0.0
            pcorr[:, ~valid] = 0.0
        max_stats[b] = float(np.max(pcorr[iu, iv]))

    max_stats.sort()
    # Exact finite-sample order statistic: ceil((1 - alpha) * (B + 1))-th smallest (1-indexed -> -1 for 0-indexed)
    k_idx = min(n_shifts - 1, max(0, int(math.ceil((1.0 - alpha) * (n_shifts + 1))) - 1))
    q_crit = float(max_stats[k_idx])

    keep = np.abs(r_mat[iu, iv]) > q_crit
    G = _build_graph_from_mask(N, r_mat, keep)
    meta = {
        "mean_vif": float("nan"),
        "mean_bandwidth": float(n_shifts),
        "threshold_stat": q_crit,
    }
    return G, meta


# ---------------------------------------------------------------------------
# 3. Data Generators (4 Global Nulls + 6 Disconnected/Connected Graph Regimes)
# ---------------------------------------------------------------------------

def sim_null_iid(N: int, T: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.choice(np.array([-1.0, 1.0]), size=(T, N))


def sim_null_ar1_binary(N: int, T: int, seed: int, phi: float = 0.70, burn: int = 200) -> np.ndarray:
    rng = np.random.default_rng(seed)
    p_stay = 0.5 * (1.0 + phi)
    total = T + burn
    x = np.empty((total, N), dtype=np.float64)
    x[0] = rng.choice(np.array([-1.0, 1.0]), size=N)
    stays = rng.random((total - 1, N)) < p_stay
    for t in range(1, total):
        x[t] = np.where(stays[t - 1], x[t - 1], -x[t - 1])
    return x[burn:]


def sim_null_ar2_osc(N: int, T: int, seed: int, a1: float = 1.2, a2: float = -0.65, burn: int = 400) -> np.ndarray:
    rng = np.random.default_rng(seed)
    total = T + burn
    eps = rng.standard_normal((total, N))
    x = np.zeros((total, N), dtype=np.float64)
    x[0] = eps[0]
    x[1] = a1 * x[0] + eps[1]
    for t in range(2, total):
        x[t] = a1 * x[t - 1] + a2 * x[t - 2] + eps[t]
    return x[burn:]


def sim_null_noisy_hmm(N: int, T: int, seed: int, p_flip: float = 0.01, p_obs_flip: float = 0.20, burn: int = 400) -> np.ndarray:
    """Role 6's exact Session 13 killer null: sticky 2-state latent Markov (rho=0.98) + 20% obs flips."""
    rng = np.random.default_rng(seed)
    total = T + burn
    z = np.empty((total, N), dtype=np.float64)
    z[0] = rng.choice(np.array([-1.0, 1.0]), size=N)
    flips = rng.random((total - 1, N)) < p_flip
    for t in range(1, total):
        z[t] = np.where(flips[t - 1], -z[t - 1], z[t - 1])
    z_out = z[burn:]
    obs_flips = rng.random((T, N)) < p_obs_flip
    return np.where(obs_flips, -z_out, z_out)


def make_disjoint_periodic_grids(n_comp: int, side: int) -> nx.Graph:
    G = nx.Graph()
    offset = 0
    for _ in range(n_comp):
        sub = nx.grid_2d_graph(side, side, periodic=True)
        mapping = {node: offset + idx for idx, node in enumerate(sorted(sub.nodes()))}
        sub = nx.relabel_nodes(sub, mapping)
        G = nx.union(G, sub)
        offset += side * side
    return G


def sim_connected_gauss_hmm_2d(side: int, T: int, seed: int, rho: float = 0.96, coupling: float = 0.18, sigma_obs: float = 0.50, burn: int = 400) -> tuple[nx.Graph, np.ndarray]:
    """Temporally sticky noisy-HMM coupled 2D Gaussian MRF."""
    N = side * side
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(side, side, periodic=False), ordering="sorted")
    A = nx.to_numpy_array(G, nodelist=range(N), dtype=np.float64)
    Omega = np.eye(N) - coupling * A
    eigvals = np.linalg.eigvalsh(Omega)
    assert eigvals.min() > 0.1, f"Omega not PD: min eig={eigvals.min()}"
    Sigma = np.linalg.inv(Omega)
    L_chol = np.linalg.cholesky(Sigma)

    rng = np.random.default_rng(seed)
    total = T + burn
    eta = rng.standard_normal((total, N)) @ L_chol.T
    scale = math.sqrt(1.0 - rho * rho)
    Z = np.empty((total, N), dtype=np.float64)
    Z[0] = eta[0]
    for t in range(1, total):
        Z[t] = rho * Z[t - 1] + scale * eta[t]
    X = Z[burn:] + sigma_obs * rng.standard_normal((T, N))
    return G, X


# ---------------------------------------------------------------------------
# 4. Graph Recovery Evaluation Metrics
# ---------------------------------------------------------------------------

def evaluate_graph_recovery(G_true: nx.Graph, G_hat: nx.Graph) -> dict[str, Any]:
    N = G_true.number_of_nodes()
    true_edges = {tuple(sorted(e)) for e in G_true.edges()}
    hat_edges = {tuple(sorted(e)) for e in G_hat.edges()}

    tp = len(true_edges & hat_edges)
    fp = len(hat_edges - true_edges)
    fn = len(true_edges - hat_edges)
    prec = tp / (tp + fp) if (tp + fp) > 0 else (1.0 if len(true_edges) == 0 else 0.0)
    rec = tp / (tp + fn) if (tp + fn) > 0 else 1.0
    f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else (1.0 if len(true_edges) == 0 and len(hat_edges) == 0 else 0.0)

    # Exact vertex partition equality (NOT merely component count!)
    true_parts = {frozenset(c) for c in nx.connected_components(G_true)}
    hat_parts = {frozenset(c) for c in nx.connected_components(G_hat)}
    exact_partition = int(true_parts == hat_parts)

    # Count false cross-component bridges and 2-hop false positives
    comp_id = {}
    for cid, comp in enumerate(nx.connected_components(G_true)):
        for v in comp:
            comp_id[v] = cid
    cross_comp_fp = 0
    two_hop_fp = 0
    if fp > 0 and len(true_edges) > 0:
        sp_true = dict(nx.all_pairs_shortest_path_length(G_true))
        for u, v in (hat_edges - true_edges):
            if comp_id[u] != comp_id[v]:
                cross_comp_fp += 1
            elif sp_true[u].get(v, 999) == 2:
                two_hop_fp += 1
    elif fp > 0:
        cross_comp_fp = fp  # Global null: every vertex is its own component

    # Geodesic Spearman correlation on connected true pairs
    rho_s = float("nan")
    if len(true_edges) > 0 and nx.is_connected(G_true):
        sp_t = dict(nx.all_pairs_shortest_path_length(G_true))
        sp_h = dict(nx.all_pairs_shortest_path_length(G_hat))
        d_true = []
        d_hat = []
        for u in range(N):
            for v in range(u + 1, N):
                if v in sp_h[u]:
                    d_true.append(sp_t[u][v])
                    d_hat.append(sp_h[u][v])
        if len(d_true) >= 10 and np.std(d_hat) > 0 and np.std(d_true) > 0:
            rho_s = float(spearmanr(d_true, d_hat).statistic)
        else:
            rho_s = 0.0

    return {
        "n_true_edges": len(true_edges),
        "n_hat_edges": len(hat_edges),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "fwer_event": int(fp >= 1),
        "precision": prec,
        "recall": rec,
        "edge_f1": f1,
        "exact_partition": exact_partition,
        "cross_comp_fp": cross_comp_fp,
        "two_hop_fp": two_hop_fp,
        "geodesic_spearman": rho_s,
    }


# ---------------------------------------------------------------------------
# 5. Full Experimental Runner & Pre-Registered Gate Evaluation
# ---------------------------------------------------------------------------

def main() -> None:
    t0 = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    n_validated = validate_seeds()
    print(f"[EXP-001f] Validated {n_validated} collision-free seeds. Running 210 trials x 3 estimators...")

    T = 4000
    regimes = [
        (1, "null_iid", "global_null", 64, 30),
        (2, "null_ar1_phi70", "global_null", 64, 30),
        (3, "null_ar2_osc", "global_null", 64, 30),
        (4, "null_noisy_hmm", "global_null", 64, 30),
        (5, "disjoint_2x_grid4x4", "disconnected", 32, 15),
        (6, "disjoint_4x_grid4x4", "disconnected", 64, 15),
        (7, "connected_ising_2d", "connected_ising", 64, 15),
        (8, "connected_ising_tree", "connected_ising", 64, 15),
        (9, "connected_ising_regular4", "connected_ising", 64, 15),
        (10, "connected_gauss_hmm_2d", "connected_hmm", 64, 15),
    ]

    rows: list[dict[str, Any]] = []
    for rid, rname, rgroup, N, n_seeds in regimes:
        t_reg = time.perf_counter()
        for s in range(n_seeds):
            data_seed = stream(rid, N, s, 0)
            graph_seed = stream(rid, N, s, 1)
            perm_seed = stream(rid, N, s, 2)

            if rname == "null_iid":
                G_true = nx.empty_graph(N)
                X = sim_null_iid(N, T, data_seed)
            elif rname == "null_ar1_phi70":
                G_true = nx.empty_graph(N)
                X = sim_null_ar1_binary(N, T, data_seed, phi=0.70)
            elif rname == "null_ar2_osc":
                G_true = nx.empty_graph(N)
                X = sim_null_ar2_osc(N, T, data_seed)
            elif rname == "null_noisy_hmm":
                G_true = nx.empty_graph(N)
                X = sim_null_noisy_hmm(N, T, data_seed)
            elif rname == "disjoint_2x_grid4x4":
                G_true = make_disjoint_periodic_grids(2, 4)
                X = simulate_wolff_ising(G_true, beta=0.30, n_samples=T, n_burn=600, clusters_per_sample=24, seed=data_seed).astype(np.float64)
            elif rname == "disjoint_4x_grid4x4":
                G_true = make_disjoint_periodic_grids(4, 4)
                X = simulate_wolff_ising(G_true, beta=0.30, n_samples=T, n_burn=600, clusters_per_sample=38, seed=data_seed).astype(np.float64)
            elif rname == "connected_ising_2d":
                G_true = generate_graph("lattice_2d", N, seed=graph_seed)
                X = simulate_wolff_ising(G_true, beta=0.30, n_samples=T, n_burn=600, clusters_per_sample=38, seed=data_seed).astype(np.float64)
            elif rname == "connected_ising_tree":
                G_true = generate_graph("tree", N, seed=graph_seed)
                X = simulate_wolff_ising(G_true, beta=0.30, n_samples=T, n_burn=600, clusters_per_sample=38, seed=data_seed).astype(np.float64)
            elif rname == "connected_ising_regular4":
                G_true = generate_graph("regular", N, seed=graph_seed)
                X = simulate_wolff_ising(G_true, beta=0.30, n_samples=T, n_burn=600, clusters_per_sample=38, seed=data_seed).astype(np.float64)
            elif rname == "connected_gauss_hmm_2d":
                G_true, X = sim_connected_gauss_hmm_2d(8, T, data_seed)
            else:
                raise ValueError(rname)

            estimators = [
                ("bartlett_lag1_legacy", reconstruct_bartlett_lag1_legacy(X, alpha=0.05)),
                ("flattop_pw_precision_bonf", reconstruct_flattop_pw_precision_bonf(X, alpha=0.05)),
                ("circular_shift_precision_fwer", reconstruct_circular_shift_precision_fwer(X, perm_seed=perm_seed, alpha=0.05, n_shifts=199)),
            ]
            for est_name, (G_hat, meta) in estimators:
                m = evaluate_graph_recovery(G_true, G_hat)
                rows.append({
                    "regime_id": rid,
                    "regime": rname,
                    "group": rgroup,
                    "N": N,
                    "seed": s,
                    "estimator": est_name,
                    **m,
                    **meta,
                })
        print(f"  [EXP-001f] Finished {rname} ({n_seeds} runs) in {time.perf_counter() - t_reg:.1f}s")

    df = pd.DataFrame(rows)
    df.to_csv(OUT / "trials.csv", index=False)

    # Aggregate summary table
    agg_rows: list[dict[str, Any]] = []
    for (est, rname, rgroup), grp in df.groupby(["estimator", "regime", "group"], sort=False):
        agg_rows.append({
            "estimator": est,
            "regime": rname,
            "group": rgroup,
            "n_runs": int(len(grp)),
            "fwer": float(grp["fwer_event"].mean()),
            "mean_fp": float(grp["fp"].mean()),
            "mean_two_hop_fp": float(grp["two_hop_fp"].mean()),
            "mean_fn": float(grp["fn"].mean()),
            "mean_recall": float(grp["recall"].mean()),
            "mean_edge_f1": float(grp["edge_f1"].mean()),
            "exact_partition_rate": float(grp["exact_partition"].mean()),
            "zero_bridge_rate": float((grp["cross_comp_fp"] == 0).mean()),
            "mean_geodesic_spearman": float(grp["geodesic_spearman"].mean()) if grp["geodesic_spearman"].notna().any() else float("nan"),
            "mean_vif": float(grp["mean_vif"].mean()) if grp["mean_vif"].notna().any() else float("nan"),
            "mean_bandwidth": float(grp["mean_bandwidth"].mean()),
        })
    sum_df = pd.DataFrame(agg_rows)
    sum_df.to_csv(OUT / "summary_table.csv", index=False)

    # Evaluate Pre-Registered H043a & H043b Gates per Estimator
    null_regimes = ["null_iid", "null_ar1_phi70", "null_ar2_osc", "null_noisy_hmm"]
    disj_regimes = ["disjoint_2x_grid4x4", "disjoint_4x_grid4x4"]
    ising_regimes = ["connected_ising_2d", "connected_ising_tree", "connected_ising_regular4"]

    legacy_hmm_fwer = float(df[(df["estimator"] == "bartlett_lag1_legacy") & (df["regime"] == "null_noisy_hmm")]["fwer_event"].mean())
    legacy_pos_ctrl_ok = legacy_hmm_fwer >= 0.80

    est_gates: dict[str, Any] = {}
    for est in ("bartlett_lag1_legacy", "flattop_pw_precision_bonf", "circular_shift_precision_fwer"):
        sub = df[df["estimator"] == est]
        per_null_fwer = {r: float(sub[sub["regime"] == r]["fwer_event"].mean()) for r in null_regimes}
        pooled_null_fwer = float(sub[sub["group"] == "global_null"]["fwer_event"].mean())
        h043a_each_ok = all(v <= (4.0 / 30.0) + 1e-12 for v in per_null_fwer.values())
        h043a_pooled_ok = pooled_null_fwer <= (10.0 / 120.0) + 1e-12
        h043a_pass = bool(h043a_each_ok and h043a_pooled_ok and legacy_pos_ctrl_ok)

        disj_ok = True
        for r in disj_regimes:
            g = sub[sub["regime"] == r]
            zb_and_part = int(((g["cross_comp_fp"] == 0) & (g["exact_partition"] == 1)).sum())
            if zb_and_part < 14 or float(g["edge_f1"].mean()) < 0.98:
                disj_ok = False

        ising_ok = True
        for r in ising_regimes:
            g = sub[sub["regime"] == r]
            if float(g["edge_f1"].mean()) < 0.98 or float(g["geodesic_spearman"].mean()) < 0.97 or float(g["fwer_event"].mean()) > 0.15 + 1e-12:
                ising_ok = False

        ghmm = sub[sub["regime"] == "connected_gauss_hmm_2d"]
        ghmm_f1 = float(ghmm["edge_f1"].mean())
        ghmm_rec = float(ghmm["recall"].mean())
        ghmm_rho = float(ghmm["geodesic_spearman"].mean())
        ghmm_ok = (ghmm_f1 >= 0.85) and (ghmm_rec >= 0.90) and (ghmm_rho >= 0.90)

        h043b_pass = bool(h043a_pass and disj_ok and ising_ok and ghmm_ok)
        est_gates[est] = {
            "per_null_fwer": per_null_fwer,
            "pooled_null_fwer": pooled_null_fwer,
            "H043a_each_null_ok": h043a_each_ok,
            "H043a_pooled_null_ok": h043a_pooled_ok,
            "H043a_pass": h043a_pass,
            "H043b_disjoint_ok": disj_ok,
            "H043b_connected_ising_ok": ising_ok,
            "H043b_connected_gauss_hmm_ok": ghmm_ok,
            "connected_gauss_hmm_metrics": {
                "mean_edge_f1": ghmm_f1,
                "mean_recall": ghmm_rec,
                "mean_geodesic_spearman": ghmm_rho,
                "mean_fp": float(ghmm["fp"].mean()),
                "mean_two_hop_fp": float(ghmm["two_hop_fp"].mean()),
            },
            "H043b_pass": h043b_pass,
        }

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-001f",
        "elapsed_seconds": round(elapsed, 2),
        "n_trials_total": int(len(df) // 3),
        "legacy_noisy_hmm_fwer": legacy_hmm_fwer,
        "legacy_positive_control_ok": legacy_pos_ctrl_ok,
        "estimators": est_gates,
        "hypotheses": {
            "H043a_any_new_pass": any(est_gates[e]["H043a_pass"] for e in ("flattop_pw_precision_bonf", "circular_shift_precision_fwer")),
            "H043b_any_new_pass": any(est_gates[e]["H043b_pass"] for e in ("flattop_pw_precision_bonf", "circular_shift_precision_fwer")),
        },
    }
    save_json(OUT / "summary.json", summary)
    save_json(OUT / "provenance.json", collect_provenance({"experiment": "EXP-001f", "n_validated_seeds": n_validated}))

    print(f"[EXP-001f] Completed in {elapsed:.2f}s.")
    print(sum_df[["estimator", "regime", "fwer", "mean_fp", "mean_recall", "mean_edge_f1", "exact_partition_rate"]].to_string(index=False))
    print(json.dumps(summary["hypotheses"], indent=2))


if __name__ == "__main__":
    main()
