"""Run EXP-006c: L^2-Equilibrated 2D Noisy Majority Universality (p_c=0.075) & Exact Discrete FK Cluster MLE."""

from __future__ import annotations

import importlib.util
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
from simulations.information_geometry.agent_network import simulate_wolff_ising


def teff_1d_sokal(x: np.ndarray) -> float:
    """Exact Sokal initial-positive-sequence effective sample size for a 1D observable time series."""
    T = len(x)
    xc = x - float(np.mean(x))
    var = float(np.dot(xc, xc))
    if var <= 1e-15:
        return 1.0
    max_lag = min(T // 4, 4000)
    tau = 0.5
    for lag in range(1, max_lag):
        ac = float(np.dot(xc[:-lag], xc[lag:])) / var
        if ac <= 0.0:
            break
        tau += ac
    return float(T / max(2.0 * tau, 1.0))

_spec6b = importlib.util.spec_from_file_location("run_exp006b", ROOT / "experiments" / "EXP-006b" / "run_exp006b.py")
assert _spec6b is not None and _spec6b.loader is not None
_mod6b = importlib.util.module_from_spec(_spec6b)
_spec6b.loader.exec_module(_mod6b)
_periodic_fk_clusters = _mod6b._periodic_fk_clusters


@njit
def _fast_2d_noisy_majority_mag(L: int, noise_p: float, n_burn: int, n_samples: int, seed: int) -> np.ndarray:
    """Ultra-fast Numba 2D torus asynchronous isotropic majority-vote CA returning magnetization series m(t)."""
    np.random.seed(seed)
    N = L * L
    spins = np.empty((L, L), dtype=np.int8)
    for r in range(L):
        for c in range(L):
            spins[r, c] = 1 if np.random.random() < 0.5 else -1

    m_out = np.empty(n_samples, dtype=np.float64)
    total_sweeps = n_burn + n_samples
    for sw in range(total_sweeps):
        for _ in range(N):
            r = np.random.randint(0, L)
            c = np.random.randint(0, L)
            s_nbr = (
                spins[(r - 1) % L, c]
                + spins[(r + 1) % L, c]
                + spins[r, (c - 1) % L]
                + spins[r, (c + 1) % L]
            )
            if s_nbr > 0:
                new_s = 1
            elif s_nbr < 0:
                new_s = -1
            else:
                new_s = 1 if np.random.random() < 0.5 else -1
            if np.random.random() < noise_p:
                new_s = -new_s
            spins[r, c] = new_s
        if sw >= n_burn:
            acc = 0
            for r in range(L):
                for c in range(L):
                    acc += spins[r, c]
            m_out[sw - n_burn] = acc / float(N)
    return m_out


def discrete_truncated_powerlaw_vs_geom(sizes: np.ndarray, x_min: int = 4, x_max: int = 200) -> dict[str, float]:
    """Exact discrete truncated power-law (Hurwitz-zeta) MLE vs discrete truncated geometric MLE."""
    x = np.asarray(sizes, dtype=np.int64)
    x = x[(x >= x_min) & (x <= x_max)]
    n = len(x)
    if n < 50:
        return {"alpha_disc": float("nan"), "ks_disc": float("nan"), "llr_disc_pow_minus_geom": float("nan"), "n_clusters": float(n)}

    support = np.arange(x_min, x_max + 1, dtype=np.float64)
    log_sup = np.log(support)
    sum_log_x = float(np.sum(np.log(x.astype(np.float64))))
    sum_shift = float(np.sum(x - x_min))

    def neg_ll_pow(alpha: float) -> float:
        log_w = -alpha * log_sup
        m_lw = float(np.max(log_w))
        log_z = m_lw + float(np.log(np.sum(np.exp(log_w - m_lw))))
        return float(n * log_z + alpha * sum_log_x)

    res_p = minimize_scalar(neg_ll_pow, bounds=(1.05, 5.0), method="bounded")
    alpha = float(res_p.x)
    ll_pow = float(-res_p.fun)

    def neg_ll_geom(lam: float) -> float:
        log_w = -lam * (support - x_min)
        m_lw = float(np.max(log_w))
        log_z = m_lw + float(np.log(np.sum(np.exp(log_w - m_lw))))
        return float(n * log_z + lam * sum_shift)

    res_g = minimize_scalar(neg_ll_geom, bounds=(1e-5, 2.0), method="bounded")
    ll_geom = float(-res_g.fun)

    # Exact discrete CDF KS statistic
    pmf = support ** (-alpha)
    pmf /= pmf.sum()
    theo_cdf = np.cumsum(pmf)
    emp_counts = np.bincount(x - x_min, minlength=len(support)).astype(np.float64)
    emp_cdf = np.cumsum(emp_counts) / n
    ks_disc = float(np.max(np.abs(emp_cdf - theo_cdf)))

    return {
        "alpha_disc": alpha,
        "ks_disc": ks_disc,
        "llr_disc_pow_minus_geom": float((ll_pow - ll_geom) / n),
        "n_clusters": float(n),
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-006c"
    res_dir.mkdir(parents=True, exist_ok=True)

    print("=== EXP-006c Part 1: L^2-Equilibrated 2D Noisy Majority CA (p_c=0.075, L=12..32) ===", flush=True)
    maj_rows: list[dict[str, Any]] = []
    for L in [12, 16, 24, 32]:
        N = L * L
        n_burn = max(2500, 12 * N)
        n_samples = max(6000, 28 * N)
        n_seeds = 8 if L <= 24 else 6
        chis, binders, teffs = [], [], []
        tl = time.perf_counter()
        for seed in range(n_seeds):
            m = _fast_2d_noisy_majority_mag(L, 0.075, n_burn=n_burn, n_samples=n_samples, seed=seed * 97 + L)
            m_abs = np.abs(m)
            chis.append(float(N * np.var(m_abs)))
            binders.append(float(1.0 - np.mean(m**4) / (3.0 * max(np.mean(m**2) ** 2, 1e-12))))
            teff = teff_1d_sokal(m_abs)
            teffs.append(float(teff))
        row = {
            "substrate": "noisy_majority_2d_L2_equil",
            "L": L,
            "control_param": 0.075,
            "n_burn": n_burn,
            "n_samples": n_samples,
            "chi_mean": float(np.mean(chis)),
            "chi_sd": float(np.std(chis)),
            "binder_U4": float(np.mean(binders)),
            "binder_sd": float(np.std(binders)),
            "T_eff_abs_mag_mean": float(np.mean(teffs)),
        }
        maj_rows.append(row)
        print(
            f"  L={L:2d} (burn={n_burn:5d}, samp={n_samples:5d}): chi={row['chi_mean']:6.2f}+-{row['chi_sd']:4.2f}  "
            f"U4={row['binder_U4']:.4f}+-{row['binder_sd']:.4f}  T_eff={row['T_eff_abs_mag_mean']:6.1f} ({time.perf_counter()-tl:.1f}s)",
            flush=True,
        )

    # Disordered negative control for Noisy Majority (L=24, p=0.25)
    m_dis = _fast_2d_noisy_majority_mag(24, 0.25, n_burn=2000, n_samples=6000, seed=777)
    maj_dis_row = {
        "substrate": "noisy_majority_2d_disordered_ctrl",
        "L": 24,
        "control_param": 0.25,
        "n_burn": 2000,
        "n_samples": 6000,
        "chi_mean": float(576 * np.var(np.abs(m_dis))),
        "chi_sd": 0.0,
        "binder_U4": float(1.0 - np.mean(m_dis**4) / (3.0 * max(np.mean(m_dis**2) ** 2, 1e-12))),
        "binder_sd": 0.0,
        "T_eff_abs_mag_mean": float(teff_1d_sokal(np.abs(m_dis))),
    }
    print(f"  CTRL Disordered Majority (L=24, p=0.25): chi={maj_dis_row['chi_mean']:.3f}, U4={maj_dis_row['binder_U4']:.4f}", flush=True)

    df_maj = pd.DataFrame(maj_rows + [maj_dis_row])
    df_maj.to_csv(res_dir / "noisy_majority_fss.csv", index=False)

    d = pd.DataFrame(maj_rows)
    x = np.log(d["L"].to_numpy(dtype=float))
    y = np.log(d["chi_mean"].to_numpy(dtype=float))
    slope, intercept = np.polyfit(x, y, 1)
    yhat = slope * x + intercept
    ss_res = float(np.sum((y - yhat) ** 2))
    r2 = 1.0 - ss_res / max(float(np.sum((y - np.mean(y)) ** 2)), 1e-12)
    se = float(np.sqrt((ss_res / max(len(x) - 2, 1)) / max(float(np.sum((x - np.mean(x)) ** 2)), 1e-12)))
    maj_fit = {"gamma_over_nu_est": float(slope), "se": se, "r2": float(r2), "exact_2d_ising_theory": 1.75}
    print(f"  => Noisy Majority FSS gamma/nu = {slope:.4f} +- {se:.4f} (R2={r2:.5f}, exact 2D Ising = 1.750)", flush=True)

    print("=== EXP-006c Part 2: Exact Discrete Hurwitz-Zeta FK Cluster Audit (2D Wolff Ising) ===", flush=True)
    fk_rows: list[dict[str, Any]] = []
    for label, L, beta in [
        ("ising_critical_L16", 16, 0.4406868),
        ("ising_critical_L24", 24, 0.4406868),
        ("ising_critical_L32", 32, 0.4406868),
        ("ising_critical_L48", 48, 0.4406868),
        ("ising_disordered_L32", 32, 0.25),
    ]:
        G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(L, L, periodic=True))
        N = L * L
        p_bond = 1.0 - np.exp(-2.0 * beta)
        fk_sizes: list[int] = []
        n_s = 8 if L <= 32 else 6
        for seed in range(n_s):
            cps = 40 if beta < 0.35 else max(6, L // 2)
            hist = simulate_wolff_ising(G, beta=beta, n_burn=300, n_samples=400, clusters_per_sample=cps, seed=seed * 61 + L)
            for idx, frame in enumerate(hist[::15]):
                fk_sizes.extend(_periodic_fk_clusters(frame.reshape(L, L), p_bond, seed=seed * 300 + idx).tolist())
        fit = discrete_truncated_powerlaw_vs_geom(np.array(fk_sizes), x_min=4, x_max=int(0.35 * N))
        fk_rows.append({"condition": label, "L": L, "beta": beta, **fit})
        print(
            f"  {label:22s}: tau_disc={fit['alpha_disc']:.4f}  KS_disc={fit['ks_disc']:.4f}  "
            f"LLR_disc={fit['llr_disc_pow_minus_geom']:+.4f} (n={int(fit['n_clusters'])})",
            flush=True,
        )

    pd.DataFrame(fk_rows).to_csv(res_dir / "discrete_fk_audit.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(
        res_dir / "summary.json",
        {
            "experiment": "EXP-006c",
            "elapsed_seconds": elapsed,
            "noisy_majority_fss_fit": maj_fit,
            "noisy_majority_table": maj_rows,
            "noisy_majority_disordered_ctrl": maj_dis_row,
            "discrete_fk_audit": fk_rows,
        },
    )
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-006c", "elapsed_seconds": elapsed}))
    print(f"\nEXP-006c COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
