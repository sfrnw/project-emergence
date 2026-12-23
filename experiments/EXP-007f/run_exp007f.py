"""Run EXP-007f (H032): Prospective Disjoint Active Coherent Objects, Causal Collision & Time-Reversal Symmetry."""

from __future__ import annotations

import importlib.util
import math
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json
from simulations.cellular_automata.reversible_ca import step_backward

_spec7b = importlib.util.spec_from_file_location("run_exp007b", ROOT / "experiments" / "EXP-007b" / "run_exp007b.py")
assert _spec7b is not None and _spec7b.loader is not None
_mod7b = importlib.util.module_from_spec(_spec7b)
_spec7b.loader.exec_module(_mod7b)
extract_torus_objects = _mod7b.extract_torus_objects

_spec7e = importlib.util.spec_from_file_location("run_exp007e", ROOT / "experiments" / "EXP-007e" / "run_exp007e.py")
assert _spec7e is not None and _spec7e.loader is not None
_mod7e = importlib.util.module_from_spec(_spec7e)
_spec7e.loader.exec_module(_mod7e)
make_rule_spec = _mod7e.make_rule_spec
evolve_with_spec = _mod7e.evolve_with_spec


def _fg_frame(frame: np.ndarray) -> np.ndarray:
    """Foreground polarity normalization (handles Critters alternating vacuum cleanly)."""
    return (frame if float(frame.mean()) <= 0.5 else (1 - frame)).astype(np.uint8)


def _local_step_change_rate(traj: np.ndarray, t0: int, cy: float, cx: float, radius: int = 3) -> float:
    """Fraction of consecutive single steps in [t0-4, t0] (strictly causal/past!) where foreground patch changes.

    Frozen dead blobs (Conway block, birthless random_bs_null) have rate == 0.0.
    Active oscillators (Conway blinker, period-2/4 breathers) have rate > 0.0.
    """
    T, H, W = traj.shape
    t_start = max(0, t0 - 4)
    if t0 <= t_start or t0 >= T:
        return 0.0
    r0 = int(round(cy)) % H
    c0 = int(round(cx)) % W
    rr = [(r0 + dr) % H for dr in range(-radius, radius + 1)]
    cc = [(c0 + dc) % W for dc in range(-radius, radius + 1)]
    patches = [_fg_frame(traj[t])[np.ix_(rr, cc)] for t in range(t_start, t0 + 1)]
    diffs = [int(np.any(patches[k + 1] != patches[k])) for k in range(len(patches) - 1)]
    return float(np.mean(diffs)) if diffs else 0.0


