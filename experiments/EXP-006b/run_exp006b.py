"""Run EXP-006b: Multi-L Finite-Size Scaling (L=16..48) & Periodic Fortuin-Kasteleyn Clusters (2D Ising vs Noisy Majority)."""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
from numba import njit
from scipy.optimize import minimize_scalar

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.agent_network import simulate_noisy_majority, simulate_wolff_ising


@njit
def _periodic_fk_clusters(grid: np.ndarray, p_bond: float, seed: int) -> np.ndarray:
    """Periodic-torus Fortuin-Kasteleyn bond clusters (exact 2D Ising Fisher exponent tau_FK = 31/15 = 2.0667)."""
    np.random.seed(seed)
    H, W = grid.shape
    N = H * W
    parent = np.arange(N, dtype=np.int32)

    def _find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def _union(a: int, b: int) -> None:
        ra, rb = _find(a), _find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    for r in range(H):
        for c in range(W):
            u = r * W + c
            s = grid[r, c]
            nc = (c + 1) % W
            if grid[r, nc] == s and np.random.random() < p_bond:
                _union(u, r * W + nc)
            nr = (r + 1) % H
            if grid[nr, c] == s and np.random.random() < p_bond:
                _union(u, nr * W + c)

    counts = np.zeros(N, dtype=np.int32)
    for i in range(N):
        counts[_find(i)] += 1
    out = np.empty(N, dtype=np.int32)
    k = 0
    for i in range(N):
        if counts[i] > 0:
            out[k] = counts[i]
            k += 1
    return out[:k]


