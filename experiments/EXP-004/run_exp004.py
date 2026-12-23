"""Run EXP-004: Observer-Dependent Reality (Bounded Observers on Ising Lattice & Reversible CA)."""

from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.cellular_automata.reversible_ca import evolve_reversible_ca, make_initial_state
from simulations.information_geometry.agent_network import shortest_path_matrix, simulate_glauber_ising
from simulations.information_geometry.distances import compute_all_observer_distances


def _binary_cross_entropy(y_true: np.ndarray, p_pred: np.ndarray) -> float:
    p = np.clip(p_pred, 1e-6, 1.0 - 1e-6)
    return float(-np.mean(y_true * np.log2(p) + (1.0 - y_true) * np.log2(1.0 - p)))


def _fit_eval_binned_predictor(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_test: np.ndarray,
    y_test: np.ndarray,
    n_bins: int,
) -> tuple[float, float]:
    """Empirical Bayes (Laplace-smoothed) discrete predictor P(Y=1 | X=bin) evaluated on unseen test data."""
    counts_tot = np.bincount(x_train, minlength=n_bins).astype(np.float64)
    counts_pos = np.bincount(x_train, weights=y_train, minlength=n_bins).astype(np.float64)
    probs = (counts_pos + 1.0) / (counts_tot + 2.0)
    p_test = probs[x_test]
    acc = float(np.mean((p_test >= 0.5) == (y_test == 1)))
    ce = _binary_cross_entropy(y_test.astype(np.float64), p_test)
    return acc, ce


def _effective_xi_from_distances(rho: np.ndarray, D_geo: np.ndarray) -> float:
    r1 = float(np.mean(np.abs(rho[D_geo == 1])))
    r2 = float(np.mean(np.abs(rho[D_geo == 2])))
    if r1 > 1e-4 and r2 > 1e-4 and r2 < r1:
        return float(-1.0 / np.log(r2 / r1))
    return float(-1.0 / np.log(np.clip(r1, 1e-3, 0.999)))