def _track_single_phase_disjoint(
    traj: np.ndarray,
    stride: int = 4,
    start_step: int = 40,
    max_jump: float = 3.2,
    max_fg_density: float = 0.25,
    registered: bool = False,
) -> dict[str, Any]:
    """Track coherent objects on a single stride phase and partition into strictly disjoint categories.

    IMPORTANT (Astra Week 1 prospective fix): For every track reaching 7 samples (24 elapsed steps),
    prospective classification ('is_prospective_glider', 'is_prospective_osc') uses ONLY history up
    to sample_frame (strictly ZERO lookahead past sample_frame!).
    """
    T, H, W = traj.shape
    frames = traj[start_step::stride]
    active: list[dict[str, Any]] = []
    finished: list[dict[str, Any]] = []

    for f_idx, frame in enumerate(frames):
        fg = _fg_frame(frame)
        if float(fg.mean()) > max_fg_density:
            finished.extend(active)
            active = []
            continue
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
                if tr["life_frames"] == 7:  # 6 intervals = 24 elapsed steps (strictly prospective!)
                    tr["sample_frame"] = tr["last_frame"]
                    tr["sample_cells"] = obj["cells"]
                    tr["sample_y"], tr["sample_x"] = obj["y"], obj["x"]
                    dt = max(tr["last_frame"] - tr["start_frame"], 1)
                    tr["vy"] = tr["cum_dy"] / dt
                    tr["vx"] = tr["cum_dx"] / dt
                    # Prospective metrics computed strictly from frames <= sample_frame
                    tr["prosp_net_disp"] = math.hypot(tr["cum_dy"], tr["cum_dx"])
                    tr["prosp_straightness"] = tr["prosp_net_disp"] / max(tr["path_len"], 1e-9) if tr["path_len"] > 1e-6 else 0.0
                    tr["prosp_sz_std"] = float(np.std(tr["sizes"]))
                    tr["prosp_step_change"] = _local_step_change_rate(traj, tr["sample_frame"], tr["sample_y"], tr["sample_x"], radius=3)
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
                        "vy": 0.0,
                        "vx": 0.0,
                        "prosp_net_disp": 0.0,
                        "prosp_straightness": 0.0,
                        "prosp_sz_std": 99.0,
                        "prosp_step_change": 0.0,
                    }
                )
        active = next_active

    all_tracks = finished + active
    gliders: list[dict[str, Any]] = []
    active_oscs: list[dict[str, Any]] = []
    frozen_statics: list[dict[str, Any]] = []
    other_pers: list[dict[str, Any]] = []

    # Strictly prospective intervention candidates (zero lookahead past sample_frame!)
    prosp_gliders: list[dict[str, Any]] = []
    prosp_oscs: list[dict[str, Any]] = []

    for tr in all_tracks:
        if tr["sample_frame"] >= 0 and tr["prosp_sz_std"] <= 0.50:
            if tr["prosp_net_disp"] >= 4.0 and tr["prosp_straightness"] >= 0.85:
                prosp_gliders.append(tr)
            elif tr["prosp_net_disp"] < 3.0 and tr["prosp_step_change"] > 0.0:
                prosp_oscs.append(tr)

        elapsed_steps = tr["last_frame"] - tr["start_frame"]
        sz_std = float(np.std(tr["sizes"]))
        if elapsed_steps >= (28 if registered else 24) and sz_std <= 0.50:
            net_disp = math.hypot(tr["cum_dy"], tr["cum_dx"])
            straightness = net_disp / max(tr["path_len"], 1e-9) if tr["path_len"] > 1e-6 else 0.0
            tr["elapsed_steps"] = elapsed_steps
            tr["net_disp"] = net_disp
            tr["straightness"] = straightness
            t_check = tr["sample_frame"] if tr["sample_frame"] >= 0 else tr["last_frame"]
            tr["step_change_rate"] = _local_step_change_rate(traj, t_check, tr["sample_y"], tr["sample_x"], radius=3)

            if registered:
                # The census is retrospective. The original intervention screen remains separate.
                patch = traj[t_check:t_check + 4]
                tr["step_change_rate"] = _local_step_change_rate(
                    patch, 3, tr["sample_y"], tr["sample_x"], radius=3
                )
            if net_disp >= 8.0 and straightness >= 0.85:
                gliders.append(tr)
            elif net_disp < 4.0:
                if tr["step_change_rate"] > 0.0:
                    active_oscs.append(tr)
                else:
                    frozen_statics.append(tr)
            else:
                other_pers.append(tr)

    n_active = len(gliders) + len(active_oscs)
    return {
        "n_gliders": float(len(gliders)),
        "n_active_oscillators": float(len(active_oscs)),
        "n_active_coherent": float(n_active),
        "n_frozen_static": float(len(frozen_statics)),
        "n_total_persistent": float(n_active + len(frozen_statics) + len(other_pers)),
        "max_glider_disp": float(max([t["net_disp"] for t in gliders], default=0.0)),
        "cond_glider_straightness": float(np.mean([t["straightness"] for t in gliders])) if gliders else float("nan"),
        "glider_tracks": prosp_gliders[:4],
        "active_osc_tracks": prosp_oscs[:4],
    }


def track_disjoint_dual_phase(traj: np.ndarray, start_step: int = 40, *, registered: bool = False) -> dict[str, Any]:
    """Check both even Margolus phases (t%4==0 and t%4==2) and return strictly disjoint track lists."""
    r0 = _track_single_phase_disjoint(traj, stride=4, start_step=start_step, registered=registered)
    r2 = _track_single_phase_disjoint(traj, stride=4, start_step=start_step + 2, registered=registered)
    key0 = (r0["n_gliders"], r0["n_active_coherent"], r0["n_total_persistent"])
    key2 = (r2["n_gliders"], r2["n_active_coherent"], r2["n_total_persistent"])
    return r0 if key0 >= key2 else r2


