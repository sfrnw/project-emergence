"""EXP-085: Unselected Fixed-Deadline Multi-Size Scaling (N = 64, 100, 144, 256),
Schedule-Length Convergence (Short 1x vs Long 4x), and Defect-Matched Shortcut-Torus,
3D Diamond Block, 2D Slab, and Shuffled-Twin Rivals (H121a, H121b, H121c).

Author: Aleksandr Safronov, in collaboration with AI.
Pre-registered in experiments/EXP-085/SPECIFICATION.md (originally frozen as EXP-082 at commit 3f2f91d).
Fresh unseen evaluation seed stream: np.random.SeedSequence([82082, 431]).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(ROOT / "experiments" / "EXP-073"),
    str(ROOT / "experiments" / "EXP-072"),
    str(ROOT / "experiments" / "EXP-048"),
    str(ROOT / "reports" / "verification"),
    str(ROOT / "src"),
]

import networkx as nx
import numpy as np
import pandas as pd

import run_exp048 as law
import run_exp072 as spins
import run_exp073 as r73
from emergence import fast_growth as fg
from check_071 import flat

OUT_DIR = ROOT / "results" / "EXP-085"
SEED_STREAM = (82082, 431)

SIZES = (64, 100, 144, 256)
COUNTS = {64: 16, 100: 16, 144: 16, 256: 12}

# Exact pre-registered cooling ramps (Short 20k*N vs Long 80k*N)
RAMP_FRACS: tuple[tuple[float, float], ...] = (
    (0.43, 0.50),
    (0.37, 0.25),
    (0.31, 0.17),
    (0.25, 0.08),
)
BUDGET_PER_NODE = {"short": 20_000, "long": 80_000}

T_GRID = r73.T
BURN = 6_000
SWEEPS = 60_000
BLOCKS = 8
LATTICE_REPEATS = 4

TORUS_SHAPES = {64: (8, 8), 100: (10, 10), 144: (12, 12), 256: (16, 16)}
DIAMOND_3D_SHAPES = {64: (2, 4, 4), 144: (3, 4, 6), 256: (4, 4, 8)}
SLAB_2D_SHAPES = {64: (2, 4, 4), 144: (2, 6, 6), 256: (2, 8, 8)}


def _graph_metrics(A: np.ndarray, kmat: np.ndarray | None = None) -> dict:
    n = int(len(A))
    G = nx.from_numpy_array(A)
    assert nx.is_connected(G), "Disconnected graph encountered"
    if kmat is None:
        _, _, _, kmat, k2, cong = law._compute_full_state(A)
    else:
        u0, v0 = np.nonzero(np.triu(A))
        k2 = float(np.sum(kmat[u0, v0] ** 2))
        A2 = A.astype(np.int64) @ A.astype(np.int64)
        cong = int(np.sum(np.maximum(0, np.triu(A2, 1) * (1 - np.triu(A, 1)) - 2) ** 2))
    u, v = np.nonzero(np.triu(A))
    flat_frac = float((np.abs(kmat[u, v]) <= 1e-9).mean())
    bent_frac = 1.0 - flat_frac
    deg = np.sum(A, axis=1)
    frac_d4 = float((deg == 4).mean())
    is_bip = int(nx.is_bipartite(G))
    is_closed = int(flat_frac == 1.0 and flat(A.astype(int)))

    # Exact all-pairs shortest path distance + ball sizes B1, B2, B3
    d_sum = 0
    b1 = b2 = b3 = 0
    for _, row in nx.all_pairs_shortest_path_length(G):
        for dist in row.values():
            d_sum += dist
            if dist <= 1:
                b1 += 1
            if dist <= 2:
                b2 += 1
            if dist <= 3:
                b3 += 1
    mean_d = float(d_sum) / float(n * (n - 1))
    return {
        "n": n,
        "mean_dist": mean_d,
        "B1": float(b1) / n,
        "B2": float(b2) / n,
        "B3": float(b3) / n,
        "flat_frac": flat_frac,
        "bent_frac": bent_frac,
        "frac_d4": frac_d4,
        "is_bipartite": is_bip,
        "is_closed": is_closed,
        "k2": float(k2),
        "cong": int(cong),
    }


def make_shortcut_torus(n: int, target_bent_frac: float, rng: np.random.Generator) -> np.ndarray:
    """Build a simple connected 4-regular torus with random 2-edge swaps matching target_bent_frac."""
    A = r73.torus(*TORUS_SHAPES[n]).astype(np.int8)
    if target_bent_frac <= 1e-9:
        return A
    G = nx.from_numpy_array(A)
    # Each isolated 2-edge swap on a large torus creates ~10-14 bent edges; do greedy swap steps
    # and stop at the swap count closest to target_bent_frac.
    best_A = A.copy()
    best_err = abs(0.0 - target_bent_frac)
    max_swaps = max(1, int(round(n * 0.6)))
    for _ in range(max_swaps):
        edges = list(G.edges())
        m = len(edges)
        moved = False
        for _attempt in range(200):
            i, j = rng.choice(m, size=2, replace=False)
            u, v = edges[i]
            x, y = edges[j]
            if len({u, v, x, y}) < 4:
                continue
            if rng.random() < 0.5:
                x, y = y, x
            if G.has_edge(u, x) or G.has_edge(v, y):
                continue
            G.remove_edge(u, v)
            G.remove_edge(x, y)
            G.add_edge(u, x)
            G.add_edge(v, y)
            if nx.is_connected(G):
                moved = True
                break
            G.remove_edge(u, x)
            G.remove_edge(v, y)
            G.add_edge(u, v)
            G.add_edge(x, y)
        if not moved:
            break
        A_cur = nx.to_numpy_array(G, dtype=np.int8)
        _, _, _, kmat, _, _ = law._compute_full_state(A_cur)
        uu, vv = np.nonzero(np.triu(A_cur))
        bf = float((np.abs(kmat[uu, vv]) > 1e-9).mean())
        err = abs(bf - target_bent_frac)
        if err < best_err:
            best_err = err
            best_A = A_cur.copy()
        if bf >= target_bent_frac:
            break
    return best_A


def make_shuffled_twin(A: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Connected degree-preserving Maslov-Sneppen shuffled twin (same exact degree sequence)."""
    G = nx.from_numpy_array(A)
    n = G.number_of_nodes()
    edges = list(G.edges())
    m = len(edges)
    # 12 * m double-edge swaps keeping connectivity
    swaps = 0
    target_swaps = 12 * m
    attempts = 0
    while swaps < target_swaps and attempts < 40 * target_swaps:
        attempts += 1
        i = int(rng.integers(0, m))
        j = int(rng.integers(0, m - 1))
        if j >= i:
            j += 1
        u, v = edges[i]
        x, y = edges[j]
        if len({u, v, x, y}) < 4:
            continue
        if rng.random() < 0.5:
            x, y = y, x
        if G.has_edge(u, x) or G.has_edge(v, y):
            continue
        G.remove_edge(u, v)
        G.remove_edge(x, y)
        G.add_edge(u, x)
        G.add_edge(v, y)
        if nx.is_connected(G):
            edges[i] = (u, x)
            edges[j] = (v, y)
            swaps += 1
        else:
            G.remove_edge(u, x)
            G.remove_edge(v, y)
            G.add_edge(u, v)
            G.add_edge(x, y)
    A_out = nx.to_numpy_array(G, dtype=np.int8)
    assert np.array_equal(np.sum(A_out, axis=1), np.sum(A, axis=1))
    assert nx.is_connected(nx.from_numpy_array(A_out))
    return A_out


