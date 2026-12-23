"""Run EXP-008: Spontaneous Emergence of Locality from All-to-All Permutation-Symmetric Couplings (Anti-Circularity Test)."""

from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit
from scipy.linalg import eigh

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.distances import compute_pairwise_information_stats


@njit
def _weighted_glauber_numba(
    W: np.ndarray,
    n_burn: int,
    n_samples: int,
    thin: int,
    seed: int,
) -> np.ndarray:
    """Asynchronous Glauber dynamics on an arbitrary continuous weighted symmetric coupling matrix W."""
    np.random.seed(seed)
    n = W.shape[0]
    spins = np.empty(n, dtype=np.int8)
    for i in range(n):
        spins[i] = 1 if np.random.random() < 0.5 else -1

    total = n_burn + n_samples * thin
    hist = np.empty((n_samples, n), dtype=np.uint8)
    s_idx = 0

    for step in range(total):
        for _ in range(n):
            u = np.random.randint(0, n)
            h = 0.0
            for j in range(n):
                h += W[u, j] * spins[j]
            p_plus = 1.0 / (1.0 + math.exp(-2.0 * h))
            spins[u] = 1 if np.random.random() < p_plus else -1
        if step >= n_burn and ((step - n_burn) % thin == 0):
            if s_idx < n_samples:
                for i in range(n):
                    hist[s_idx, i] = 1 if spins[i] > 0 else 0
                s_idx += 1
    return hist


def sinkhorn_symmetric_normalize(W: np.ndarray, capacity: float, n_iter: int = 12) -> np.ndarray:
    """Doubly-stochastic symmetric Sinkhorn scaling so every agent has total coupling budget ~ capacity."""
    M = np.maximum(W, 0.0).copy()
    np.fill_diagonal(M, 0.0)
    M = 0.5 * (M + M.T)
    for _ in range(n_iter):
        row_sums = M.sum(axis=1)
        row_sums = np.where(row_sums > 1e-12, row_sums, 1.0)
        M = M * (capacity / row_sums)[:, None]
        M = 0.5 * (M + M.T)
    np.fill_diagonal(M, 0.0)
    return M


def effective_degree(W: np.ndarray) -> float:
    """Mean perplexity / effective number of neighbors k_eff = mean_i exp(H(W_i / sum_j W_ij))."""
    row_sums = W.sum(axis=1, keepdims=True)
    P = W / np.maximum(row_sums, 1e-12)
    nz = P > 1e-15
    H = -np.sum(np.where(nz, P * np.log(np.maximum(P, 1e-15)), 0.0), axis=1)
    return float(np.mean(np.exp(H)))


def top_k_edge_set(W: np.ndarray, k_edges: int) -> set[tuple[int, int]]:
    n = W.shape[0]
    iu = np.triu_indices(n, k=1)
    vals = W[iu]
    idx = np.argsort(-vals)[:k_edges]
    return {(int(iu[0][m]), int(iu[1][m])) for m in idx}


def analyze_emergent_backbone(W: np.ndarray, n_edges_target: int) -> dict[str, float]:
    """Analyze geometry, connectivity, clustering, modularity, and spectral dimension of top-edge sparse backbone."""
    n = W.shape[0]
    edges = top_k_edge_set(W, n_edges_target)
    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from(edges)

    comps = list(nx.connected_components(G))
    lcc_nodes = max(comps, key=len)
    lcc_frac = len(lcc_nodes) / n
    n_comps = len(comps)
    G_lcc = G.subgraph(lcc_nodes).copy()
    diam = int(nx.diameter(G_lcc)) if len(lcc_nodes) > 1 else 0
    avg_clust = float(nx.average_clustering(G))
    degs = np.array([d for _, d in G.degree()], dtype=np.float64)
    cv_deg = float(np.std(degs) / max(np.mean(degs), 1e-12))

    # Weighted Laplacian spectral gap & effective dimension of W itself
    deg_w = W.sum(axis=1)
    inv_sq = 1.0 / np.sqrt(np.maximum(deg_w, 1e-12))
    L_norm = np.eye(n) - (W * inv_sq[:, None]) * inv_sq[None, :]
    L_norm = 0.5 * (L_norm + L_norm.T)
    eigvals = np.maximum(0.0, eigh(L_norm, eigvals_only=True))
    spectral_gap = float(eigvals[1]) if len(eigvals) > 1 else 0.0

    # Local predictability gain: mean mutual information on backbone edges vs non-backbone pairs
    return {
        "k_eff": effective_degree(W),
        "lcc_fraction": float(lcc_frac),
        "n_components": float(n_comps),
        "lcc_diameter": float(diam),
        "avg_clustering": avg_clust,
        "cv_degree_backbone": cv_deg,
        "weighted_spectral_gap": spectral_gap,
        "max_edge_weight": float(np.max(W)),
    }


