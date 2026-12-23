"""Run EXP-002d: Non-Circular Pure-Graph Confluent Rules vs Multi-Edge Overlapping Rewriting (GPU n_probes=512)."""

from __future__ import annotations

import importlib.util
import os
import sys
import time
from pathlib import Path
from typing import Any

os.environ.setdefault("CUPY_ACCELERATORS", "")

import networkx as nx
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json

_spec2b = importlib.util.spec_from_file_location("run_exp002b", ROOT / "experiments" / "EXP-002b" / "run_exp002b.py")
assert _spec2b is not None and _spec2b.loader is not None
_mod2b = importlib.util.module_from_spec(_spec2b)
_spec2b.loader.exec_module(_mod2b)
evolve_scheduled = _mod2b.evolve_scheduled

_spec2c = importlib.util.spec_from_file_location("run_exp002c", ROOT / "experiments" / "EXP-002c" / "run_exp002c.py")
assert _spec2c is not None and _spec2c.loader is not None
_mod2c = importlib.util.module_from_spec(_spec2c)
_spec2c.loader.exec_module(_mod2c)

hutchinson_lazy_rw_spectral_dim = _mod2c.hutchinson_lazy_rw_spectral_dim
sampled_metrics_large = _mod2c.sampled_metrics_large
HAS_GPU = _mod2c.HAS_GPU
GPU_NAME = _mod2c.GPU_NAME


def evolve_pure_graph_confluent(rule: str, generations: int, schedule: str = "random_async", seed: int = 0) -> nx.Graph:
    """Strictly pure 1D-graph confluent edge-substitution rules (ZERO 2D face lists!)."""
    rng = np.random.default_rng(seed)
    G = nx.cycle_graph(4)

    for _ in range(generations):
        edges = list(G.edges())
        if schedule == "random_async":
            rng.shuffle(edges)
        elif schedule == "newest_first":
            edges.reverse()
        nxt = max(G.nodes()) + 1

        if rule == "C01_pure_edge_bisect":
            for u, v in edges:
                G.remove_edge(u, v)
                G.add_edges_from([(u, nxt), (nxt, v)])
                nxt += 1
        elif rule == "C04_pure_diamond":
            for u, v in edges:
                G.remove_edge(u, v)
                G.add_edges_from([(u, nxt), (nxt, v), (u, nxt + 1), (nxt + 1, v)])
                nxt += 2
        elif rule == "C05_pure_edge_triangle":
            # Keep edge (u, v) and attach a new apex w to both u and v (pure 1-edge substitution, d_H = 2!)
            for u, v in edges:
                G.add_edges_from([(u, nxt), (nxt, v)])
                nxt += 1
        else:
            raise ValueError(f"Unknown pure confluent rule: {rule}")

    return nx.convert_node_labels_to_integers(G)


def evolve_wolfram_2edge(target_nodes: int, schedule: str = "random_async", seed: int = 0) -> nx.Graph:
    """Pure 2-edge overlapping Wolfram-style graph rule: {(x,y),(x,z)} -> {(x,y),(x,w),(y,w),(z,w)} (ZERO face lists!)."""
    rng = np.random.default_rng(seed)
    G = nx.cycle_graph(4)
    nxt = 4
    while G.number_of_nodes() < target_nodes:
        nodes = [u for u in G.nodes() if G.degree(u) >= 2]
        if not nodes:
            break
        if schedule == "random_async":
            x = int(nodes[int(rng.integers(0, len(nodes)))])
            nbrs = list(G.neighbors(x))
            idx = rng.choice(len(nbrs), size=2, replace=False)
            y, z = int(nbrs[int(idx[0])]), int(nbrs[int(idx[1])])
        elif schedule == "oldest_first":
            x = min(nodes)
            nbrs = sorted(G.neighbors(x))
            y, z = nbrs[0], nbrs[1]
        elif schedule == "newest_first":
            x = max(nodes)
            nbrs = sorted(G.neighbors(x), reverse=True)
            y, z = nbrs[0], nbrs[1]
        else:
            raise ValueError(f"Unknown schedule: {schedule}")

        # Remove (x, z) and add new vertex w connected to x, y, z (pure 2-edge local rewrite!)
        G.remove_edge(x, z)
        G.add_edges_from([(x, nxt), (y, nxt), (z, nxt)])
        nxt += 1

    return nx.convert_node_labels_to_integers(G)


