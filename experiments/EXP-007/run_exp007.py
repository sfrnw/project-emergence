"""Run EXP-007: Spontaneous Emergence of Persistent Localized Mobile Objects in Discrete CA."""

from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit
from scipy.ndimage import label

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.cellular_automata.reversible_ca import step_forward


@njit
def _totalistic_step(grid: np.ndarray, birth_mask: np.ndarray, surv_mask: np.ndarray) -> np.ndarray:
    H, W = grid.shape
    out = np.empty_like(grid)
    for r in range(H):
        rm = (r - 1) % H
        rp = (r + 1) % H
        for c in range(W):
            cm = (c - 1) % W
            cp = (c + 1) % W
            nb = (
                grid[rm, cm] + grid[rm, c] + grid[rm, cp]
                + grid[r, cm] + grid[r, cp]
                + grid[rp, cm] + grid[rp, c] + grid[rp, cp]
            )
            if grid[r, c] == 1:
                out[r, c] = 1 if surv_mask[nb] == 1 else 0
            else:
                out[r, c] = 1 if birth_mask[nb] == 1 else 0
    return out


def evolve_ca_rule(g0: np.ndarray, rule: str, n_steps: int, rng: np.random.Generator) -> np.ndarray:
    H, W = g0.shape
    traj = np.empty((n_steps + 1, H, W), dtype=np.uint8)
    curr = g0.astype(np.uint8).copy()
    traj[0] = curr

    if rule in ("margolus_critters", "margolus_gas"):
        for t in range(n_steps):
            curr = step_forward(curr, rule, t)
            traj[t + 1] = curr
        return traj

    if rule == "conway_life":
        b = np.array([0, 0, 0, 1, 0, 0, 0, 0, 0], dtype=np.uint8)
        s = np.array([0, 0, 1, 1, 0, 0, 0, 0, 0], dtype=np.uint8)
    elif rule == "highlife":
        b = np.array([0, 0, 0, 1, 0, 0, 1, 0, 0], dtype=np.uint8)
        s = np.array([0, 0, 1, 1, 0, 0, 0, 0, 0], dtype=np.uint8)
    elif rule == "random_bs_null":
        # Random non-trivial outer-totalistic rule (B0=0 to prevent global background flicker)
        b = np.zeros(9, dtype=np.uint8)
        s = np.zeros(9, dtype=np.uint8)
        b[1:] = (rng.random(8) < 0.25).astype(np.uint8)
        s[:] = (rng.random(9) < 0.30).astype(np.uint8)
        if b.sum() == 0:
            b[int(rng.integers(1, 5))] = 1
    else:
        raise ValueError(f"Unknown EXP-007 rule: {rule}")

    for t in range(n_steps):
        curr = _totalistic_step(curr, b, s)
        traj[t + 1] = curr
    return traj


def extract_localized_objects(frame: np.ndarray, min_size: int = 2, max_size: int = 25) -> list[tuple[float, float, int]]:
    """Extract 8-connected localized minority-phase clusters as (cy, cx, size) on periodic torus."""
    H, W = frame.shape
    fg = frame if frame.mean() <= 0.5 else (1 - frame)
    struct = np.ones((3, 3), dtype=np.int32)
    labeled, n_obj = label(fg, structure=struct)
    objs: list[tuple[float, float, int]] = []
    for oid in range(1, n_obj + 1):
        ys, xs = np.where(labeled == oid)
        sz = len(ys)
        if min_size <= sz <= max_size:
            # Circular mean centroid on torus
            ang_y = 2.0 * np.pi * ys / H
            ang_x = 2.0 * np.pi * xs / W
            cy = (math.atan2(float(np.mean(np.sin(ang_y))), float(np.mean(np.cos(ang_y)))) % (2.0 * np.pi)) * H / (2.0 * np.pi)
            cx = (math.atan2(float(np.mean(np.sin(ang_x))), float(np.mean(np.cos(ang_x)))) % (2.0 * np.pi)) * W / (2.0 * np.pi)
            objs.append((cy, cx, sz))
    return objs


def torus_dist(y1: float, x1: float, y2: float, x2: float, H: int, W: int) -> float:
    dy = min(abs(y1 - y2), H - abs(y1 - y2))
    dx = min(abs(x1 - x2), W - abs(x1 - x2))
    return math.hypot(dy, dx)