def eval_prospective_causal_pert(
    traj: np.ndarray,
    rule: str,
    b_mask: np.ndarray | None,
    s_mask: np.ndarray | None,
    tracks: list[dict[str, Any]],
    mode: str,
    seed: int,
) -> dict[str, float]:
    """Prospective pre-flip causal-cone perturbation with explicit sham/endpoint-damage verification."""
    if not tracks or rule == "iid_white_noise_null":
        return {
            "tested": 0.0,
            "causal_hit_rate": float("nan"),
            "endpoint_damage_rate": float("nan"),
            "iou_surv": float("nan"),
            "iou_null": float("nan"),
            "post_collision_coherent": float("nan"),
        }

    T, H, W = traj.shape
    rng_null = np.random.default_rng(seed + 42424)
    hits, ep_dmg, surv, null_s, post_objs, tested = 0, 0, 0, 0, [], 0

    for tr in tracks:
        t0 = tr["sample_frame"]
        cells = tr["sample_cells"]
        if t0 < 0 or t0 + 20 >= T or not cells:
            continue
        u_frame = traj[t0 + 20]
        fg_u = _fg_frame(u_frame)
        if float(fg_u.mean()) > 0.25:
            continue

        cell_set = set(cells)
        g_pert = traj[t0].copy()

        if mode == "glider_in_path":
            pr = int(round(tr["sample_y"] + tr["vy"] * 6.0)) % H
            pc = int(round(tr["sample_x"] + tr["vx"] * 6.0)) % W
            if (pr, pc) in cell_set:
                pr = int(round(tr["sample_y"] + tr["vy"] * 8.0)) % H
                pc = int(round(tr["sample_x"] + tr["vx"] * 8.0)) % W
            g_pert[pr, pc] = 1 - g_pert[pr, pc]
        else:
            pr = int(round(tr["sample_y"] + 2.0)) % H
            pc = int(round(tr["sample_x"])) % W
            if (pr, pc) in cell_set:
                pr = int(round(tr["sample_y"] - 2.0)) % H
            g_pert[pr, pc] = 1 - g_pert[pr, pc]

        pert_traj = evolve_with_spec(g_pert, rule, n_steps=20, b_mask=b_mask, s_mask=s_mask, start_step=t0)
        g_after = pert_traj[-1]
        fg_p = _fg_frame(g_after)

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
        # Astra-calibrated check: actual XOR difference on the target reference cells at t0+20!
        target_damaged = int(any(fg_p[r, c] != fg_u[r, c] for (r, c) in ref_set))
        causal_hit = 0
        for dt_chk in (10, 20):
            cy_chk = int(round(tr["sample_y"] + tr["vy"] * dt_chk)) % H
            cx_chk = int(round(tr["sample_x"] + tr["vx"] * dt_chk)) % W
            rr = [(cy_chk + dr) % H for dr in range(-5, 6)]
            cc = [(cx_chk + dc) % W for dc in range(-5, 6)]
            if np.any(_fg_frame(pert_traj[dt_chk])[np.ix_(rr, cc)] != _fg_frame(traj[t0 + dt_chk])[np.ix_(rr, cc)]):
                causal_hit = 1
                break

        p_objs = extract_torus_objects(g_after, min_size=3, max_size=20)
        best_iou = 0.0
        n_near_cone = 0
        for po in p_objs:
            d_cone = math.hypot(min(abs(po["y"] - exp_y), H - abs(po["y"] - exp_y)), min(abs(po["x"] - exp_x), W - abs(po["x"] - exp_x)))
            if d_cone <= 12.0:
                n_near_cone += 1
            ps = set(po["cells"])
            inter = len(ref_set & ps)
            if inter > 0:
                best_iou = max(best_iou, inter / float(len(ref_set | ps)))

        dr = int(rng_null.integers(0, H))
        dc = int(rng_null.integers(0, W))
        shift_set = {((r + dr) % H, (c + dc) % W) for (r, c) in ref_set}
        null_iou = 0.0
        for po in p_objs:
            ps = set(po["cells"])
            inter = len(shift_set & ps)
            if inter > 0:
                null_iou = max(null_iou, inter / float(len(shift_set | ps)))

        hits += causal_hit
        ep_dmg += target_damaged
        surv += int(best_iou >= 0.50)
        null_s += int(null_iou >= 0.50)
        post_objs.append(float(n_near_cone))
        tested += 1

    if tested == 0:
        return {
            "tested": 0.0,
            "causal_hit_rate": float("nan"),
            "endpoint_damage_rate": float("nan"),
            "iou_surv": float("nan"),
            "iou_null": float("nan"),
            "post_collision_coherent": float("nan"),
        }
    return {
        "tested": float(tested),
        "causal_hit_rate": float(hits / tested),
        "endpoint_damage_rate": float(ep_dmg / tested),
        "iou_surv": float(surv / tested),
        "iou_null": float(null_s / tested),
        "post_collision_coherent": float(np.mean(post_objs)),
    }


