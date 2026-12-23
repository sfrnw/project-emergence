"""Run EXP-008g (H031): Ablation of Imposed Global Spectral Connectivity Priors vs Box-Capped MI Across N=36,64,100,144 (ep=120)."""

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


def fiedler_gradient_matrix(W: np.ndarray, deg_tol: float = 1e-4) -> tuple[np.ndarray, float]:
    """Basis-independent, strictly permutation-equivariant Fiedler proxy, averaged over near ties."""
    W_sym = 0.5 * (W + W.T)
    np.fill_diagonal(W_sym, 0.0)
    L = np.diag(W_sym.sum(axis=1)) - W_sym
    evals, evecs = np.linalg.eigh(L)
    lam2 = float(max(0.0, evals[1]))
    idx = [k for k in range(len(evals)) if abs(evals[k] - evals[1]) <= deg_tol]
    V = evecs[:, idx]
    # Remove the constant subspace, even for multiple zero eigenvalues.
    V = V - V.mean(axis=0)
    P2 = (V @ V.T) / (len(idx) - int(0 in idx))
    d = np.diag(P2)
    F = np.maximum(0.0, d[:, None] + d[None, :] - 2.0 * P2)
    np.fill_diagonal(F, 0.0)
    return 0.5 * (F + F.T), lam2


def effective_resistance_matrix(W: np.ndarray, eps: float = 1e-4) -> tuple[np.ndarray, float]:
    """Strictly permutation-equivariant spectrally clipped effective resistance matrix R_eff(i, j)."""
    W_sym = 0.5 * (W + W.T)
    np.fill_diagonal(W_sym, 0.0)
    L = np.diag(W_sym.sum(axis=1)) - W_sym
    evals, evecs = np.linalg.eigh(L)
    lam2 = float(max(0.0, evals[1]))
    inv_lam = 1.0 / np.maximum(evals, eps)
    V = evecs
    L_pinv = (V * inv_lam[None, :]) @ V.T
    d = np.diag(L_pinv)
    R = np.maximum(0.0, d[:, None] + d[None, :] - 2.0 * L_pinv)
    np.fill_diagonal(R, 0.0)
    return 0.5 * (R + R.T), lam2


def spectral_dimension_active(G: nx.Graph) -> float:
    """Normalized Laplacian finite heat-trace slope averaged over t in (2.0, 4.0, 8.0) on LCC."""
    if G.number_of_nodes() < 4 or G.number_of_edges() < 3:
        return 0.0
    lcc_nodes = max(nx.connected_components(G), key=len)
    if len(lcc_nodes) < 4:
        return 0.0
    sub = G.subgraph(lcc_nodes)
    L = nx.normalized_laplacian_matrix(sub).toarray().astype(np.float64)
    evals = np.maximum(0.0, np.linalg.eigvalsh(L))
    ds_vals = []
    for t in (2.0, 4.0, 8.0):
        w = np.exp(-evals * t)
        num = float(np.sum(evals * w))
        den = float(np.sum(w))
        if den > 1e-12:
            ds_vals.append(2.0 * t * num / den)
    return float(np.mean(ds_vals)) if ds_vals else 0.0


def _lcc_diam_and_frac(W: np.ndarray, rel_thresh: float) -> tuple[float, float, float]:
    n = W.shape[0]
    edges = active_edge_set(W, rel_thresh=rel_thresh)
    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from(edges)
    comps = list(nx.connected_components(G))
    lcc = max(comps, key=len) if comps else set()
    diam = float(nx.diameter(G.subgraph(lcc))) if len(lcc) > 1 else 0.0
    tot_w = float(W.sum())
    act_w = float(sum(2.0 * W[u, v] for u, v in edges))
    return float(len(lcc) / n), diam, float(act_w / max(tot_w, 1e-12))