def track_persistent_objects(traj: np.ndarray, stride: int = 2, max_jump: float = 3.5) -> dict[str, float]:
    """Track localized objects across even-parity frames (stride=2 handles Critters & Conway blinkers cleanly!)."""
    T, H, W = traj.shape
    frames = traj[40::stride]  # allow 40-step transient self-organization before tracking!
    active: list[dict[str, Any]] = []
    finished: list[dict[str, Any]] = []

    for f_idx, frame in enumerate(frames):
        objs = extract_localized_objects(frame)
        used = set()
        next_active = []
        for tr in active:
            best_j = -1
            best_d = max_jump
            for j, (cy, cx, sz) in enumerate(objs):
                if j in used:
                    continue
                d = torus_dist(tr["y"], tr["x"], cy, cx, H, W)
                if d <= best_d:
                    best_d = d
                    best_j = j
            if best_j >= 0:
                cy, cx, sz = objs[best_j]
                used.add(best_j)
                # Accumulate signed periodic displacement to avoid torus wrap cancellation
                dy = cy - tr["y"]
                if dy > H / 2:
                    dy -= H
                elif dy < -H / 2:
                    dy += H
                dx = cx - tr["x"]
                if dx > W / 2:
                    dx -= W
                elif dx < -W / 2:
                    dx += W
                tr["y"], tr["x"] = cy, cx
                tr["cum_dy"] += dy
                tr["cum_dx"] += dx
                tr["life_frames"] += 1
                tr["sizes"].append(sz)
                next_active.append(tr)
            else:
                finished.append(tr)

        for j, (cy, cx, sz) in enumerate(objs):
            if j not in used:
                next_active.append(
                    {"y": cy, "x": cx, "cum_dy": 0.0, "cum_dx": 0.0, "life_frames": 1, "sizes": [sz]}
                )
        active = next_active

    all_tracks = finished + active
    if not all_tracks:
        return {
            "n_tracks_total": 0.0,
            "n_persistent_ge15": 0.0,
            "n_mobile_persistent": 0.0,
            "mean_lifetime_steps": 0.0,
            "max_lifetime_steps": 0.0,
            "mean_displacement_persistent": 0.0,
            "max_displacement_persistent": 0.0,
            "mean_size_std_persistent": 0.0,
            "final_density": float(traj[-1].mean()),
        }

    lifetimes = [tr["life_frames"] * stride for tr in all_tracks]
    pers = [tr for tr in all_tracks if tr["life_frames"] * stride >= 16]
    disps = [math.hypot(tr["cum_dy"], tr["cum_dx"]) for tr in pers]
    mobile = [d for d in disps if d >= 4.0]
    size_stds = [float(np.std(tr["sizes"])) for tr in pers]

    return {
        "n_tracks_total": float(len(all_tracks)),
        "n_persistent_ge15": float(len(pers)),
        "n_mobile_persistent": float(len(mobile)),
        "mean_lifetime_steps": float(np.mean(lifetimes)),
        "max_lifetime_steps": float(np.max(lifetimes)),
        "mean_displacement_persistent": float(np.mean(disps)) if disps else 0.0,
        "max_displacement_persistent": float(np.max(disps)) if disps else 0.0,
        "mean_size_std_persistent": float(np.mean(size_stds)) if size_stds else 0.0,
        "final_density": float(traj[-1].mean()),
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-007"
    res_dir.mkdir(parents=True, exist_ok=True)

    rules = ["margolus_critters", "margolus_gas", "conway_life", "highlife", "random_bs_null"]
    densities = [0.12, 0.25]
    L = 48
    T = 220
    rows = []

    print("=== EXP-007: Spontaneous Persistent Localized & Mobile Objects (5 rules x 2 densities x 20 seeds) ===", flush=True)
    for rule in rules:
        tr = time.perf_counter()
        for dens in densities:
            for seed in range(20):
                rng = np.random.default_rng(seed * 257 + int(dens * 100))
                g0 = (rng.random((L, L)) < dens).astype(np.uint8)
                traj = evolve_ca_rule(g0, rule, n_steps=T, rng=rng)
                metrics = track_persistent_objects(traj, stride=2, max_jump=3.5)
                rows.append({"rule": rule, "init_density": dens, "seed": seed, **metrics})
        print(f"  Completed {rule} in {time.perf_counter() - tr:.2f}s", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "object_tracking_trials.csv", index=False)
    agg = df.groupby(["rule", "init_density"]).mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-007", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-007", "elapsed_seconds": elapsed}))
    print(f"\nEXP-007 COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