def run_plasticity_trajectory(
    mode: str,
    n: int = 36,
    n_epochs: int = 30,
    capacity: float = 1.5,
    alpha: float = 0.35,
    seed: int = 0,
) -> tuple[list[dict[str, Any]], np.ndarray]:
    rng = np.random.default_rng(seed)

    if mode == "fixed_2d_lattice_ref":
        side = int(round(math.sqrt(n)))
        G_lat = nx.convert_node_labels_to_integers(nx.grid_2d_graph(side, side, periodic=False))
        W = nx.to_numpy_array(G_lat, nodelist=range(n), dtype=np.float64)
        W = sinkhorn_symmetric_normalize(W, capacity=capacity)
    else:
        # 100% permutation-symmetric all-to-all initialization (+ tiny symmetry-breaking noise 1e-3)
        noise = rng.normal(0.0, 1e-3, size=(n, n))
        noise = 0.5 * (noise + noise.T)
        W = np.full((n, n), capacity / (n - 1), dtype=np.float64) + noise
        W = sinkhorn_symmetric_normalize(W, capacity=capacity)

    target_edges = 2 * n  # 72 edges for N=36 (comparable to 2D lattice 60-72 edges)
    prev_edges = top_k_edge_set(W, target_edges)
    epoch_rows: list[dict[str, Any]] = []

    for ep in range(n_epochs):
        hist = _weighted_glauber_numba(W, n_burn=80, n_samples=350, thin=2, seed=seed * 1009 + ep * 17 + 3)
        stats = compute_pairwise_information_stats(hist)
        MI = stats["MI"].copy()
        np.fill_diagonal(MI, 0.0)
        mean_H = stats["mean_entropy"]

        if mode == "hebbian_linear":
            drive = MI + 1e-5
            W = sinkhorn_symmetric_normalize((1.0 - alpha) * W + alpha * (drive / max(drive.mean(), 1e-12)) * (capacity / (n - 1)), capacity=capacity)
        elif mode == "hebbian_comp_1_5":
            drive = (MI + 1e-5) ** 1.5
            W = sinkhorn_symmetric_normalize((1.0 - alpha) * W + alpha * (drive / max(drive.mean(), 1e-12)) * (capacity / (n - 1)), capacity=capacity)
        elif mode == "hebbian_comp_2_0":
            drive = (MI + 1e-5) ** 2.0
            W = sinkhorn_symmetric_normalize((1.0 - alpha) * W + alpha * (drive / max(drive.mean(), 1e-12)) * (capacity / (n - 1)), capacity=capacity)
        elif mode == "random_rewiring_ctrl":
            # Keep same Hebbian weight distribution, then randomly permute all node pairs (destroys memory)
            drive = (MI + 1e-5) ** 2.0
            W_tmp = sinkhorn_symmetric_normalize((1.0 - alpha) * W + alpha * (drive / max(drive.mean(), 1e-12)) * (capacity / (n - 1)), capacity=capacity)
            iu = np.triu_indices(n, k=1)
            vals = W_tmp[iu].copy()
            rng.shuffle(vals)
            W_shuf = np.zeros_like(W_tmp)
            W_shuf[iu] = vals
            W = sinkhorn_symmetric_normalize(W_shuf + W_shuf.T, capacity=capacity)
        elif mode in ("fixed_uniform_ctrl", "fixed_2d_lattice_ref"):
            pass
        else:
            raise ValueError(f"Unknown EXP-008 mode: {mode}")

        curr_edges = top_k_edge_set(W, target_edges)
        jacc = len(curr_edges & prev_edges) / max(len(curr_edges | prev_edges), 1)
        prev_edges = curr_edges

        if ep in (0, 5, 10, 15, 20, 29):
            bb = analyze_emergent_backbone(W, target_edges)
            # Measure mean MI inside top-2N edges vs outside
            iu = np.triu_indices(n, k=1)
            in_mi = [MI[u, v] for u, v in curr_edges]
            out_mi = [MI[u, v] for u, v in zip(iu[0], iu[1]) if (int(u), int(v)) not in curr_edges]
            epoch_rows.append(
                {
                    "mode": mode,
                    "seed": seed,
                    "epoch": ep,
                    "edge_jaccard_stability": float(jacc),
                    "mean_entropy": float(mean_H),
                    "mi_in_backbone": float(np.mean(in_mi)),
                    "mi_outside_backbone": float(np.mean(out_mi)),
                    "mi_locality_ratio": float(np.mean(in_mi) / max(np.mean(out_mi), 1e-6)),
                    **bb,
                }
            )

    return epoch_rows, W


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-008"
    res_dir.mkdir(parents=True, exist_ok=True)

    modes = [
        "hebbian_linear",
        "hebbian_comp_1_5",
        "hebbian_comp_2_0",
        "random_rewiring_ctrl",
        "fixed_uniform_ctrl",
        "fixed_2d_lattice_ref",
    ]
    all_rows: list[dict[str, Any]] = []
    exemplar_W: dict[str, Any] = {}

    print("=== EXP-008: Spontaneous Locality from All-to-All Symmetric Couplings (6 modes x 15 seeds) ===", flush=True)
    for mode in modes:
        tm = time.perf_counter()
        for seed in range(15):
            rows, W_final = run_plasticity_trajectory(mode=mode, n=36, n_epochs=30, capacity=1.5, alpha=0.35, seed=seed)
            all_rows.extend(rows)
            if seed == 0:
                exemplar_W[mode] = W_final.tolist()
        print(f"  Completed {mode} (15 seeds) in {time.perf_counter() - tm:.2f}s", flush=True)

    df = pd.DataFrame(all_rows)
    df.to_csv(res_dir / "locality_evolution.csv", index=False)

    final_df = df[df["epoch"] == 29]
    summary_cols = [
        "k_eff",
        "edge_jaccard_stability",
        "lcc_fraction",
        "n_components",
        "lcc_diameter",
        "avg_clustering",
        "cv_degree_backbone",
        "weighted_spectral_gap",
        "mean_entropy",
        "mi_locality_ratio",
    ]
    agg = final_df.groupby("mode")[summary_cols].mean().reset_index()
    agg.to_csv(res_dir / "final_epoch_summary.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "exemplars.json", exemplar_W)
    save_json(res_dir / "summary.json", {"experiment": "EXP-008", "elapsed_seconds": elapsed, "final_summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-008", "elapsed_seconds": elapsed}))
    print(f"\nEXP-008 COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