def run_ising_observers(L: int = 12, n_seeds: int = 20) -> pd.DataFrame:
    """Compare 5 bounded observers watching the EXACT SAME 2D periodic Ising trajectory."""
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(L, L, periodic=True))
    N = L * L
    D_geo = shortest_path_matrix(G)
    iu = np.triu_indices(N, k=1)

    # Precompute 4-neighbor index table for local predictor
    nbrs = np.array([sorted(list(G.neighbors(u))) for u in range(N)], dtype=np.int32)

    # Coarse 3x3 super-grid (4x4 = 16 macro-agents)
    b = 3
    Lc = L // b
    G_coarse = nx.convert_node_labels_to_integers(nx.grid_2d_graph(Lc, Lc, periodic=True))
    D_geo_coarse = shortest_path_matrix(G_coarse)
    iu_c = np.triu_indices(Lc * Lc, k=1)
    nbrs_c = np.array([sorted(list(G_coarse.neighbors(u))) for u in range(Lc * Lc)], dtype=np.int32)

    # Local 6x6 patch indices for short-range observer
    patch_nodes = [r * L + c for r in range(6) for c in range(6)]
    D_geo_patch = D_geo[np.ix_(patch_nodes, patch_nodes)]
    iu_p = np.triu_indices(len(patch_nodes), k=1)

    rows: list[dict[str, Any]] = []
    T_train, T_test = 800, 400
    T_tot = T_train + T_test

    for beta in [0.15, 0.35, 0.44, 0.65]:
        for seed in range(n_seeds):
            # Generate ONE shared trajectory with thin=1 (every Glauber sweep observed!)
            hist = simulate_glauber_ising(G, beta=beta, n_burn=250, n_samples=T_tot, thin=1, seed=seed * 197 + int(beta * 100))
            rng = np.random.default_rng(seed * 311 + 5)

            # 1. Obs_Micro_Local: sees full resolution (b=1), every sweep (dt=1), local 4-neighbor sum + self
            h_tr, h_te = hist[:T_train], hist[T_train:]
            # State feature: self_bit * 5 + sum(4 neighbors) in {0..9}
            x_tr = (h_tr[:-1] * 5 + h_tr[:-1][:, nbrs].sum(axis=2)).ravel()
            y_tr = h_tr[1:].ravel()
            x_te = (h_te[:-1] * 5 + h_te[:-1][:, nbrs].sum(axis=2)).ravel()
            y_te = h_te[1:].ravel()
            acc_loc, ce_loc = _fit_eval_binned_predictor(x_tr, y_tr, x_te, y_te, n_bins=10)
            d_loc, m_loc = compute_all_observer_distances(hist)
            sp_loc = float(spearmanr(d_loc["d_NVI"][iu], D_geo[iu]).statistic)
            xi_loc = _effective_xi_from_distances(m_loc["rho"], D_geo)

            rows.append(
                {
                    "substrate": "ising_2d",
                    "beta": beta,
                    "seed": seed,
                    "observer": "Obs_Micro_Local",
                    "test_accuracy": acc_loc,
                    "test_cross_entropy_bits": ce_loc,
                    "mean_node_entropy": m_loc["mean_entropy"],
                    "inferred_geo_spearman": sp_loc,
                    "inferred_xi": xi_loc,
                    "model_params": 10,
                }
            )

            # 2. Obs_Coarse_Block3: 3x3 majority-vote block coarse-graining (16 macro-spins)
            blocks = hist.reshape(T_tot, Lc, b, Lc, b).sum(axis=(2, 4))
            coarse = (blocks >= 5).astype(np.uint8).reshape(T_tot, Lc * Lc)
            c_tr, c_te = coarse[:T_train], coarse[T_train:]
            xc_tr = (c_tr[:-1] * 5 + c_tr[:-1][:, nbrs_c].sum(axis=2)).ravel()
            yc_tr = c_tr[1:].ravel()
            xc_te = (c_te[:-1] * 5 + c_te[:-1][:, nbrs_c].sum(axis=2)).ravel()
            yc_te = c_te[1:].ravel()
            acc_c, ce_c = _fit_eval_binned_predictor(xc_tr, yc_tr, xc_te, yc_te, n_bins=10)
            d_c, m_c = compute_all_observer_distances(coarse)
            sp_c = float(spearmanr(d_c["d_NVI"][iu_c], D_geo_coarse[iu_c]).statistic)
            xi_c = _effective_xi_from_distances(m_c["rho"], D_geo_coarse)

            rows.append(
                {
                    "substrate": "ising_2d",
                    "beta": beta,
                    "seed": seed,
                    "observer": "Obs_Coarse_Block3",
                    "test_accuracy": acc_c,
                    "test_cross_entropy_bits": ce_c,
                    "mean_node_entropy": m_c["mean_entropy"],
                    "inferred_geo_spearman": sp_c,
                    "inferred_xi": xi_c,
                    "model_params": 10,
                }
            )

            # 3. Obs_Subsampled_dt5: temporal sampling every 5 sweeps (misses fast local transitions)
            sub = hist[::5]
            n_tr_s = int(0.67 * len(sub))
            s_tr, s_te = sub[:n_tr_s], sub[n_tr_s:]
            xs_tr = (s_tr[:-1] * 5 + s_tr[:-1][:, nbrs].sum(axis=2)).ravel()
            ys_tr = s_tr[1:].ravel()
            xs_te = (s_te[:-1] * 5 + s_te[:-1][:, nbrs].sum(axis=2)).ravel()
            ys_te = s_te[1:].ravel()
            acc_s, ce_s = _fit_eval_binned_predictor(xs_tr, ys_tr, xs_te, ys_te, n_bins=10)
            d_s, m_s = compute_all_observer_distances(sub)
            sp_s = float(spearmanr(d_s["d_NVI"][iu], D_geo[iu]).statistic)
            xi_s = _effective_xi_from_distances(m_s["rho"], D_geo)

            rows.append(
                {
                    "substrate": "ising_2d",
                    "beta": beta,
                    "seed": seed,
                    "observer": "Obs_Subsampled_dt5",
                    "test_accuracy": acc_s,
                    "test_cross_entropy_bits": ce_s,
                    "mean_node_entropy": m_s["mean_entropy"],
                    "inferred_geo_spearman": sp_s,
                    "inferred_xi": xi_s,
                    "model_params": 10,
                }
            )

            # 4. Obs_Noisy_Patch: limited 6x6 sensor range + 15% bit-flip observation noise
            patch = hist[:, patch_nodes].copy()
            flips = rng.random(patch.shape) < 0.15
            noisy_patch = np.where(flips, 1 - patch, patch).astype(np.uint8)
            d_n, m_n = compute_all_observer_distances(noisy_patch)
            sp_n = float(spearmanr(d_n["d_NVI"][iu_p], D_geo_patch[iu_p]).statistic)
            xi_n = _effective_xi_from_distances(m_n["rho"], D_geo_patch)
            # Predict center 4x4 interior using noisy 6x6 local neighbors
            G_p = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=False))
            p_tr, p_te = noisy_patch[:T_train], noisy_patch[T_train:]
            inner = [r * 6 + c for r in range(1, 5) for c in range(1, 5)]
            in_nbrs = np.array([sorted(list(G_p.neighbors(u))) for u in inner], dtype=np.int32)
            xn_tr = (p_tr[:-1, inner] * 5 + p_tr[:-1][:, in_nbrs].sum(axis=2)).ravel()
            yn_tr = p_tr[1:, inner].ravel()
            xn_te = (p_te[:-1, inner] * 5 + p_te[:-1][:, in_nbrs].sum(axis=2)).ravel()
            yn_te = p_te[1:, inner].ravel()
            acc_n, ce_n = _fit_eval_binned_predictor(xn_tr, yn_tr, xn_te, yn_te, n_bins=10)

            rows.append(
                {
                    "substrate": "ising_2d",
                    "beta": beta,
                    "seed": seed,
                    "observer": "Obs_Noisy_Patch",
                    "test_accuracy": acc_n,
                    "test_cross_entropy_bits": ce_n,
                    "mean_node_entropy": m_n["mean_entropy"],
                    "inferred_geo_spearman": sp_n,
                    "inferred_xi": xi_n,
                    "model_params": 10,
                }
            )

            # 5. Obs_MeanField_Budget: low-compute observer that only tracks scalar global magnetization (5 bins)
            mag_tr = np.clip((h_tr[:-1].mean(axis=1) * 5).astype(int), 0, 4)
            mag_te = np.clip((h_te[:-1].mean(axis=1) * 5).astype(int), 0, 4)
            xm_tr = np.repeat(mag_tr, N)
            xm_te = np.repeat(mag_te, N)
            acc_m, ce_m = _fit_eval_binned_predictor(xm_tr, y_tr, xm_te, y_te, n_bins=5)

            rows.append(
                {
                    "substrate": "ising_2d",
                    "beta": beta,
                    "seed": seed,
                    "observer": "Obs_MeanField_Budget",
                    "test_accuracy": acc_m,
                    "test_cross_entropy_bits": ce_m,
                    "mean_node_entropy": m_loc["mean_entropy"],
                    "inferred_geo_spearman": 0.0,  # spatial-blind global mean-field observer
                    "inferred_xi": float("nan"),
                    "model_params": 5,
                }
            )

    return pd.DataFrame(rows)


