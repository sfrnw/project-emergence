"""Run EXP-006: Cross-Substrate Universality — 2D Ising, 2D Noisy Majority CA, Kauffman RBN (K=1,2,3), Conway Life."""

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
from scipy.ndimage import label

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.agent_network import simulate_noisy_majority, simulate_wolff_ising


def estimate_powerlaw_mle(sizes: np.ndarray, x_min: int = 3) -> tuple[float, float]:
    """Clauset-Shalizi-Newman discrete power-law MLE exponent alpha and KS goodness-of-fit statistic."""
    x = np.asarray(sizes, dtype=np.float64)
    x = x[x >= x_min]
    if len(x) < 25:
        return float("nan"), float("nan")
    # Continuous/discrete MLE approximation alpha = 1 + n / sum(ln(x / (x_min - 0.5)))
    alpha = 1.0 + len(x) / float(np.sum(np.log(x / (x_min - 0.5))))
    # Empirical CDF vs theoretical power-law CDF KS distance
    xs = np.sort(x)
    emp_cdf = np.arange(1, len(xs) + 1) / len(xs)
    theo_cdf = 1.0 - (xs / (x_min - 0.5)) ** (1.0 - alpha)
    ks = float(np.max(np.abs(emp_cdf - theo_cdf)))
    return float(alpha), ks


def cluster_sizes_2d(grid: np.ndarray) -> list[int]:
    """Extract 4-connected cluster sizes of spin=1 on 2D grid."""
    labeled, n_c = label(grid)
    if n_c == 0:
        return []
    counts = np.bincount(labeled.ravel())[1:]
    return counts.tolist()


@njit
def _rbn_evolve(
    inputs: np.ndarray,
    tables: np.ndarray,
    state_init: np.ndarray,
    n_steps: int,
) -> np.ndarray:
    n, K = inputs.shape
    curr = state_init.copy()
    nxt = np.empty_like(curr)
    traj = np.empty((n_steps + 1, n), dtype=np.uint8)
    traj[0] = curr
    for t in range(n_steps):
        for i in range(n):
            code = 0
            for j in range(K):
                code = (code << 1) | curr[inputs[i, j]]
            nxt[i] = tables[i, code]
        curr[:] = nxt
        traj[t + 1] = curr
    return traj


def run_rbn_derrida_and_avalanches(N: int = 256, K: int = 2, n_nets: int = 30) -> dict[str, Any]:
    """Measure Derrida sensitivity slope (1-step Hamming expansion) and perturbation avalanche sizes on Kauffman RBN."""
    derrida_ratios = []
    avalanche_sizes = []
    final_hammings = []

    for seed in range(n_nets):
        rng = np.random.default_rng(seed * 401 + K * 17)
        inputs = np.empty((N, K), dtype=np.int32)
        for i in range(N):
            inputs[i] = rng.choice(N, size=K, replace=False)
        tables = rng.integers(0, 2, size=(N, 1 << K), dtype=np.uint8)
        s0 = rng.integers(0, 2, size=N, dtype=np.uint8)

        # Single-bit perturbation trials (5 per network)
        for p_idx in range(5):
            s0_p = s0.copy()
            bit = int(rng.integers(0, N))
            s0_p[bit] = 1 - s0_p[bit]
            tr1 = _rbn_evolve(inputs, tables, s0, n_steps=40)
            tr2 = _rbn_evolve(inputs, tables, s0_p, n_steps=40)
            diff = tr1 ^ tr2
            d1 = int(diff[1].sum())
            derrida_ratios.append(float(d1))  # initial damage = 1 bit => E[d1] = Derrida sensitivity!
            # Total space-time avalanche size (sum of flipped bits over 40 steps)
            avalanche_sizes.append(int(diff.sum()))
            final_hammings.append(float(diff[-1].mean()))

    alpha_av, ks_av = estimate_powerlaw_mle(np.array(avalanche_sizes), x_min=3)
    return {
        "substrate": f"kauffman_RBN_K{K}",
        "control_param": float(K),
        "derrida_sensitivity": float(np.mean(derrida_ratios)),
        "derrida_sd": float(np.std(derrida_ratios)),
        "final_damage_t40": float(np.mean(final_hammings)),
        "powerlaw_alpha": alpha_av,
        "powerlaw_ks": ks_av,
        "mean_avalanche_or_cluster": float(np.mean(avalanche_sizes)),
    }


