"""Information-theoretic, statistical, and correlation distance matrices, metric audits, and geometry reconstruction."""

from __future__ import annotations

from typing import Any

import networkx as nx
import numpy as np
from numba import njit
from scipy.stats import pearsonr, rankdata, spearmanr


def compute_roc_auc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Exact tie-aware ROC-AUC via Mann-Whitney U rank statistic."""
    y = np.asarray(y_true, dtype=np.int32)
    s = np.asarray(y_score, dtype=np.float64)
    n_pos = int(np.sum(y == 1))
    n_neg = int(np.sum(y == 0))
    if n_pos == 0 or n_neg == 0:
        return 0.5
    ranks = rankdata(s, method="average")
    sum_pos_ranks = float(np.sum(ranks[y == 1]))
    u_stat = sum_pos_ranks - n_pos * (n_pos + 1) / 2.0
    return float(u_stat / (n_pos * n_neg))


def compute_average_precision(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Exact Average Precision (step-wise area under precision-recall curve, tie-safe)."""
    y = np.asarray(y_true, dtype=np.int32)
    s = np.asarray(y_score, dtype=np.float64)
    n_pos = int(np.sum(y == 1))
    if n_pos == 0:
        return 0.0
    order = np.argsort(-s, kind="mergesort")
    y_sorted = y[order]
    s_sorted = s[order]
    # Group by distinct threshold values so ties are handled exactly
    distinct_idx = np.where(np.diff(s_sorted) != 0)[0]
    threshold_idx = np.r_[distinct_idx, y_sorted.size - 1]
    tps = np.cumsum(y_sorted)[threshold_idx]
    fps = (1 + threshold_idx) - tps
    precisions = tps / (tps + fps)
    recalls = tps / n_pos
    recalls_prev = np.r_[0.0, recalls[:-1]]
    return float(np.sum((recalls - recalls_prev) * precisions))


OBSERVER_METRICS = [
    "d_VI",
    "d_NVI",
    "d_neglog_MI",
    "d_TV_ind",
    "d_JSD_prof",
    "d_corr_euclid",
    "d_corr_sine",
    "d_corr_naive",
    "d_neglog_corr",
]

THEORETICALLY_METRIC = {
    "d_VI": True,
    "d_NVI": True,
    "d_neglog_MI": False,
    "d_TV_ind": False,
    "d_JSD_prof": True,
    "d_corr_euclid": True,
    "d_corr_sine": True,
    "d_corr_naive": False,
    "d_neglog_corr": False,
}


def _xlog2x(p: np.ndarray) -> np.ndarray:
    out = np.zeros_like(p, dtype=np.float64)
    mask = p > 0.0
    out[mask] = p[mask] * np.log2(p[mask])
    return out


def compute_pairwise_information_stats(history: np.ndarray) -> dict[str, np.ndarray]:
    """Compute exact pairwise binary marginals, joint entropies, MI, TV independence, and Pearson correlation."""
    X = history.astype(np.float64)
    T, N = X.shape
    X1 = X
    X0 = 1.0 - X

    p11 = (X1.T @ X1) / T
    p10 = (X1.T @ X0) / T
    p01 = (X0.T @ X1) / T
    p00 = (X0.T @ X0) / T

    p1 = X.mean(axis=0)
    p0 = 1.0 - p1

    # Single-node entropies H(X_i) in bits
    H_marg = -(_xlog2x(p0) + _xlog2x(p1))

    # Joint entropies H(X_i, X_j) in bits
    H_joint = -(_xlog2x(p00) + _xlog2x(p01) + _xlog2x(p10) + _xlog2x(p11))
    # Enforce exact symmetry and diagonal H(X_i, X_i) = H(X_i)
    H_joint = 0.5 * (H_joint + H_joint.T)
    np.fill_diagonal(H_joint, H_marg)

    # Mutual information I(X_i; X_j) = H(X_i) + H(X_j) - H(X_i, X_j)
    MI = np.maximum(0.0, H_marg[:, None] + H_marg[None, :] - H_joint)
    MI = 0.5 * (MI + MI.T)
    np.fill_diagonal(MI, H_marg)

    # Total variation distance between joint p_ij and product p_i x p_j
    q11 = np.outer(p1, p1)
    q10 = np.outer(p1, p0)
    q01 = np.outer(p0, p1)
    q00 = np.outer(p0, p0)
    tv_ind = 0.5 * (
        np.abs(p11 - q11) + np.abs(p10 - q10) + np.abs(p01 - q01) + np.abs(p00 - q00)
    )
    tv_ind = 0.5 * (tv_ind + tv_ind.T)

    # Pearson correlation rho_ij (handle zero-variance frozen spins cleanly)
    Xc = X - p1[None, :]
    var = np.mean(Xc * Xc, axis=0)
    std = np.sqrt(var)
    cov = (Xc.T @ Xc) / T
    denom = np.outer(std, std)
    rho = np.zeros((N, N), dtype=np.float64)
    valid = denom > 1e-12
    rho[valid] = np.clip(cov[valid] / denom[valid], -1.0, 1.0)
    rho = 0.5 * (rho + rho.T)
    np.fill_diagonal(rho, 1.0)

    return {
        "H_marg": H_marg,
        "H_joint": H_joint,
        "MI": MI,
        "tv_ind": tv_ind,
        "rho": rho,
        "frozen_fraction": float(np.mean(var <= 1e-12)),
        "mean_entropy": float(np.mean(H_marg)),
    }