def evaluate_graph_snapshot(W: np.ndarray, capacity: float = 0.85) -> dict[str, float]:
    """Structural diagnostics distinguishing exact isolated K5 components from overlapping K5+ cliques."""
    n = W.shape[0]
    edges = active_edge_set(W, rel_thresh=0.08)
    G = nx.Graph()
    G.add_nodes_from(range(n))
    G.add_edges_from(edges)
    comps = list(nx.connected_components(G))
    lcc = max(comps, key=len) if comps else set()
    diam = int(nx.diameter(G.subgraph(lcc))) if len(lcc) > 1 else 0
    aspl = float(nx.average_shortest_path_length(G.subgraph(lcc))) if len(lcc) > 1 else 0.0

    # Astra-calibrated distinction: isolated exact K5 components (O(|V|+|E|)) vs overlapping K5+ cliques (guarded against dense graphs)
    iso_k5 = [c for c in comps if len(c) == 5 and G.subgraph(c).number_of_edges() == 10]
    if G.number_of_edges() <= 8 * n:
        k5_cliques = [c for c in nx.find_cliques(G) if len(c) >= 5]
        nodes_in_k5 = set()
        for c in k5_cliques:
            nodes_in_k5.update(c)
        n_ov_k5 = float(len(k5_cliques))
        frac_in_k5 = float(len(nodes_in_k5) / n)
    else:
        n_ov_k5 = float("nan")
        frac_in_k5 = float("nan")

    tot_w = float(W.sum())
    act_w = float(sum(2.0 * W[u, v] for u, v in edges))
    max_row_err = float(np.max(np.abs(W.sum(axis=1) - capacity)))

    return {
        "k_eff": effective_degree(W),
        "max_row_err": max_row_err,
        "active_weight_mass_t08": float(act_w / max(tot_w, 1e-12)),
        "lcc_fraction_active": float(len(lcc) / n),
        "n_components_active": float(len(comps)),
        "lcc_diameter_active": float(diam),
        "lcc_aspl_active": aspl,
        "avg_clustering_active": float(nx.average_clustering(G)),
        "n_isolated_exact_k5": float(len(iso_k5)),
        "frac_nodes_isolated_k5": float(5 * len(iso_k5) / n),
        "n_overlapping_k5_cliques": n_ov_k5,
        "frac_nodes_in_k5": frac_in_k5,
        "normalized_gap": weighted_spectral_gap(W),
        "weighted_spectral_gap": float(np.linalg.eigvalsh(np.diag(W.sum(axis=1)) - W)[1]),
        "spectral_dim_mid": spectral_dimension_active(G),
    }


def evaluate_oos_final(W: np.ndarray, seed: int, capacity: float = 0.85) -> dict[str, float]:
    n = W.shape[0]
    snap = evaluate_graph_snapshot(W, capacity=capacity)
    # Threshold sensitivity audit (Astra Week 1 recommendation: 0.04, 0.08, 0.12)
    lcc_t04, diam_t04, mass_t04 = _lcc_diam_and_frac(W, 0.04)
    lcc_t12, diam_t12, mass_t12 = _lcc_diam_and_frac(W, 0.12)

    hist = _weighted_glauber_numba(W, n_burn=250, n_samples=3000, thin=2, seed=seed)
    MI = compute_pairwise_information_stats(hist)["MI"].copy()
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

    return {
        **snap,
        "lcc_t04": lcc_t04,
        "diam_t04": diam_t04,
        "mass_t04": mass_t04,
        "lcc_t12": lcc_t12,
        "diam_t12": diam_t12,
        "mass_t12": mass_t12,
        "oos_mi_locality_ratio": oos_mi_ratio,
        "oos_ce_gain_bits": float(np.mean(ce_rand) - np.mean(ce_local)),
    }