def grow_one(task: dict) -> dict:
    sched = str(task["sched"])
    n = int(task["n"])
    seed_idx = int(task["seed_idx"])
    ckpt_dir = task.get("_ckpt_dir")
    key = f"{sched}_N{n}_s{seed_idx}"
    if ckpt_dir:
        cpath = Path(ckpt_dir) / f"grow_{key}.json"
        npath = Path(ckpt_dir) / f"grow_{key}.npz"
        if cpath.exists() and npath.exists():
            row = json.loads(cpath.read_text(encoding="utf-8"))
            with np.load(npath) as d:
                return {"key": key, "row": row, "A": d["A"], "S": d["S"]}

    t0 = time.perf_counter()
    # Exact paired initial state shared by Short and Long for identical (n, seed_idx)
    ss_init = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 100, n, seed_idx])
    rng_init = np.random.default_rng(ss_init)
    A = law.make_initial_connected_er(n, rng_init)
    signs = rng_init.permutation(np.repeat([-1, 1], n // 2)).astype(np.int8)
    S = signs[None]

    sched_id = 1 if sched == "short" else 2
    ss_run = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 200 + sched_id, n, seed_idx])
    rng_run = np.random.default_rng(ss_run)
    state = np.uint64(int(rng_run.integers(1, 2**63 - 1)))
    A2, adj, deg, kmat, k2, c = law._compute_full_state(A)

    # Hot start p0 (scaled by N/64)
    for label, t_hot, steps, p, q in law.build_burgers_8w_schedule():
        if label.startswith("p0"):
            k2, c, _, _, state = fg.run(
                S, A, A2, adj, deg, kmat, k2, c,
                -3.0, 10.0, 7.5, 2.0, t_hot, steps * n // 64, p, q, np.uint64(state), sparse=True,
            )

    total_hold = BUDGET_PER_NODE[sched] * n
    for temp, frac in RAMP_FRACS:
        st_steps = int(round(total_hold * frac))
        k2, c, _, _, state = fg.run(
            S, A, A2, adj, deg, kmat, k2, c,
            -3.0, 10.0, 7.5, 2.0, temp, st_steps, 0.005, 0.96, np.uint64(state), sparse=True,
        )

    m = _graph_metrics(A, kmat)
    row = {
        "family": f"grown_{sched}", "sched": sched, "n": n, "seed_idx": seed_idx,
        "hold_steps": total_hold, **m, "runtime_s": float(time.perf_counter() - t0),
    }
    A_out = A.astype(np.int8)
    S_out = S.astype(np.int8)
    if ckpt_dir:
        Path(ckpt_dir).mkdir(parents=True, exist_ok=True)
        np.savez_compressed(Path(ckpt_dir) / f"grow_{key}.npz", A=A_out, S=S_out)
        (Path(ckpt_dir) / f"grow_{key}.json").write_text(json.dumps(row, sort_keys=True), encoding="utf-8")
    return {"key": key, "row": row, "A": A_out, "S": S_out}


