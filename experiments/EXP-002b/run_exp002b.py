"""Run EXP-002b: Large-N Recalibration (up to N=1728), Manifold vs Fractal Discrimination & Update-Order Invariance."""

from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
from scipy.linalg import eigh

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.graph_rewriting.dimension import _ols_r2, box_covering_dimension
from simulations.graph_rewriting.rewriting import (
    RULE_NAMES,
    evolve_rewriting_graph,
    make_initial_graph,
)


def large_n_spectral_profile(G: nx.Graph) -> dict[str, float]:
    """Exact normalized-Laplacian heat kernel and lazy RW spectral dimension calibrated for N up to 2000."""
    n = G.number_of_nodes()
    A = nx.to_numpy_array(G, nodelist=range(n), dtype=np.float64)
    deg = A.sum(axis=1)
    inv_sqrt = 1.0 / np.sqrt(np.maximum(deg, 1e-12))
    L_norm = np.eye(n) - (A * inv_sqrt[:, None]) * inv_sqrt[None, :]
    L_norm = 0.5 * (L_norm + L_norm.T)
    eigvals = np.maximum(0.0, eigh(L_norm, eigvals_only=True))

    t_grid = np.geomspace(0.5, 1000.0, 140)
    exps = np.exp(-np.outer(t_grid, eigvals))
    P_t = np.mean(exps, axis=1)
    num = np.mean(exps * eigvals[None, :], axis=1)
    d_S_curve = 2.0 * t_grid * num / np.maximum(P_t, 1e-300)

    # Clear UV Bessel peak (t >= 6.0 for N >= 500, else t >= 4.0) while staying above IR zero-mode (P_ex >= 2/N)
    t_lo = 6.0 if n >= 500 else 4.0
    p_ex = np.maximum(0.0, P_t - 1.0 / n)
    mask = (t_grid >= t_lo) & (p_ex >= 2.0 / n) & (p_ex <= 0.35)
    if np.sum(mask) < 3:
        mask = (t_grid >= 3.0) & (p_ex >= 1.5 / n) & (p_ex <= 0.50)
    if np.sum(mask) < 2:
        mask = (t_grid >= 1.5) & (p_ex >= 1.0 / n)

    d_S_est = float(np.median(d_S_curve[mask])) if np.sum(mask) >= 2 else float(np.max(d_S_curve))
    d_S_sd = float(np.std(d_S_curve[mask])) if np.sum(mask) >= 2 else float("nan")

    # Lazy RW exact trace via eigenvalues mu = 1 - 0.5 * lambda
    mu = np.clip(1.0 - 0.5 * eigvals, 0.0, 1.0)
    steps = np.unique(np.round(np.geomspace(4, 500, 60)).astype(int))
    P_rw = np.array([float(np.mean(mu**s)) for s in steps], dtype=np.float64)
    p_rw_ex = np.maximum(0.0, P_rw - 1.0 / n)
    s_lo = 12 if n >= 500 else 8
    rw_mask = (steps >= s_lo) & (p_rw_ex >= 2.0 / n) & (p_rw_ex <= 0.35)
    if np.sum(rw_mask) < 3:
        rw_mask = (steps >= 6) & (p_rw_ex >= 1.5 / n) & (p_rw_ex <= 0.50)
    if np.sum(rw_mask) >= 3:
        slope_rw, _, _ = _ols_r2(np.log(steps[rw_mask].astype(np.float64)), np.log(P_rw[rw_mask]))
        d_S_rw = float(-2.0 * slope_rw)
    else:
        d_S_rw = float("nan")

    return {
        "d_S_est": d_S_est,
        "d_S_plateau_sd": d_S_sd,
        "d_S_rw_est": d_S_rw,
        "d_S_peak": float(np.max(d_S_curve)),
        "spectral_gap": float(eigvals[1]) if len(eigvals) > 1 else 0.0,
    }