def run_2d_ising_and_majority_universality(L: int = 24, n_seeds: int = 12) -> list[dict[str, Any]]:
    """Compare susceptibility chi = N * Var(|M|) and geometric cluster power-law alpha across 2D Ising vs 2D Noisy Majority."""
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(L, L, periodic=True))
    N = L * L
    rows = []

    # 1. 2D Wolff Ising across subcritical, critical (beta_c=0.4407), supercritical
    for beta in [0.25, 0.38, 0.44, 0.55]:
        chis, mags, all_clusters = [], [], []
        for seed in range(n_seeds):
            hist = simulate_wolff_ising(G, beta=beta, n_burn=250, n_samples=300, clusters_per_sample=3, seed=seed * 59 + int(beta * 100))
            spins = hist.astype(np.float64) * 2.0 - 1.0
            m_abs = np.abs(spins.mean(axis=1))
            mags.append(float(m_abs.mean()))
            chis.append(float(N * np.var(m_abs)))
            for frame in hist[::15]:
                all_clusters.extend(cluster_sizes_2d(frame.reshape(L, L)))
        alpha_c, ks_c = estimate_powerlaw_mle(np.array(all_clusters), x_min=4)
        rows.append(
            {
                "substrate": "ising_2d_wolff",
                "control_param": beta,
                "mean_abs_order": float(np.mean(mags)),
                "susceptibility_chi": float(np.mean(chis)),
                "susceptibility_sd": float(np.std(chis)),
                "powerlaw_alpha": alpha_c,
                "powerlaw_ks": ks_c,
                "mean_avalanche_or_cluster": float(np.mean(all_clusters)) if all_clusters else 0.0,
            }
        )

    # 2. 2D Non-Equilibrium Noisy Majority CA across supercritical, near-critical (~0.075), disordered
    for noise_p in [0.03, 0.075, 0.12, 0.25]:
        chis, mags, all_clusters = [], [], []
        for seed in range(n_seeds):
            hist = simulate_noisy_majority(G, noise_p=noise_p, n_burn=300, n_samples=300, thin=2, seed=seed * 71 + int(noise_p * 1000))
            spins = hist.astype(np.float64) * 2.0 - 1.0
            m_abs = np.abs(spins.mean(axis=1))
            mags.append(float(m_abs.mean()))
            chis.append(float(N * np.var(m_abs)))
            for frame in hist[::15]:
                all_clusters.extend(cluster_sizes_2d(frame.reshape(L, L)))
        alpha_c, ks_c = estimate_powerlaw_mle(np.array(all_clusters), x_min=4)
        rows.append(
            {
                "substrate": "noisy_majority_2d",
                "control_param": noise_p,
                "mean_abs_order": float(np.mean(mags)),
                "susceptibility_chi": float(np.mean(chis)),
                "susceptibility_sd": float(np.std(chis)),
                "powerlaw_alpha": alpha_c,
                "powerlaw_ks": ks_c,
                "mean_avalanche_or_cluster": float(np.mean(all_clusters)) if all_clusters else 0.0,
            }
        )

    return rows


def run_conway_avalanche_scaling(L: int = 32, n_seeds: int = 20) -> dict[str, Any]:
    """Perturbation avalanche sizes in relaxed Conway's Game of Life (SOC / Bak-Chen-Creutz benchmark)."""
    import importlib.util
    spec7 = importlib.util.spec_from_file_location("run_exp007", ROOT / "experiments" / "EXP-007" / "run_exp007.py")
    assert spec7 is not None and spec7.loader is not None
    m7 = importlib.util.module_from_spec(spec7)
    spec7.loader.exec_module(m7)

    b = np.array([0, 0, 0, 1, 0, 0, 0, 0, 0], dtype=np.uint8)
    s = np.array([0, 0, 1, 1, 0, 0, 0, 0, 0], dtype=np.uint8)
    avalanches = []
    derridas = []

    for seed in range(n_seeds):
        rng = np.random.default_rng(seed * 97 + 5)
        g = (rng.random((L, L)) < 0.30).astype(np.uint8)
        for _ in range(120):
            g = m7._totalistic_step(g, b, s)
        # Apply 5 separate 1-bit perturbations
        for _ in range(5):
            g1 = g.copy()
            g2 = g.copy()
            r, c = int(rng.integers(0, L)), int(rng.integers(0, L))
            g2[r, c] = 1 - g2[r, c]
            tot_diff = 0
            for t in range(50):
                g1 = m7._totalistic_step(g1, b, s)
                g2 = m7._totalistic_step(g2, b, s)
                d = int(np.sum(g1 != g2))
                if t == 0:
                    derridas.append(float(d))
                tot_diff += d
                if d == 0:
                    break
            avalanches.append(tot_diff)

    alpha_av, ks_av = estimate_powerlaw_mle(np.array(avalanches), x_min=3)
    return {
        "substrate": "conway_life_2d",
        "control_param": 0.30,
        "derrida_sensitivity": float(np.mean(derridas)),
        "derrida_sd": float(np.std(derridas)),
        "powerlaw_alpha": alpha_av,
        "powerlaw_ks": ks_av,
        "mean_avalanche_or_cluster": float(np.mean(avalanches)),
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-006"
    res_dir.mkdir(parents=True, exist_ok=True)

    print("=== EXP-006 Part 1: 2D Ising vs 2D Noisy Majority Universality (L=24, 12 seeds) ===", flush=True)
    z2_rows = run_2d_ising_and_majority_universality(L=24, n_seeds=12)

    print("=== EXP-006 Part 2: Kauffman RBN Criticality (K=1, 2, 3, N=256, 30 nets) ===", flush=True)
    rbn_rows = [run_rbn_derrida_and_avalanches(N=256, K=K, n_nets=30) for K in [1, 2, 3]]

    print("=== EXP-006 Part 3: Conway's Game of Life Perturbation Avalanches (L=32, 20 seeds) ===", flush=True)
    life_row = run_conway_avalanche_scaling(L=32, n_seeds=20)

    df_z2 = pd.DataFrame(z2_rows)
    df_dyn = pd.DataFrame(rbn_rows + [life_row])
    df_z2.to_csv(res_dir / "z2_ising_vs_majority.csv", index=False)
    df_dyn.to_csv(res_dir / "rbn_and_life_scaling.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(
        res_dir / "summary.json",
        {
            "experiment": "EXP-006",
            "elapsed_seconds": elapsed,
            "z2_comparison": z2_rows,
            "rbn_and_life": rbn_rows + [life_row],
        },
    )
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-006", "elapsed_seconds": elapsed}))
    print(f"\nEXP-006 COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