def measure_spin_one(task: dict) -> dict:
    key = str(task["key"])
    ckpt_dir = task.get("_ckpt_dir")
    if ckpt_dir:
        mpath = Path(ckpt_dir) / f"spin_{key}.npy"
        if mpath.exists():
            return {"key": key, "moments": np.load(mpath)}
    A = task["A"]
    seeds = task["seeds"]
    net = spins.pack(A)
    moments = np.array(
        [[spins.chain(*net, r, spins.K[r] * t, BURN, SWEEPS, BLOCKS, np.uint64(seeds[r, i]))
          for i, t in enumerate(T_GRID)] for r in range(3)],
        dtype=np.float64,
    )
    if ckpt_dir:
        Path(ckpt_dir).mkdir(parents=True, exist_ok=True)
        np.save(Path(ckpt_dir) / f"spin_{key}.npy", moments)
    return {"key": key, "moments": moments}


def ols_distance_slope(size_means: dict[int, float], sizes: tuple[int, ...] = SIZES) -> float:
    xs = np.log([float(n) for n in sizes])
    ys = np.log([float(size_means[n]) for n in sizes])
    return float(np.polyfit(xs, ys, 1)[0])


def bootstrap_distance_slopes(
    by_size: dict[int, np.ndarray],
    seed: int,
    n_boot: int = 20_000,
    sizes: tuple[int, ...] = SIZES,
) -> dict:
    rng = np.random.default_rng(seed)
    xs = np.log(np.array(sizes, dtype=np.float64))
    xc = xs - np.mean(xs)
    denom = float(np.sum(xc * xc))

    boot_means = {}
    for n in sizes:
        arr = np.asarray(by_size[n], dtype=np.float64)
        idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
        boot_means[n] = np.mean(arr[idx], axis=1)

    ys = np.stack([np.log(boot_means[n]) for n in sizes], axis=1)
    ols_b = np.sum(ys * xc[None, :], axis=1) / denom
    s_64_144_b = (np.log(boot_means[144]) - np.log(boot_means[64])) / math.log(144.0 / 64.0)
    s_144_256_b = (np.log(boot_means[256]) - np.log(boot_means[144])) / math.log(256.0 / 144.0)

    point_means = {n: float(np.mean(by_size[n])) for n in sizes}
    return {
        "ols": {
            "point": ols_distance_slope(point_means, sizes),
            "ci95": [float(np.percentile(ols_b, 2.5)), float(np.percentile(ols_b, 97.5))],
        },
        "s_64_144": {
            "point": float(math.log(point_means[144] / point_means[64]) / math.log(144.0 / 64.0)),
            "ci95": [float(np.percentile(s_64_144_b, 2.5)), float(np.percentile(s_64_144_b, 97.5))],
        },
        "s_144_256": {
            "point": float(math.log(point_means[256] / point_means[144]) / math.log(256.0 / 144.0)),
            "ci95": [float(np.percentile(s_144_256_b, 2.5)), float(np.percentile(s_144_256_b, 97.5))],
        },
    }


