"""Run EXP-009b (H025): Kesten-Stigum Phase Transition of p-Adic Bruhat-Tits Ultrametric Geometry vs Euclidean Boundaries."""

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
from scipy.cluster.hierarchy import cophenet, linkage
from scipy.spatial.distance import squareform
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.agent_network import shortest_path_matrix, simulate_wolff_ising
from simulations.information_geometry.distances import compute_all_observer_distances

_spec9 = importlib.util.spec_from_file_location("run_exp009", ROOT / "experiments" / "EXP-009" / "run_exp009.py")
assert _spec9 is not None and _spec9.loader is not None
_mod9 = importlib.util.module_from_spec(_spec9)
_spec9.loader.exec_module(_mod9)

make_bruhat_tits_tree = _mod9.make_bruhat_tits_tree
make_2d_bulk_with_boundary = _mod9.make_2d_bulk_with_boundary
gromov_delta_hyperbolicity = _mod9.gromov_delta_hyperbolicity
ultrametricity_metrics = _mod9.ultrametricity_metrics
extract_clades_from_linkage = _mod9.extract_clades_from_linkage
bulk_tree_clades_true = _mod9.bulk_tree_clades_true


def eval_logcorr_boundary(D_obs: np.ndarray, D_true: np.ndarray, true_clades: set[frozenset[int]] | None, seed: int) -> dict[str, float]:
    n = D_obs.shape[0]
    D_sym = 0.5 * (D_obs + D_obs.T)
    np.fill_diagonal(D_sym, 0.0)
    D_sym = np.maximum(0.0, D_sym)
    gh = gromov_delta_hyperbolicity(D_sym, n_quads=3000, seed=seed)
    um = ultrametricity_metrics(D_sym, tol=0.10, n_triples=3000, seed=seed)

    cond = squareform(D_sym, checks=False)
    Z = linkage(cond, method="average")
    _, coph_d = cophenet(Z, cond)
    iu = np.triu_indices(n, k=1)
    true_vec = D_true[iu]
    coph_rho = float(spearmanr(coph_d, true_vec).statistic)
    raw_rho = float(spearmanr(D_sym[iu], true_vec).statistic)

    recall = float("nan")
    f1 = float("nan")
    if true_clades is not None and len(true_clades) > 0:
        pred = extract_clades_from_linkage(Z, n)
        tp = len(pred & true_clades)
        recall = float(tp / len(true_clades))
        prec = float(tp / max(len(pred), 1))
        f1 = float(2.0 * prec * recall / max(prec + recall, 1e-12))

    return {
        **gh,
        **um,
        "raw_spearman_vs_bulk": raw_rho,
        "upgma_coph_spearman": coph_rho,
        "true_clade_recall": recall,
        "bulk_clade_f1": f1,
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-009b"
    res_dir.mkdir(parents=True, exist_ok=True)

    betas_tree_ring = [0.40, 0.55, 0.70, 0.88, 1.05, 1.20]
    betas_2d = [0.25, 0.35, 0.42]
    n_seeds = 8
    rows: list[dict[str, Any]] = []

    print("=== EXP-009b (H025): Kesten-Stigum Phase Transition of p-Adic Ultrametric Geometry ===", flush=True)
    specs = [
        ("padic_tree_p2_h5", "tree", (2, 5), betas_tree_ring, math.atanh(1.0 / math.sqrt(2.0))),
        ("padic_tree_p3_h3", "tree", (3, 3), betas_tree_ring, math.atanh(1.0 / math.sqrt(3.0))),
        ("ctrl_1d_ring_32", "ring", (32,), betas_tree_ring, float("nan")),
        ("ctrl_2d_grid_boundary_32", "grid2d_bnd", (9,), betas_2d, 0.4406868),
    ]

    for name, kind, params, beta_list, beta_crit in specs:
        if kind == "tree":
            G, obs_nodes = make_bruhat_tits_tree(params[0], params[1])
            true_clades = bulk_tree_clades_true(G, obs_nodes)
        elif kind == "ring":
            G = nx.cycle_graph(params[0])
            obs_nodes = list(range(params[0]))
            true_clades = None
        else:
            G, obs_nodes = make_2d_bulk_with_boundary(params[0])
            true_clades = None

        N_bulk = G.number_of_nodes()
        D_true_obs = shortest_path_matrix(G)[np.ix_(obs_nodes, obs_nodes)]
        cps = max(10, int(round(0.45 * N_bulk)))

        for beta in beta_list:
            tb = time.perf_counter()
            for seed in range(n_seeds):
                hist_bulk = simulate_wolff_ising(
                    G, beta=beta, n_burn=300, n_samples=4000, clusters_per_sample=cps, seed=seed * 173 + int(beta * 1000) + N_bulk
                )
                hist_bnd = hist_bulk[:, obs_nodes]
                dists, _ = compute_all_observer_distances(hist_bnd)
                ev = eval_logcorr_boundary(dists["d_neglog_corr"], D_true_obs, true_clades, seed=seed)
                rows.append(
                    {
                        "system": name,
                        "beta": beta,
                        "beta_c_theory": beta_crit,
                        "seed": seed,
                        **ev,
                    }
                )
            sub = [r for r in rows if r["system"] == name and r["beta"] == beta]
            print(
                f"  {name:25s} beta={beta:.2f}: delta_rel={np.mean([r['delta_mean_rel'] for r in sub]):.4f}  "
                f"ultra10%={np.mean([r['ultra_frac_10pct'] for r in sub]):.3f}  "
                f"coph_rho={np.mean([r['upgma_coph_spearman'] for r in sub]):.4f}  "
                f"recall={np.nanmean([r['true_clade_recall'] for r in sub]):.3f} ({time.perf_counter()-tb:.1f}s)",
                flush=True,
            )

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp009b_trials.csv", index=False)
    agg = df.groupby(["system", "beta"]).mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-009b", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-009b", "elapsed_seconds": elapsed}))
    print(f"\nEXP-009b COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
