"""Run EXP-008f (H028): Trugenberger 4-Cycle Plaquette Plasticity Across N=36, 64, 100 (Manifold vs Small-World Scaling)."""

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

_spec8d = importlib.util.spec_from_file_location("run_exp008d", ROOT / "experiments" / "EXP-008d" / "run_exp008d.py")
assert _spec8d is not None and _spec8d.loader is not None
_mod8d = importlib.util.module_from_spec(_spec8d)
_spec8d.loader.exec_module(_mod8d)
active_edge_set = _mod8d.active_edge_set

_spec8e = importlib.util.spec_from_file_location("run_exp008e", ROOT / "experiments" / "EXP-008e" / "run_exp008e.py")
assert _spec8e is not None and _spec8e.loader is not None
_mod8e = importlib.util.module_from_spec(_spec8e)
_spec8e.loader.exec_module(_mod8e)
birkhoff_box_project = _mod8e.birkhoff_box_project


def squares_per_edge(G: nx.Graph) -> float:
    """Average number of simple 4-cycles containing each edge (exact 2.0 on a periodic 2D square torus!)."""
    m = G.number_of_edges()
    if m == 0:
        return 0.0
    A = nx.to_numpy_array(G, dtype=np.int64)
    A2 = A @ A
    total_sq = 0
    for u, v in G.edges():
        # A 4-cycle u-v-w-x-u corresponds to neighbors x of u (x != v) and w of v (w != u) connected by edge (x, w), x != w
        nu = [x for x in G.neighbors(u) if x != v]
        nv = set(G.neighbors(v)) - {u}
        cnt = 0
        for x in nu:
            for w in G.neighbors(x):
                if w in nv and w != x:
                    cnt += 1
        total_sq += cnt
    return float(total_sq / m)


def evaluate_oos_scaling(W: np.ndarray, seed: int) -> dict[str, float]:
    n = W.shape[0]
    hist = _weighted_glauber_numba(W, n_burn=250, n_samples=3000, thin=2, seed=seed)
    stats = compute_pairwise_information_stats(hist)
    MI = stats["MI"].copy()
    np.fill_diagonal(MI, 0.0)

    edges = active_edge_set(W, rel_thresh=0.08)
    iu = np.triu_indices(n, k=1)
    in_mi = [MI[u, v] for u, v in edges]
    out_mi = [MI[u, v] for u, v in zip(iu[0], iu[1]) if (int(u), int(v)) not in edges]
    oos_mi_ratio = float(np.mean(in_mi) / max(np.mean(out_mi), 1e-6)) if in_mi and out_mi else 1.0

    h_tr, h_te = hist[:1000], hist[1000:]
    rng = np.random.default_rng(seed + 71)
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
    aspl = float(nx.average_shortest_path_length(G.subgraph(lcc))) if len(lcc) > 1 else 0.0

    row_sums = np.maximum(W.sum(axis=1), 1e-12)
    top1_share = float(np.mean(np.max(W / row_sums[:, None], axis=1)))

    return {
        "k_eff": effective_degree(W),
        "top1_share": top1_share,
        "oos_mi_locality_ratio": oos_mi_ratio,
        "oos_ce_gain_bits": float(np.mean(ce_rand) - np.mean(ce_local)),
        "lcc_fraction_active": float(len(lcc) / n),
        "n_components_active": float(len(comps)),
        "lcc_diameter_active": float(diam),
        "lcc_aspl_active": aspl,
        "avg_clustering_active": float(nx.average_clustering(G)),
        "squares_per_edge": squares_per_edge(G),
        "weighted_spectral_gap": weighted_spectral_gap(W),
    }