def sampled_volume_and_homogeneity(G: nx.Graph, n_roots: int = 120, seed: int = 0) -> dict[str, float]:
    """Sampled (or exact when N <= n_roots) geodesic volume growth, diameter estimate, and spatial homogeneity."""
    n = G.number_of_nodes()
    rng = np.random.default_rng(seed)
    roots = list(range(n)) if n <= n_roots else [int(x) for x in rng.choice(n, size=n_roots, replace=False)]

    max_r = 0
    per_root_v3: list[int] = []
    eccentricities: list[int] = []
    shell_counts: dict[int, int] = {}

    for u in roots:
        lengths = nx.single_source_shortest_path_length(G, u)
        ecc = max(lengths.values())
        eccentricities.append(ecc)
        if ecc > max_r:
            max_r = ecc
        v3 = 0
        for d in lengths.values():
            shell_counts[d] = shell_counts.get(d, 0) + 1
            if d <= 3:
                v3 += 1
        per_root_v3.append(v3)

    radii = np.arange(0, max_r + 1, dtype=np.int32)
    mean_vols = np.cumsum(np.array([shell_counts.get(int(r), 0) / len(roots) for r in radii], dtype=np.float64))

    # Avoid discrete r=1 downward bias when enough radii exist (start at r=2 if >= 4 radii below 0.5*N)
    cand_r = [int(r) for r in range(1, max_r + 1) if mean_vols[r] <= 0.50 * n]
    if len(cand_r) >= 5 and cand_r[0] == 1:
        fit_r = cand_r[1:]  # start at r=2 to avoid r=1 lattice discretization bias!
    elif len(cand_r) >= 2:
        fit_r = cand_r
    else:
        fit_r = list(range(1, min(max_r + 1, 4)))

    if len(fit_r) >= 2:
        r_arr = np.array(fit_r, dtype=np.float64)
        v_arr = mean_vols[fit_r]
        d_V, _, r2_pow = _ols_r2(np.log(r_arr), np.log(v_arr))
        _, _, r2_exp = _ols_r2(r_arr, np.log(v_arr))
    else:
        d_V, r2_pow, r2_exp = float("nan"), float("nan"), float("nan")

    degs = np.array([d for _, d in G.degree()], dtype=np.float64)
    cv_deg = float(np.std(degs) / max(np.mean(degs), 1e-12))
    v3_arr = np.array(per_root_v3, dtype=np.float64)
    cv_v3 = float(np.std(v3_arr) / max(np.mean(v3_arr), 1e-12))

    # Vertex-link homogeneity: fraction of sampled vertices whose 1-neighborhood induced graph is a single cycle (2D triangulation check) or connected
    link_conn = 0
    link_cycle = 0
    for u in roots[: min(len(roots), 60)]:
        nbrs = list(G.neighbors(u))
        if len(nbrs) >= 3:
            sub = G.subgraph(nbrs)
            if nx.is_connected(sub):
                link_conn += 1
                if all(d == 2 for _, d in sub.degree()):
                    link_cycle += 1
    n_chk = max(1, min(len(roots), 60))

    return {
        "d_V_est": float(d_V),
        "r2_power": float(r2_pow),
        "r2_exp": float(r2_exp),
        "exp_minus_pow_r2": float(r2_exp - r2_pow),
        "est_diameter": int(max(eccentricities)),
        "mean_eccentricity": float(np.mean(eccentricities)),
        "mean_degree": float(np.mean(degs)),
        "max_degree": int(np.max(degs)),
        "cv_degree": cv_deg,
        "cv_ball_vol_r3": cv_v3,
        "frac_link_connected": float(link_conn / n_chk),
        "frac_link_S1_cycle": float(link_cycle / n_chk),
    }


