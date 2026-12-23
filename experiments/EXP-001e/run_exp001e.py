"""Run EXP-001e (H037a/H037b): Abstention-Capable FWER-Calibrated Precision & Ising-Logistic Graph Recovery."""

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
from scipy.stats import norm, spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.agent_network import generate_graph, simulate_wolff_ising

_spec1d = importlib.util.spec_from_file_location("exp001d_mod", ROOT / "experiments" / "EXP-001d" / "run_exp001d.py")
assert _spec1d is not None and _spec1d.loader is not None
_mod1d = importlib.util.module_from_spec(_spec1d)
_spec1d.loader.exec_module(_mod1d)
legacy_fwer_precision_stitch = _mod1d.fwer_precision_stitch

OUT = ROOT / "results" / "EXP-001e"


def stream(regime_id: int, n: int, seed: int, slot: int) -> int:
    return int(np.random.SeedSequence([105, regime_id, n, seed, slot]).generate_state(1)[0])


def validate_seeds() -> int:
    """Verify zero internal seed collisions across all 204 runs and evaluation slots."""
    configs = [
        (1, 36, 20), (1, 64, 20), (1, 100, 20),     # iid null
        (2, 36, 20), (2, 64, 20), (2, 100, 20),     # AR(1) phi=0.70 null
        (3, 72, 10), (4, 64, 10),                   # disconnected 2x6x6 and 4x4x4
        (5, 64, 8), (5, 100, 8),                    # lattice_2d
        (6, 64, 8), (6, 100, 8),                    # tree
        (7, 64, 8), (7, 100, 8),                    # regular_4
        (8, 64, 8), (8, 100, 8),                    # erdos_renyi
    ]
    vals = []
    for rid, n, n_seeds in configs:
        for s in range(n_seeds):
            for slot in (0, 1, 2):
                vals.append(stream(rid, n, s, slot))
    if min(vals) <= 60000 or len(vals) != len(set(vals)):
        raise ValueError("Seed collision or low seed detected in EXP-001e")
    return len(vals)


def per_vertex_lag1_autocorr(history: np.ndarray) -> np.ndarray:
    """Compute per-vertex lag-1 autocorrelation clipped to [-0.95, 0.95]."""
    X = history.astype(np.float64)
    Xc = X - X.mean(axis=0, keepdims=True)
    var = np.mean(Xc * Xc, axis=0)
    cov1 = np.mean(Xc[:-1] * Xc[1:], axis=0)
    phi = np.zeros(X.shape[1], dtype=np.float64)
    valid = var > 1e-12
    phi[valid] = cov1[valid] / var[valid]
    return np.clip(phi, -0.95, 0.95)


def bartlett_vif_matrix(history: np.ndarray) -> np.ndarray:
    """Pairwise Bartlett variance inflation factor (1 + |phi_i phi_j|) / (1 - |phi_i phi_j|) >= 1."""
    phi = per_vertex_lag1_autocorr(history)
    prod = np.clip(np.abs(np.outer(phi, phi)), 0.0, 0.95)
    return (1.0 + prod) / (1.0 - prod)


def reconstruct_bartlett_precision_bonf(
    history: np.ndarray,
    alpha: float = 0.05,
    ridge: float = 1e-4,
) -> tuple[nx.Graph, np.ndarray]:
    """Abstention-capable Bartlett-adjusted Fisher-z Bonferroni precision graph estimator (zero forced edges)."""
    T, N = history.shape
    X = history.astype(np.float64)
    Xc = X - X.mean(axis=0, keepdims=True)
    std = np.std(Xc, axis=0)
    valid = std > 1e-12
    Xs = np.zeros_like(Xc)
    Xs[:, valid] = Xc[:, valid] / std[None, valid]
    corr = (Xs.T @ Xs) / float(T)
    corr_reg = (1.0 - ridge) * corr + ridge * np.eye(N)
    prec = np.linalg.inv(corr_reg)
    d = np.sqrt(np.maximum(np.diag(prec), 1e-12))
    r_mat = -prec / np.outer(d, d)
    r_mat = 0.5 * (r_mat + r_mat.T)
    np.fill_diagonal(r_mat, 0.0)
    # Zero out frozen vertices
    r_mat[~valid, :] = 0.0
    r_mat[:, ~valid] = 0.0

    vif = bartlett_vif_matrix(history)
    t_eff = float(T) / vif
    dof = np.maximum(t_eff - float(N) - 1.0, 1.0)
    z_mat = np.sqrt(dof) * np.arctanh(np.clip(np.abs(r_mat), 0.0, 1.0 - 1e-12))

    n_pairs = N * (N - 1) // 2
    z_crit = float(norm.isf(alpha / (2.0 * max(n_pairs, 1))))

    G = nx.Graph()
    G.add_nodes_from(range(N))
    iu, iv = np.triu_indices(N, 1)
    keep = z_mat[iu, iv] >= z_crit
    for u, v in zip(iu[keep].tolist(), iv[keep].tolist()):
        G.add_edge(u, v, weight=float(abs(r_mat[u, v])))
    return G, z_mat


