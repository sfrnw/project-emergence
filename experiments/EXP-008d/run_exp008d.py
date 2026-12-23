"""Run EXP-008d (H024): Concave-Return & Entropy-Regulated Coordinate-Free Plasticity vs Sinkhorn Dimerization."""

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

_spec8c = importlib.util.spec_from_file_location("run_exp008c", ROOT / "experiments" / "EXP-008c" / "run_exp008c.py")
assert _spec8c is not None and _spec8c.loader is not None
_mod8c = importlib.util.module_from_spec(_spec8c)
_spec8c.loader.exec_module(_mod8c)
ridge_partial_corr_abs = _mod8c.ridge_partial_corr_abs
weighted_spectral_gap = _mod8c.weighted_spectral_gap


def row_entropy_homeostasis(scores: np.ndarray, k_target: float = 4.0) -> np.ndarray:
    """Coordinate-free per-row Boltzmann homeostasis solving exp(H(p_i)) == k_target via bisection."""
    n = scores.shape[0]
    P = np.zeros((n, n), dtype=np.float64)
    target_H = math.log(k_target)
    for i in range(n):
        s = scores[i].copy()
        s[i] = -1e12
        mask = np.arange(n) != i
        sv = s[mask]
        sv_std = float(np.std(sv))
        if sv_std < 1e-12:
            P[i, mask] = 1.0 / (n - 1)
            continue
        sv_z = (sv - float(np.mean(sv))) / sv_std

        lo, hi = 0.0, 25.0
        for _ in range(32):
            mid = 0.5 * (lo + hi)
            logits = mid * sv_z
            logits -= np.max(logits)
            p = np.exp(logits)
            p /= np.sum(p)
            H = -float(np.sum(p * np.log(np.maximum(p, 1e-15))))
            if H > target_H:
                lo = mid
            else:
                hi = mid
        logits = 0.5 * (lo + hi) * sv_z
        logits -= np.max(logits)
        p = np.exp(logits)
        p /= np.sum(p)
        P[i, mask] = p
    return 0.5 * (P + P.T)


def active_edge_set(W: np.ndarray, rel_thresh: float = 0.04) -> set[tuple[int, int]]:
    """Edges carrying strictly > rel_thresh of mean node capacity (eliminating 1e-6 floor noise!)."""
    n = W.shape[0]
    cap = float(W.sum(axis=1).mean())
    thr = rel_thresh * cap
    edges: set[tuple[int, int]] = set()
    for i in range(n):
        for j in range(i + 1, n):
            if W[i, j] > thr:
                edges.add((i, j))
    return edges


def evaluate_oos_high_precision(W: np.ndarray, seed: int) -> dict[str, float]:
    """High-precision strictly out-of-sample evaluation (n_tr=1200, n_te=2000 frames at thin=2)."""
    n = W.shape[0]
    hist = _weighted_glauber_numba(W, n_burn=250, n_samples=3200, thin=2, seed=seed)
    stats = compute_pairwise_information_stats(hist)
    MI = stats["MI"].copy()
    np.fill_diagonal(MI, 0.0)

    edges = active_edge_set(W, rel_thresh=0.04)
    iu = np.triu_indices(n, k=1)
    in_mi = [MI[u, v] for u, v in edges]
    out_mi = [MI[u, v] for u, v in zip(iu[0], iu[1]) if (int(u), int(v)) not in edges]
    oos_mi_ratio = float(np.mean(in_mi) / max(np.mean(out_mi), 1e-6)) if in_mi and out_mi else 1.0

    h_tr, h_te = hist[:1200], hist[1200:]
    rng = np.random.default_rng(seed + 41)
    ce_local, ce_rand = [], []
    for i in range(n):
        row_w = W[i].copy()
        row_w[i] = -1.0
        top4 = np.argsort(-row_w)[:4]
        others = [j for j in range(n) if j != i]
        rand4 = rng.choice(others, size=4, replace=False)

        for nbr_idx, ce_buf in [(top4, ce_local), (rand4, ce_rand)]:
            x_tr = (h_tr[:-1, i] * 5 + h_tr[:-1][:, nbr_idx].sum(axis=1)).astype(np.int32)
            y_tr = h_tr[1:, i]
            x_te = (h_te[:-1, i] * 5 + h_te[:-1][:, nbr_idx].sum(axis=1)).astype(np.int32)
            y_te = h_te[1:, i]
            ct = np.bincount(x_tr, minlength=10).astype(np.float64)
            cp = np.bincount(x_tr, weights=y_tr, minlength=10).astype(np.float64)
            probs = np.clip((cp + 1.0) / (ct + 2.0), 1e-6, 1.0 - 1e-6)
            p_te = probs[x_te]
            ce_buf.append(-float(np.mean(y_te * np.log2(p_te) + (1.0 - y_te) * np.log2(1.0 - p_te))))

    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from(edges)
    comps = list(nx.connected_components(G))
    lcc = max(comps, key=len) if comps else set()
    diam = int(nx.diameter(G.subgraph(lcc))) if len(lcc) > 1 else 0

    return {
        "k_eff": effective_degree(W),
        "oos_mi_locality_ratio": oos_mi_ratio,
        "oos_ce_gain_bits": float(np.mean(ce_rand) - np.mean(ce_local)),
        "oos_mean_entropy": float(stats["mean_entropy"]),
        "lcc_fraction_active": float(len(lcc) / n),
        "n_components_active": float(len(comps)),
        "lcc_diameter_active": float(diam),
        "avg_clustering_active": float(nx.average_clustering(G)),
        "active_n_edges": float(G.number_of_edges()),
        "weighted_spectral_gap": weighted_spectral_gap(W),
    }