def eval_critters_time_symmetry_and_matched_mass(n_seeds: int = 15, L: int = 64, T: int = 240) -> dict[str, Any]:
    """Astra Week 1 symmetry audit: compare forward droplet, reverse-time droplet, and mass/grid-matched permuted droplet."""
    fwd_gl, rev_gl, perm_gl = [], [], []
    for seed in range(n_seeds):
        rng = np.random.default_rng(seed * 419 + 23)
        g0 = np.zeros((L, L), dtype=np.uint8)
        r0, c0 = L // 2 - 8, L // 2 - 8
        g0[r0 : r0 + 16, c0 : c0 + 16] = (rng.random((16, 16)) < 0.50).astype(np.uint8)

        # Forward 240 steps
        traj_f = evolve_with_spec(g0, "margolus_critters", T, None, None, start_step=0)
        fwd_gl.append(track_disjoint_dual_phase(traj_f, start_step=40)["n_gliders"])

        # Reverse 240 steps from the exact same low-entropy droplet!
        traj_r = np.empty((T + 1, L, L), dtype=np.uint8)
        curr = g0.copy()
        traj_r[0] = curr
        for k in range(T):
            curr = step_backward(curr, "margolus_critters", -(k + 1))
            traj_r[k + 1] = curr
        rev_gl.append(track_disjoint_dual_phase(traj_r, start_step=40)["n_gliders"])

        # Exact mass/grid/duration-matched uniformly permuted bits!
        flat = g0.ravel().copy()
        rng.shuffle(flat)
        g_perm = flat.reshape(L, L)
        traj_p = evolve_with_spec(g_perm, "margolus_critters", T, None, None, start_step=0)
        perm_gl.append(track_disjoint_dual_phase(traj_p, start_step=40)["n_gliders"])

    return {
        "n_seeds": n_seeds,
        "L": L,
        "T": T,
        "forward_droplet_gliders_mean": float(np.mean(fwd_gl)),
        "reverse_droplet_gliders_mean": float(np.mean(rev_gl)),
        "matched_mass_permuted_gliders_mean": float(np.mean(perm_gl)),
        "forward_total": int(sum(fwd_gl)),
        "reverse_total": int(sum(rev_gl)),
        "matched_mass_permuted_total": int(sum(perm_gl)),
    }