def bootstrap_paired_slope_delta(
    long_by_size: dict[int, np.ndarray],
    short_by_size: dict[int, np.ndarray],
    seed: int,
    n_boot: int = 20_000,
    sizes: tuple[int, ...] = SIZES,
) -> dict:
    rng = np.random.default_rng(seed)
    xs = np.log(np.array(sizes, dtype=np.float64))
    xc = xs - np.mean(xs)
    denom = float(np.sum(xc * xc))

    yl_cols, ys_cols = [], []
    for n in sizes:
        la = np.asarray(long_by_size[n], dtype=np.float64)
        sa = np.asarray(short_by_size[n], dtype=np.float64)
        assert len(la) == len(sa)
        idx = rng.integers(0, len(la), size=(n_boot, len(la)))
        yl_cols.append(np.log(np.mean(la[idx], axis=1)))
        ys_cols.append(np.log(np.mean(sa[idx], axis=1)))
    ols_l = np.sum(np.stack(yl_cols, axis=1) * xc[None, :], axis=1) / denom
    ols_s = np.sum(np.stack(ys_cols, axis=1) * xc[None, :], axis=1) / denom
    diff_b = ols_l - ols_s
    pt = (
        ols_distance_slope({n: float(np.mean(long_by_size[n])) for n in sizes}, sizes)
        - ols_distance_slope({n: float(np.mean(short_by_size[n])) for n in sizes}, sizes)
    )
    return {"point": float(pt), "ci95": [float(np.percentile(diff_b, 2.5)), float(np.percentile(diff_b, 97.5))]}


def spin_pair_summary(m0: np.ndarray, m1: np.ndarray, n0: int, n1: int, seed: int, rounds: int = 20_000) -> dict:
    est = r73.pair(m0, m1, n0, n1)
    rng = np.random.default_rng(seed)
    boot = r73.resample(m0, m1, n0, n1, rng, rounds=rounds)
    lo = np.nanpercentile(boot, 2.5, axis=0)
    hi = np.nanpercentile(boot, 97.5, axis=0)
    rules = ("ising", "majority", "three_state")
    out = {}
    for idx, rname in enumerate(rules):
        out[rname] = {
            "t_star": float(est[idx, 0]),
            "y": float(est[idx, 1]),
            "y_ci95": [float(lo[idx, 1]), float(hi[idx, 1])],
            "U_star": float(est[idx, 2]),
            "U_ci95": [float(lo[idx, 2]), float(hi[idx, 2])],
            "nan_frac": float(np.isnan(boot[:, idx, 1]).mean()),
        }
    return out