def run_reversible_ca_observers(L: int = 24, n_seeds: int = 20) -> pd.DataFrame:
    """Compare micro vs coarse vs subsampled observers on the EXACT SAME deterministic bijective margolus_gas."""
    rows: list[dict[str, Any]] = []
    for seed in range(n_seeds):
        g0 = make_initial_state(L, "equilibrium_control", seed=seed, patch_density=0.50)
        traj = evolve_reversible_ca(g0, "margolus_gas", n_steps=300)
        # Focus on even-to-odd Margolus block transitions (exact 2x2 bijection!)
        # Extract 2x2 block codes at even t -> t+1
        even_frames = traj[0:300:2]  # shape (150, L, L)
        odd_frames = traj[1:301:2]   # shape (150, L, L)

        def _codes(arr: np.ndarray) -> np.ndarray:
            T_f, H, W = arr.shape
            b = arr.reshape(T_f, H // 2, 2, W // 2, 2)
            return ((b[:, :, 0, :, 0] << 3) | (b[:, :, 0, :, 1] << 2) | (b[:, :, 1, :, 0] << 1) | b[:, :, 1, :, 1]).astype(np.int32)

        c_in = _codes(even_frames)
        c_out = _codes(odd_frames)
        split = 100

        # 1. Obs_Micro_Exact: sees full 4-bit block state (16 bins), predicts next 4-bit block state
        tr_in, tr_out = c_in[:split].ravel(), c_out[:split].ravel()
        te_in, te_out = c_in[split:].ravel(), c_out[split:].ravel()
        trans = np.zeros((16, 16), dtype=np.float64)
        np.add.at(trans, (tr_in, tr_out), 1.0)
        probs = (trans + 1e-9) / (trans.sum(axis=1, keepdims=True) + 16e-9)
        pred_micro = np.argmax(probs[te_in], axis=1)
        acc_micro = float(np.mean(pred_micro == te_out))
        ce_micro = float(-np.mean(np.log2(np.clip(probs[te_in, te_out], 1e-9, 1.0))))

        rows.append(
            {
                "substrate": "margolus_gas_deterministic",
                "seed": seed,
                "observer": "Obs_Micro_Exact_2x2",
                "test_accuracy": acc_micro,
                "test_cross_entropy_bits": ce_micro,
            }
        )

        # 2. Obs_Coarse_BlockCount: sees only 2x2 particle count (0..4) at t and predicts 4x4 block count at t+2!
        # Wait: 2x2 count is conserved on t->t+1 (even pass), so across 2 steps (t->t+2, crossing odd shift) particles move!
        cnt_all = traj.reshape(301, L // 2, 2, L // 2, 2).sum(axis=(2, 4))  # values in 0..4
        x_tr_c = cnt_all[0:200:2].ravel()
        y_tr_c = cnt_all[2:202:2].ravel()
        x_te_c = cnt_all[200:298:2].ravel()
        y_te_c = cnt_all[202:300:2].ravel()
        trans_c = np.zeros((5, 5), dtype=np.float64)
        np.add.at(trans_c, (x_tr_c, y_tr_c), 1.0)
        probs_c = (trans_c + 1.0) / (trans_c.sum(axis=1, keepdims=True) + 5.0)
        acc_c = float(np.mean(np.argmax(probs_c[x_te_c], axis=1) == y_te_c))
        ce_c = float(-np.mean(np.log2(np.clip(probs_c[x_te_c, y_te_c], 1e-9, 1.0))))

        rows.append(
            {
                "substrate": "margolus_gas_deterministic",
                "seed": seed,
                "observer": "Obs_Coarse_Density_dt2",
                "test_accuracy": acc_c,
                "test_cross_entropy_bits": ce_c,
            }
        )

        # 3. Obs_Subsampled_dt4: sees exact 2x2 block microstate, but only every 4 steps (cannot see neighbors entering)
        c_sub = _codes(traj[0:300:4])
        xs_tr, ys_tr = c_sub[:50].ravel(), c_sub[1:51].ravel()
        xs_te, ys_te = c_sub[50:-1].ravel(), c_sub[51:].ravel()
        trans_s = np.zeros((16, 16), dtype=np.float64)
        np.add.at(trans_s, (xs_tr, ys_tr), 1.0)
        probs_s = (trans_s + 1.0) / (trans_s.sum(axis=1, keepdims=True) + 16.0)
        acc_s = float(np.mean(np.argmax(probs_s[xs_te], axis=1) == ys_te))
        ce_s = float(-np.mean(np.log2(np.clip(probs_s[xs_te, ys_te], 1e-9, 1.0))))

        rows.append(
            {
                "substrate": "margolus_gas_deterministic",
                "seed": seed,
                "observer": "Obs_Subsampled_dt4",
                "test_accuracy": acc_s,
                "test_cross_entropy_bits": ce_s,
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-004"
    res_dir.mkdir(parents=True, exist_ok=True)

    print("=== EXP-004 Part A: 5 Bounded Observers on 2D Ising Lattice (12x12, 4 betas x 20 seeds) ===", flush=True)
    df_ising = run_ising_observers(L=12, n_seeds=20)
    df_ising.to_csv(res_dir / "ising_observers.csv", index=False)

    print("=== EXP-004 Part B: Micro vs Coarse vs Subsampled Observers on Deterministic Reversible CA ===", flush=True)
    df_ca = run_reversible_ca_observers(L=24, n_seeds=20)
    df_ca.to_csv(res_dir / "reversible_ca_observers.csv", index=False)

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-004",
        "elapsed_seconds": elapsed,
        "ising_summary": df_ising.groupby(["beta", "observer"])[["test_accuracy", "test_cross_entropy_bits", "mean_node_entropy", "inferred_geo_spearman", "inferred_xi"]].mean().reset_index().to_dict(orient="records"),
        "ca_summary": df_ca.groupby("observer")[["test_accuracy", "test_cross_entropy_bits"]].mean().reset_index().to_dict(orient="records"),
    }
    save_json(res_dir / "summary.json", summary)
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-004", "elapsed_seconds": elapsed}))
    print(f"\nEXP-004 COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
