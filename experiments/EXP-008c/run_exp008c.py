"""Run EXP-008c: Subcritical Out-of-Sample Conditional Cross-Entropy & Partial-Correlation Plasticity (H020)."""

from __future__ import annotations

import importlib.util
import math
import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
from scipy.linalg import eigh

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.distances import compute_pairwise_information_stats

_spec8 = importlib.util.spec_from_file_location("run_exp008", ROOT / "experiments" / "EXP-008" / "run_exp008.py")
assert _spec8 is not None and _spec8.loader is not None
_mod8 = importlib.util.module_from_spec(_spec8)
_spec8.loader.exec_module(_mod8)

_weighted_glauber_numba = _mod8._weighted_glauber_numba
sinkhorn_symmetric_normalize = _mod8.sinkhorn_symmetric_normalize
effective_degree = _mod8.effective_degree


def top_k_positive_edge_set(W: np.ndarray, k: int, min_weight: float = 1e-9) -> set[tuple[int, int]]:
    """Return up to top-k undirected edges with STRICTLY positive weight W[i, j] > min_weight (fixes EXP-008b bug!)."""
    n = W.shape[0]
    iu = np.triu_indices(n, k=1)
    vals = W[iu]
    pos_mask = vals > min_weight
    pos_idx = np.flatnonzero(pos_mask)
    if len(pos_idx) == 0:
        return set()
    order = pos_idx[np.argsort(-vals[pos_idx])[:k]]
    return {(int(iu[0][idx]), int(iu[1][idx])) for idx in order}


def ridge_partial_corr_abs(history: np.ndarray, ridge: float = 0.08) -> np.ndarray:
    """Coordinate-free ridge-regularized |partial correlation| matrix."""
    X = history.astype(np.float64) * 2.0 - 1.0
    X = X - X.mean(axis=0, keepdims=True)
    cov = (X.T @ X) / max(X.shape[0] - 1, 1)
    var = np.maximum(np.diag(cov), 1e-6)
    inv_sd = 1.0 / np.sqrt(var)
    corr = (cov * inv_sd[:, None]) * inv_sd[None, :]
    corr = (1.0 - ridge) * corr + ridge * np.eye(X.shape[1])
    prec = np.linalg.inv(corr)
    d = np.sqrt(np.maximum(np.diag(prec), 1e-12))
    pcorr = -prec / (d[:, None] * d[None, :])
    np.fill_diagonal(pcorr, 0.0)
    return np.abs(pcorr)


def weighted_spectral_gap(W: np.ndarray) -> float:
    n = W.shape[0]
    deg = W.sum(axis=1)
    if np.any(deg <= 1e-12):
        return 0.0
    inv_sq = 1.0 / np.sqrt(deg)
    L = np.eye(n) - (W * inv_sq[:, None]) * inv_sq[None, :]
    L = 0.5 * (L + L.T)
    eigvals = np.maximum(0.0, eigh(L, eigvals_only=True))
    return float(eigvals[1]) if len(eigvals) > 1 else 0.0