def run_exp008g_trial(
    mode: str,
    n: int,
    n_epochs: int = 120,
    capacity: float = 0.85,
    seed: int = 0,
    archive: Path | None = None,
    seed_schedule: tuple[int, ...] | None = None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if seed_schedule is not None and len(seed_schedule) != n_epochs + 2:
        raise ValueError("Expected initialization, one seed per epoch, and evaluation")
    rng = np.random.default_rng(seed if seed_schedule is None else seed_schedule[0])
    alpha = 0.35
    lam_shrink = 0.28 * capacity / (n - 1)
    lam_target = 1.6 * capacity / n

    if mode == "fixed_2d_torus_ref":
        side = int(round(math.sqrt(n)))
        G_lat = nx.convert_node_labels_to_integers(nx.grid_2d_graph(side, side, periodic=True))
        W = sinkhorn_symmetric_normalize(nx.to_numpy_array(G_lat, nodelist=range(n), dtype=np.float64), capacity=capacity)
    elif mode == "random_4reg_ctrl":
        G_reg = nx.convert_node_labels_to_integers(nx.random_regular_graph(4, n, seed=seed + 500 + n))
        W = sinkhorn_symmetric_normalize(nx.to_numpy_array(G_reg, nodelist=range(n), dtype=np.float64), capacity=capacity)
    else:
        noise = rng.normal(0.0, 2e-3 * (36.0 / n), size=(n, n))
        W = sinkhorn_symmetric_normalize(np.full((n, n), capacity / (n - 1)) + 0.5 * (noise + noise.T), capacity=capacity)

    prev_edges = active_edge_set(W, rel_thresh=0.08)
    last_jacc = 1.0
    checkpoints: list[dict[str, Any]] = []

    matrices = {}
    if mode not in ("fixed_2d_torus_ref", "random_4reg_ctrl"):
        for ep in range(1, n_epochs + 1):
            hist = _weighted_glauber_numba(W, n_burn=50, n_samples=350, thin=2, seed=seed * 2027 + ep * 53 + n if seed_schedule is None else seed_schedule[ep])
            MI = compute_pairwise_information_stats(hist)["MI"].copy()
            np.fill_diagonal(MI, 0.0)
            drive = (MI + 1e-6) ** 1.5
            drive_norm = drive / max(float(drive.mean()), 1e-12)

            if mode == "birkhoff_box_cap_mi_ep120":
                total_drive = drive_norm
            elif mode == "adaptive_fiedler_mi":
                F, lam2 = fiedler_gradient_matrix(W)
                gamma = 0.45 * max(0.0, 1.0 - lam2 / max(lam_target, 1e-9))
                F_norm = F / max(float(F.mean()), 1e-12)
                total_drive = drive_norm + gamma * F_norm
            elif mode == "const_fiedler_mi":
                F, _ = fiedler_gradient_matrix(W)
                F_norm = F / max(float(F.mean()), 1e-12)
                total_drive = drive_norm + 0.25 * F_norm
            elif mode == "kirchhoff_reff_mi":
                R, lam2 = effective_resistance_matrix(W, eps=1e-4)
                gamma = 0.35 * max(0.0, 1.0 - lam2 / max(lam_target, 1e-9))
                R_norm = R / max(float(R.mean()), 1e-12)
                total_drive = drive_norm + gamma * R_norm
            else:
                raise ValueError(f"Unknown mode: {mode}")

            W_raw = (1.0 - alpha) * W + alpha * (total_drive / max(float(total_drive.mean()), 1e-12)) * (capacity / (n - 1))
            W = birkhoff_box_project(np.maximum(0.0, W_raw - lam_shrink) + 1e-6, capacity=capacity, max_edge_frac=0.25, n_iter=50)

            curr_edges = active_edge_set(W, rel_thresh=0.08)
            last_jacc = len(curr_edges & prev_edges) / max(len(curr_edges | prev_edges), 1)
            prev_edges = curr_edges

            if ep in (40, 80, 120):
                matrices[f"ep{ep}"] = W.copy()
                snap = evaluate_graph_snapshot(W, capacity=capacity)
                checkpoints.append({"mode": mode, "N": n, "seed": seed, "epoch": ep, "active_edge_jaccard": float(last_jacc), **snap})
    else:
        snap = evaluate_graph_snapshot(W, capacity=capacity)
        for ep in (40, 80, 120):
            checkpoints.append({"mode": mode, "N": n, "seed": seed, "epoch": ep, "active_edge_jaccard": 1.0, **snap})

    if archive is not None:
        archive.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(archive / f"{mode}_{n}_{seed}.npz", **(matrices or {"fixed": W}))
    oos = evaluate_oos_final(W, seed=seed * 9973 + n * 17 + 11 if seed_schedule is None else seed_schedule[-1], capacity=capacity)
    final_row = {"mode": mode, "N": n, "seed": seed, "n_epochs": n_epochs, "active_edge_jaccard": float(last_jacc), **oos}
    return final_row, checkpoints


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-008g"
    res_dir.mkdir(parents=True, exist_ok=True)

    modes = [
        "birkhoff_box_cap_mi_ep120",
        "adaptive_fiedler_mi",
        "const_fiedler_mi",
        "kirchhoff_reff_mi",
        "random_4reg_ctrl",
        "fixed_2d_torus_ref",
    ]
    Ns = [36, 64, 100, 144]
    n_seeds = 6
    rows: list[dict[str, Any]] = []
    ckpts: list[dict[str, Any]] = []

    print("=== EXP-008g (H031): Imposed Spectral Connectivity Priors vs Box-Cap MI (N=36,64,100,144 x 6 seeds, ep=120) ===", flush=True)
    for mode in modes:
        for n in Ns:
            tm = time.perf_counter()
            for seed in range(n_seeds):
                r, c = run_exp008g_trial(mode=mode, n=n, n_epochs=120, capacity=0.85, seed=seed, archive=res_dir / "weights")
                rows.append(r)
                ckpts.extend(c)
            sub = [r for r in rows if r["mode"] == mode and r["N"] == n]
            print(
                f"  {mode:26s} N={n:3d}: lcc={np.mean([r['lcc_fraction_active'] for r in sub]):.3f} "
                f"(t04={np.mean([r['lcc_t04'] for r in sub]):.2f},t12={np.mean([r['lcc_t12'] for r in sub]):.2f}) "
                f"isoK5={np.mean([r['frac_nodes_isolated_k5'] for r in sub]):.2f} "
                f"clust={np.mean([r['avg_clustering_active'] for r in sub]):.2f} "
                f"diam={np.mean([r['lcc_diameter_active'] for r in sub]):4.1f} "
                f"dS={np.mean([r['spectral_dim_mid'] for r in sub]):4.2f} "
                f"CE={np.mean([r['oos_ce_gain_bits'] for r in sub]):+.4f} ({time.perf_counter()-tm:.1f}s)",
                flush=True,
            )

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp008g_trials.csv", index=False)
    df_ck = pd.DataFrame(ckpts)
    df_ck.to_csv(res_dir / "exp008g_checkpoints.csv", index=False)
    agg = df.groupby(["mode", "N"]).mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)
    agg_ck = df_ck.groupby(["mode", "N", "epoch"]).mean(numeric_only=True).reset_index()
    agg_ck.to_csv(res_dir / "checkpoints_summary.csv", index=False)

    scaling_fits = {}
    for mode in modes:
        sub = agg[(agg["mode"] == mode) & (agg["N"] <= 100)].sort_values("N")
        x = np.log(sub["N"].to_numpy(dtype=float))
        y_d = np.log(np.maximum(sub["lcc_diameter_active"].to_numpy(dtype=float), 1e-6))
        y_a = np.log(np.maximum(sub["lcc_aspl_active"].to_numpy(dtype=float), 1e-6))
        alpha_diam, _ = np.polyfit(x, y_d, 1)
        alpha_aspl, _ = np.polyfit(x, y_a, 1)
        scaling_fits[mode] = {
            "diam_exponent_alpha": float(alpha_diam),
            "aspl_exponent": float(alpha_aspl),
            "min_lcc_ep120": float(sub["lcc_fraction_active"].min()),
            "max_iso_k5_frac_ep120": float(sub["frac_nodes_isolated_k5"].max()),
            "max_k5_frac_ep120": float(sub["frac_nodes_in_k5"].max()),
        }
    print("\n=== PRIMARY ep=120 SCALING EXPONENTS (N=36..100) ===", scaling_fits, flush=True)

    elapsed = time.perf_counter() - t0
    save_json(
        res_dir / "summary.json",
        {
            "experiment": "EXP-008g",
            "elapsed_seconds": elapsed,
            "note": "Spectral modes impose an explicit permutation-equivariant global connectivity prior, ablated against birkhoff_box_cap_mi_ep120 across N=36,64,100,144 and thresholds 0.04/0.08/0.12.",
            "scaling_exponents": scaling_fits,
            "summary": agg.to_dict(orient="records"),
            "checkpoints": agg_ck.to_dict(orient="records"),
        },
    )
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-008g", "elapsed_seconds": elapsed}))
    print(f"\nEXP-008g COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