def run_exp008d_trial(mode: str, n: int = 36, n_epochs: int = 35, capacity: float = 0.85, seed: int = 0) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    alpha = 0.35

    if mode == "fixed_2d_torus_ref":
        side = int(round(math.sqrt(n)))
        G_lat = nx.convert_node_labels_to_integers(nx.grid_2d_graph(side, side, periodic=True))
        W = sinkhorn_symmetric_normalize(nx.to_numpy_array(G_lat, nodelist=range(n), dtype=np.float64), capacity=capacity)
    elif mode == "random_4reg_ctrl":
        G_reg = nx.convert_node_labels_to_integers(nx.random_regular_graph(4, n, seed=seed + 200))
        W = sinkhorn_symmetric_normalize(nx.to_numpy_array(G_reg, nodelist=range(n), dtype=np.float64), capacity=capacity)
    else:
        noise = rng.normal(0.0, 2e-3, size=(n, n))
        W = sinkhorn_symmetric_normalize(np.full((n, n), capacity / (n - 1)) + 0.5 * (noise + noise.T), capacity=capacity)

    prev_edges = active_edge_set(W, rel_thresh=0.04)
    last_jacc = 0.0

    for ep in range(n_epochs):
        if mode in ("fixed_uniform_ctrl", "fixed_2d_torus_ref", "random_4reg_ctrl"):
            last_jacc = 1.0
            continue

        hist = _weighted_glauber_numba(W, n_burn=80, n_samples=500, thin=2, seed=seed * 1013 + ep * 31 + 17)

        if mode == "entropy_homeo_mi_concave":
            MI = compute_pairwise_information_stats(hist)["MI"].copy()
            np.fill_diagonal(MI, 0.0)
            scores = np.sqrt(np.maximum(MI, 0.0))
        elif mode == "entropy_homeo_pcorr_concave":
            pcorr = ridge_partial_corr_abs(hist, ridge=0.08)
            scores = np.sqrt(np.maximum(pcorr, 0.0))
        elif mode == "entropy_homeo_pcorr_inhib":
            pcorr = ridge_partial_corr_abs(hist, ridge=0.08)
            P = W / np.maximum(W.sum(axis=1, keepdims=True), 1e-12)
            P2 = P @ P
            np.fill_diagonal(P2, 0.0)
            s_pc = np.sqrt(np.maximum(pcorr, 0.0))
            s_p2 = P2 / max(float(P2.mean()), 1e-6) * float(s_pc.mean())
            scores = s_pc - 0.50 * s_p2
        else:
            raise ValueError(mode)

        W_target = row_entropy_homeostasis(scores, k_target=4.0) * capacity
        W = sinkhorn_symmetric_normalize((1.0 - alpha) * W + alpha * W_target, capacity=capacity)

        curr_edges = active_edge_set(W, rel_thresh=0.04)
        last_jacc = len(curr_edges & prev_edges) / max(len(curr_edges | prev_edges), 1)
        prev_edges = curr_edges

    oos = evaluate_oos_high_precision(W, seed=seed * 9973 + 888)
    passes_connected_sparse = bool(
        oos["lcc_fraction_active"] >= 0.95
        and oos["weighted_spectral_gap"] >= 0.05
        and 3.2 <= oos["k_eff"] <= 5.5
        and last_jacc >= 0.70
        and oos["oos_mi_locality_ratio"] >= 6.0
        and oos["oos_ce_gain_bits"] >= 0.014
    )
    passes_extended_manifold = bool(passes_connected_sparse and oos["lcc_diameter_active"] >= 6.0)
    return {
        "mode": mode,
        "seed": seed,
        "active_edge_jaccard": float(last_jacc),
        "passes_H024_sparse_local": passes_connected_sparse,
        "passes_extended_manifold": passes_extended_manifold,
        **oos,
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-008d"
    res_dir.mkdir(parents=True, exist_ok=True)

    modes = [
        "entropy_homeo_mi_concave",
        "entropy_homeo_pcorr_concave",
        "entropy_homeo_pcorr_inhib",
        "random_4reg_ctrl",
        "fixed_2d_torus_ref",
        "fixed_uniform_ctrl",
    ]
    rows: list[dict[str, Any]] = []
    print("=== EXP-008d (H024): Concave Entropy-Homeostatic Plasticity (6 modes x 15 seeds, n_te=2000) ===", flush=True)
    for mode in modes:
        tm = time.perf_counter()
        for seed in range(15):
            rows.append(run_exp008d_trial(mode=mode, n=36, n_epochs=35, capacity=0.85, seed=seed))
        sub = [r for r in rows if r["mode"] == mode]
        print(
            f"  {mode:28s}: k_eff={np.mean([r['k_eff'] for r in sub]):5.2f}  "
            f"lcc={np.mean([r['lcc_fraction_active'] for r in sub]):.3f}  "
            f"diam={np.mean([r['lcc_diameter_active'] for r in sub]):4.2f}  "
            f"clust={np.mean([r['avg_clustering_active'] for r in sub]):.3f}  "
            f"gap={np.mean([r['weighted_spectral_gap'] for r in sub]):.3f}  "
            f"J={np.mean([r['active_edge_jaccard'] for r in sub]):.3f}  "
            f"CE={np.mean([r['oos_ce_gain_bits'] for r in sub]):+.4f}  "
            f"loc={sum(r['passes_H024_sparse_local'] for r in sub):2d}/15  "
            f"man={sum(r['passes_extended_manifold'] for r in sub):2d}/15 ({time.perf_counter()-tm:.1f}s)",
            flush=True,
        )

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp008d_trials.csv", index=False)
    agg = df.groupby("mode").mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-008d", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-008d", "elapsed_seconds": elapsed}))
    print(f"\nEXP-008d COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