def evolve_scheduled(rule_name: str, schedule: str, target_n: int = 256, seed: int = 0) -> nx.Graph:
    """Run local rewriting under 3 distinct coordinate-free update schedules: random_async, oldest_first, newest_first."""
    if schedule == "random_async":
        G, _ = evolve_rewriting_graph(rule_name, init_name="K3", target_n=target_n, max_steps=2000, seed=seed)
        return G

    G = make_initial_graph("K3")
    rng = np.random.default_rng(seed)
    step = 0
    edge_order = list(G.edges())

    while G.number_of_nodes() < target_n and step < 2000:
        edges = [e for e in edge_order if G.has_edge(*e)]
        if not edges:
            edges = list(G.edges())
        if not edges:
            break
        e = edges[0] if schedule == "oldest_first" else edges[-1]
        u, v = e
        nxt = max(G.nodes()) + 1

        if rule_name == "R02_edge_diamond":
            G.remove_edge(u, v)
            new_e = [(u, nxt), (nxt, v), (u, nxt + 1), (nxt + 1, v)]
            G.add_edges_from(new_e)
            edge_order.extend(new_e)
        elif rule_name == "R05_wedge_closure":
            # Pick a 2-path containing (u, v)
            nbrs = [z for z in G.neighbors(v) if z != u]
            if not nbrs:
                nbrs = [z for z in G.neighbors(u) if z != v]
                u, v = v, u
            if not nbrs:
                break
            z = nbrs[0] if schedule == "oldest_first" else nbrs[-1]
            G.remove_edge(u, v)
            if G.has_edge(v, z):
                G.remove_edge(v, z)
            new_e = [(u, nxt), (nxt, v), (nxt, z), (u, z)]
            G.add_edges_from(new_e)
            edge_order.extend(new_e)
        elif rule_name == "R06_wedge_mesh":
            nbrs = [z for z in G.neighbors(v) if z != u]
            if not nbrs:
                nbrs = [z for z in G.neighbors(u) if z != v]
                u, v = v, u
            if not nbrs:
                break
            z = nbrs[0] if schedule == "oldest_first" else nbrs[-1]
            G.remove_edge(u, v)
            if G.has_edge(v, z):
                G.remove_edge(v, z)
            new_e = [(u, nxt), (v, nxt), (z, nxt), (nxt, nxt + 1), (u, nxt + 1), (z, nxt + 1)]
            G.add_edges_from(new_e)
            edge_order.extend(new_e)
        elif rule_name == "R07_tri_barycentric":
            common = sorted(nx.common_neighbors(G, u, v))
            if not common:
                edge_order = [x for x in edge_order if x != e]
                step += 1
                continue
            w = common[0] if schedule == "oldest_first" else common[-1]
            new_e = [(nxt, u), (nxt, v), (nxt, w)]
            G.add_edges_from(new_e)
            edge_order.extend(new_e)
        elif rule_name == "R09_local_triad_attach":
            nbrs_u = sorted([k for k in G.neighbors(u) if k != v])
            new_e = [(nxt, u), (nxt, v)]
            if nbrs_u:
                z = nbrs_u[0] if schedule == "oldest_first" else nbrs_u[-1]
                new_e.append((nxt, z))
            G.add_edges_from(new_e)
            edge_order.extend(new_e)
        else:
            break
        step += 1

    if not nx.is_connected(G):
        G = G.subgraph(max(nx.connected_components(G), key=len)).copy()
    return nx.convert_node_labels_to_integers(G, first_label=0)


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-002b"
    res_dir.mkdir(parents=True, exist_ok=True)

    # =========================================================================
    # PART 1: Large-N Calibration Controls (N = 1000..1728)
    # =========================================================================
    print("=== EXP-002b Part 1: Large-N Calibration Controls (N = 1000..1728) ===", flush=True)
    large_controls: list[tuple[str, nx.Graph, float | None]] = [
        ("ctrl_1d_ring_1024", nx.cycle_graph(1024), 1.0),
        ("ctrl_2d_torus_1024", nx.convert_node_labels_to_integers(nx.grid_2d_graph(32, 32, periodic=True)), 2.0),
        ("ctrl_3d_torus_1000", nx.convert_node_labels_to_integers(nx.grid_graph(dim=(10, 10, 10), periodic=True)), 3.0),
        ("ctrl_3d_torus_1728", nx.convert_node_labels_to_integers(nx.grid_graph(dim=(12, 12, 12), periodic=True)), 3.0),
        ("ctrl_binary_tree_1023", nx.convert_node_labels_to_integers(nx.balanced_tree(2, 9)), None),
    ]
    # Connected ER N=1024, <k> ~ 4.5
    for attempt in range(50):
        G_er = nx.erdos_renyi_graph(1024, 4.5 / 1023.0, seed=100 + attempt)
        if nx.is_connected(G_er):
            large_controls.append(("ctrl_erdos_renyi_1024", nx.convert_node_labels_to_integers(G_er), None))
            break

    ctrl_rows = []
    for cname, G, true_d in large_controls:
        tc = time.perf_counter()
        sp = large_n_spectral_profile(G)
        vh = sampled_volume_and_homogeneity(G, n_roots=120, seed=0)
        bc = box_covering_dimension(G, seed=0) if G.number_of_nodes() <= 512 else {"d_B_est": float("nan"), "r2_box": float("nan")}
        row = {"control": cname, "true_dim": true_d, "n_nodes": G.number_of_nodes(), **sp, **vh, "d_B_est": bc["d_B_est"]}
        ctrl_rows.append(row)
        print(
            f"  {cname:22s} (N={G.number_of_nodes():4d}): d_V={vh['d_V_est']:.3f}  d_S={sp['d_S_est']:.3f}  "
            f"d_S_rw={sp['d_S_rw_est']:.3f}  diam={vh['est_diameter']:3d}  CV_deg={vh['cv_degree']:.3f} ({time.perf_counter()-tc:.2f}s)",
            flush=True,
        )
    df_ctrl = pd.DataFrame(ctrl_rows)
    df_ctrl.to_csv(res_dir / "large_n_controls.csv", index=False)

    # =========================================================================
    # PART 2: Asymptotic Size Scaling across N in [128, 256, 512, 1024] (10 rules x 5 seeds)
    # =========================================================================
    print("=== EXP-002b Part 2: Asymptotic Scaling N in [128, 256, 512, 1024] (10 rules x 5 seeds) ===", flush=True)
    scale_rows = []
    for rule in RULE_NAMES:
        tr = time.perf_counter()
        for target_n in [128, 256, 512, 1024]:
            n_seeds = 5 if target_n <= 512 else 3
            for seed in range(n_seeds):
                G, meta = evolve_rewriting_graph(rule, init_name="K3", target_n=target_n, max_steps=2500, seed=700 + seed * 41)
                sp = large_n_spectral_profile(G)
                vh = sampled_volume_and_homogeneity(G, n_roots=120, seed=seed)
                d_B = box_covering_dimension(G, seed=seed)["d_B_est"] if target_n == 256 else float("nan")
                scale_rows.append(
                    {
                        "rule": rule,
                        "target_n": target_n,
                        "n_nodes": G.number_of_nodes(),
                        "seed": seed,
                        "d_B_est_fixed": d_B,
                        **sp,
                        **vh,
                    }
                )
        print(f"  Scaled {rule} up to N=1024 in {time.perf_counter() - tr:.2f}s", flush=True)
    df_scale = pd.DataFrame(scale_rows)
    df_scale.to_csv(res_dir / "asymptotic_scaling.csv", index=False)

    # Compute diameter-scaling law diam(N) ~ N^(1/d_diam) vs a*ln(N) + b for each rule
    diam_law_rows = []
    for rule in RULE_NAMES:
        sub = df_scale[df_scale["rule"] == rule].groupby("target_n", as_index=False).mean(numeric_only=True)
        ns = sub["n_nodes"].to_numpy()
        diams = sub["est_diameter"].to_numpy()
        slope_pow, _, r2_pow = _ols_r2(np.log(ns), np.log(np.maximum(diams, 1.0)))
        slope_log, _, r2_log = _ols_r2(np.log(ns), diams)
        d_diam = float(1.0 / slope_pow) if (not np.isnan(slope_pow) and slope_pow > 1e-4) else float("inf")
        sub1024 = df_scale[(df_scale["rule"] == rule) & (df_scale["target_n"] == 1024)]
        sub256 = df_scale[(df_scale["rule"] == rule) & (df_scale["target_n"] == 256)]
        diam_law_rows.append(
            {
                "rule": rule,
                "d_V_1024": float(sub1024["d_V_est"].mean()),
                "d_S_1024": float(sub1024["d_S_est"].mean()),
                "d_S_rw_1024": float(sub1024["d_S_rw_est"].mean()),
                "d_B_256_fixed": float(sub256["d_B_est_fixed"].mean()),
                "d_diam_from_scaling": d_diam,
                "diam_128": float(sub[sub["target_n"] == 128]["est_diameter"].iloc[0]),
                "diam_1024": float(sub[sub["target_n"] == 1024]["est_diameter"].iloc[0]),
                "diam_r2_power": r2_pow,
                "diam_r2_log_smallworld": r2_log,
                "cv_degree_1024": float(sub1024["cv_degree"].mean()),
                "cv_ball_vol_r3_1024": float(sub1024["cv_ball_vol_r3"].mean()),
                "frac_link_S1_1024": float(sub1024["frac_link_S1_cycle"].mean()),
                "passes_strict_manifold_H010": bool(
                    1.5 <= d_diam <= 4.0
                    and abs(float(sub1024["d_V_est"].mean()) - float(sub1024["d_S_est"].mean())) < 0.25
                    and float(sub1024["cv_degree"].mean()) < 0.35
                    and float(sub1024["cv_ball_vol_r3"].mean()) < 0.25
                ),
            }
        )
    df_diam = pd.DataFrame(diam_law_rows)
    df_diam.to_csv(res_dir / "manifold_discrimination.csv", index=False)

    # =========================================================================
    # PART 3: Update-Order Invariance (Causal Invariance Check, N=256)
    # =========================================================================
    print("=== EXP-002b Part 3: Update-Order Invariance (random_async vs oldest_first vs newest_first) ===", flush=True)
    sched_rows = []
    for rule in ["R02_edge_diamond", "R05_wedge_closure", "R06_wedge_mesh", "R07_tri_barycentric", "R09_local_triad_attach"]:
        for sched in ["random_async", "oldest_first", "newest_first"]:
            n_seeds = 5 if sched == "random_async" else 1
            for seed in range(n_seeds):
                G = evolve_scheduled(rule, schedule=sched, target_n=256, seed=seed)
                sp = large_n_spectral_profile(G)
                vh = sampled_volume_and_homogeneity(G, n_roots=120, seed=seed)
                sched_rows.append(
                    {
                        "rule": rule,
                        "schedule": sched,
                        "seed": seed,
                        "n_nodes": G.number_of_nodes(),
                        "d_V_est": vh["d_V_est"],
                        "d_S_est": sp["d_S_est"],
                        "d_S_rw_est": sp["d_S_rw_est"],
                        "est_diameter": vh["est_diameter"],
                        "cv_degree": vh["cv_degree"],
                    }
                )
    df_sched = pd.DataFrame(sched_rows)
    df_sched.to_csv(res_dir / "update_order_invariance.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(
        res_dir / "summary.json",
        {
            "experiment": "EXP-002b",
            "elapsed_seconds": elapsed,
            "large_n_controls": ctrl_rows,
            "manifold_discrimination": diam_law_rows,
            "update_order_summary": df_sched.groupby(["rule", "schedule"])[["d_V_est", "d_S_est", "est_diameter", "cv_degree"]].mean().reset_index().to_dict(orient="records"),
        },
    )
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-002b", "elapsed_seconds": elapsed}))
    print(f"\nEXP-002b COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