def evaluate_oos_subcritical(W: np.ndarray, target_edges: int, seed: int) -> dict[str, float]:
    """Strictly OUT-OF-SAMPLE evaluation with conditional cross-entropy (bits/step) & positive-weight edge graph."""
    n = W.shape[0]
    hist = _weighted_glauber_numba(W, n_burn=200, n_samples=1200, thin=2, seed=seed)
    stats = compute_pairwise_information_stats(hist)
    MI = stats["MI"].copy()
    np.fill_diagonal(MI, 0.0)

    edges = top_k_positive_edge_set(W, target_edges, min_weight=1e-9)
    iu = np.triu_indices(n, k=1)
    in_mi = [MI[u, v] for u, v in edges]
    out_mi = [MI[u, v] for u, v in zip(iu[0], iu[1]) if (int(u), int(v)) not in edges]
    oos_mi_ratio = float(np.mean(in_mi) / max(np.mean(out_mi), 1e-6)) if in_mi and out_mi else 1.0

    # Out-of-sample 1-step conditional cross-entropy (bits/step) & accuracy: top-4 W-neighbors vs 4 random nodes
    h_tr, h_te = hist[:750], hist[750:]
    rng = np.random.default_rng(seed + 31)
    ce_local, ce_rand, acc_local, acc_rand = [], [], [], []
    for i in range(n):
        row_w = W[i].copy()
        row_w[i] = -1.0
        top4 = np.argsort(-row_w)[:4]
        others = [j for j in range(n) if j != i]
        rand4 = rng.choice(others, size=4, replace=False)

        for nbr_idx, ce_buf, acc_buf in [(top4, ce_local, acc_local), (rand4, ce_rand, acc_rand)]:
            x_tr = (h_tr[:-1, i] * 5 + h_tr[:-1][:, nbr_idx].sum(axis=1)).astype(np.int32)
            y_tr = h_tr[1:, i]
            x_te = (h_te[:-1, i] * 5 + h_te[:-1][:, nbr_idx].sum(axis=1)).astype(np.int32)
            y_te = h_te[1:, i]
            ct = np.bincount(x_tr, minlength=10).astype(np.float64)
            cp = np.bincount(x_tr, weights=y_tr, minlength=10).astype(np.float64)
            probs = np.clip((cp + 1.0) / (ct + 2.0), 1e-6, 1.0 - 1e-6)
            p_te = probs[x_te]
            ce = -float(np.mean(y_te * np.log2(p_te) + (1.0 - y_te) * np.log2(1.0 - p_te)))
            ce_buf.append(ce)
            acc_buf.append(float(np.mean((p_te >= 0.5) == (y_te == 1))))

    # Active graph from edges carrying > 4% of node capacity (clean threshold independent of target_edges!)
    cap_mean = float(W.sum(axis=1).mean())
    G_act = nx.Graph()
    G_act.add_nodes_from(range(n))
    for i in range(n):
        for j in range(i + 1, n):
            if W[i, j] > 0.04 * cap_mean:
                G_act.add_edge(i, j)
    comps = list(nx.connected_components(G_act))
    lcc = max(comps, key=len) if comps else set()
    G_lcc = G_act.subgraph(lcc)
    diam = int(nx.diameter(G_lcc)) if len(lcc) > 1 else 0

    # Also top-2N strictly-positive graph metrics
    G_top = nx.Graph()
    G_top.add_nodes_from(range(n))
    G_top.add_edges_from(edges)
    comps_t = list(nx.connected_components(G_top))
    lcc_t = max(comps_t, key=len) if comps_t else set()
    diam_t = int(nx.diameter(G_top.subgraph(lcc_t))) if len(lcc_t) > 1 else 0

    return {
        "k_eff": effective_degree(W),
        "oos_mi_locality_ratio": oos_mi_ratio,
        "oos_ce_top4_bits": float(np.mean(ce_local)),
        "oos_ce_rand4_bits": float(np.mean(ce_rand)),
        "oos_ce_gain_bits": float(np.mean(ce_rand) - np.mean(ce_local)),
        "oos_acc_top4": float(np.mean(acc_local)),
        "oos_acc_rand4": float(np.mean(acc_rand)),
        "oos_mean_entropy": float(stats["mean_entropy"]),
        "lcc_fraction_active": float(len(lcc) / n),
        "n_components_active": float(len(comps)),
        "lcc_diameter_active": float(diam),
        "avg_clustering_active": float(nx.average_clustering(G_act)),
        "active_n_edges": float(G_act.number_of_edges()),
        "top2N_n_edges": float(G_top.number_of_edges()),
        "top2N_clustering": float(nx.average_clustering(G_top)),
        "top2N_diameter": float(diam_t),
        "weighted_spectral_gap": weighted_spectral_gap(W),
    }


