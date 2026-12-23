"""Run EXP-009 (RQ07): Hierarchical / p-Adic Bruhat-Tits Trees — Gromov delta-Hyperbolicity, Ultrametricity & Bulk Tree Reconstruction."""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cophenet, linkage, to_tree
from scipy.spatial.distance import squareform
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.information_geometry.agent_network import shortest_path_matrix, simulate_wolff_ising
from simulations.information_geometry.distances import compute_all_observer_distances


def make_bruhat_tits_tree(p: int, depth: int) -> tuple[nx.Graph, list[int]]:
    """Construct regular rooted p-adic Bruhat-Tits tree T_{p,depth} and return (G_bulk, leaf_indices)."""
    G = nx.balanced_tree(r=p, h=depth)
    G = nx.convert_node_labels_to_integers(G)
    leaves = sorted([v for v, d in G.degree() if d == 1])
    return G, leaves


def make_2d_bulk_with_boundary(side: int = 9) -> tuple[nx.Graph, list[int]]:
    """2D open square lattice (side x side) where observer sees ONLY the perimeter boundary spins."""
    G_raw = nx.grid_2d_graph(side, side, periodic=False)
    mapping = {node: idx for idx, node in enumerate(sorted(G_raw.nodes()))}
    G = nx.relabel_nodes(G_raw, mapping)
    boundary = sorted([mapping[(r, c)] for (r, c) in G_raw.nodes() if r in (0, side - 1) or c in (0, side - 1)])
    return G, boundary


def gromov_delta_hyperbolicity(D: np.ndarray, n_quads: int = 4000, seed: int = 0) -> dict[str, float]:
    """Sampled 4-point Gromov delta-hyperbolicity normalized by metric diameter."""
    n = D.shape[0]
    diam = float(np.max(D))
    if diam <= 1e-12 or n < 4:
        return {"delta_mean_rel": float("nan"), "delta_p95_rel": float("nan"), "delta_max_rel": float("nan")}
    rng = np.random.default_rng(seed)
    deltas = np.empty(n_quads, dtype=np.float64)
    for k in range(n_quads):
        q = rng.choice(n, size=4, replace=False)
        a, b, c, d = q[0], q[1], q[2], q[3]
        s1 = D[a, b] + D[c, d]
        s2 = D[a, c] + D[b, d]
        s3 = D[a, d] + D[b, c]
        # delta(a,b,c,d) = 0.5 * (largest - second_largest)
        if s1 >= s2 and s1 >= s3:
            delta = 0.5 * (s1 - max(s2, s3))
        elif s2 >= s1 and s2 >= s3:
            delta = 0.5 * (s2 - max(s1, s3))
        else:
            delta = 0.5 * (s3 - max(s1, s2))
        deltas[k] = delta
    return {
        "delta_mean_rel": float(2.0 * np.mean(deltas) / diam),
        "delta_p95_rel": float(2.0 * np.quantile(deltas, 0.95) / diam),
        "delta_max_rel": float(2.0 * np.max(deltas) / diam),
    }


def ultrametricity_metrics(D: np.ndarray, tol: float = 0.10, n_triples: int = 4000, seed: int = 0) -> dict[str, float]:
    """Measure fraction of triples obeying strong ultrametric inequality d(x,z) <= (1+tol)*max(d(x,y),d(y,z))."""
    n = D.shape[0]
    if n < 3:
        return {"ultra_frac_10pct": float("nan"), "ultra_mean_rel_excess": float("nan")}
    rng = np.random.default_rng(seed)
    excesses = np.empty(n_triples, dtype=np.float64)
    for k in range(n_triples):
        i, j, l = rng.choice(n, size=3, replace=False)
        vals = sorted([float(D[i, j]), float(D[j, l]), float(D[i, l])])
        # Strong ultrametricity requires the two LARGEST sides to be equal: vals[2] == vals[1]
        denom = max(vals[1], 1e-12)
        excesses[k] = max(0.0, (vals[2] - vals[1]) / denom)
    return {
        "ultra_frac_10pct": float(np.mean(excesses <= tol)),
        "ultra_mean_rel_excess": float(np.mean(excesses)),
    }


def extract_clades_from_linkage(Z: np.ndarray, n_leaves: int) -> set[frozenset[int]]:
    """Return all non-trivial internal clades (size in [2, n_leaves-1]) of an UPGMA tree."""
    root, _ = to_tree(Z, rd=True)
    clades: set[frozenset[int]] = set()

    def _dfs(node) -> frozenset[int]:
        if node.is_leaf():
            return frozenset([int(node.id)])
        left = _dfs(node.get_left())
        right = _dfs(node.get_right())
        u = left | right
        if 2 <= len(u) < n_leaves:
            clades.add(u)
        return u

    _dfs(root)
    return clades


def bulk_tree_clades_true(G_tree: nx.Graph, leaves: list[int]) -> set[frozenset[int]]:
    """Extract all non-trivial clades induced by internal nodes of the true rooted Bruhat-Tits tree."""
    leaf_to_idx = {v: idx for idx, v in enumerate(leaves)}
    n_leaves = len(leaves)
    clades: set[frozenset[int]] = set()
    # Root is node 0 in nx.balanced_tree
    bfs_tree = nx.bfs_tree(G_tree, source=0)

    def _dfs(u: int) -> frozenset[int]:
        ch = list(bfs_tree.successors(u))
        if not ch:
            return frozenset([leaf_to_idx[u]]) if u in leaf_to_idx else frozenset()
        acc: set[int] = set()
        for c in ch:
            acc.update(_dfs(c))
        fs = frozenset(acc)
        if 2 <= len(fs) < n_leaves:
            clades.add(fs)
        return fs

    _dfs(0)
    return clades


