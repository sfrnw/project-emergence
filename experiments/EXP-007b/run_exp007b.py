"""Run EXP-007b: White-Noise-Immune Coherent Object & Glider Tracker + 1-Bit Perturbation Survival."""

from __future__ import annotations

import importlib.util
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json

_spec7 = importlib.util.spec_from_file_location("run_exp007", ROOT / "experiments" / "EXP-007" / "run_exp007.py")
assert _spec7 is not None and _spec7.loader is not None
_mod7 = importlib.util.module_from_spec(_spec7)
_spec7.loader.exec_module(_mod7)
evolve_ca_rule = _mod7.evolve_ca_rule


@njit
def _periodic_8conn_components(fg: np.ndarray) -> np.ndarray:
    """Exact periodic-torus 8-connected component labeling via union-find."""
    H, W = fg.shape
    N = H * W
    parent = np.arange(N, dtype=np.int32)

    def _find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def _union(a: int, b: int) -> None:
        ra = _find(a)
        rb = _find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    for r in range(H):
        for c in range(W):
            if fg[r, c] == 0:
                continue
            u = r * W + c
            # 4 forward periodic neighbors cover all 8-adjacency symmetrically
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                nr = (r + dr) % H
                nc = (c + dc) % W
                if fg[nr, nc] == 1:
                    _union(u, nr * W + nc)

    labels = np.zeros((H, W), dtype=np.int32)
    root_map = np.full(N, -1, dtype=np.int32)
    nxt_lbl = 1
    for r in range(H):
        for c in range(W):
            if fg[r, c] == 1:
                rt = _find(r * W + c)
                if root_map[rt] == -1:
                    root_map[rt] = nxt_lbl
                    nxt_lbl += 1
                labels[r, c] = root_map[rt]
    return labels


def extract_torus_objects(frame: np.ndarray, min_size: int = 3, max_size: int = 20) -> list[dict[str, Any]]:
    H, W = frame.shape
    fg = (frame if frame.mean() <= 0.5 else (1 - frame)).astype(np.uint8)
    lbl = _periodic_8conn_components(fg)
    max_id = int(lbl.max())
    objs: list[dict[str, Any]] = []
    if max_id == 0:
        return objs
    counts = np.bincount(lbl.ravel())
    valid_ids = np.where((counts >= min_size) & (counts <= max_size))[0]
    for oid in valid_ids:
        if oid == 0:
            continue
        ys, xs = np.where(lbl == oid)
        ay = 2.0 * np.pi * ys / H
        ax = 2.0 * np.pi * xs / W
        cy = (math.atan2(float(np.mean(np.sin(ay))), float(np.mean(np.cos(ay)))) % (2.0 * np.pi)) * H / (2.0 * np.pi)
        cx = (math.atan2(float(np.mean(np.sin(ax))), float(np.mean(np.cos(ax)))) % (2.0 * np.pi)) * W / (2.0 * np.pi)
        objs.append({"y": cy, "x": cx, "size": int(len(ys)), "cells": list(zip(ys.tolist(), xs.tolist()))})
    return objs


def track_coherent_objects(traj: np.ndarray, stride: int = 2, start_step: int = 40) -> dict[str, Any]:
    """White-noise-immune coherent object & glider tracker (strict size rigidity + ballistic straightness)."""
    T, H, W = traj.shape
    frames = traj[start_step::stride]
    active: list[dict[str, Any]] = []
    finished: list[dict[str, Any]] = []

    for f_idx, frame in enumerate(frames):
        objs = extract_torus_objects(frame, min_size=3, max_size=20)
        used = set()
        next_active = []
        for tr in active:
            best_j = -1
            best_d = 2.5
            for j, obj in enumerate(objs):
                if j in used:
                    continue
                if abs(obj["size"] - tr["sizes"][-1]) > 1:
                    continue
                dy = obj["y"] - tr["y"]
                if dy > H / 2:
                    dy -= H
                elif dy < -H / 2:
                    dy += H
                dx = obj["x"] - tr["x"]
                if dx > W / 2:
                    dx -= W
                elif dx < -W / 2:
                    dx += W
                d = math.hypot(dy, dx)
                if d <= best_d:
                    best_d = d
                    best_j = j
            if best_j >= 0:
                obj = objs[best_j]
                used.add(best_j)
                dy = obj["y"] - tr["y"]
                if dy > H / 2:
                    dy -= H
                elif dy < -H / 2:
                    dy += H
                dx = obj["x"] - tr["x"]
                if dx > W / 2:
                    dx -= W
                elif dx < -W / 2:
                    dx += W
                tr["y"], tr["x"] = obj["y"], obj["x"]
                tr["cum_dy"] += dy
                tr["cum_dx"] += dx
                tr["path_len"] += math.hypot(dy, dx)
                tr["life_frames"] += 1
                tr["sizes"].append(obj["size"])
                tr["last_frame"] = start_step + f_idx * stride
                tr["last_cells"] = obj["cells"]
                if tr["life_frames"] == 12:
                    tr["sample_frame"] = tr["last_frame"]
                    tr["sample_cells"] = obj["cells"]
                    tr["sample_y"] = obj["y"]
                    tr["sample_x"] = obj["x"]
                next_active.append(tr)
            else:
                finished.append(tr)

        for j, obj in enumerate(objs):
            if j not in used:
                next_active.append(
                    {
                        "y": obj["y"],
                        "x": obj["x"],
                        "cum_dy": 0.0,
                        "cum_dx": 0.0,
                        "path_len": 0.0,
                        "life_frames": 1,
                        "sizes": [obj["size"]],
                        "start_frame": start_step + f_idx * stride,
                        "last_frame": start_step + f_idx * stride,
                        "last_cells": obj["cells"],
                        "sample_frame": -1,
                        "sample_cells": [],
                        "sample_y": obj["y"],
                        "sample_x": obj["x"],
                    }
                )
        active = next_active

    all_tracks = finished + active
    coherent_persistent = []
    coherent_static = []
    coherent_mobile_gliders = []

    for tr in all_tracks:
        life_steps = tr["life_frames"] * stride
        sz_std = float(np.std(tr["sizes"]))
        if life_steps >= 24 and sz_std <= 0.50:
            net_disp = math.hypot(tr["cum_dy"], tr["cum_dx"])
            straightness = net_disp / max(tr["path_len"], 1e-9) if tr["path_len"] > 1e-6 else 0.0
            tr["life_steps"] = life_steps
            tr["net_disp"] = net_disp
            tr["straightness"] = straightness
            tr["size_std"] = sz_std
            coherent_persistent.append(tr)
            if net_disp >= 8.0 and straightness >= 0.80:
                coherent_mobile_gliders.append(tr)
            elif net_disp < 1.5:
                coherent_static.append(tr)

    return {
        "n_coherent_persistent": float(len(coherent_persistent)),
        "n_coherent_static": float(len(coherent_static)),
        "n_coherent_mobile_gliders": float(len(coherent_mobile_gliders)),
        "max_coherent_lifetime": float(max([t["life_steps"] for t in coherent_persistent], default=0.0)),
        "max_glider_disp": float(max([t["net_disp"] for t in coherent_mobile_gliders], default=0.0)),
        "mean_glider_straightness": float(np.mean([t["straightness"] for t in coherent_mobile_gliders])) if coherent_mobile_gliders else 0.0,
        "tracks_for_pert": coherent_persistent[:3],
    }


