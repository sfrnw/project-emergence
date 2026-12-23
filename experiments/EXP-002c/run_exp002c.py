"""Run EXP-002c: Confluent (Causal-Invariant) Rewriting, Fixed ER-1024 Control & GPU-Accelerated N=4096 Spectral Scaling."""

from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd
from scipy import sparse

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.graph_rewriting.dimension import _ols_r2

import os
os.environ.setdefault("CUPY_ACCELERATORS", "")

# Optional GPU acceleration via CuPy (transparent fallback to SciPy CPU sparse matvec)
try:
    import cupy as cp
    import cupyx.scipy.sparse as cpsp
    _p_test = cpsp.csr_matrix(sparse.eye(8, format="csr", dtype=np.float32))
    _v_test = cp.ones((8, 4), dtype=cp.float32)
    _ = float(cp.sum((_p_test @ _v_test) ** 2).item())
    HAS_GPU = True
    GPU_NAME = cp.cuda.runtime.getDeviceProperties(0)["name"].decode()
except Exception:
    cp = None
    cpsp = None
    HAS_GPU = False
    GPU_NAME = "CPU-fallback (Windows MAX_PATH on CuPy CCCL headers)"


def hutchinson_lazy_rw_spectral_dim(
    G: nx.Graph,
    n_probes: int = 96,
    max_step: int = 400,
    seed: int = 0,
    use_gpu: bool = True,
) -> dict[str, float]:
    """Fast scalable lazy-RW spectral dimension via Hutchinson Rademacher trace on sparse P_lazy (GPU or CPU).

    P_lazy = 0.5 * (I + D^{-1/2} A D^{-1/2}) (symmetric, identical trace to 0.5*(I + D^{-1}A)!).
    Uses exact quadratic-form identity: Tr(P_sym^{2k}) = || P_sym^k Z ||_F^2 / M  (half the matmuls + lower variance!).
    """
    n = G.number_of_nodes()
    A = nx.to_scipy_sparse_array(G, nodelist=range(n), format="csr", dtype=np.float32)
    deg = np.asarray(A.sum(axis=1)).ravel()
    inv_sqrt = np.where(deg > 0, 1.0 / np.sqrt(np.maximum(deg, 1e-12)), 0.0).astype(np.float32)
    D_inv = sparse.diags(inv_sqrt, format="csr")
    P_sym = 0.5 * (sparse.eye(n, format="csr", dtype=np.float32) + D_inv @ A @ D_inv)

    rng = np.random.default_rng(seed)
    Z_cpu = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), size=(n, n_probes))

    sample_k = sorted(set(np.unique(np.round(np.geomspace(2, max_step // 2, 40)).astype(int)).tolist()))
    k_set = set(sample_k)
    steps_out: list[int] = []
    P_rw_out: list[float] = []

    if use_gpu and HAS_GPU and n >= 512:
        P_gpu = cpsp.csr_matrix(P_sym)
        V = cp.asarray(Z_cpu)
        for k in range(1, max(sample_k) + 1):
            V = P_gpu @ V
            if k in k_set:
                # Tr(P^{2k}) / n = mean(||V||_F^2) / (n * n_probes)
                tr_2k = float(cp.sum(V * V).item()) / (n * n_probes)
                steps_out.append(2 * k)
                P_rw_out.append(tr_2k)
    else:
        V = Z_cpu.copy()
        for k in range(1, max(sample_k) + 1):
            V = P_sym @ V
            if k in k_set:
                tr_2k = float(np.sum(V * V)) / (n * n_probes)
                steps_out.append(2 * k)
                P_rw_out.append(tr_2k)

    steps_arr = np.array(steps_out, dtype=np.float64)
    P_arr = np.array(P_rw_out, dtype=np.float64)
    p_ex = np.maximum(0.0, P_arr - 1.0 / n)

    s_lo = 16 if n >= 1000 else 10
    mask = (steps_arr >= s_lo) & (p_ex >= 2.0 / n) & (p_ex <= 0.30)
    if np.sum(mask) < 4:
        mask = (steps_arr >= 8) & (p_ex >= 1.5 / n) & (p_ex <= 0.45)
    if np.sum(mask) < 3:
        mask = (steps_arr >= 4) & (p_ex >= 1.0 / n)

    if np.sum(mask) >= 3:
        slope, _, r2 = _ols_r2(np.log(steps_arr[mask]), np.log(P_arr[mask]))
        d_s_rw = float(-2.0 * slope)
    else:
        d_s_rw, r2 = float("nan"), float("nan")

    return {"d_S_rw_hutch": d_s_rw, "r2_spectral": r2, "used_gpu": bool(use_gpu and HAS_GPU and n >= 512)}


def sampled_metrics_large(G: nx.Graph, n_roots: int = 64, seed: int = 0) -> dict[str, float]:
    n = G.number_of_nodes()
    rng = np.random.default_rng(seed)
    roots = list(range(n)) if n <= n_roots else [int(x) for x in rng.choice(n, size=n_roots, replace=False)]
    max_r = 0
    eccs = []
    shell: dict[int, int] = {}
    for u in roots:
        lengths = nx.single_source_shortest_path_length(G, u)
        ecc = max(lengths.values())
        eccs.append(ecc)
        if ecc > max_r:
            max_r = ecc
        for d in lengths.values():
            shell[d] = shell.get(d, 0) + 1
    mean_vols = np.cumsum([shell.get(r, 0) / len(roots) for r in range(max_r + 1)])
    cand = [r for r in range(2, max_r + 1) if mean_vols[r] <= 0.45 * n]
    if len(cand) < 3:
        cand = list(range(1, min(max_r + 1, 5)))
    d_V, _, r2_v = _ols_r2(np.log(np.array(cand, dtype=np.float64)), np.log(mean_vols[cand]))
    degs = np.array([d for _, d in G.degree()], dtype=np.float64)
    # Vertex link S^1 fraction (1-neighborhood is a single cycle)
    s1_cnt = 0
    chk = min(len(roots), 50)
    for u in roots[:chk]:
        nbrs = list(G.neighbors(u))
        if len(nbrs) >= 3:
            sub = G.subgraph(nbrs)
            if nx.is_connected(sub) and all(d == 2 for _, d in sub.degree()):
                s1_cnt += 1
    return {
        "n_nodes": float(n),
        "n_edges": float(G.number_of_edges()),
        "d_V_est": float(d_V),
        "r2_vol": float(r2_v),
        "est_diameter": float(max(eccs)),
        "mean_degree": float(np.mean(degs)),
        "cv_degree": float(np.std(degs) / max(np.mean(degs), 1e-12)),
        "frac_link_S1": float(s1_cnt / max(chk, 1)),
    }


def evolve_confluent_rule(rule: str, generations: int, schedule: str = "random_async", seed: int = 0) -> nx.Graph:
    """Explicitly confluent (causal-invariant) local rewriting rules tested across schedules!

    In confluent generation-based refinement, every cell/edge of generation g is refined into generation g+1
    in ANY order (`random_async`, `oldest_first`, `newest_first`) and yields an ISOMORPHIC graph at each generation!
    """
    rng = np.random.default_rng(seed)

    if rule == "C01_confluent_edge_bisect":
        G = nx.cycle_graph(4)
        for _ in range(generations):
            edges = list(G.edges())
            if schedule == "random_async":
                rng.shuffle(edges)
            elif schedule == "newest_first":
                edges.reverse()
            nxt = max(G.nodes()) + 1
            for u, v in edges:
                G.remove_edge(u, v)
                G.add_edges_from([(u, nxt), (nxt, v)])
                nxt += 1
        return nx.convert_node_labels_to_integers(G)

    if rule == "C02_confluent_quad_refine":
        # Start from cube (6 square faces = S^2 quad mesh, zero background coordinates!)
        faces: list[tuple[int, int, int, int]] = [
            (0, 1, 2, 3),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (2, 3, 7, 6),
            (1, 2, 6, 5),
            (3, 0, 4, 7),
        ]
        nxt = 8
        for _ in range(generations):
            order = list(range(len(faces)))
            if schedule == "random_async":
                rng.shuffle(order)
            elif schedule == "newest_first":
                order.reverse()
            edge_mid: dict[tuple[int, int], int] = {}
            new_faces: list[tuple[int, int, int, int]] = []
            for idx in order:
                a, b, c, d = faces[idx]
                mids = []
                for x, y in [(a, b), (b, c), (c, d), (d, a)]:
                    ek = (min(x, y), max(x, y))
                    if ek not in edge_mid:
                        edge_mid[ek] = nxt
                        nxt += 1
                    mids.append(edge_mid[ek])
                mab, mbc, mcd, mda = mids
                center = nxt
                nxt += 1
                new_faces.extend(
                    [
                        (a, mab, center, mda),
                        (mab, b, mbc, center),
                        (center, mbc, c, mcd),
                        (mda, center, mcd, d),
                    ]
                )
            faces = new_faces
        G = nx.Graph()
        for a, b, c, d in faces:
            G.add_edges_from([(a, b), (b, c), (c, d), (d, a)])
        return nx.convert_node_labels_to_integers(G)

    if rule == "C03_confluent_tri_loop":
        # Start from octahedron (8 triangular faces = S^2 simplicial mesh, zero coordinates!)
        faces3: list[tuple[int, int, int]] = [
            (0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1),
            (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4),
        ]
        nxt = 6
        for _ in range(generations):
            order = list(range(len(faces3)))
            if schedule == "random_async":
                rng.shuffle(order)
            elif schedule == "newest_first":
                order.reverse()
            edge_mid: dict[tuple[int, int], int] = {}
            new_faces3: list[tuple[int, int, int]] = []
            for idx in order:
                a, b, c = faces3[idx]
                mids = []
                for x, y in [(a, b), (b, c), (c, a)]:
                    ek = (min(x, y), max(x, y))
                    if ek not in edge_mid:
                        edge_mid[ek] = nxt
                        nxt += 1
                    mids.append(edge_mid[ek])
                mab, mbc, mca = mids
                new_faces3.extend([(a, mab, mca), (mab, b, mbc), (mca, mbc, c), (mab, mbc, mca)])
            faces3 = new_faces3
        G = nx.Graph()
        for a, b, c in faces3:
            G.add_edges_from([(a, b), (b, c), (c, a)])
        return nx.convert_node_labels_to_integers(G)

    if rule == "C04_confluent_diamond_sync":
        # Confluent Berker-Ostlund hierarchical diamond fractal (tests confluence != manifold!)
        G = nx.cycle_graph(4)
        for _ in range(generations):
            edges = list(G.edges())
            if schedule == "random_async":
                rng.shuffle(edges)
            elif schedule == "newest_first":
                edges.reverse()
            nxt = max(G.nodes()) + 1
            for u, v in edges:
                G.remove_edge(u, v)
                G.add_edges_from([(u, nxt), (nxt, v), (u, nxt + 1), (nxt + 1, v)])
                nxt += 2
        return nx.convert_node_labels_to_integers(G)

    raise ValueError(f"Unknown confluent rule: {rule}")


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-002c"
    res_dir.mkdir(parents=True, exist_ok=True)
    print(f"=== EXP-002c: GPU={HAS_GPU} ({GPU_NAME}) ===", flush=True)

    # Part 1: Fixed Large-N Controls INCLUDING Connected ER-1024 (<k>=8) and 3D Torus 16^3=4096!
    print("=== EXP-002c Part 1: Fixed ER-1024 & Large-N Controls up to N=4096 ===", flush=True)
    G_er = None
    for att in range(50):
        cand = nx.erdos_renyi_graph(1024, 8.0 / 1023.0, seed=200 + att)
        if nx.is_connected(cand):
            G_er = nx.convert_node_labels_to_integers(cand)
            break
    if G_er is None:
        raise RuntimeError("ctrl_erdos_renyi_1024 MUST NOT silently drop!")

    controls = [
        ("ctrl_1d_ring_2048", nx.cycle_graph(2048), 1.0),
        ("ctrl_2d_torus_4096", nx.convert_node_labels_to_integers(nx.grid_2d_graph(64, 64, periodic=True)), 2.0),
        ("ctrl_3d_torus_4096", nx.convert_node_labels_to_integers(nx.grid_graph(dim=(16, 16, 16), periodic=True)), 3.0),
        ("ctrl_erdos_renyi_1024_k8", G_er, None),
    ]
    ctrl_rows = []
    for name, G, td in controls:
        tc = time.perf_counter()
        sp = hutchinson_lazy_rw_spectral_dim(G, n_probes=96, max_step=400, seed=0, use_gpu=True)
        sm = sampled_metrics_large(G, n_roots=64, seed=0)
        row = {"control": name, "true_dim": td, **sp, **sm}
        ctrl_rows.append(row)
        print(
            f"  {name:26s} (N={int(sm['n_nodes']):4d}, gpu={sp['used_gpu']}): "
            f"d_S_rw={sp['d_S_rw_hutch']:.3f}  d_V={sm['d_V_est']:.3f}  diam={sm['est_diameter']:.0f}  CV_deg={sm['cv_degree']:.3f} ({time.perf_counter()-tc:.2f}s)",
            flush=True,
        )
    pd.DataFrame(ctrl_rows).to_csv(res_dir / "large_n_controls_4096.csv", index=False)

    # Part 2: Confluent Rules Across Schedules (Schedule-Invariance Proof!) + Large-N N~4096 Scaling
    print("=== EXP-002c Part 2: Confluent Rules Schedule Invariance & N~4096 Scaling ===", flush=True)
    conf_specs = [
        ("C01_confluent_edge_bisect", 6, 10),   # 256 -> 4096 nodes
        ("C02_confluent_quad_refine", 3, 5),    # 386 -> 6146 nodes (use gen 4 => 1538, gen 5 => 6146)
        ("C03_confluent_tri_loop", 3, 5),       # 258 -> 4098 nodes!
        ("C04_confluent_diamond_sync", 3, 5),   # 172 -> 2732 nodes!
    ]
    sched_rows = []
    large_rows = []
    for rule, g_small, g_large in conf_specs:
        # Check schedule invariance at g_small across all 3 schedules
        for sched in ["random_async", "oldest_first", "newest_first"]:
            G = evolve_confluent_rule(rule, generations=g_small, schedule=sched, seed=42)
            sp = hutchinson_lazy_rw_spectral_dim(G, n_probes=96, max_step=300, seed=0, use_gpu=True)
            sm = sampled_metrics_large(G, n_roots=64, seed=0)
            sched_rows.append({"rule": rule, "schedule": sched, **sp, **sm})

        # Large-N run (N ~ 2732..6146)
        G_big = evolve_confluent_rule(rule, generations=g_large, schedule="random_async", seed=0)
        sp_b = hutchinson_lazy_rw_spectral_dim(G_big, n_probes=96, max_step=400, seed=0, use_gpu=True)
        sm_b = sampled_metrics_large(G_big, n_roots=64, seed=0)
        large_rows.append({"rule": rule, "generations": g_large, **sp_b, **sm_b})
        print(
            f"  {rule:28s} (N={int(sm_b['n_nodes']):4d}, gpu={sp_b['used_gpu']}): "
            f"d_S_rw={sp_b['d_S_rw_hutch']:.3f}  d_V={sm_b['d_V_est']:.3f}  CV_deg={sm_b['cv_degree']:.3f}  S1_link={sm_b['frac_link_S1']:.3f}",
            flush=True,
        )

    df_sched = pd.DataFrame(sched_rows)
    df_large = pd.DataFrame(large_rows)
    df_sched.to_csv(res_dir / "confluent_schedule_invariance.csv", index=False)
    df_large.to_csv(res_dir / "confluent_large_n.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(
        res_dir / "summary.json",
        {
            "experiment": "EXP-002c",
            "gpu_available": HAS_GPU,
            "gpu_name": GPU_NAME,
            "elapsed_seconds": elapsed,
            "controls": ctrl_rows,
            "confluent_large_n": large_rows,
            "schedule_invariance": sched_rows,
        },
    )
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-002c", "gpu_name": GPU_NAME, "elapsed_seconds": elapsed}))
    print(f"\nEXP-002c COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