def _nodewise_logistic_wald(X_other: np.ndarray, y: np.ndarray, l2: float = 1e-3, max_iter: int = 12) -> tuple[np.ndarray, np.ndarray]:
    """Damped Newton-IRLS for binary logistic regression with tiny L2 stabilizer on non-intercept weights."""
    T, p = X_other.shape
    X = np.empty((T, p + 1), dtype=np.float64)
    X[:, 0] = 1.0
    X[:, 1:] = X_other
    pen = np.full(p + 1, l2, dtype=np.float64)
    pen[0] = 0.0

    theta = np.zeros(p + 1, dtype=np.float64)
    p_bar = float(np.clip(y.mean(), 1e-6, 1.0 - 1e-6))
    theta[0] = math.log(p_bar / (1.0 - p_bar))

    def _neg_loglik(th: np.ndarray) -> float:
        eta = np.clip(X @ th, -25.0, 25.0)
        # log(1 + exp(eta)) - y*eta
        ll = np.sum(np.logaddexp(0.0, eta) - y * eta)
        return float(ll + 0.5 * np.sum(pen * th * th))

    curr_loss = _neg_loglik(theta)
    H_hess = np.eye(p + 1, dtype=np.float64)
    for _ in range(max_iter):
        eta = np.clip(X @ theta, -25.0, 25.0)
        prob = 1.0 / (1.0 + np.exp(-eta))
        w = np.maximum(prob * (1.0 - prob), 1e-8)
        grad = X.T @ (prob - y) + pen * theta
        Xw = X * np.sqrt(w)[:, None]
        H_hess = Xw.T @ Xw
        H_hess.flat[:: p + 2] += pen + 1e-9
        try:
            step = np.linalg.solve(H_hess, grad)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(H_hess, grad, rcond=None)[0]

        scale = 1.0
        for _bt in range(6):
            cand = theta - scale * step
            cand_loss = _neg_loglik(cand)
            if cand_loss <= curr_loss + 1e-9:
                theta = cand
                curr_loss = cand_loss
                break
            scale *= 0.5
        if float(np.max(np.abs(scale * step))) < 1e-6:
            break

    cov = np.linalg.inv(H_hess)
    se = np.sqrt(np.maximum(np.diag(cov)[1:], 1e-15))
    return theta[1:], se


def reconstruct_ising_logistic_wald_bonf(
    history: np.ndarray,
    alpha: float = 0.05,
    l2: float = 1e-3,
) -> tuple[nx.Graph, np.ndarray]:
    """Abstention-capable exact nodewise Ising logistic Wald estimator with Bartlett VIF and symmetric AND-rule."""
    T, N = history.shape
    H_bin = history.astype(np.float64)
    S = 2.0 * H_bin - 1.0
    vif_sqrt = np.sqrt(bartlett_vif_matrix(history))

    z_dir = np.zeros((N, N), dtype=np.float64)
    all_idx = np.arange(N)
    for i in range(N):
        y = H_bin[:, i]
        if float(y.var()) < 1e-12:
            continue
        others = all_idx[all_idx != i]
        beta_hat, se_hat = _nodewise_logistic_wald(S[:, others], y, l2=l2)
        z_dir[i, others] = np.abs(beta_hat) / (se_hat * vif_sqrt[i, others])

    # Conservative symmetric AND-rule: both directional Wald tests must clear Bonferroni!
    z_sym = np.minimum(z_dir, z_dir.T)
    np.fill_diagonal(z_sym, 0.0)

    n_pairs = N * (N - 1) // 2
    z_crit = float(norm.isf(alpha / (2.0 * max(n_pairs, 1))))

    G = nx.Graph()
    G.add_nodes_from(range(N))
    iu, iv = np.triu_indices(N, 1)
    keep = z_sym[iu, iv] >= z_crit
    for u, v in zip(iu[keep].tolist(), iv[keep].tolist()):
        G.add_edge(u, v, weight=float(z_sym[u, v]))
    return G, z_sym