def evaluate_bulk_reconstruction(D_obs: np.ndarray, D_true: np.ndarray, true_clades: set[frozenset[int]] | None) -> dict[str, float]:
    """Run UPGMA hierarchical bulk reconstruction purely from boundary observer distances."""
    n = D_obs.shape[0]
    D_sym = 0.5 * (D_obs + D_obs.T)
    np.fill_diagonal(D_sym, 0.0)
    D_sym = np.maximum(0.0, D_sym)
    cond_obs = squareform(D_sym, checks=False)
    Z = linkage(cond_obs, method="average")
    _, coph_dists = cophenet(Z, cond_obs)
    iu = np.triu_indices(n, k=1)
    true_vec = D_true[iu]
    rho_coph = float(spearmanr(coph_dists, true_vec).statistic)
    rho_raw = float(spearmanr(D_sym[iu], true_vec).statistic)

    clade_f1 = float("nan")
    if true_clades is not None and len(true_clades) > 0:
        pred_clades = extract_clades_from_linkage(Z, n)
        tp = len(pred_clades & true_clades)
        prec = tp / max(len(pred_clades), 1)
        rec = tp / max(len(true_clades), 1)
        clade_f1 = float(2.0 * prec * rec / max(prec + rec, 1e-12))

    return {"raw_spearman_vs_bulk": rho_raw, "upgma_coph_spearman": rho_coph, "bulk_clade_f1": clade_f1}


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-009"
    res_dir.mkdir(parents=True, exist_ok=True)

    configs = [
        ("padic_tree_p2_h5", "tree", (2, 5), 0.55),
        ("padic_tree_p2_h6", "tree", (2, 6), 0.55),
        ("padic_tree_p3_h3", "tree", (3, 3), 0.55),
        ("padic_tree_p3_h4", "tree", (3, 4), 0.55),
        ("ctrl_1d_ring_32", "ring", (32,), 0.55),
        ("ctrl_2d_grid_boundary_32", "grid2d_bnd", (9,), 0.38),
        ("ctrl_random_regular_32", "reg", (32,), 0.30),
    ]
    n_seeds = 10
    rows: list[dict[str, Any]] = []

    print("=== EXP-009 (RQ07): p-Adic Bruhat-Tits Ultrametric Geometry & Bulk Reconstruction (7 systems x 10 seeds) ===", flush=True)
    for name, kind, params, beta in configs:
        tc = time.perf_counter()
        for seed in range(n_seeds):
            if kind == "tree":
                G, obs_nodes = make_bruhat_tits_tree(params[0], params[1])
                true_clades = bulk_tree_clades_true(G, obs_nodes)
            elif kind == "ring":
                G = nx.cycle_graph(params[0])
                obs_nodes = list(range(params[0]))
                true_clades = None
            elif kind == "grid2d_bnd":
                G, obs_nodes = make_2d_bulk_with_boundary(params[0])
                true_clades = None
            elif kind == "reg":
                G = nx.convert_node_labels_to_integers(nx.random_regular_graph(3, params[0], seed=seed + 100))
                obs_nodes = list(range(params[0]))
                true_clades = None
            else:
                raise ValueError(kind)

            N_bulk = G.number_of_nodes()
            D_bulk = shortest_path_matrix(G)
            D_true_obs = D_bulk[np.ix_(obs_nodes, obs_nodes)]

            # N-scaled Wolff sampling so spins are thoroughly decorrelated!
            cps = max(8, int(round(0.45 * N_bulk)))
            hist_bulk = simulate_wolff_ising(G, beta=beta, n_burn=300, n_samples=3500, clusters_per_sample=cps, seed=seed * 131 + N_bulk)
            hist_bnd = hist_bulk[:, obs_nodes]

            dists, _ = compute_all_observer_distances(hist_bnd)
            for mname in ["d_NVI", "d_neglog_corr", "d_JSD_prof"]:
                D_m = dists[mname]
                gh = gromov_delta_hyperbolicity(D_m, n_quads=3000, seed=seed)
                um = ultrametricity_metrics(D_m, tol=0.10, n_triples=3000, seed=seed)
                br = evaluate_bulk_reconstruction(D_m, D_true_obs, true_clades)
                rows.append(
                    {
                        "system": name,
                        "n_bulk": N_bulk,
                        "n_boundary": len(obs_nodes),
                        "beta": beta,
                        "metric": mname,
                        "seed": seed,
                        **gh,
                        **um,
                        **br,
                    }
                )
        sub_nvi = [r for r in rows if r["system"] == name and r["metric"] == "d_NVI"]
        print(
            f"  {name:26s} (N_b={sub_nvi[0]['n_boundary']:2d}/{sub_nvi[0]['n_bulk']:3d}): "
            f"delta_rel={np.mean([r['delta_mean_rel'] for r in sub_nvi]):.4f}  "
            f"ultra10%={np.mean([r['ultra_frac_10pct'] for r in sub_nvi]):.3f}  "
            f"coph_rho={np.mean([r['upgma_coph_spearman'] for r in sub_nvi]):.3f}  "
            f"clade_F1={np.nanmean([r['bulk_clade_f1'] for r in sub_nvi]):.3f} ({time.perf_counter()-tc:.1f}s)",
            flush=True,
        )

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp009_trials.csv", index=False)
    agg = df.groupby(["system", "metric"]).mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-009", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-009", "elapsed_seconds": elapsed}))
    print(f"\nEXP-009 COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