def compute_all_observer_distances(history: np.ndarray, delta: float = 1e-4) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    """Compute all 9 observer-computable distance matrices from binary state histories alone."""
    stats = compute_pairwise_information_stats(history)
    H_marg = stats["H_marg"]
    H_joint = stats["H_joint"]
    MI = stats["MI"]
    tv_ind = stats["tv_ind"]
    rho = stats["rho"]
    N = len(H_marg)

    # 1. Variation of Information: H(X,Y) - I(X;Y)
    d_VI = np.maximum(0.0, H_joint - MI)
    np.fill_diagonal(d_VI, 0.0)

    # 2. Normalized Variation of Information (Rajski distance): 1 - I(X;Y)/H(X,Y)
    d_NVI = np.zeros((N, N), dtype=np.float64)
    nz = H_joint > 1e-12
    d_NVI[nz] = np.clip(1.0 - MI[nz] / H_joint[nz], 0.0, 1.0)
    np.fill_diagonal(d_NVI, 0.0)

    # 3. Negative-log normalized MI proxy (Cao-Carroll-Michalakis inspired; non-metric control)
    geom_H = np.sqrt(np.outer(H_marg, H_marg))
    ratio_mi = (MI + delta) / (geom_H + delta)
    d_neglog_MI = np.maximum(0.0, -np.log(np.clip(ratio_mi, delta, 1.0)))
    np.fill_diagonal(d_neglog_MI, 0.0)

    # 4. Statistical distinguishability (joint vs product TV dissimilarity)
    # Note: max TV for binary pair is 0.5 (achieved when H=1 bit and X_i = X_j).
    d_TV_ind = np.clip(1.0 - 2.0 * tv_ind, 0.0, 1.0)
    np.fill_diagonal(d_TV_ind, 0.0)

    # 5. Information-profile Jensen-Shannon distance sqrt(JSD(w_i || w_j))
    # Build normalized MI profile per node (with tiny uniform floor to handle frozen nodes)
    W = MI.copy()
    row_sums = W.sum(axis=1, keepdims=True)
    W_norm = np.where(row_sums > 1e-12, W / np.maximum(row_sums, 1e-12), 1.0 / N)
    # Pairwise JSD in base 2 => sqrt(JSD) in [0, 1]
    d_JSD_prof = np.zeros((N, N), dtype=np.float64)
    for i in range(N):
        pi = W_norm[i]
        for j in range(i + 1, N):
            pj = W_norm[j]
            m = 0.5 * (pi + pj)
            # KL(pi || m) + KL(pj || m)
            kl_i = np.sum(np.where(pi > 0, pi * np.log2(np.maximum(pi, 1e-300) / np.maximum(m, 1e-300)), 0.0))
            kl_j = np.sum(np.where(pj > 0, pj * np.log2(np.maximum(pj, 1e-300) / np.maximum(m, 1e-300)), 0.0))
            jsd = max(0.0, 0.5 * (kl_i + kl_j))
            val = float(np.sqrt(jsd))
            d_JSD_prof[i, j] = val
            d_JSD_prof[j, i] = val

    # 6. Euclidean correlation distance sqrt(2*(1 - rho))
    d_corr_euclid = np.sqrt(np.maximum(0.0, 2.0 * (1.0 - rho)))
    np.fill_diagonal(d_corr_euclid, 0.0)

    # 7. Unsigned sine correlation distance sqrt(1 - rho^2)
    d_corr_sine = np.sqrt(np.maximum(0.0, 1.0 - rho * rho))
    np.fill_diagonal(d_corr_sine, 0.0)

    # 8. Naive correlation dissimilarity 1 - |rho| (known non-metric control)
    d_corr_naive = np.maximum(0.0, 1.0 - np.abs(rho))
    np.fill_diagonal(d_corr_naive, 0.0)

    # 9. Negative-log |rho| proxy (exact linear map to d_G on trees!)
    d_neglog_corr = np.maximum(0.0, -np.log(np.maximum(np.abs(rho), delta)))
    np.fill_diagonal(d_neglog_corr, 0.0)

    distances = {
        "d_VI": d_VI,
        "d_NVI": d_NVI,
        "d_neglog_MI": d_neglog_MI,
        "d_TV_ind": d_TV_ind,
        "d_JSD_prof": d_JSD_prof,
        "d_corr_euclid": d_corr_euclid,
        "d_corr_sine": d_corr_sine,
        "d_corr_naive": d_corr_naive,
        "d_neglog_corr": d_neglog_corr,
    }
    meta = {
        "frozen_fraction": stats["frozen_fraction"],
        "mean_entropy": stats["mean_entropy"],
        "MI": MI,
        "rho": rho,
    }
    return distances, meta


