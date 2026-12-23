"""Run EXP-008b: Coordinate-Free Sparsification & Lateral Inhibition for Spontaneous Locality (Out-of-Sample Verified)."""

from __future__ import annotations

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

# Import reusable weighted Glauber & Sinkhorn from EXP-008 via importlib
import importlib.util

_spec8 = importlib.util.spec_from_file_location("run_exp008", ROOT / "experiments" / "EXP-008" / "run_exp008.py")
assert _spec8 is not None and _spec8.loader is not None
_mod8 = importlib.util.module_from_spec(_spec8)
_spec8.loader.exec_module(_mod8)

_weighted_glauber_numba = _mod8._weighted_glauber_numba
sinkhorn_symmetric_normalize = _mod8.sinkhorn_symmetric_normalize
effective_degree = _mod8.effective_degree
top_k_edge_set = _mod8.top_k_edge_set


def weighted_spectral_dim(W: np.ndarray) -> tuple[float, float]:
    """Compute weighted normalized-Laplacian spectral gap and lazy-RW spectral dimension."""
    n = W.shape[0]
    deg = W.sum(axis=1)
    if np.any(deg <= 1e-12):
        return 0.0, float("nan")
    inv_sq = 1.0 / np.sqrt(deg)
    L = np.eye(n) - (W * inv_sq[:, None]) * inv_sq[None, :]
    L = 0.5 * (L + L.T)
    eigvals = np.maximum(0.0, eigh(L, eigvals_only=True))
    gap = float(eigvals[1]) if len(eigvals) > 1 else 0.0

    mu = np.clip(1.0 - 0.5 * eigvals, 0.0, 1.0)
    steps = np.array([4, 6, 8, 12, 16, 24, 32], dtype=np.int32)
    P_rw = np.array([float(np.mean(mu**s)) for s in steps], dtype=np.float64)
    p_ex = P_rw - 1.0 / n
    mask = (p_ex >= 2.0 / n) & (p_ex <= 0.50)
    if np.sum(mask) >= 3:
        slope, _ = np.polyfit(np.log(steps[mask].astype(np.float64)), np.log(P_rw[mask]), 1)
        d_s = float(-2.0 * slope)
    else:
        d_s = float("nan")
    return gap, d_s


