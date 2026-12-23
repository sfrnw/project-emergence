"""Intrinsic graph dimensionality estimators: volume growth, spectral heat kernel, RW return prob, box covering."""

from __future__ import annotations

from typing import Any

import networkx as nx
import numpy as np
from scipy.linalg import eigh


def _ols_r2(x: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """Return (slope, intercept, R^2) for 1D linear regression."""
    if len(x) < 2 or np.std(x) < 1e-12:
        return float("nan"), float("nan"), float("nan")
    slope, intercept = np.polyfit(x, y, 1)
    y_hat = slope * x + intercept
    ss_res = float(np.sum((y - y_hat) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-12 else 0.0
    return float(slope), float(intercept), float(r2)


def volume_growth_profile(G: nx.Graph) -> dict[str, Any]:
    """Compute exact average geodesic ball volume V(r), local d_V(r), power-law vs exponential R^2."""
    n = G.number_of_nodes()
    if n < 4 or not nx.is_connected(G):
        return {
            "d_V_est": float("nan"),
            "d_V_local_sd": float("nan"),
            "r2_power": float("nan"),
            "r2_exp": float("nan"),
            "exp_minus_pow_r2": float("nan"),
            "is_exponential_growth": False,
            "diameter": 0,
            "radii": [],
            "mean_volumes": [],
            "local_d_V": [],
        }

    # Exact all-pairs shortest path lengths
    max_r = 0
    counts_by_r: dict[int, int] = {}
    for _, lengths in nx.all_pairs_shortest_path_length(G):
        for d in lengths.values():
            if d > max_r:
                max_r = d
            counts_by_r[d] = counts_by_r.get(d, 0) + 1

    radii = np.arange(0, max_r + 1, dtype=np.int32)
    shell_means = np.array([counts_by_r.get(int(r), 0) / n for r in radii], dtype=np.float64)
    mean_vols = np.cumsum(shell_means)

    # Local log-slope d_V(r) for r >= 1
    local_d_v = []
    for r in range(1, max_r):
        if mean_vols[r] > 0 and mean_vols[r + 1] > mean_vols[r]:
            val = (np.log(mean_vols[r + 1]) - np.log(mean_vols[r])) / (np.log(r + 1) - np.log(r))
            local_d_v.append(float(val))
        else:
            local_d_v.append(0.0)

    # Intermediate scaling window: r >= 1 and mean_vols[r] <= 0.55 * n (at least 3 radii if possible)
    valid_r = [int(r) for r in range(1, max_r + 1) if mean_vols[r] <= 0.55 * n]
    if len(valid_r) < 3:
        valid_r = list(range(1, min(max_r + 1, 4)))

    if len(valid_r) >= 2:
        r_arr = np.array(valid_r, dtype=np.float64)
        v_arr = mean_vols[valid_r]
        d_v_slope, _, r2_pow = _ols_r2(np.log(r_arr), np.log(v_arr))
        _, _, r2_exp = _ols_r2(r_arr, np.log(v_arr))
        local_win = [local_d_v[r - 1] for r in valid_r[:-1] if r - 1 < len(local_d_v)]
        d_v_sd = float(np.std(local_win)) if len(local_win) >= 2 else float("nan")
        exp_minus_pow = float(r2_exp - r2_pow)
        is_exp = bool(exp_minus_pow > 0.02 and d_v_slope > 2.5)
    else:
        d_v_slope = float("nan")
        r2_pow = float("nan")
        r2_exp = float("nan")
        d_v_sd = float("nan")
        exp_minus_pow = float("nan")
        is_exp = False

    return {
        "d_V_est": float(d_v_slope),
        "d_V_local_sd": float(d_v_sd),
        "r2_power": float(r2_pow),
        "r2_exp": float(r2_exp),
        "exp_minus_pow_r2": float(exp_minus_pow),
        "is_exponential_growth": is_exp,
        "diameter": int(max_r),
        "radii": radii.tolist(),
        "mean_volumes": mean_vols.tolist(),
        "local_d_V": local_d_v,
    }


def spectral_dimension_profile(
    G: nx.Graph,
    t_min: float = 0.2,
    t_max: float = 500.0,
    n_grid: int = 120,
) -> dict[str, Any]:
    """Exact heat-kernel spectral dimension d_S(t) from normalized Laplacian eigenvalues + lazy RW cross-check."""
    n = G.number_of_nodes()
    if n < 4 or not nx.is_connected(G):
        return {
            "d_S_est": float("nan"),
            "d_S_peak": float("nan"),
            "d_S_plateau_sd": float("nan"),
            "d_S_rw_est": float("nan"),
            "t_grid": [],
            "P_t": [],
            "d_S_curve": [],
        }

    A = nx.to_numpy_array(G, nodelist=range(n), dtype=np.float64)
    deg = A.sum(axis=1)
    inv_sqrt_deg = 1.0 / np.sqrt(np.maximum(deg, 1e-12))
    L_norm = np.eye(n) - (A * inv_sqrt_deg[:, None]) * inv_sqrt_deg[None, :]
    L_norm = 0.5 * (L_norm + L_norm.T)
    eigvals = np.maximum(0.0, eigh(L_norm, eigvals_only=True))

    t_grid = np.geomspace(t_min, t_max, n_grid)
    # Vectorized P(t) = mean_k exp(-t * lambda_k)
    exps = np.exp(-np.outer(t_grid, eigvals))
    P_t = np.mean(exps, axis=1)
    # Exact analytical derivative: -2 d ln P / d ln t = 2 t * mean(lambda * exp(-t*lambda)) / P(t)
    num = np.mean(exps * eigvals[None, :], axis=1)
    d_S_curve = 2.0 * t_grid * num / np.maximum(P_t, 1e-300)

    # Intermediate diffusive window:
    # Avoid UV discrete-lattice overshoot (t < 4.0) and IR zero-mode saturation (P_ex < 2/N)
    p_ex_raw = np.maximum(0.0, P_t - 1.0 / n)
    mask = (t_grid >= 4.0) & (p_ex_raw >= 2.0 / n) & (p_ex_raw <= 0.45)
    if np.sum(mask) < 3:
        mask = (t_grid >= 2.0) & (p_ex_raw >= 1.5 / n) & (p_ex_raw <= 0.55)
    if np.sum(mask) < 2:
        mask = (t_grid >= 1.0) & (p_ex_raw >= 1.0 / n)

    if np.sum(mask) >= 2:
        win_vals = d_S_curve[mask]
        d_S_est = float(np.median(win_vals))
        d_S_plateau_sd = float(np.std(win_vals))
    else:
        d_S_est = float(np.max(d_S_curve))
        d_S_plateau_sd = float("nan")
    d_S_peak = float(np.max(d_S_curve))

    # Discrete lazy random walk cross-check: eigenvalues of P_lazy = I - 0.5 * L_norm are 1 - 0.5*lambda_k
    mu = np.clip(1.0 - 0.5 * eigvals, 0.0, 1.0)
    steps = np.unique(np.round(np.geomspace(2, 250, 45)).astype(int))
    P_rw = np.array([float(np.mean(mu**s)) for s in steps], dtype=np.float64)
    p_rw_ex = np.maximum(0.0, P_rw - 1.0 / n)
    rw_mask = (steps >= 8) & (p_rw_ex >= 2.0 / n) & (p_rw_ex <= 0.45)
    if np.sum(rw_mask) < 3:
        rw_mask = (steps >= 4) & (p_rw_ex >= 1.5 / n) & (p_rw_ex <= 0.55)
    if np.sum(rw_mask) >= 3:
        slope_rw, _, _ = _ols_r2(np.log(steps[rw_mask].astype(np.float64)), np.log(P_rw[rw_mask]))
        d_S_rw_est = float(-2.0 * slope_rw)
    else:
        d_S_rw_est = float("nan")

    return {
        "d_S_est": d_S_est,
        "d_S_peak": d_S_peak,
        "d_S_plateau_sd": d_S_plateau_sd,
        "d_S_rw_est": d_S_rw_est,
        "spectral_gap": float(eigvals[1]) if len(eigvals) > 1 else 0.0,
        "t_grid": t_grid.tolist(),
        "P_t": P_t.tolist(),
        "d_S_curve": d_S_curve.tolist(),
    }


def box_covering_dimension(G: nx.Graph, seed: int = 0) -> dict[str, Any]:
    """Greedy Song-Havlin-Makse box-covering dimension d_B across box diameters l_B."""
    n = G.number_of_nodes()
    if n < 8 or not nx.is_connected(G):
        return {"d_B_est": float("nan"), "r2_box": float("nan"), "box_scales": [], "box_counts": []}

    # Precompute all-pairs shortest path distance matrix
    D = np.full((n, n), n + 1, dtype=np.int32)
    for u, lengths in nx.all_pairs_shortest_path_length(G):
        for v, dist in lengths.items():
            D[u, v] = dist
    diam = int(np.max(D))
    max_lb = min(diam, 10)
    if max_lb < 3:
        return {"d_B_est": float("nan"), "r2_box": float("nan"), "box_scales": [], "box_counts": []}

    rng = np.random.default_rng(seed)
    scales = list(range(2, max_lb + 1))
    counts = []
    for lb in scales:
        # Strict diameter-bounded greedy box covering: every pair (u, v) in a box satisfies D[u, v] < lb
        uncovered = np.ones(n, dtype=bool)
        n_boxes = 0
        order = rng.permutation(n)
        for seed_node in order:
            if not uncovered[seed_node]:
                continue
            box = [int(seed_node)]
            uncovered[seed_node] = False
            # Greedily add uncovered nodes whose distance to ALL current box members is < lb
            candidates = np.where(uncovered & (D[seed_node] < lb))[0]
            for cand in candidates:
                c = int(cand)
                if all(D[c, m] < lb for m in box):
                    box.append(c)
                    uncovered[c] = False
            n_boxes += 1
        counts.append(n_boxes)

    # Fit log(N_B) vs log(lb) where N_B > 1
    valid = [(lb, nb) for lb, nb in zip(scales, counts) if nb > 1]
    if len(valid) >= 2:
        xs = np.log(np.array([v[0] for v in valid], dtype=np.float64))
        ys = np.log(np.array([v[1] for v in valid], dtype=np.float64))
        slope, _, r2 = _ols_r2(xs, ys)
        d_B = float(-slope)
    else:
        d_B = float("nan")
        r2 = float("nan")

    return {
        "d_B_est": d_B,
        "r2_box": float(r2),
        "box_scales": scales,
        "box_counts": counts,
    }


def analyze_graph_dimensionality(G: nx.Graph, seed: int = 0) -> dict[str, Any]:
    """Compute all dimensionality estimators and manifold-likeness diagnostics on graph G."""
    vol = volume_growth_profile(G)
    spec = spectral_dimension_profile(G)
    box = box_covering_dimension(G, seed=seed)

    d_v = vol["d_V_est"]
    d_s = spec["d_S_est"]
    dv_ds_gap = float(abs(d_v - d_s)) if (not np.isnan(d_v) and not np.isnan(d_s)) else float("nan")
    manifold_like = bool(
        (not np.isnan(dv_ds_gap))
        and (dv_ds_gap < 0.35)
        and (not vol["is_exponential_growth"])
        and (not np.isnan(spec["d_S_plateau_sd"]))
        and (spec["d_S_plateau_sd"] < 0.25)
        and (d_s >= 1.5)
    )
    return {
        "n_nodes": G.number_of_nodes(),
        "n_edges": G.number_of_edges(),
        "mean_degree": float(2.0 * G.number_of_edges() / max(G.number_of_nodes(), 1)),
        "avg_clustering": float(nx.average_clustering(G)),
        "diameter": vol["diameter"],
        "d_V_est": d_v,
        "d_V_local_sd": vol["d_V_local_sd"],
        "r2_power": vol["r2_power"],
        "r2_exp": vol["r2_exp"],
        "exp_minus_pow_r2": vol["exp_minus_pow_r2"],
        "is_exponential_growth": vol["is_exponential_growth"],
        "d_S_est": d_s,
        "d_S_peak": spec["d_S_peak"],
        "d_S_plateau_sd": spec["d_S_plateau_sd"],
        "d_S_rw_est": spec["d_S_rw_est"],
        "spectral_gap": spec["spectral_gap"],
        "d_B_est": box["d_B_est"],
        "r2_box": box["r2_box"],
        "dv_ds_gap": dv_ds_gap,
        "manifold_like_d_ge_1_5": manifold_like,
        "profiles": {
            "radii": vol["radii"],
            "mean_volumes": vol["mean_volumes"],
            "local_d_V": vol["local_d_V"],
            "t_grid": spec["t_grid"],
            "P_t": spec["P_t"],
            "d_S_curve": spec["d_S_curve"],
        },
    }
