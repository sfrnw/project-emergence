"""Run EXP-007d (H027): Dual-Phase stride=4 Tracker, Liouville Past-Hypothesis Critters Droplets & Velocity-Matched Strict IoU."""

from __future__ import annotations

import importlib.util
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.cellular_automata.reversible_ca import make_initial_state, step_forward

_spec7 = importlib.util.spec_from_file_location("run_exp007", ROOT / "experiments" / "EXP-007" / "run_exp007.py")
assert _spec7 is not None and _spec7.loader is not None
_mod7 = importlib.util.module_from_spec(_spec7)
_spec7.loader.exec_module(_mod7)
evolve_ca_rule = _mod7.evolve_ca_rule

_spec7b = importlib.util.spec_from_file_location("run_exp007b", ROOT / "experiments" / "EXP-007b" / "run_exp007b.py")
assert _spec7b is not None and _spec7b.loader is not None
_mod7b = importlib.util.module_from_spec(_spec7b)
_spec7b.loader.exec_module(_mod7b)
extract_torus_objects = _mod7b.extract_torus_objects


def _track_single_phase(traj: np.ndarray, stride: int = 4, start_step: int = 40, max_jump: float = 3.2) -> dict[str, Any]:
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
            best_d = max_jump
            for j, obj in enumerate(objs):
                if j in used or abs(obj["size"] - tr["sizes"][-1]) > 1:
                    continue
                dy = obj["y"] - tr["y"]
                if dy > H / 2: dy -= H
                elif dy < -H / 2: dy += H
                dx = obj["x"] - tr["x"]
                if dx > W / 2: dx -= W
                elif dx < -W / 2: dx += W
                d = math.hypot(dy, dx)
                if d <= best_d:
                    best_d = d
                    best_j = j
            if best_j >= 0:
                obj = objs[best_j]
                used.add(best_j)
                dy = obj["y"] - tr["y"]
                if dy > H / 2: dy -= H
                elif dy < -H / 2: dy += H
                dx = obj["x"] - tr["x"]
                if dx > W / 2: dx -= W
                elif dx < -W / 2: dx += W
                tr["y"], tr["x"] = obj["y"], obj["x"]
                tr["cum_dy"] += dy
                tr["cum_dx"] += dx
                tr["path_len"] += math.hypot(dy, dx)
                tr["life_frames"] += 1
                tr["sizes"].append(obj["size"])
                tr["last_frame"] = start_step + f_idx * stride
                tr["last_cells"] = obj["cells"]
                if tr["life_frames"] == 7:  # 28 steps
                    tr["sample_frame"] = tr["last_frame"]
                    tr["sample_cells"] = obj["cells"]
                    tr["sample_y"], tr["sample_x"] = obj["y"], obj["x"]
                    dt = max(tr["last_frame"] - tr["start_frame"], 1)
                    tr["vy"] = tr["cum_dy"] / dt
                    tr["vx"] = tr["cum_dx"] / dt
                next_active.append(tr)
            else:
                finished.append(tr)

        for j, obj in enumerate(objs):
            if j not in used:
                next_active.append(
                    {
                        "y": obj["y"], "x": obj["x"], "cum_dy": 0.0, "cum_dx": 0.0, "path_len": 0.0,
                        "life_frames": 1, "sizes": [obj["size"]],
                        "start_frame": start_step + f_idx * stride, "last_frame": start_step + f_idx * stride,
                        "last_cells": obj["cells"], "sample_frame": -1, "sample_cells": [],
                        "sample_y": obj["y"], "sample_x": obj["x"], "vy": 0.0, "vx": 0.0,
                    }
                )
        active = next_active

    all_tracks = finished + active
    pers, gliders = [], []
    for tr in all_tracks:
        life_steps = tr["life_frames"] * stride
        sz_std = float(np.std(tr["sizes"]))
        if life_steps >= 28 and sz_std <= 0.50:
            net_disp = math.hypot(tr["cum_dy"], tr["cum_dx"])
            straightness = net_disp / max(tr["path_len"], 1e-9) if tr["path_len"] > 1e-6 else 0.0
            tr["life_steps"] = life_steps
            tr["net_disp"] = net_disp
            tr["straightness"] = straightness
            pers.append(tr)
            if net_disp >= 8.0 and straightness >= 0.85:
                gliders.append(tr)

    return {
        "n_coherent_persistent": float(len(pers)),
        "n_coherent_mobile_gliders": float(len(gliders)),
        "max_coherent_lifetime": float(max([t["life_steps"] for t in pers], default=0.0)),
        "max_glider_disp": float(max([t["net_disp"] for t in gliders], default=0.0)),
        "cond_glider_straightness": float(np.mean([t["straightness"] for t in gliders])) if gliders else float("nan"),
        "tracks_for_pert": (gliders[:2] + pers[:2])[:3],
    }