def evaluate_out_of_sample_locality(W: np.ndarray, target_edges: int, seed: int) -> dict[str, float]:
    """Freeze W and evaluate strictly OUT-OF-SAMPLE MI locality & local 1-step predictability on fresh trajectory."""
    n = W.shape[0]
    hist = _weighted_glauber_numba(W, n_burn=150, n_samples=1000, thin=1, seed=seed)
    stats = compute_pairwise_information_stats(hist)
    MI = stats["MI"].copy()
    np.fill_diagonal(MI, 0.0)

    # Sparse backbone from significant weights (thresholded at > 5% of mean active edge weight, capped or top_2N)
    edges = top_k_edge_set(W, target_edges)
    iu = np.triu_indices(n, k=1)
    in_mi = [MI[u, v] for u, v in edges]
    out_mi = [MI[u, v] for u, v in zip(iu[0], iu[1]) if (int(u), int(v)) not in edges]
    oos_mi_ratio = float(np.mean(in_mi) / max(np.mean(out_mi), 1e-6))

    # Out-of-sample 1-step predictability: compare predicting X_i(t+1) from top-4 W-neighbors vs 4 random nodes
    h_tr, h_te = hist[:650], hist[650:]
    rng = np.random.default_rng(seed + 19)
    acc_local_list = []
    acc_rand_list = []
    for i in range(n):
        top4 = np.argsort(-W[i])[:4]
        others = [j for j in range(n) if j != i]
        rand4 = rng.choice(others, size=4, replace=False)

        for nbr_idx, acc_buf in [(top4, acc_local_list), (rand4, acc_rand_list)]:
            x_tr = (h_tr[:-1, i] * 5 + h_tr[:-1][:, nbr_idx].sum(axis=1)).astype(np.int32)
            y_tr = h_tr[1:, i]
            x_te = (h_te[:-1, i] * 5 + h_te[:-1][:, nbr_idx].sum(axis=1)).astype(np.int32)
            y_te = h_te[1:, i]
            ct = np.bincount(x_tr, minlength=10).astype(np.float64)
            cp = np.bincount(x_tr, weights=y_tr, minlength=10).astype(np.float64)
            probs = (cp + 1.0) / (ct + 2.0)
            acc_buf.append(float(np.mean((probs[x_te] >= 0.5) == (y_te == 1))))

    # Structural analysis of thresholded active graph (weights > 0.03 * capacity)
    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from(edges)
    comps = list(nx.connected_components(G))
    lcc = max(comps, key=len)
    G_lcc = G.subgraph(lcc)
    diam = int(nx.diameter(G_lcc)) if len(lcc) > 1 else 0
    gap, d_s_w = weighted_spectral_dim(W)

    # Also check strict weight-thresholded graph (edges carrying > 2% of node capacity)
    G_thr = nx.Graph()
    G_thr.add_nodes_from(range(n))
    for i in range(n):
        for j in range(i + 1, n):
            if W[i, j] > 0.05:
                G_thr.add_edge(i, j)
    thr_comps = list(nx.connected_components(G_thr))
    thr_lcc = max(thr_comps, key=len) if thr_comps else set()

    return {
        "k_eff": effective_degree(W),
        "oos_mi_locality_ratio": oos_mi_ratio,
        "oos_acc_top4_nbrs": float(np.mean(acc_local_list)),
        "oos_acc_rand4_nodes": float(np.mean(acc_rand_list)),
        "oos_pred_gain_over_rand": float(np.mean(acc_local_list) - np.mean(acc_rand_list)),
        "oos_mean_entropy": float(stats["mean_entropy"]),
        "lcc_fraction_top2N": float(len(lcc) / n),
        "n_components_top2N": float(len(comps)),
        "lcc_diameter_top2N": float(diam),
        "avg_clustering_top2N": float(nx.average_clustering(G)),
        "thr_lcc_fraction": float(len(thr_lcc) / n),
        "thr_n_components": float(len(thr_comps)),
        "thr_mean_degree": float(2.0 * G_thr.number_of_edges() / n),
        "weighted_spectral_gap": gap,
        "weighted_d_S_rw": d_s_w,
    }


