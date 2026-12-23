"""Run EXP-005: Discrete Curvature (Ollivier-Ricci & Forman-Ricci) vs Information Flow & Degree-Preserving Controls."""

from __future__ import annotations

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
from simulations.graph_rewriting.rewriting import evolve_rewriting_graph
from simulations.information_geometry.agent_network import simulate_glauber_ising, simulate_wolff_ising
from simulations.information_geometry.curvature import (
    compute_edge_curvatures_and_resistance,
    compute_edge_transfer_entropy,
    partial_correlation,
)
from simulations.information_geometry.distances import compute_pairwise_information_stats


def make_exp005_graph(family: str, n: int = 48, seed: int = 0) -> nx.Graph:
    rng = np.random.default_rng(seed)
    py_seed = int(rng.integers(0, 2**31 - 1))

    if family == "rgg_2d":
        for radius in [0.27, 0.30, 0.34, 0.40]:
            for att in range(30):
                G = nx.random_geometric_graph(n, radius, seed=py_seed + att)
                if nx.is_connected(G):
                    return nx.convert_node_labels_to_integers(G)
        raise RuntimeError("Failed to generate connected RGG")

    if family == "sbm_modular":
        sizes = [n // 3, n // 3, n - 2 * (n // 3)]
        probs = [[0.32, 0.02, 0.02], [0.02, 0.32, 0.02], [0.02, 0.02, 0.32]]
        for att in range(100):
            G = nx.stochastic_block_model(sizes, probs, seed=py_seed + att)
            if nx.is_connected(G):
                return nx.convert_node_labels_to_integers(G)
        raise RuntimeError("Failed to generate connected SBM")

    if family == "small_world":
        return nx.convert_node_labels_to_integers(nx.connected_watts_strogatz_graph(n, 4, 0.15, tries=200, seed=py_seed))

    if family == "scale_free":
        return nx.convert_node_labels_to_integers(nx.barabasi_albert_graph(n, 2, seed=py_seed))

    if family == "rewriting_R05":
        G, _ = evolve_rewriting_graph("R05_wedge_closure", init_name="K3", target_n=n, max_steps=300, seed=seed)
        return G

    raise ValueError(f"Unknown EXP-005 family: {family}")


def maslov_sneppen_null(G: nx.Graph, seed: int = 0) -> nx.Graph:
    """Degree-preserving connected edge-swap randomization (Maslov & Sneppen 2002)."""
    G_null = G.copy()
    nswap = max(20, 4 * G.number_of_edges())
    try:
        nx.connected_double_edge_swap(G_null, nswap=nswap, seed=seed)
    except (nx.NetworkXError, nx.NetworkXAlgorithmError):
        pass
    return G_null


def evaluate_graph_curvature_info(G: nx.Graph, seed: int) -> tuple[dict[str, float], pd.DataFrame]:
    curv = compute_edge_curvatures_and_resistance(G, alpha=0.5)
    edges = list(curv.keys())

    # Equilibrium MI via Wolff cluster Ising (beta=0.25 avoids freezing even in dense SBM clusters!)
    hist_eq = simulate_wolff_ising(G, beta=0.25, n_burn=250, n_samples=1500, clusters_per_sample=4, seed=seed * 67 + 3)
    stats_eq = compute_pairwise_information_stats(hist_eq)
    MI = stats_eq["MI"]
    H_marg = stats_eq["H_marg"]

    # Directed lagged Transfer Entropy via Glauber dynamics (thin=1 captures 1-step causal propagation!)
    hist_gl = simulate_glauber_ising(G, beta=0.25, n_burn=200, n_samples=1500, thin=1, seed=seed * 89 + 5)
    te_map = compute_edge_transfer_entropy(hist_gl, edges)

    edge_rows = []
    for u, v in edges:
        c = curv[(u, v)]
        edge_rows.append(
            {
                "u": u,
                "v": v,
                **c,
                "edge_MI": float(MI[u, v]),
                "edge_TE": float(te_map[(u, v)]),
                "edge_mean_H": 0.5 * float(H_marg[u] + H_marg[v]),
            }
        )
    df_e = pd.DataFrame(edge_rows)

    deg_ctrl = df_e[["deg_sum", "deg_prod"]].to_numpy()
    deg_tri_ctrl = df_e[["deg_sum", "deg_prod", "n_triangles"]].to_numpy()

    def _safe_r(a: np.ndarray, b: np.ndarray) -> float:
        if np.std(a) < 1e-12 or np.std(b) < 1e-12:
            return 0.0
        return float(np.corrcoef(a, b)[0, 1])

    out: dict[str, float] = {
        "n_edges": float(len(df_e)),
        "mean_ollivier": float(df_e["ollivier_ricci"].mean()),
        "sd_ollivier": float(df_e["ollivier_ricci"].std()),
        "mean_clustering": float(nx.average_clustering(G)),
    }
    for curv_col in ["ollivier_ricci", "forman_ricci", "forman_aug"]:
        x = df_e[curv_col].to_numpy()
        for target_col in ["edge_MI", "edge_TE", "effective_resistance", "edge_mean_H"]:
            y = df_e[target_col].to_numpy()
            out[f"r_{curv_col}_vs_{target_col}"] = _safe_r(x, y)
            out[f"r_part_deg_{curv_col}_vs_{target_col}"] = partial_correlation(x, y, deg_ctrl)
            out[f"r_part_degtri_{curv_col}_vs_{target_col}"] = partial_correlation(x, y, deg_tri_ctrl)

    return out, df_e


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-005"
    res_dir.mkdir(parents=True, exist_ok=True)

    families = ["rgg_2d", "sbm_modular", "small_world", "scale_free", "rewriting_R05"]
    rows: list[dict[str, Any]] = []
    exemplar_edges: list[pd.DataFrame] = []

    print("=== EXP-005: Ollivier/Forman Curvature vs MI, TE, R_eff + Maslov-Sneppen Controls (5 fams x 15 seeds) ===", flush=True)
    for fam in families:
        tf = time.perf_counter()
        for seed in range(15):
            G = make_exp005_graph(fam, n=48, seed=seed)
            ev_real, df_e_real = evaluate_graph_curvature_info(G, seed=seed * 17 + 1)
            rows.append({"family": fam, "condition": "real", "seed": seed, **ev_real})

            G_null = maslov_sneppen_null(G, seed=seed * 97 + 13)
            ev_null, _ = evaluate_graph_curvature_info(G_null, seed=seed * 17 + 2)
            rows.append({"family": fam, "condition": "maslov_sneppen_null", "seed": seed, **ev_null})

            if seed == 0:
                df_e_real["family"] = fam
                exemplar_edges.append(df_e_real)
        print(f"  Completed {fam} (15 real + 15 null) in {time.perf_counter() - tf:.2f}s", flush=True)

    df_res = pd.DataFrame(rows)
    df_res.to_csv(res_dir / "curvature_info_trials.csv", index=False)
    pd.concat(exemplar_edges, ignore_index=True).to_csv(res_dir / "exemplar_edges.csv", index=False)

    key_cols = [
        "mean_ollivier",
        "mean_clustering",
        "r_ollivier_ricci_vs_edge_MI",
        "r_part_deg_ollivier_ricci_vs_edge_MI",
        "r_part_degtri_ollivier_ricci_vs_edge_MI",
        "r_forman_ricci_vs_edge_MI",
        "r_part_deg_forman_ricci_vs_edge_MI",
        "r_ollivier_ricci_vs_edge_TE",
        "r_part_deg_ollivier_ricci_vs_edge_TE",
        "r_ollivier_ricci_vs_effective_resistance",
        "r_part_deg_ollivier_ricci_vs_effective_resistance",
    ]
    agg = df_res.groupby(["family", "condition"])[key_cols].mean().reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-005", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-005", "elapsed_seconds": elapsed}))
    print(f"\nEXP-005 COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