def truncated_powerlaw_vs_exp_ll(sizes: np.ndarray, x_min: int = 4, x_max: int = 200) -> dict[str, float]:
    """Exact bounded/truncated power-law MLE vs. bounded/truncated exponential MLE on [x_min-0.5, x_max+0.5]."""
    x = np.asarray(sizes, dtype=np.float64)
    x = x[(x >= x_min) & (x <= x_max)]
    n = len(x)
    if n < 40:
        return {"alpha": float("nan"), "ks": float("nan"), "llr_pow_minus_exp": float("nan"), "n_clusters": float(n)}

    a = float(x_min) - 0.5
    b = float(x_max) + 0.5
    log_x = np.log(x)

    def neg_ll_pow(alpha: float) -> float:
        if abs(alpha - 1.0) < 1e-6:
            norm = np.log(b / a)
        else:
            norm = (a ** (1.0 - alpha) - b ** (1.0 - alpha)) / (alpha - 1.0)
        if norm <= 0.0 or not np.isfinite(norm):
            return 1e18
        return float(n * np.log(norm) + alpha * np.sum(log_x))

    res_p = minimize_scalar(neg_ll_pow, bounds=(1.05, 5.0), method="bounded")
    alpha = float(res_p.x)
    ll_pow = float(-res_p.fun)

    def neg_ll_exp(lam: float) -> float:
        denom = np.exp(-lam * a) - np.exp(-lam * b)
        if denom <= 1e-300 or not np.isfinite(denom):
            return 1e18
        return float(n * np.log(denom / lam) + lam * np.sum(x))

    res_e = minimize_scalar(neg_ll_exp, bounds=(1e-5, 2.0), method="bounded")
    ll_exp = float(-res_e.fun)

    xs = np.sort(x)
    emp = np.arange(1, n + 1) / n
    theo = (a ** (1.0 - alpha) - xs ** (1.0 - alpha)) / (a ** (1.0 - alpha) - b ** (1.0 - alpha))
    return {
        "alpha": alpha,
        "ks": float(np.max(np.abs(emp - theo))),
        "llr_pow_minus_exp": float((ll_pow - ll_exp) / n),
        "n_clusters": float(n),
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-006b"
    res_dir.mkdir(parents=True, exist_ok=True)

    print("=== EXP-006b: Multi-L FSS (L=16..48) & Periodic FK Clusters ===", flush=True)
    fss_rows: list[dict[str, Any]] = []

    for L in [16, 24, 32, 48]:
        G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(L, L, periodic=True))
        N = L * L
        n_seeds = 10 if L <= 32 else 6
        x_max = max(32, int(0.35 * N))

        # 1. Exact critical 2D Wolff Ising (beta_c = 0.4406868)
        beta_c = 0.4406868
        p_bond_c = 1.0 - np.exp(-2.0 * beta_c)
        chis, binders, fk_sizes = [], [], []
        for seed in range(n_seeds):
            hist = simulate_wolff_ising(
                G,
                beta=beta_c,
                n_burn=350,
                n_samples=500,
                clusters_per_sample=max(6, L // 2),
                seed=seed * 53 + L,
            )
            m = (hist.astype(np.float64) * 2.0 - 1.0).mean(axis=1)
            m_abs = np.abs(m)
            chis.append(float(N * np.var(m_abs)))
            binders.append(float(1.0 - np.mean(m**4) / (3.0 * max(np.mean(m**2) ** 2, 1e-12))))
            for idx, frame in enumerate(hist[::20]):
                fk_sizes.extend(_periodic_fk_clusters(frame.reshape(L, L), p_bond_c, seed=seed * 100 + idx).tolist())
        pl = truncated_powerlaw_vs_exp_ll(np.array(fk_sizes), x_min=4, x_max=x_max)
        fss_rows.append(
            {
                "substrate": "ising_2d_wolff_critical",
                "L": L,
                "control_param": beta_c,
                "chi_mean": float(np.mean(chis)),
                "chi_sd": float(np.std(chis)),
                "binder_U4": float(np.mean(binders)),
                "fk_cluster_alpha": pl["alpha"],
                "fk_cluster_ks": pl["ks"],
                "llr_pow_minus_exp": pl["llr_pow_minus_exp"],
                "n_clusters": pl["n_clusters"],
            }
        )

        # 2. 2D Noisy Majority CA near critical noise p_c ~ 0.075
        best_chi = -1.0
        best_row: dict[str, Any] = {}
        for p_noise in [0.062, 0.068, 0.075, 0.082, 0.090]:
            chis_m, binders_m = [], []
            for seed in range(n_seeds):
                hist = simulate_noisy_majority(
                    G,
                    noise_p=p_noise,
                    n_burn=500,
                    n_samples=500,
                    thin=2,
                    seed=seed * 71 + L + int(p_noise * 1000),
                )
                m = (hist.astype(np.float64) * 2.0 - 1.0).mean(axis=1)
                m_abs = np.abs(m)
                chis_m.append(float(N * np.var(m_abs)))
                binders_m.append(float(1.0 - np.mean(m**4) / (3.0 * max(np.mean(m**2) ** 2, 1e-12))))
            cm = float(np.mean(chis_m))
            if cm > best_chi:
                best_chi = cm
                best_row = {
                    "substrate": "noisy_majority_2d_peak",
                    "L": L,
                    "control_param": p_noise,
                    "chi_mean": cm,
                    "chi_sd": float(np.std(chis_m)),
                    "binder_U4": float(np.mean(binders_m)),
                    "fk_cluster_alpha": float("nan"),
                    "fk_cluster_ks": float("nan"),
                    "llr_pow_minus_exp": float("nan"),
                    "n_clusters": 0.0,
                }
        fss_rows.append(best_row)
        print(
            f"  L={L:2d}: Ising chi={fss_rows[-2]['chi_mean']:6.1f} (U4={fss_rows[-2]['binder_U4']:.3f}, "
            f"FK tau={fss_rows[-2]['fk_cluster_alpha']:.3f}, LLR={fss_rows[-2]['llr_pow_minus_exp']:+.4f}) | "
            f"Majority peak chi={best_row['chi_mean']:6.1f} (p={best_row['control_param']:.3f}, U4={best_row['binder_U4']:.3f})",
            flush=True,
        )

    # 3. Disordered Negative Controls at L=32 (verifying FK + truncated LLR rejects non-criticality!)
    L_ctrl = 32
    G_ctrl = nx.convert_node_labels_to_integers(nx.grid_2d_graph(L_ctrl, L_ctrl, periodic=True))
    N_ctrl = L_ctrl * L_ctrl
    beta_dis = 0.25
    p_bond_dis = 1.0 - np.exp(-2.0 * beta_dis)
    chis_d, binders_d, fk_dis = [], [], []
    for seed in range(8):
        hist_d = simulate_wolff_ising(G_ctrl, beta=beta_dis, n_burn=250, n_samples=400, clusters_per_sample=40, seed=seed * 83 + 9)
        m = (hist_d.astype(np.float64) * 2.0 - 1.0).mean(axis=1)
        chis_d.append(float(N_ctrl * np.var(np.abs(m))))
        binders_d.append(float(1.0 - np.mean(m**4) / (3.0 * max(np.mean(m**2) ** 2, 1e-12))))
        for idx, frame in enumerate(hist_d[::10]):
            fk_dis.extend(_periodic_fk_clusters(frame.reshape(L_ctrl, L_ctrl), p_bond_dis, seed=seed * 200 + idx).tolist())
    pl_dis = truncated_powerlaw_vs_exp_ll(np.array(fk_dis), x_min=4, x_max=int(0.35 * N_ctrl))
    dis_row = {
        "substrate": "ising_2d_disordered_ctrl",
        "L": L_ctrl,
        "control_param": beta_dis,
        "chi_mean": float(np.mean(chis_d)),
        "chi_sd": float(np.std(chis_d)),
        "binder_U4": float(np.mean(binders_d)),
        "fk_cluster_alpha": pl_dis["alpha"],
        "fk_cluster_ks": pl_dis["ks"],
        "llr_pow_minus_exp": pl_dis["llr_pow_minus_exp"],
        "n_clusters": pl_dis["n_clusters"],
    }
    print(
        f"  CTRL L=32 Disordered Ising (beta=0.25): chi={dis_row['chi_mean']:.2f}, U4={dis_row['binder_U4']:.3f}, "
        f"FK tau={dis_row['fk_cluster_alpha']:.3f}, LLR={dis_row['llr_pow_minus_exp']:+.4f} (negative => Exp beats Power-Law!)",
        flush=True,
    )

    df_fss = pd.DataFrame(fss_rows + [dis_row])
    df_fss.to_csv(res_dir / "fss_2d_universality.csv", index=False)

    # Fit gamma/nu from log(chi_mean) vs log(L) with R^2 and SE
    exp_fits: dict[str, Any] = {}
    for sub in ["ising_2d_wolff_critical", "noisy_majority_2d_peak"]:
        d = df_fss[df_fss["substrate"] == sub]
        x = np.log(d["L"].to_numpy(dtype=float))
        y = np.log(d["chi_mean"].to_numpy(dtype=float))
        slope, intercept = np.polyfit(x, y, 1)
        yhat = slope * x + intercept
        ss_res = float(np.sum((y - yhat) ** 2))
        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
        r2 = 1.0 - ss_res / max(ss_tot, 1e-12)
        se = float(np.sqrt((ss_res / max(len(x) - 2, 1)) / max(np.sum((x - np.mean(x)) ** 2), 1e-12)))
        exp_fits[sub] = {
            "gamma_over_nu_est": float(slope),
            "se": se,
            "r2": float(r2),
            "exact_2d_ising_theory": 1.75,
        }
    print("\n=== FINITE-SIZE SCALING EXPONENT gamma/nu (Exact 2D Ising = 1.750) ===", exp_fits, flush=True)

    elapsed = time.perf_counter() - t0
    save_json(
        res_dir / "summary.json",
        {
            "experiment": "EXP-006b",
            "elapsed_seconds": elapsed,
            "fss_exponents": exp_fits,
            "disordered_control": dis_row,
            "table": fss_rows,
        },
    )
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-006b", "elapsed_seconds": elapsed}))
    print(f"\nEXP-006b COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