def measure_graph_bundle(G: nx.Graph, n_probes: int = 512, seed: int = 0) -> dict[str, Any]:
    sp = hutchinson_lazy_rw_spectral_dim(G, n_probes=n_probes, max_step=400, seed=seed, use_gpu=True)
    sm = sampled_metrics_large(G, n_roots=64, seed=seed)
    degs = np.array([d for _, d in G.degree()], dtype=np.int32)
    return {
        **sp,
        **sm,
        "max_degree": int(degs.max()),
        "min_degree": int(degs.min()),
        "avg_clustering": float(nx.average_clustering(G)),
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-002d"
    res_dir.mkdir(parents=True, exist_ok=True)
    print(f"=== EXP-002d: Non-Circular Pure-Graph Rewriting (GPU={HAS_GPU}: {GPU_NAME}, n_probes=512) ===", flush=True)

    # Part 1: Pure 1-Edge Confluent Rules — Exact nx.is_isomorphic Verification + Hub Blowup Scaling
    print("=== Part 1: Pure 1-Edge Confluent Rules (Exact Isomorphism + Scaling) ===", flush=True)
    iso_rows = []
    conf_large_rows = []
    conf_specs = [
        ("C01_pure_edge_bisect", 4, 10),    # iso at N=64, large at N=4096
        ("C04_pure_diamond", 2, 5),         # iso at N=44, large at N=2732
        ("C05_pure_edge_triangle", 3, 6),   # iso at N=56, large at N=2916
    ]
    for rule, g_iso, g_big in conf_specs:
        g_by_sched = {
            sc: evolve_pure_graph_confluent(rule, generations=g_iso, schedule=sc, seed=42)
            for sc in ["random_async", "oldest_first", "newest_first"]
        }
        iso_old = bool(nx.is_isomorphic(g_by_sched["random_async"], g_by_sched["oldest_first"]))
        iso_new = bool(nx.is_isomorphic(g_by_sched["random_async"], g_by_sched["newest_first"]))
        iso_rows.append(
            {
                "rule": rule,
                "g_iso": g_iso,
                "n_nodes_iso": g_by_sched["random_async"].number_of_nodes(),
                "isomorphic_rand_vs_oldest": iso_old,
                "isomorphic_rand_vs_newest": iso_new,
                "all_schedules_isomorphic": bool(iso_old and iso_new),
            }
        )
        print(f"  {rule:24s} (g={g_iso}, N={g_by_sched['random_async'].number_of_nodes():3d}): exact_iso={iso_old and iso_new}", flush=True)

        # Scaling across generations to document CV_deg & max_degree blowup vs constant degree
        for g in range(2, g_big + 1):
            Gg = evolve_pure_graph_confluent(rule, generations=g, schedule="random_async", seed=0)
            m = measure_graph_bundle(Gg, n_probes=512 if Gg.number_of_nodes() >= 512 else 256, seed=0)
            conf_large_rows.append({"rule": rule, "generation": g, **m})
        last = conf_large_rows[-1]
        print(
            f"    -> g={g_big} (N={int(last['n_nodes']):4d}, gpu={last['used_gpu']}): "
            f"d_S={last['d_S_rw_hutch']:.3f} (R2={last['r2_spectral']:.3f}), d_V={last['d_V_est']:.3f}, "
            f"CV_deg={last['cv_degree']:.3f}, max_deg={last['max_degree']}",
            flush=True,
        )

    pd.DataFrame(iso_rows).to_csv(res_dir / "pure_confluent_isomorphism.csv", index=False)
    pd.DataFrame(conf_large_rows).to_csv(res_dir / "pure_confluent_scaling.csv", index=False)

    # Part 2: Pure Multi-Edge Overlapping Graph Rules (R05, R07, W01) across all 3 schedules at N=1024!
    print("=== Part 2: Pure Multi-Edge Overlapping Graph Rules (N=1024 x 3 Schedules) ===", flush=True)
    multi_rows = []
    for rule in ["R05_wedge_closure", "R07_tri_barycentric", "W01_wolfram_2edge"]:
        ds_vals = []
        for sched in ["random_async", "oldest_first", "newest_first"]:
            if rule == "W01_wolfram_2edge":
                G = evolve_wolfram_2edge(target_nodes=1024, schedule=sched, seed=7)
            else:
                G = evolve_scheduled(rule_name=rule, schedule=sched, target_n=1024, seed=7)
            m = measure_graph_bundle(G, n_probes=512, seed=0)
            ds_vals.append(m["d_S_rw_hutch"])
            multi_rows.append({"rule": rule, "schedule": sched, **m})
            print(
                f"  {rule:22s} | {sched:12s} (N={int(m['n_nodes']):4d}, gpu={m['used_gpu']}): "
                f"d_S={m['d_S_rw_hutch']:.3f} (R2={m['r2_spectral']:.3f}) d_V={m['d_V_est']:.3f} "
                f"CV_deg={m['cv_degree']:.3f} max_deg={m['max_degree']} clust={m['avg_clustering']:.3f}",
                flush=True,
            )
        valid_ds = [v for v in ds_vals if np.isfinite(v)]
        swing = float(max(valid_ds) - min(valid_ds)) if len(valid_ds) >= 2 else float("nan")
        print(f"    => {rule} schedule d_S swing = {swing:.3f}", flush=True)

    pd.DataFrame(multi_rows).to_csv(res_dir / "multi_edge_schedule_comparison.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(
        res_dir / "summary.json",
        {
            "experiment": "EXP-002d",
            "gpu_available": HAS_GPU,
            "gpu_name": GPU_NAME,
            "elapsed_seconds": elapsed,
            "isomorphism_checks": iso_rows,
            "pure_confluent_final": [r for r in conf_large_rows if r["generation"] in (10, 5, 6) and r["n_nodes"] >= 2000],
            "multi_edge_comparison": multi_rows,
        },
    )
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-002d", "gpu_name": GPU_NAME, "elapsed_seconds": elapsed}))
    print(f"\nEXP-002d COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