@njit(cache=True)
def _triangle_audit_numba(D: np.ndarray, tol: float) -> tuple[int, int, float]:
    n = D.shape[0]
    violations = 0
    total = 0
    max_rel_excess = 0.0
    for i in range(n):
        for k in range(n):
            if i == k:
                continue
            dik = D[i, k]
            denom = dik if dik > tol else tol
            for j in range(n):
                if j == i or j == k:
                    continue
                total += 1
                excess = dik - (D[i, j] + D[j, k])
                if excess > tol:
                    violations += 1
                    rel = excess / denom
                    if rel > max_rel_excess:
                        max_rel_excess = rel
    return violations, total, max_rel_excess


def check_metric_axioms(D: np.ndarray, tol: float = 1e-10) -> dict[str, Any]:
    """Audit all four metric axioms exactly over all ordered triples."""
    min_val = float(np.min(D))
    max_diag = float(np.max(np.abs(np.diag(D))))
    sym_err = float(np.max(np.abs(D - D.T)))
    violations, total, max_rel_excess = _triangle_audit_numba(D.astype(np.float64), float(tol))
    off_diag = D[~np.eye(D.shape[0], dtype=bool)]
    zero_offdiag_frac = float(np.mean(off_diag <= tol)) if off_diag.size > 0 else 0.0

    nonneg_ok = min_val >= -tol
    diag_ok = max_diag <= tol
    sym_ok = sym_err <= tol
    tri_ok = violations == 0

    return {
        "is_pseudometric": bool(nonneg_ok and diag_ok and sym_ok and tri_ok),
        "is_strict_metric": bool(nonneg_ok and diag_ok and sym_ok and tri_ok and zero_offdiag_frac == 0.0),
        "min_value": min_val,
        "max_diag_error": max_diag,
        "symmetry_error": sym_err,
        "triangle_violations": int(violations),
        "triangle_total_triples": int(total),
        "triangle_violation_rate": float(violations / max(total, 1)),
        "triangle_max_rel_excess": float(max_rel_excess),
        "zero_offdiag_fraction": zero_offdiag_frac,
    }


def classical_mds(D: np.ndarray, n_components: int = 2) -> tuple[np.ndarray, float]:
    """Classical metric multidimensional scaling (Torgerson) and Kruskal Stress-1."""
    n = D.shape[0]
    D2 = D * D
    J = np.eye(n) - np.ones((n, n)) / n
    B = -0.5 * (J @ D2 @ J)
    B = 0.5 * (B + B.T)
    eigvals, eigvecs = np.linalg.eigh(B)
    idx = np.argsort(eigvals)[::-1]
    eigvals = eigvals[idx]
    eigvecs = eigvecs[:, idx]

    pos_vals = np.maximum(eigvals[:n_components], 0.0)
    coords = eigvecs[:, :n_components] * np.sqrt(pos_vals)[None, :]

    # Reconstructed Euclidean distances
    diff = coords[:, None, :] - coords[None, :, :]
    D_hat = np.sqrt(np.maximum(0.0, np.sum(diff * diff, axis=-1)))
    iu = np.triu_indices(n, k=1)
    denom = float(np.sum(D[iu] ** 2))
    stress1 = float(np.sqrt(np.sum((D[iu] - D_hat[iu]) ** 2) / denom)) if denom > 1e-12 else 0.0
    return coords, stress1