def main(registered: bool = False) -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-007f"
    if registered:
        res_dir = res_dir / "census28"
    res_dir.mkdir(parents=True, exist_ok=True)

    rules = ["margolus_critters", "margolus_gas", "conway_life", "highlife", "random_bs_null", "iid_white_noise_null"]
    regimes = [("vacuum_droplet", 64, 240), ("uniform_soup_d12", 48, 220)]
    n_seeds = 15
    rows: list[dict[str, Any]] = []

    print("=== EXP-007f (H032): Prospective Disjoint Active Coherent Objects & Causal Collision Dynamics ===", flush=True)
    for rule in rules:
        tr_t = time.perf_counter()
        for regime, L, T in regimes:
            for seed in range(n_seeds):
                rng = np.random.default_rng(seed * 419 + (23 if regime == "vacuum_droplet" else 97))
                b_mask, s_mask = make_rule_spec(rule, rng)
                if rule == "iid_white_noise_null":
                    if regime == "vacuum_droplet":
                        traj = np.zeros((T + 1, L, L), dtype=np.uint8)
                        traj[:, 24:40, 24:40] = (rng.random((T + 1, 16, 16)) < 0.50).astype(np.uint8)
                    else:
                        traj = (rng.random((T + 1, L, L)) < 0.12).astype(np.uint8)
                else:
                    if regime == "vacuum_droplet":
                        g0 = np.zeros((L, L), dtype=np.uint8)
                        r0, c0 = L // 2 - 8, L // 2 - 8
                        g0[r0 : r0 + 16, c0 : c0 + 16] = (rng.random((16, 16)) < 0.50).astype(np.uint8)
                    else:
                        g0 = (rng.random((L, L)) < 0.12).astype(np.uint8)
                    traj = evolve_with_spec(g0, rule, T, b_mask, s_mask, start_step=0)

                res = track_disjoint_dual_phase(traj, start_step=40, registered=registered)
                gl_trks = res.pop("glider_tracks")
                osc_trks = res.pop("active_osc_tracks")
                if registered:
                    rows.append({"rule": rule, "regime": regime, "seed": seed, **res})
                    continue
                gl_p = eval_prospective_causal_pert(traj, rule, b_mask, s_mask, gl_trks, "glider_in_path", seed)
                osc_p = eval_prospective_causal_pert(traj, rule, b_mask, s_mask, osc_trks, "osc_causal_r2", seed + 200)

                rows.append(
                    {
                        "rule": rule,
                        "regime": regime,
                        "seed": seed,
                        "glider_tested": gl_p["tested"],
                        "glider_causal_hit_rate": gl_p["causal_hit_rate"],
                        "glider_endpoint_damage_rate": gl_p["endpoint_damage_rate"],
                        "glider_in_path_iou_surv": gl_p["iou_surv"],
                        "glider_in_path_null": gl_p["iou_null"],
                        "glider_post_collision_coherent": gl_p["post_collision_coherent"],
                        "osc_tested": osc_p["tested"],
                        "osc_causal_hit_rate": osc_p["causal_hit_rate"],
                        "osc_endpoint_damage_rate": osc_p["endpoint_damage_rate"],
                        "osc_r2_iou_surv": osc_p["iou_surv"],
                        "osc_r2_null": osc_p["iou_null"],
                        **res,
                    }
                )
        if registered:
            continue
        sub_v = [r for r in rows if r["rule"] == rule and r["regime"] == "vacuum_droplet"]
        sub_u = [r for r in rows if r["rule"] == rule and r["regime"] == "uniform_soup_d12"]
        print(
            f"  {rule:20s}: droplet active={np.mean([r['n_active_coherent'] for r in sub_v]):5.2f} "
            f"(gl={np.mean([r['n_gliders'] for r in sub_v]):4.2f}, osc={np.mean([r['n_active_oscillators'] for r in sub_v]):4.2f}, "
            f"frz={np.mean([r['n_frozen_static'] for r in sub_v]):4.2f}, dmg={np.nanmean([r['glider_endpoint_damage_rate'] for r in sub_v]):.2f}) | "
            f"soup active={np.mean([r['n_active_coherent'] for r in sub_u]):5.2f} "
            f"(osc={np.mean([r['n_active_oscillators'] for r in sub_u]):4.2f}, frz={np.mean([r['n_frozen_static'] for r in sub_u]):4.2f}, "
            f"osc_dmg={np.nanmean([r['osc_endpoint_damage_rate'] for r in sub_u]):.2f}, osc_surv={np.nanmean([r['osc_r2_iou_surv'] for r in sub_u]):.2f}) "
            f"({time.perf_counter()-tr_t:.1f}s)",
            flush=True,
        )

    sym_check = None if registered else eval_critters_time_symmetry_and_matched_mass(n_seeds=15, L=64, T=240)
    print(f"  [TIME-SYMMETRY & MATCHED-MASS CHECK]: {sym_check}", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp007f_trials.csv", index=False)
    agg = df.groupby(["rule", "regime"]).mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    mwu_tests: dict[str, dict[str, float]] = {}
    for regime in ("vacuum_droplet", "uniform_soup_d12"):
        for target in ("margolus_critters", "conway_life", "highlife"):
            x = df[(df["rule"] == target) & (df["regime"] == regime)]["n_active_coherent"].to_numpy()
            for ctrl in ("margolus_gas", "random_bs_null", "iid_white_noise_null"):
                y = df[(df["rule"] == ctrl) & (df["regime"] == regime)]["n_active_coherent"].to_numpy()
                stat, pval = mannwhitneyu(x, y, alternative="greater")
                mwu_tests[f"{regime}:{target}_vs_{ctrl}"] = {
                    "target_mean": float(np.mean(x)),
                    "ctrl_mean": float(np.mean(y)),
                    "U": float(stat),
                    "p_value": float(pval),
                }

    elapsed = time.perf_counter() - t0
    save_json(
        res_dir / "summary.json",
        {
            "experiment": "EXP-007f",
            "elapsed_seconds": elapsed,
            "critters_time_symmetry_check": sym_check,
            "mwu_active_coherent_tests": mwu_tests,
            "summary": json.loads(agg.to_json(orient="records", double_precision=15)),
            "census_min_steps": 28 if registered else 24,
        },
    )
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-007f", "elapsed_seconds": elapsed}))
    print(f"\nEXP-007f COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main(registered="--census28" in sys.argv)
