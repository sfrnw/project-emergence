"""Exact discrete Ricci curvatures (Ollivier-Ricci via LP, Forman-Ricci), effective resistance, and Transfer Entropy for EXP-005."""

from __future__ import annotations

import math
from typing import Any

import networkx as nx
import numpy as np
from scipy.optimize import linprog


def ollivier_ricci_edge(
    G: nx.Graph,
    u: int,
    v: int,
    D_sp: np.ndarray,
    alpha: float = 0.5,
) -> float:
    """Exact Ollivier-Ricci curvature kappa(u, v) = 1 - W_1(m_u, m_v) via linear programming."""
    nbrs_u = list(G.neighbors(u))
    nbrs_v = list(G.neighbors(v))
    du, dv = len(nbrs_u), len(nbrs_v)
    if du == 0 or dv == 0:
        return 0.0

    supp_u = [u] + nbrs_u
    supp_v = [v] + nbrs_v
    mu = np.array([alpha] + [(1.0 - alpha) / du] * du, dtype=np.float64)
    mv = np.array([alpha] + [(1.0 - alpha) / dv] * dv, dtype=np.float64)

    n1, n2 = len(supp_u), len(supp_v)
    cost = D_sp[np.ix_(supp_u, supp_v)].ravel()

    # Transport constraints: sum_j T_ij = mu_i, sum_i T_ij = mv_j, T_ij >= 0
    A_eq = np.zeros((n1 + n2, n1 * n2), dtype=np.float64)
    for i in range(n1):
        A_eq[i, i * n2 : (i + 1) * n2] = 1.0
    for j in range(n2):
        A_eq[n1 + j, j::n2] = 1.0
    b_eq = np.concatenate([mu, mv])

    res = linprog(cost, A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
    if not res.success:
        raise RuntimeError(f"OT LP failed on edge ({u}, {v}): {res.message}")
    w1 = float(res.fun)
    return float(1.0 - w1)


def compute_edge_curvatures_and_resistance(G: nx.Graph, alpha: float = 0.5) -> dict[tuple[int, int], dict[str, float]]:
    """Compute Ollivier-Ricci, plain Forman-Ricci, augmented Forman-Ricci, and effective resistance per edge."""
    n = G.number_of_nodes()
    D_sp = np.full((n, n), float(n), dtype=np.float64)
    for src, lengths in nx.all_pairs_shortest_path_length(G):
        for dst, dist in lengths.items():
            D_sp[src, dst] = float(dist)

    # Combinatorial Laplacian pseudoinverse for exact effective resistance R_eff(u,v) = L+_{uu} + L+_{vv} - 2 L+_{uv}
    L = nx.laplacian_matrix(G, nodelist=range(n)).toarray().astype(np.float64)
    L_pinv = np.linalg.pinv(L, hermitian=True)

    out: dict[tuple[int, int], dict[str, float]] = {}
    for u, v in G.edges():
        e = (min(u, v), max(u, v))
        du, dv = G.degree(u), G.degree(v)
        n_tri = len(list(nx.common_neighbors(G, u, v)))
        kappa = ollivier_ricci_edge(G, u, v, D_sp, alpha=alpha)
        forman = float(4 - du - dv)
        forman_aug = float(4 - du - dv + 3 * n_tri)
        r_eff = float(max(0.0, L_pinv[u, u] + L_pinv[v, v] - 2.0 * L_pinv[u, v]))
        out[e] = {
            "ollivier_ricci": kappa,
            "forman_ricci": forman,
            "forman_aug": forman_aug,
            "effective_resistance": r_eff,
            "deg_sum": float(du + dv),
            "deg_prod": float(du * dv),
            "n_triangles": float(n_tri),
        }
    return out


def compute_edge_transfer_entropy(history: np.ndarray, edges: list[tuple[int, int]]) -> dict[tuple[int, int], float]:
    """Exact empirical symmetric Transfer Entropy T_{u->v} + T_{v->u} (bits) for binary histories (T, N)."""
    X = history.astype(np.int32)
    T = X.shape[0]
    if T < 4:
        return {(min(u, v), max(u, v)): 0.0 for u, v in edges}

    def _te_dir(src: np.ndarray, dst: np.ndarray) -> float:
        # I(dst_{t+1}; src_t | dst_t) using exact 8-state joint counts (src_t, dst_t, dst_{t+1})
        s_t = src[:-1]
        d_t = dst[:-1]
        d_next = dst[1:]
        code = (s_t << 2) | (d_t << 1) | d_next
        cnt = np.bincount(code, minlength=8).astype(np.float64)
        p = cnt / cnt.sum()
        # p(d_t, d_next), p(s_t, d_t), p(d_t)
        p_sdn = p.reshape(2, 2, 2)
        p_sd = p_sdn.sum(axis=2)
        p_dn = p_sdn.sum(axis=0)
        p_d = p_sd.sum(axis=0)
        te = 0.0
        for s in range(2):
            for d in range(2):
                for dn in range(2):
                    val = p_sdn[s, d, dn]
                    if val > 0:
                        denom = p_sd[s, d] * p_dn[d, dn]
                        if denom > 0 and p_d[d] > 0:
                            te += val * math.log2((val * p_d[d]) / denom)
        return float(max(0.0, te))

    out: dict[tuple[int, int], float] = {}
    for u, v in edges:
        e = (min(u, v), max(u, v))
        out[e] = _te_dir(X[:, u], X[:, v]) + _te_dir(X[:, v], X[:, u])
    return out


def partial_correlation(x: np.ndarray, y: np.ndarray, controls: np.ndarray) -> float:
    """OLS partial Pearson correlation between x and y controlling for columns of `controls`."""
    if len(x) < controls.shape[1] + 3:
        return float("nan")
    Z = np.column_stack([np.ones(len(x)), controls])
    bx, _, _, _ = np.linalg.lstsq(Z, x, rcond=None)
    by, _, _, _ = np.linalg.lstsq(Z, y, rcond=None)
    rx = x - Z @ bx
    ry = y - Z @ by
    if np.std(rx) < 1e-12 or np.std(ry) < 1e-12:
        return 0.0
    return float(np.corrcoef(rx, ry)[0, 1])