def chow_liu_f1(MI: np.ndarray, G_true: nx.Graph) -> float:
    """Compute F1 score of Chow-Liu maximum spanning tree edges vs true graph edges."""
    n = MI.shape[0]
    complete = nx.Graph()
    for i in range(n):
        for j in range(i + 1, n):
            complete.add_edge(i, j, weight=float(MI[i, j]))
    mst = nx.maximum_spanning_tree(complete, weight="weight")
    pred_edges = {tuple(sorted(e)) for e in mst.edges()}
    true_edges = {tuple(sorted(e)) for e in G_true.edges()}
    tp = len(pred_edges & true_edges)
    if tp == 0:
        return 0.0
    prec = tp / len(pred_edges)
    rec = tp / len(true_edges)
    return float(2.0 * prec * rec / (prec + rec))


def evaluate_distance_vs_graph(
    D_obs: np.ndarray,
    D_geo: np.ndarray,
    D_diff: np.ndarray,
    G_true: nx.Graph,
) -> dict[str, Any]:
    """Compare an observer-derived distance matrix against hidden graph geometry and edges."""
    n = D_obs.shape[0]
    iu = np.triu_indices(n, k=1)
    obs_vec = D_obs[iu]
    geo_vec = D_geo[iu]
    diff_vec = D_diff[iu]

    def _safe_spearman(a: np.ndarray, b: np.ndarray) -> float:
        if np.std(a) < 1e-12 or np.std(b) < 1e-12:
            return 0.0
        r = spearmanr(a, b).statistic
        return 0.0 if np.isnan(r) else float(r)

    def _safe_pearson(a: np.ndarray, b: np.ndarray) -> float:
        if np.std(a) < 1e-12 or np.std(b) < 1e-12:
            return 0.0
        r = pearsonr(a, b).statistic
        return 0.0 if np.isnan(r) else float(r)

    spearman_geo = _safe_spearman(obs_vec, geo_vec)
    pearson_geo = _safe_pearson(obs_vec, geo_vec)
    spearman_diff = _safe_spearman(obs_vec, diff_vec)

    # Edge recovery from smallest distances (-D_obs as edge score)
    A = nx.to_numpy_array(G_true, nodelist=range(n), dtype=np.int32)
    y_true = A[iu]
    scores = -obs_vec
    if len(np.unique(y_true)) == 2 and np.std(scores) > 1e-12:
        auroc = compute_roc_auc(y_true, scores)
        auprc = compute_average_precision(y_true, scores)
    else:
        auroc = 0.5
        auprc = float(np.mean(y_true))

    # Top-|E| edge F1
    n_edges = int(y_true.sum())
    if n_edges > 0:
        top_idx = np.argsort(obs_vec)[:n_edges]
        tp = int(y_true[top_idx].sum())
        top_e_f1 = float(tp / n_edges)  # precision == recall == F1 when |pred| == |true|
    else:
        top_e_f1 = 0.0

    # Classical MDS 2D and 3D reconstruction quality
    coords2, stress2 = classical_mds(D_obs, n_components=2)
    coords3, stress3 = classical_mds(D_obs, n_components=3)
    d2_mat = np.linalg.norm(coords2[:, None, :] - coords2[None, :, :], axis=-1)
    d3_mat = np.linalg.norm(coords3[:, None, :] - coords3[None, :, :], axis=-1)
    mds2_spearman_geo = _safe_spearman(d2_mat[iu], geo_vec)
    mds3_spearman_geo = _safe_spearman(d3_mat[iu], geo_vec)

    axioms = check_metric_axioms(D_obs)

    return {
        "spearman_geo": spearman_geo,
        "pearson_geo": pearson_geo,
        "spearman_diff": spearman_diff,
        "edge_auroc": auroc,
        "edge_auprc": auprc,
        "edge_topE_f1": top_e_f1,
        "mds2_stress1": stress2,
        "mds3_stress1": stress3,
        "mds2_spearman_geo": mds2_spearman_geo,
        "mds3_spearman_geo": mds3_spearman_geo,
        **axioms,
    }