def track_dual_phase_stride4(traj: np.ndarray, start_step: int = 40) -> dict[str, Any]:
    """Check both even Margolus phases (t%4==0 and t%4==2) to guarantee detection of period-4 Critters & Conway gliders."""
    r0 = _track_single_phase(traj, stride=4, start_step=start_step)
    r2 = _track_single_phase(traj, stride=4, start_step=start_step + 2)
    return r0 if (r0["n_coherent_mobile_gliders"], r0["n_coherent_persistent"]) >= (r2["n_coherent_mobile_gliders"], r2["n_coherent_persistent"]) else r2


def velocity_matched_iou_survival(traj: np.ndarray, rule: str, tracks: list[dict[str, Any]], init_grid: np.ndarray, rule_seed: int) -> tuple[float, float, float]:
    """Strict cell-set IoU >= 0.50 at extrapolated t0+20 vs random empty-point null."""
    if not tracks or rule == "iid_white_noise_null":
        return float("nan"), float("nan"), float("nan")
    T, H, W = traj.shape
    surv, null_s, tested = 0, 0, 0
    fg_dens_list = []
    rng_null = np.random.default_rng(rule_seed + 9191)

    for tr in tracks:
        t0 = tr["sample_frame"] if tr["sample_frame"] >= 0 else tr["last_frame"]
        cells = tr["sample_cells"] if tr["sample_cells"] else tr["last_cells"]
        if t0 + 20 >= T or not cells:
            continue

        g_pert = traj[t0].copy()
        r0, c0 = cells[0]
        g_pert[r0, c0] = 1 - g_pert[r0, c0]
        if rule in ("margolus_critters", "margolus_gas"):
            curr = g_pert
            for k in range(20):
                curr = step_forward(curr, rule, t0 + k)
            g_after = curr
        else:
            rng_r = np.random.default_rng(rule_seed)
            _ = rng_r.random(init_grid.shape)
            g_after = evolve_ca_rule(g_pert, rule, n_steps=20, rng=rng_r)[-1]

        u_frame = traj[t0 + 20]
        fg_u = (u_frame if u_frame.mean() <= 0.5 else (1 - u_frame)).astype(np.uint8)
        fg_p = (g_after if g_after.mean() <= 0.5 else (1 - g_after)).astype(np.uint8)
        fg_dens_list.append(float(fg_p.mean()))

        # Extrapolate expected position at t0 + 20 using measured track velocity!
        exp_y = (tr["sample_y"] + tr["vy"] * 20.0) % H
        exp_x = (tr["sample_x"] + tr["vx"] * 20.0) % W
        u_objs = extract_torus_objects(u_frame, min_size=3, max_size=20)
        best_u, best_d = None, 4.0
        for o in u_objs:
            d = math.hypot(min(abs(o["y"] - exp_y), H - abs(o["y"] - exp_y)), min(abs(o["x"] - exp_x), W - abs(o["x"] - exp_x)))
            if d < best_d:
                best_d, best_u = d, o
        if best_u is None:
            continue

        ref_set = set(best_u["cells"])
        p_objs = extract_torus_objects(g_after, min_size=3, max_size=20)
        best_iou = 0.0
        for po in p_objs:
            ps = set(po["cells"])
            inter = len(ref_set & ps)
            if inter > 0:
                best_iou = max(best_iou, inter / float(len(ref_set | ps)))
        surv += int(best_iou >= 0.50)

        # Random translation null
        dr = int(rng_null.integers(0, H))
        dc = int(rng_null.integers(0, W))
        shift_set = {((r + dr) % H, (c + dc) % W) for (r, c) in ref_set}
        null_iou = 0.0
        for po in p_objs:
            ps = set(po["cells"])
            inter = len(shift_set & ps)
            if inter > 0:
                null_iou = max(null_iou, inter / float(len(shift_set | ps)))
        null_s += int(null_iou >= 0.50)
        tested += 1

    if tested == 0:
        return float("nan"), float("nan"), float("nan")
    return float(surv / tested), float(null_s / tested), float(np.mean(fg_dens_list))


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-007d"
    res_dir.mkdir(parents=True, exist_ok=True)

    rules = ["margolus_critters", "margolus_gas", "conway_life", "highlife", "random_bs_null", "iid_white_noise_null"]
    regimes = [("vacuum_droplet", 64, 240), ("uniform_soup_d12", 48, 220)]
    n_seeds = 15
    rows: list[dict[str, Any]] = []

    print("=== EXP-007d (H027): Dual-Phase stride=4 Tracker — Vacuum Droplets vs Equilibrium Soups ===", flush=True)
    for rule in rules:
        tr_t = time.perf_counter()
        for regime, L, T in regimes:
            for seed in range(n_seeds):
                rule_seed = seed * 353 + (11 if regime == "vacuum_droplet" else 99)
                rng = np.random.default_rng(rule_seed)
                if rule == "iid_white_noise_null":
                    if regime == "vacuum_droplet":
                        traj = np.zeros((T + 1, L, L), dtype=np.uint8)
                        traj[:, 16:48, 16:48] = (rng.random((T + 1, 32, 32)) < 0.16).astype(np.uint8)
                    else:
                        traj = (rng.random((T + 1, L, L)) < 0.12).astype(np.uint8)
                    g0 = traj[0]
                else:
                    if regime == "vacuum_droplet":
                        g0 = np.zeros((L, L), dtype=np.uint8)
                        r0, c0 = L // 2 - 8, L // 2 - 8
                        g0[r0 : r0 + 16, c0 : c0 + 16] = (rng.random((16, 16)) < 0.50).astype(np.uint8)
                        _ = rng.random((L, L))  # align rng state for random_bs_null replay
                    else:
                        g0 = (rng.random((L, L)) < 0.12).astype(np.uint8)
                    traj = evolve_ca_rule(g0, rule, n_steps=T, rng=rng)
                res = track_dual_phase_stride4(traj, start_step=40)
                tracks = res.pop("tracks_for_pert")
                iou_s, null_s, fg_d = velocity_matched_iou_survival(traj, rule, tracks, g0, rule_seed)
                rows.append(
                    {
                        "rule": rule,
                        "regime": regime,
                        "seed": seed,
                        "strict_iou_survival": iou_s,
                        "empty_point_iou_null": null_s,
                        "fg_density_at_test": fg_d,
                        **res,
                    }
                )
        sub_v = [r for r in rows if r["rule"] == rule and r["regime"] == "vacuum_droplet"]
        sub_u = [r for r in rows if r["rule"] == rule and r["regime"] == "uniform_soup_d12"]
        print(
            f"  {rule:20s}: droplet gliders={np.mean([r['n_coherent_mobile_gliders'] for r in sub_v]):4.2f} "
            f"(str={np.nanmean([r['cond_glider_straightness'] for r in sub_v]):.3f}, IoU={np.nanmean([r['strict_iou_survival'] for r in sub_v]):.3f} vs {np.nanmean([r['empty_point_iou_null'] for r in sub_v]):.3f}) | "
            f"soup gliders={np.mean([r['n_coherent_mobile_gliders'] for r in sub_u]):4.2f} "
            f"(IoU={np.nanmean([r['strict_iou_survival'] for r in sub_u]):.3f} vs {np.nanmean([r['empty_point_iou_null'] for r in sub_u]):.3f}) ({time.perf_counter()-tr_t:.1f}s)",
            flush=True,
        )

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp007d_trials.csv", index=False)
    agg = df.groupby(["rule", "regime"]).mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-007d", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-007d", "elapsed_seconds": elapsed}))
    print(f"\nEXP-007d COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