def run_exp008f_trial(mode: str, n: int, n_epochs: int = 40, capacity: float = 0.85, seed: int = 0) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    alpha = 0.35
    lam_shrink = 0.28 * capacity / (n - 1)  # Scale-invariant L1 shrinkage!

    if mode == "fixed_2d_torus_ref":
        side = int(round(math.sqrt(n)))
        G_lat = nx.convert_node_labels_to_integers(nx.grid_2d_graph(side, side, periodic=True))
        W = sinkhorn_symmetric_normalize(nx.to_numpy_array(G_lat, nodelist=range(n), dtype=np.float64), capacity=capacity)
    elif mode == "random_4reg_ctrl":
        G_reg = nx.convert_node_labels_to_integers(nx.random_regular_graph(4, n, seed=seed + 400 + n))
        W = sinkhorn_symmetric_normalize(nx.to_numpy_array(G_reg, nodelist=range(n), dtype=np.float64), capacity=capacity)
    else:
        noise = rng.normal(0.0, 2e-3 * (36.0 / n), size=(n, n))
        W = sinkhorn_symmetric_normalize(np.full((n, n), capacity / (n - 1)) + 0.5 * (noise + noise.T), capacity=capacity)

    prev_edges = active_edge_set(W, rel_thresh=0.08)
    last_jacc = 0.0

    for ep in range(n_epochs):
        if mode in ("fixed_2d_torus_ref", "random_4reg_ctrl"):
            last_jacc = 1.0
            continue

        hist = _weighted_glauber_numba(W, n_burn=80, n_samples=500, thin=2, seed=seed * 1013 + ep * 41 + n)

        if mode == "birkhoff_box_cap_mi":
            MI = compute_pairwise_information_stats(hist)["MI"].copy()
            np.fill_diagonal(MI, 0.0)
            drive = (MI + 1e-6) ** 1.5
            W_raw = (1.0 - alpha) * W + alpha * (drive / max(float(drive.mean()), 1e-12)) * (capacity / (n - 1))
            W = birkhoff_box_project(np.maximum(0.0, W_raw - lam_shrink) + 1e-6, capacity=capacity, max_edge_frac=0.25)

        elif mode in ("plaquette_4cycle_mild", "plaquette_4cycle_strong"):
            c4 = 0.8 if mode == "plaquette_4cycle_mild" else 1.8
            c3 = 0.9 if mode == "plaquette_4cycle_mild" else 1.4
            pcorr = ridge_partial_corr_abs(hist, ridge=0.08)
            P = W / np.maximum(W.sum(axis=1, keepdims=True), 1e-12)
            P2 = P @ P
            # Non-backtracking 3-step paths (approximate 4-cycle completion without trivial u->v->u->v backtracking!)
            P3_raw = P2 @ P
            # Subtract self-backtracking terms P_ij * (diag(P2)_i + diag(P2)_j)
            d2 = np.diag(P2)
            P3 = np.maximum(0.0, P3_raw - P * (d2[:, None] + d2[None, :] - P * P))
            np.fill_diagonal(P2, 0.0)
            np.fill_diagonal(P3, 0.0)

            s_pc = pcorr / max(float(pcorr.mean()), 1e-6)
            s_p2 = P2 / max(float(P2.mean()), 1e-6)
            s_p3 = P3 / max(float(P3.mean()), 1e-6)
            net = np.maximum(0.0, s_pc + c4 * s_p3 - c3 * s_p2)
            drive = (net + 1e-6) ** 1.5
            W_raw = (1.0 - alpha) * W + alpha * (drive / max(float(drive.mean()), 1e-12)) * (capacity / (n - 1))
            W = birkhoff_box_project(np.maximum(0.0, W_raw - lam_shrink) + 1e-6, capacity=capacity, max_edge_frac=0.25)

        curr_edges = active_edge_set(W, rel_thresh=0.08)
        last_jacc = len(curr_edges & prev_edges) / max(len(curr_edges | prev_edges), 1)
        prev_edges = curr_edges

    oos = evaluate_oos_scaling(W, seed=seed * 9973 + n * 13 + 5)
    return {
        "mode": mode,
        "N": n,
        "seed": seed,
        "active_edge_jaccard": float(last_jacc),
        **oos,
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-008f"
    res_dir.mkdir(parents=True, exist_ok=True)

    modes = [
        "plaquette_4cycle_mild",
        "plaquette_4cycle_strong",
        "birkhoff_box_cap_mi",
        "random_4reg_ctrl",
        "fixed_2d_torus_ref",
    ]
    Ns = [36, 64, 100]
    n_seeds = 8
    rows: list[dict[str, Any]] = []

    print("=== EXP-008f (H028): Trugenberger 4-Cycle Plaquette Plasticity Scaling (N=36, 64, 100 x 8 seeds) ===", flush=True)
    for mode in modes:
        for n in Ns:
            tm = time.perf_counter()
            for seed in range(n_seeds):
                rows.append(run_exp008f_trial(mode=mode, n=n, n_epochs=40, capacity=0.85, seed=seed))
            sub = [r for r in rows if r["mode"] == mode and r["N"] == n]
            print(
                f"  {mode:24s} N={n:3d}: lcc={np.mean([r['lcc_fraction_active'] for r in sub]):.3f} "
                f"diam={np.mean([r['lcc_diameter_active'] for r in sub]):4.2f} "
                f"aspl={np.mean([r['lcc_aspl_active'] for r in sub]):4.2f} "
                f"clust={np.mean([r['avg_clustering_active'] for r in sub]):.3f} "
                f"sq/e={np.mean([r['squares_per_edge'] for r in sub]):4.2f} "
                f"J={np.mean([r['active_edge_jaccard'] for r in sub]):.3f} "
                f"CE={np.mean([r['oos_ce_gain_bits'] for r in sub]):+.4f} ({time.perf_counter()-tm:.1f}s)",
                flush=True,
            )

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp008f_trials.csv", index=False)
    agg = df.groupby(["mode", "N"]).mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    # Fit diameter scaling exponent alpha: log(diam) = alpha * log(N) + c
    scaling_fits = {}
    for mode in modes:
        sub = agg[agg["mode"] == mode].sort_values("N")
        x = np.log(sub["N"].to_numpy(dtype=float))
        y = np.log(np.maximum(sub["lcc_diameter_active"].to_numpy(dtype=float), 1e-6))
        alpha_diam, _ = np.polyfit(x, y, 1)
        y_aspl = np.log(np.maximum(sub["lcc_aspl_active"].to_numpy(dtype=float), 1e-6))
        alpha_aspl, _ = np.polyfit(x, y_aspl, 1)
        scaling_fits[mode] = {"diam_exponent_alpha": float(alpha_diam), "aspl_exponent": float(alpha_aspl)}
    print("\n=== DIAMETER SCALING EXPONENTS (2D Torus = 0.50, Expander ~ 0.23) ===", scaling_fits, flush=True)

    elapsed = time.perf_counter() - t0
    save_json(
        res_dir / "summary.json",
        {"experiment": "EXP-008f", "elapsed_seconds": elapsed, "scaling_exponents": scaling_fits, "summary": agg.to_dict(orient="records")},
    )
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-008f", "elapsed_seconds": elapsed}))
    print(f"\nEXP-008f COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