def run_exp008b_trial(mode: str, n: int = 36, n_epochs: int = 35, capacity: float = 1.6, seed: int = 0) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    alpha = 0.35
    target_edges = 2 * n

    if mode == "fixed_2d_lattice_ref":
        side = int(round(math.sqrt(n)))
        G_lat = nx.convert_node_labels_to_integers(nx.grid_2d_graph(side, side, periodic=False))
        W = sinkhorn_symmetric_normalize(nx.to_numpy_array(G_lat, nodelist=range(n), dtype=np.float64), capacity=capacity)
    else:
        noise = rng.normal(0.0, 1e-3, size=(n, n))
        W = sinkhorn_symmetric_normalize(np.full((n, n), capacity / (n - 1)) + 0.5 * (noise + noise.T), capacity=capacity)

    prev_edges = top_k_edge_set(W, target_edges)
    last_jacc = 0.0

    for ep in range(n_epochs):
        if mode in ("fixed_uniform_ctrl", "fixed_2d_lattice_ref"):
            last_jacc = 1.0
            continue

        hist = _weighted_glauber_numba(W, n_burn=80, n_samples=350, thin=2, seed=seed * 1013 + ep * 23 + 7)
        MI = compute_pairwise_information_stats(hist)["MI"].copy()
        np.fill_diagonal(MI, 0.0)

        if mode == "hebbian_l1_sparse":
            drive = (MI + 1e-6) ** 1.5
            W_raw = (1.0 - alpha) * W + alpha * (drive / max(drive.mean(), 1e-12)) * (capacity / (n - 1))
            W_shrunk = np.maximum(0.0, W_raw - 0.015) + 1e-6
            W = sinkhorn_symmetric_normalize(W_shrunk, capacity=capacity)

        elif mode == "hebbian_softmax_anneal":
            tau = 1.0 + 4.0 * (ep / max(n_epochs - 1, 1))
            mi_std = max(float(np.std(MI)), 1e-4)
            logits = np.clip(tau * (MI - np.mean(MI)) / mi_std, -15.0, 15.0)
            drive = np.exp(logits)
            np.fill_diagonal(drive, 0.0)
            W_raw = (1.0 - alpha) * W + alpha * (drive / max(drive.mean(), 1e-12)) * (capacity / (n - 1))
            W = sinkhorn_symmetric_normalize(W_raw, capacity=capacity)

        elif mode in ("lateral_inhib_2hop", "lateral_inhib_strong"):
            gamma2 = 0.45 if mode == "lateral_inhib_2hop" else 0.85
            lam = 0.010 if mode == "lateral_inhib_2hop" else 0.015
            # Normalize W to row-stochastic P so P^2 measures 2-hop redundant transitive paths!
            P = W / np.maximum(W.sum(axis=1, keepdims=True), 1e-12)
            P2 = P @ P
            np.fill_diagonal(P2, 0.0)
            # Direct MI minus redundant 2-hop inhibition (purely algebraic, zero coordinates!)
            mi_norm = MI / max(float(MI.mean()), 1e-6)
            p2_norm = P2 / max(float(P2.mean()), 1e-6)
            net_drive = np.maximum(0.0, mi_norm - gamma2 * p2_norm)
            W_raw = (1.0 - alpha) * W + alpha * net_drive * (capacity / (n - 1))
            W_shrunk = np.maximum(0.0, W_raw - lam) + 1e-6
            W = sinkhorn_symmetric_normalize(W_shrunk, capacity=capacity)

        elif mode == "random_rewiring_ctrl":
            drive = (MI + 1e-6) ** 1.5
            W_tmp = sinkhorn_symmetric_normalize(
                np.maximum(0.0, (1.0 - alpha) * W + alpha * (drive / max(drive.mean(), 1e-12)) * (capacity / (n - 1)) - 0.015) + 1e-6,
                capacity=capacity,
            )
            iu = np.triu_indices(n, k=1)
            vals = W_tmp[iu].copy()
            rng.shuffle(vals)
            W_shuf = np.zeros_like(W_tmp)
            W_shuf[iu] = vals
            W = sinkhorn_symmetric_normalize(W_shuf + W_shuf.T, capacity=capacity)

        curr_edges = top_k_edge_set(W, target_edges)
        last_jacc = len(curr_edges & prev_edges) / max(len(curr_edges | prev_edges), 1)
        prev_edges = curr_edges

    # Strictly OUT-OF-SAMPLE evaluation on frozen W with a brand-new random seed!
    oos = evaluate_out_of_sample_locality(W, target_edges=target_edges, seed=seed * 9973 + 555)
    passes_h016 = bool(
        oos["k_eff"] <= 8.0
        and oos["lcc_fraction_top2N"] >= 0.90
        and oos["lcc_diameter_top2N"] >= 6.0
        and last_jacc >= 0.70
        and oos["oos_mi_locality_ratio"] >= 3.0
    )
    return {
        "mode": mode,
        "seed": seed,
        "edge_jaccard_stability": float(last_jacc),
        "passes_H016_strict": passes_h016,
        **oos,
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-008b"
    res_dir.mkdir(parents=True, exist_ok=True)

    modes = [
        "hebbian_l1_sparse",
        "hebbian_softmax_anneal",
        "lateral_inhib_2hop",
        "lateral_inhib_strong",
        "random_rewiring_ctrl",
        "fixed_uniform_ctrl",
        "fixed_2d_lattice_ref",
    ]
    rows = []
    print("=== EXP-008b: Coordinate-Free Sparsification & Lateral Inhibition (7 modes x 15 seeds, Out-of-Sample) ===", flush=True)
    for mode in modes:
        tm = time.perf_counter()
        for seed in range(15):
            rows.append(run_exp008b_trial(mode=mode, n=36, n_epochs=35, capacity=1.6, seed=seed))
        print(f"  Completed {mode} in {time.perf_counter() - tm:.2f}s", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp008b_trials.csv", index=False)
    agg = df.groupby("mode").mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-008b", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-008b", "elapsed_seconds": elapsed}))
    print(f"\nEXP-008b COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