def run_exp008c_trial(mode: str, n: int = 36, n_epochs: int = 35, capacity: float = 0.85, seed: int = 0) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    alpha = 0.35
    target_edges = 2 * n

    if mode == "fixed_2d_torus_ref":
        side = int(round(math.sqrt(n)))
        G_lat = nx.convert_node_labels_to_integers(nx.grid_2d_graph(side, side, periodic=True))
        W = sinkhorn_symmetric_normalize(nx.to_numpy_array(G_lat, nodelist=range(n), dtype=np.float64), capacity=capacity)
    else:
        noise = rng.normal(0.0, 1e-3, size=(n, n))
        W = sinkhorn_symmetric_normalize(np.full((n, n), capacity / (n - 1)) + 0.5 * (noise + noise.T), capacity=capacity)

    prev_edges = top_k_positive_edge_set(W, target_edges)
    last_jacc = 0.0

    for ep in range(n_epochs):
        if mode in ("fixed_uniform_ctrl", "fixed_2d_torus_ref"):
            last_jacc = 1.0
            continue

        hist = _weighted_glauber_numba(W, n_burn=80, n_samples=400, thin=2, seed=seed * 1013 + ep * 29 + 11)

        if mode == "hebbian_l1_sparse":
            MI = compute_pairwise_information_stats(hist)["MI"].copy()
            np.fill_diagonal(MI, 0.0)
            drive = (MI + 1e-6) ** 1.5
            W_raw = (1.0 - alpha) * W + alpha * (drive / max(drive.mean(), 1e-12)) * (capacity / (n - 1))
            W = sinkhorn_symmetric_normalize(np.maximum(0.0, W_raw - 0.010) + 1e-6, capacity=capacity)

        elif mode == "lateral_inhib_strong":
            MI = compute_pairwise_information_stats(hist)["MI"].copy()
            np.fill_diagonal(MI, 0.0)
            P = W / np.maximum(W.sum(axis=1, keepdims=True), 1e-12)
            P2 = P @ P
            np.fill_diagonal(P2, 0.0)
            net_drive = np.maximum(0.0, MI / max(float(MI.mean()), 1e-6) - 0.85 * P2 / max(float(P2.mean()), 1e-6))
            W_raw = (1.0 - alpha) * W + alpha * net_drive * (capacity / (n - 1))
            W = sinkhorn_symmetric_normalize(np.maximum(0.0, W_raw - 0.010) + 1e-6, capacity=capacity)

        elif mode in ("pcorr_cond_plasticity", "pcorr_cond_floor"):
            pcorr = ridge_partial_corr_abs(hist, ridge=0.08)
            drive = (pcorr + 1e-6) ** 2.0
            W_raw = (1.0 - alpha) * W + alpha * (drive / max(float(drive.mean()), 1e-12)) * (capacity / (n - 1))
            if mode == "pcorr_cond_plasticity":
                W_shrunk = np.maximum(0.0, W_raw - 0.012) + 1e-6
            else:
                # Weak universal floor preserving connectivity while sharpening top statistical couplings
                W_shrunk = np.maximum(0.0, W_raw - 0.010) + 0.0025
            W = sinkhorn_symmetric_normalize(W_shrunk, capacity=capacity)

        elif mode == "random_rewiring_ctrl":
            pcorr = ridge_partial_corr_abs(hist, ridge=0.08)
            drive = (pcorr + 1e-6) ** 2.0
            W_tmp = sinkhorn_symmetric_normalize(
                np.maximum(0.0, (1.0 - alpha) * W + alpha * (drive / max(float(drive.mean()), 1e-12)) * (capacity / (n - 1)) - 0.012) + 1e-6,
                capacity=capacity,
            )
            iu = np.triu_indices(n, k=1)
            vals = W_tmp[iu].copy()
            rng.shuffle(vals)
            W_shuf = np.zeros_like(W_tmp)
            W_shuf[iu] = vals
            W = sinkhorn_symmetric_normalize(W_shuf + W_shuf.T, capacity=capacity)

        curr_edges = top_k_positive_edge_set(W, target_edges)
        last_jacc = len(curr_edges & prev_edges) / max(len(curr_edges | prev_edges), 1)
        prev_edges = curr_edges

    oos = evaluate_oos_subcritical(W, target_edges=target_edges, seed=seed * 9973 + 777)
    passes_h020 = bool(
        oos["lcc_fraction_active"] >= 0.95
        and oos["weighted_spectral_gap"] >= 0.01
        and oos["k_eff"] <= 8.0
        and oos["lcc_diameter_active"] >= 5.0
        and last_jacc >= 0.70
        and oos["oos_mi_locality_ratio"] >= 2.5
        and oos["oos_ce_gain_bits"] >= 0.015
    )
    return {
        "mode": mode,
        "seed": seed,
        "edge_jaccard_stability": float(last_jacc),
        "passes_H020_strict": passes_h020,
        **oos,
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-008c"
    res_dir.mkdir(parents=True, exist_ok=True)

    modes = [
        "hebbian_l1_sparse",
        "lateral_inhib_strong",
        "pcorr_cond_plasticity",
        "pcorr_cond_floor",
        "random_rewiring_ctrl",
        "fixed_uniform_ctrl",
        "fixed_2d_torus_ref",
    ]
    rows = []
    print("=== EXP-008c: Subcritical (cap=0.85) OOS Conditional Cross-Entropy & Partial-Correlation Plasticity ===", flush=True)
    for mode in modes:
        tm = time.perf_counter()
        for seed in range(15):
            rows.append(run_exp008c_trial(mode=mode, n=36, n_epochs=35, capacity=0.85, seed=seed))
        sub = [r for r in rows if r["mode"] == mode]
        print(
            f"  {mode:24s}: k_eff={np.mean([r['k_eff'] for r in sub]):5.2f}  "
            f"lcc={np.mean([r['lcc_fraction_active'] for r in sub]):.3f}  "
            f"gap={np.mean([r['weighted_spectral_gap'] for r in sub]):.4f}  "
            f"CE_gain={np.mean([r['oos_ce_gain_bits'] for r in sub]):+.4f} bits  "
            f"MI_rat={np.mean([r['oos_mi_locality_ratio'] for r in sub]):5.2f}  "
            f"pass={sum(r['passes_H020_strict'] for r in sub)}/15 ({time.perf_counter()-tm:.1f}s)",
            flush=True,
        )

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp008c_trials.csv", index=False)
    agg = df.groupby("mode").mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-008c", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-008c", "elapsed_seconds": elapsed}))
    print(f"\nEXP-008c COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