def perturbation_survival_rate(
    traj: np.ndarray,
    rule: str,
    tracks: list[dict[str, Any]],
    rule_seed: int,
) -> float:
    """Flip 1 bit inside each detected coherent object at life=24 steps and check survival 20 steps later."""
    if not tracks or rule == "iid_white_noise_null":
        return float("nan")
    T, H, W = traj.shape
    survived = 0
    tested = 0
    for tr in tracks:
        t0 = tr["sample_frame"] if tr["sample_frame"] >= 0 else tr["last_frame"]
        cells = tr["sample_cells"] if tr["sample_cells"] else tr["last_cells"]
        ref_y = tr["sample_y"] if tr["sample_frame"] >= 0 else tr["y"]
        ref_x = tr["sample_x"] if tr["sample_frame"] >= 0 else tr["x"]
        if t0 + 20 >= T or not cells:
            continue
        g_pert = traj[t0].copy()
        r, c = cells[0]
        g_pert[r, c] = 1 - g_pert[r, c]
        # Evolve perturbed state 20 steps (preserve parity for Margolus and exact B/S rule for random_bs_null!)
        if rule in ("margolus_critters", "margolus_gas"):
            from simulations.cellular_automata.reversible_ca import step_forward
            curr = g_pert
            for k in range(20):
                curr = step_forward(curr, rule, t0 + k)
            g_after = curr
        else:
            # Replay exact rule rng state for random_bs_null after skipping initial LxL draw
            rng_rule = np.random.default_rng(rule_seed)
            _ = rng_rule.random((H, W))
            sub_traj = evolve_ca_rule(g_pert, rule, n_steps=20, rng=rng_rule)
            g_after = sub_traj[-1]
        objs_after = extract_torus_objects(g_after, min_size=3, max_size=20)
        ok = any(
            math.hypot(min(abs(o["y"] - ref_y), H - abs(o["y"] - ref_y)), min(abs(o["x"] - ref_x), W - abs(o["x"] - ref_x))) <= 8.0
            for o in objs_after
        )
        survived += int(ok)
        tested += 1
    return float(survived / tested) if tested > 0 else float("nan")


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-007b"
    res_dir.mkdir(parents=True, exist_ok=True)

    rules = ["conway_life", "highlife", "margolus_critters", "margolus_gas", "random_bs_null", "iid_white_noise_null"]
    densities = [0.12, 0.25]
    L, T = 48, 220
    rows = []

    print("=== EXP-007b: White-Noise-Immune Coherent Object & Glider Tracker (6 rules x 2 densities x 20 seeds) ===", flush=True)
    for rule in rules:
        tr = time.perf_counter()
        for dens in densities:
            for seed in range(20):
                rule_seed = seed * 313 + int(dens * 100)
                rng = np.random.default_rng(rule_seed)
                if rule == "iid_white_noise_null":
                    traj = (rng.random((T + 1, L, L)) < dens).astype(np.uint8)
                else:
                    g0 = (rng.random((L, L)) < dens).astype(np.uint8)
                    traj = evolve_ca_rule(g0, rule, n_steps=T, rng=rng)
                res = track_coherent_objects(traj, stride=2, start_step=40)
                pert_surv = perturbation_survival_rate(traj, rule, res.pop("tracks_for_pert"), rule_seed)
                rows.append({"rule": rule, "init_density": dens, "seed": seed, "perturbation_survival_20steps": pert_surv, **res})
        print(f"  Completed {rule} in {time.perf_counter() - tr:.2f}s", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "coherent_object_trials.csv", index=False)
    agg = df.groupby(["rule", "init_density"]).mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-007b", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-007b", "elapsed_seconds": elapsed}))
    print(f"\nEXP-007b COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