def simulate_ar1_independent_null(n: int, n_samples: int, flip_prob: float, seed: int) -> np.ndarray:
    """Independent per-vertex symmetric binary Markov chains with exact lag-1 autocorrelation phi = 1 - 2*flip_prob."""
    rng = np.random.default_rng(seed)
    hist = np.empty((n_samples, n), dtype=np.uint8)
    curr = (rng.random(n) < 0.5).astype(np.uint8)
    flips = (rng.random((n_samples, n)) < flip_prob).astype(np.uint8)
    for t in range(n_samples):
        curr = curr ^ flips[t]
        hist[t] = curr
    return hist


def make_disjoint_grids(n_blocks: int, side: int) -> nx.Graph:
    blocks = [nx.convert_node_labels_to_integers(nx.grid_2d_graph(side, side, periodic=True)) for _ in range(n_blocks)]
    return nx.disjoint_union_all(blocks)


def canonical_edges(G: nx.Graph) -> set[tuple[int, int]]:
    return {(u, v) if u < v else (v, u) for u, v in G.edges()}


def evaluate_graph_recovery(G_true: nx.Graph, G_hat: nx.Graph) -> dict[str, float]:
    n = G_true.number_of_nodes()
    e_true = canonical_edges(G_true)
    e_hat = canonical_edges(G_hat)
    tp = len(e_true & e_hat)
    fp = len(e_hat - e_true)
    fn = len(e_true - e_hat)
    prec = float(tp / (tp + fp)) if (tp + fp) > 0 else (1.0 if len(e_true) == 0 else 0.0)
    rec = float(tp / (tp + fn)) if (tp + fn) > 0 else 1.0
    f1 = float(2.0 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0

    # Component fidelity & cross-component false bridges
    true_comps = list(nx.connected_components(G_true))
    hat_comps = list(nx.connected_components(G_hat))
    comp_id = {}
    for cid, comp in enumerate(true_comps):
        for v in comp:
            comp_id[v] = cid
    cross_fp = sum(1 for u, v in e_hat if comp_id[u] != comp_id[v])

    # Within-component geodesic Spearman rho_S strictly on pairs connected in BOTH G_true and G_hat
    true_d: dict[int, dict[int, int]] = dict(nx.all_pairs_shortest_path_length(G_true))
    hat_d: dict[int, dict[int, int]] = dict(nx.all_pairs_shortest_path_length(G_hat))
    t_vals, h_vals = [], []
    n_true_conn_pairs = 0
    for u in range(n):
        tu = true_d[u]
        hu = hat_d[u]
        for v in range(u + 1, n):
            if v in tu:
                n_true_conn_pairs += 1
                if v in hu:
                    t_vals.append(tu[v])
                    h_vals.append(hu[v])
    pair_cov = float(len(t_vals) / n_true_conn_pairs) if n_true_conn_pairs > 0 else float("nan")
    if len(t_vals) >= 3 and len(set(t_vals)) > 1 and len(set(h_vals)) > 1:
        rho_s = float(spearmanr(t_vals, h_vals).statistic)
    else:
        rho_s = float("nan")

    return {
        "n_true_edges": float(len(e_true)),
        "n_hat_edges": float(len(e_hat)),
        "tp": float(tp),
        "fp": float(fp),
        "fn": float(fn),
        "any_fp": float(fp > 0),
        "precision": prec,
        "recall": rec,
        "edge_f1": f1,
        "n_true_comps": float(len(true_comps)),
        "n_hat_comps": float(len(hat_comps)),
        "exact_comp_match": float(len(true_comps) == len(hat_comps)),
        "n_cross_comp_fp": float(cross_fp),
        "pair_coverage": pair_cov,
        "geodesic_spearman": rho_s,
    }


def main() -> None:
    t0 = time.perf_counter()
    n_seeds_total = validate_seeds()
    OUT.mkdir(parents=True, exist_ok=True)

    T_SAMPLES = 4000
    BETA = 0.30
    rows: list[dict[str, Any]] = []

    def _run_estimators(regime: str, family: str, n: int, seed: int, rid: int, G_true: nx.Graph, hist: np.ndarray) -> None:
        phi_mean = float(np.mean(per_vertex_lag1_autocorr(hist)))
        G_prec, _ = reconstruct_bartlett_precision_bonf(hist, alpha=0.05, ridge=1e-4)
        G_log, _ = reconstruct_ising_logistic_wald_bonf(hist, alpha=0.05, l2=1e-3)
        _, G_leg, _ = legacy_fwer_precision_stitch(hist, seed=stream(rid, n, seed, 2), ridge=0.02)

        for method, G_hat in [
            ("bartlett_precision_bonf", G_prec),
            ("ising_logistic_wald_bonf", G_log),
            ("exp001d_mst_legacy", G_leg),
        ]:
            m = evaluate_graph_recovery(G_true, G_hat)
            rows.append(
                {
                    "regime": regime,
                    "family": family,
                    "N": n,
                    "seed": seed,
                    "method": method,
                    "mean_lag1_phi": phi_mean,
                    **m,
                }
            )

    print("=== EXP-001e (H037a/H037b): Abstention-Capable FWER-Calibrated Graph Recovery ===", flush=True)

    # 1. Edgeless iid fair-bit global null (60 runs)
    t1 = time.perf_counter()
    for n in (36, 64, 100):
        G_empty = nx.empty_graph(n)
        for seed in range(20):
            rng = np.random.default_rng(stream(1, n, seed, 0))
            hist = (rng.random((T_SAMPLES, n)) < 0.5).astype(np.uint8)
            _run_estimators("null_iid", "empty_iid", n, seed, 1, G_empty, hist)
    print(f"  [1/4] Edgeless iid nulls (60 runs) done in {time.perf_counter()-t1:.1f}s", flush=True)

    # 2. Edgeless autocorrelated AR(1) Markov-chain null (phi=0.70, 60 runs)
    t2 = time.perf_counter()
    for n in (36, 64, 100):
        G_empty = nx.empty_graph(n)
        for seed in range(20):
            hist = simulate_ar1_independent_null(n, T_SAMPLES, flip_prob=0.15, seed=stream(2, n, seed, 0))
            _run_estimators("null_ar1_phi70", "empty_ar1", n, seed, 2, G_empty, hist)
    print(f"  [2/4] Edgeless AR(1) phi=0.70 nulls (60 runs) done in {time.perf_counter()-t2:.1f}s", flush=True)

    # 3. Disconnected multi-component ferromagnetic Ising (20 runs)
    t3 = time.perf_counter()
    for rid, family, n_blocks, side in [(3, "disjoint_2x_grid6x6", 2, 6), (4, "disjoint_4x_grid4x4", 4, 4)]:
        G_disc = make_disjoint_grids(n_blocks, side)
        n = G_disc.number_of_nodes()
        cps = max(12, int(round(0.60 * n)))
        for seed in range(10):
            hist = simulate_wolff_ising(G_disc, beta=BETA, n_samples=T_SAMPLES, n_burn=600, clusters_per_sample=cps, seed=stream(rid, n, seed, 0))
            _run_estimators("disconnected_ising", family, n, seed, rid, G_disc, hist)
    print(f"  [3/4] Disconnected Ising grids (20 runs) done in {time.perf_counter()-t3:.1f}s", flush=True)

    # 4. Connected ferromagnetic Ising families (64 runs)
    t4 = time.perf_counter()
    for rid, family in [(5, "lattice_2d"), (6, "tree"), (7, "regular"), (8, "erdos_renyi")]:
        for n in (64, 100):
            cps = max(12, int(round(0.60 * n)))
            for seed in range(8):
                G_conn = generate_graph(family, n=n, seed=stream(rid, n, seed, 1))
                hist = simulate_wolff_ising(G_conn, beta=BETA, n_samples=T_SAMPLES, n_burn=600, clusters_per_sample=cps, seed=stream(rid, n, seed, 0))
                _run_estimators("connected_ising", family, n, seed, rid, G_conn, hist)
    print(f"  [4/4] Connected Ising families (64 runs) done in {time.perf_counter()-t4:.1f}s", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(OUT / "trials.csv", index=False)
    agg = df.groupby(["regime", "family", "N", "method"]).mean(numeric_only=True).reset_index()
    agg.to_csv(OUT / "summary_table.csv", index=False)

    # Evaluate pre-registered H037a & H037b gates cleanly per method!
    gate_results: dict[str, dict[str, Any]] = {}
    for method in ("bartlett_precision_bonf", "ising_logistic_wald_bonf", "exp001d_mst_legacy"):
        sub = df[df["method"] == method]
        iid_sub = sub[sub["regime"] == "null_iid"]
        ar1_sub = sub[sub["regime"] == "null_ar1_phi70"]
        disc_sub = sub[sub["regime"] == "disconnected_ising"]
        conn_sub = sub[sub["regime"] == "connected_ising"]

        iid_fwer = float(iid_sub["any_fp"].mean())
        ar1_fwer = float(ar1_sub["any_fp"].mean())
        iid_max_size_fwer = float(iid_sub.groupby("N")["any_fp"].mean().max())
        ar1_max_size_fwer = float(ar1_sub.groupby("N")["any_fp"].mean().max())

        disc_ok = True
        disc_stats = {}
        for fam in ("disjoint_2x_grid6x6", "disjoint_4x_grid4x4"):
            p = disc_sub[disc_sub["family"] == fam]
            f1_m = float(p["edge_f1"].mean())
            comp_m = int(p["exact_comp_match"].sum())
            zero_bridge = int((p["n_cross_comp_fp"] == 0).sum())
            disc_stats[fam] = {"edge_f1": f1_m, "exact_comp_runs": comp_m, "zero_bridge_runs": zero_bridge}
            if not (f1_m >= 0.98 and comp_m >= 9 and zero_bridge >= 9):
                disc_ok = False

        h037a_pass = bool(
            iid_fwer <= 0.10
            and ar1_fwer <= 0.10
            and iid_max_size_fwer <= 0.15
            and ar1_max_size_fwer <= 0.15
            and disc_ok
        )

        conn_cells_ok = True
        min_cell_f1 = 1.0
        min_cell_rho = 1.0
        min_cell_cov = 1.0
        for (fam, n_val), p in conn_sub.groupby(["family", "N"]):
            f1_m = float(p["edge_f1"].mean())
            rho_m = float(p["geodesic_spearman"].mean())
            cov_m = float(p["pair_coverage"].mean())
            min_cell_f1 = min(min_cell_f1, f1_m)
            min_cell_rho = min(min_cell_rho, rho_m)
            min_cell_cov = min(min_cell_cov, cov_m)
            if not (f1_m >= 0.95 and rho_m >= 0.95 and cov_m >= 0.98):
                conn_cells_ok = False
        strong_fwer = float(conn_sub["any_fp"].mean())
        mean_fp_conn = float(conn_sub["fp"].mean())
        h037b_pass = bool(conn_cells_ok and strong_fwer <= 0.15)

        gate_results[method] = {
            "h037a_pass": h037a_pass,
            "h037b_pass": h037b_pass,
            "null_iid_fwer": iid_fwer,
            "null_iid_max_size_fwer": iid_max_size_fwer,
            "null_ar1_fwer": ar1_fwer,
            "null_ar1_max_size_fwer": ar1_max_size_fwer,
            "disconnected": disc_stats,
            "connected_min_cell_f1": min_cell_f1,
            "connected_min_cell_rho": min_cell_rho,
            "connected_min_cell_cov": min_cell_cov,
            "connected_strong_fwer": strong_fwer,
            "connected_mean_fp": mean_fp_conn,
        }
        print(
            f"\n  METHOD {method:26s}: H037a={h037a_pass} H037b={h037b_pass} | "
            f"iid_FWER={iid_fwer:.3f} ar1_FWER={ar1_fwer:.3f} | "
            f"conn_min_F1={min_cell_f1:.4f} min_rho={min_cell_rho:.4f} cov={min_cell_cov:.4f} strong_FWER={strong_fwer:.3f} (mean_fp={mean_fp_conn:.2f})",
            flush=True,
        )

    elapsed = time.perf_counter() - t0
    save_json(
        OUT / "summary.json",
        {
            "experiment": "EXP-001e",
            "elapsed_seconds": elapsed,
            "distinct_seed_count": n_seeds_total,
            "gates": gate_results,
            "summary": agg.to_dict(orient="records"),
        },
    )
    save_json(OUT / "provenance.json", collect_provenance({"experiment": "EXP-001e", "distinct_seed_count": n_seeds_total, "elapsed": elapsed}))
    print(f"\nEXP-001e COMPLETE in {elapsed:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