def evaluate_exp082(
    df: pd.DataFrame,
    spin_moments: dict[str, dict[int, np.ndarray]],
) -> dict:
    # Distance summaries by family
    def by_size(fam: str, col: str = "mean_dist") -> dict[int, np.ndarray]:
        out = {}
        for n in SIZES:
            sub = df[(df["family"] == fam) & (df["n"] == n)].sort_values("seed_idx")
            if len(sub) > 0:
                out[n] = sub[col].to_numpy(dtype=np.float64)
        return out

    dist_stats = {
        "grown_long": bootstrap_distance_slopes(by_size("grown_long"), 820821),
        "grown_short": bootstrap_distance_slopes(by_size("grown_short"), 820822),
        "shortcut_torus": bootstrap_distance_slopes(by_size("shortcut_torus"), 820823),
        "shuffled_twin": bootstrap_distance_slopes(by_size("shuffled_twin"), 820824),
    }
    paired_delta = bootstrap_paired_slope_delta(by_size("grown_long"), by_size("grown_short"), 820825)

    # Exact deterministic slopes for lattice references/rivals
    det_slopes = {}
    for fam, szs in (("flat_torus", SIZES), ("diamond_3d", (64, 144, 256)), ("slab_2d", (64, 144, 256))):
        sm = {n: float(df[(df["family"] == fam) & (df["n"] == n)]["mean_dist"].mean()) for n in szs}
        det_slopes[fam] = {
            "ols": ols_distance_slope(sm, szs),
            "s_64_144": float(math.log(sm[144] / sm[64]) / math.log(144.0 / 64.0)),
            "s_144_256": float(math.log(sm[256] / sm[144]) / math.log(256.0 / 144.0)),
            "means": {str(k): v for k, v in sm.items()},
        }

    # Spin summaries for 64->144 and 144->256 across all families
    spin_summary: dict[str, dict] = {}
    s_seed = 820900
    for fam in ("grown_long", "shortcut_torus", "shuffled_twin", "diamond_3d", "slab_2d", "flat_torus"):
        spin_summary[fam] = {}
        for pair_label, (n0, n1) in (("64_144", (64, 144)), ("144_256", (144, 256))):
            s_seed += 1
            m0 = spin_moments[fam][n0]
            m1 = spin_moments[fam][n1]
            # For deterministic lattices (4 repeats), compute exact point estimate (and small-sample boot)
            if fam in ("diamond_3d", "slab_2d", "flat_torus"):
                est = r73.pair(m0, m1, n0, n1)
                spin_summary[fam][pair_label] = {
                    rname: {"t_star": float(est[i, 0]), "y": float(est[i, 1]), "U_star": float(est[i, 2])}
                    for i, rname in enumerate(("ising", "majority", "three_state"))
                }
            else:
                spin_summary[fam][pair_label] = spin_pair_summary(m0, m1, n0, n1, seed=s_seed)

    # --- H121a ---
    gl = dist_stats["grown_long"]
    st = dist_stats["shortcut_torus"]
    d3_ols = det_slopes["diamond_3d"]["ols"]
    s1_slope = bool(gl["ols"]["point"] >= 0.42 and gl["s_144_256"]["point"] >= 0.40)
    s2_beats = bool(gl["ols"]["ci95"][0] > d3_ols and gl["ols"]["ci95"][0] > st["ols"]["ci95"][1])
    s3_lift = bool(paired_delta["point"] >= 0.02 and paired_delta["ci95"][0] > 0.0)
    h121a_pass = bool(s1_slope and s2_beats and s3_lift)

    # --- H121b ---
    rules = ("ising", "majority", "three_state")
    s1_64_144 = True
    for r in rules:
        g = spin_summary["grown_long"]["64_144"][r]
        d3 = spin_summary["diamond_3d"]["64_144"][r]
        tw = spin_summary["shuffled_twin"]["64_144"][r]
        if math.isnan(g["y"]) or math.isnan(g["U_star"]):
            s1_64_144 = False
            break
        ok_y = abs(g["y"] - 0.875) <= 0.06 and (math.isnan(d3["y"]) or g["y_ci95"][0] > d3["y"]) and (math.isnan(tw["y"]) or g["y_ci95"][0] > tw["y"])
        ok_u = abs(g["U_star"] - 0.611) <= 0.05 and (math.isnan(d3["U_star"]) or g["U_ci95"][0] > d3["U_star"]) and (math.isnan(tw["U_star"]) or g["U_ci95"][0] > tw["U_star"])
        if not (ok_y and ok_u):
            s1_64_144 = False

    s2_144_256 = True
    for r in rules:
        g = spin_summary["grown_long"]["144_256"][r]
        d3 = spin_summary["diamond_3d"]["144_256"][r]
        tw = spin_summary["shuffled_twin"]["144_256"][r]
        if math.isnan(g["y"]):
            s2_144_256 = False
            break
        ok_y = abs(g["y"] - 0.875) <= 0.06 and (math.isnan(d3["y"]) or g["y_ci95"][0] > d3["y"]) and (math.isnan(tw["y"]) or g["y_ci95"][0] > tw["y"])
        if not ok_y:
            s2_144_256 = False
    h121b_pass = bool(s1_64_144 and s2_144_256)

    # --- H121c ---
    flat_256 = float(df[(df["family"] == "grown_long") & (df["n"] == 256)]["flat_frac"].mean())
    s1_flat = bool(flat_256 >= 0.90)
    s2_sep = bool(gl["s_144_256"]["ci95"][0] > st["s_144_256"]["ci95"][1])
    h121c_pass = bool(s1_flat and s2_sep)

    # Size-level table summary
    fam_size = {}
    for fam in ("grown_short", "grown_long", "shortcut_torus", "shuffled_twin", "diamond_3d", "slab_2d", "flat_torus"):
        fam_size[fam] = {}
        for n in SIZES:
            sub = df[(df["family"] == fam) & (df["n"] == n)]
            if len(sub) == 0:
                continue
            fam_size[fam][str(n)] = {
                "count": int(len(sub)),
                "mean_dist": float(sub["mean_dist"].mean()),
                "sd_dist": float(sub["mean_dist"].std(ddof=1)) if len(sub) > 1 else 0.0,
                "flat_frac": float(sub["flat_frac"].mean()),
                "bent_frac": float(sub["bent_frac"].mean()),
                "frac_d4": float(sub["frac_d4"].mean()),
                "bipartite_frac": float(sub["is_bipartite"].mean()),
                "closed_count": int(sub["is_closed"].sum()),
                "B1": float(sub["B1"].mean()),
                "B2": float(sub["B2"].mean()),
                "B3": float(sub["B3"].mean()),
            }

    return {
        "experiment": "EXP-085",
        "original_prereg_id": "EXP-082",
        "original_prereg_commit": "3f2f91d",
        "seed_stream": list(SEED_STREAM),
        "family_size_summary": fam_size,
        "distance_slopes": dist_stats,
        "paired_long_minus_short_slope": paired_delta,
        "lattice_distance_slopes": det_slopes,
        "spin_universality": spin_summary,
        "gates": {
            "H121a": {
                "pass": h121a_pass,
                "s1_ols_and_large_slope": s1_slope,
                "s2_beats_3d_and_shortcut_slope": s2_beats,
                "s3_cooling_lifts_slope": s3_lift,
            },
            "H121b": {
                "pass": h121b_pass,
                "s1_pair_64_144": s1_64_144,
                "s2_pair_144_256": s2_144_256,
            },
            "H121c": {
                "pass": h121c_pass,
                "s1_flatness_at_256": s1_flat,
                "s2_144_256_beats_shortcut": s2_sep,
            },
            "all_primary_pass": bool(h121a_pass and h121b_pass and h121c_pass),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run EXP-085 multi-size unselected SCALE experiment.")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--out-dir", type=str, default=str(OUT_DIR))
    parser.add_argument("--single-grow-json", type=str, default="")
    parser.add_argument("--reanalyze", action="store_true", help="Recompute summary.json from existing runs.csv and spin_moments.npz")
    args = parser.parse_args()

    if args.single_grow_json:
        task = json.loads(args.single_grow_json)
        res = grow_one(task)
        print(json.dumps(res["row"], sort_keys=True))
        return

    if args.reanalyze:
        out_dir = Path(args.out_dir)
        df = pd.read_csv(out_dir / "runs.csv")
        npz = np.load(out_dir / "spin_moments.npz")
        spin_moments = {
            fam: {n: npz[f"{fam}_N{n}"] for n in (64, 144, 256)}
            for fam in ("grown_long", "shortcut_torus", "shuffled_twin", "diamond_3d", "slab_2d", "flat_torus")
        }
        prev = json.loads((out_dir / "summary.json").read_text(encoding="utf-8")) if (out_dir / "summary.json").exists() else {}
        summary = evaluate_exp082(df, spin_moments)
        if "wall_time_s" in prev:
            summary["wall_time_s"] = prev["wall_time_s"]
        (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("Reanalyzed summary.json from unchanged archives.")
        return

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir = out_dir / "_ckpt"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.perf_counter()

    # 1. Grow all 120 unselected networks (Short 60 + Long 60)
    grow_tasks = []
    for sched in ("short", "long"):
        for n in SIZES:
            for s in range(COUNTS[n]):
                grow_tasks.append({"sched": sched, "n": n, "seed_idx": s, "_ckpt_dir": str(ckpt_dir)})

    print(f"[Stage 1/3] Growing {len(grow_tasks)} unselected networks (Short 20k*N + Long 80k*N) across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        grow_results = list(ex.map(grow_one, grow_tasks))

    rows: list[dict] = [r["row"] for r in grow_results]
    graphs_npz: dict[str, np.ndarray] = {}
    long_graphs: dict[int, list[np.ndarray]] = {n: [] for n in SIZES}
    for r in grow_results:
        graphs_npz[f"A_{r['key']}"] = r["A"]
        graphs_npz[f"S_{r['key']}"] = r["S"]
        if r["row"]["sched"] == "long":
            long_graphs[int(r["row"]["n"])].append(r["A"])

    # Compute observed mean bent-link fraction of Long at each size N
    df_grow = pd.DataFrame(rows)
    obs_bent = {
        n: float(df_grow[(df_grow["family"] == "grown_long") & (df_grow["n"] == n)]["bent_frac"].mean())
        for n in SIZES
    }
    print(f"Observed Long bent_frac by size: { {k: round(v, 4) for k, v in obs_bent.items()} }")

    # 2. Build registered rivals (defect-matched shortcut tori, shuffled twins, 3D diamond, 2D slabs, flat tori)
    print("[Stage 2/3] Constructing defect-matched shortcut tori, shuffled twins, and lattice baselines...")
    shortcut_graphs: dict[int, list[np.ndarray]] = {n: [] for n in SIZES}
    twin_graphs: dict[int, list[np.ndarray]] = {n: [] for n in SIZES}
    for n in SIZES:
        for s in range(COUNTS[n]):
            rng_sc = np.random.default_rng(np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 500, n, s]))
            A_sc = make_shortcut_torus(n, obs_bent[n], rng_sc)
            shortcut_graphs[n].append(A_sc)
            graphs_npz[f"A_shortcut_N{n}_s{s}"] = A_sc
            rows.append({"family": "shortcut_torus", "sched": "rival", "n": n, "seed_idx": s, "hold_steps": 0, **_graph_metrics(A_sc), "runtime_s": 0.0})

            rng_tw = np.random.default_rng(np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], 600, n, s]))
            A_tw = make_shuffled_twin(long_graphs[n][s], rng_tw)
            twin_graphs[n].append(A_tw)
            graphs_npz[f"A_twin_N{n}_s{s}"] = A_tw
            rows.append({"family": "shuffled_twin", "sched": "rival", "n": n, "seed_idx": s, "hold_steps": 0, **_graph_metrics(A_tw), "runtime_s": 0.0})

    lattice_graphs: dict[str, dict[int, np.ndarray]] = {"flat_torus": {}, "diamond_3d": {}, "slab_2d": {}}
    for n, sp in TORUS_SHAPES.items():
        A_ft = r73.torus(*sp).astype(np.int8)
        lattice_graphs["flat_torus"][n] = A_ft
        rows.append({"family": "flat_torus", "sched": "ref", "n": n, "seed_idx": 0, "hold_steps": 0, **_graph_metrics(A_ft), "runtime_s": 0.0})
    for n, sp in DIAMOND_3D_SHAPES.items():
        A_d3 = r73.diamond(*sp).astype(np.int8)
        lattice_graphs["diamond_3d"][n] = A_d3
        rows.append({"family": "diamond_3d", "sched": "rival", "n": n, "seed_idx": 0, "hold_steps": 0, **_graph_metrics(A_d3), "runtime_s": 0.0})
    for n, sp in SLAB_2D_SHAPES.items():
        A_sl = r73.diamond(*sp).astype(np.int8)
        lattice_graphs["slab_2d"][n] = A_sl
        rows.append({"family": "slab_2d", "sched": "rival", "n": n, "seed_idx": 0, "hold_steps": 0, **_graph_metrics(A_sl), "runtime_s": 0.0})

    # 3. Run 3-rule spin universality measurements on (64, 144, 256) for all families
    spin_sizes = (64, 144, 256)
    spin_tasks: list[dict] = []
    spin_index: list[tuple[str, int, int, str]] = []
    fam_code = {"grown_long": 701, "shortcut_torus": 702, "shuffled_twin": 703, "diamond_3d": 704, "slab_2d": 705, "flat_torus": 706}

    def add_spin(fam: str, n: int, idx: int, A_mat: np.ndarray):
        k = f"{fam}_N{n}_i{idx}"
        ss = np.random.SeedSequence([SEED_STREAM[0], SEED_STREAM[1], fam_code[fam], n, idx])
        seeds = ss.generate_state(3 * len(T_GRID), dtype=np.uint64).reshape(3, len(T_GRID))
        spin_tasks.append({"key": k, "A": A_mat, "seeds": seeds, "_ckpt_dir": str(ckpt_dir)})
        spin_index.append((fam, n, idx, k))

    for n in spin_sizes:
        for s in range(COUNTS[n]):
            add_spin("grown_long", n, s, long_graphs[n][s])
            add_spin("shortcut_torus", n, s, shortcut_graphs[n][s])
            add_spin("shuffled_twin", n, s, twin_graphs[n][s])
        for fam in ("diamond_3d", "slab_2d", "flat_torus"):
            for rep in range(LATTICE_REPEATS):
                add_spin(fam, n, rep, lattice_graphs[fam][n])

    print(f"[Stage 3/3] Measuring 3-rule spin universality on {len(spin_tasks)} networks across {args.workers} workers...")
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        spin_res = {r["key"]: r["moments"] for r in ex.map(measure_spin_one, spin_tasks)}

    spin_moments: dict[str, dict[int, np.ndarray]] = {f: {} for f in fam_code}
    for fam in fam_code:
        for n in spin_sizes:
            keys = [k for f, nn, _, k in spin_index if f == fam and nn == n]
            spin_moments[fam][n] = np.stack([spin_res[k] for k in keys], axis=0)

    # Save primary archives
    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "runs.csv", index=False)
    np.savez_compressed(out_dir / "graphs.npz", **graphs_npz)
    mom_npz = {f"{fam}_N{n}": spin_moments[fam][n] for fam in fam_code for n in spin_sizes}
    np.savez_compressed(out_dir / "spin_moments.npz", **mom_npz)

    summary = evaluate_exp082(df, spin_moments)
    summary["wall_time_s"] = float(time.perf_counter() - t_start)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"\nEXP-085 completed in {summary['wall_time_s']:.1f}s")
    print(f"Long OLS dist slope = {summary['distance_slopes']['grown_long']['ols']['point']:.4f} "
          f"(95% CI {summary['distance_slopes']['grown_long']['ols']['ci95']}) vs "
          f"Shortcut = {summary['distance_slopes']['shortcut_torus']['ols']['point']:.4f} | "
          f"3D diamond = {summary['lattice_distance_slopes']['diamond_3d']['ols']:.4f}")
    print(f"Gates: H121a={summary['gates']['H121a']['pass']} "
          f"H121b={summary['gates']['H121b']['pass']} "
          f"H121c={summary['gates']['H121c']['pass']} "
          f"ALL={summary['gates']['all_primary_pass']}")


if __name__ == "__main__":
    main()
