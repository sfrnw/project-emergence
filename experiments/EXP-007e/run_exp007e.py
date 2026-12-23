"""Run EXP-007e (H030): Explicit (b_mask, s_mask) Replay, fg<=0.25 Filter & Near-Field r=3 Glider Survival."""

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
from simulations.cellular_automata.reversible_ca import evolve_reversible_ca, step_forward

_spec7 = importlib.util.spec_from_file_location("run_exp007", ROOT / "experiments" / "EXP-007" / "run_exp007.py")
assert _spec7 is not None and _spec7.loader is not None
_mod7 = importlib.util.module_from_spec(_spec7)
_spec7.loader.exec_module(_mod7)
_totalistic_step = _mod7._totalistic_step

_spec7b = importlib.util.spec_from_file_location("run_exp007b", ROOT / "experiments" / "EXP-007b" / "run_exp007b.py")
assert _spec7b is not None and _spec7b.loader is not None
_mod7b = importlib.util.module_from_spec(_spec7b)
_spec7b.loader.exec_module(_mod7b)
extract_torus_objects = _mod7b.extract_torus_objects

_spec7d = importlib.util.spec_from_file_location("run_exp007d", ROOT / "experiments" / "EXP-007d" / "run_exp007d.py")
assert _spec7d is not None and _spec7d.loader is not None
_mod7d = importlib.util.module_from_spec(_spec7d)
_spec7d.loader.exec_module(_mod7d)
_track_single_phase = _mod7d._track_single_phase


def make_rule_spec(rule: str, rng: np.random.Generator) -> tuple[np.ndarray | None, np.ndarray | None]:
    """Return explicit deterministic (b_mask, s_mask) for totalistic CA rules so replay is 100% identical!"""
    if rule == "conway_life":
        return np.array([0, 0, 0, 1, 0, 0, 0, 0, 0], dtype=np.uint8), np.array([0, 0, 1, 1, 0, 0, 0, 0, 0], dtype=np.uint8)
    if rule == "highlife":
        return np.array([0, 0, 0, 1, 0, 0, 1, 0, 0], dtype=np.uint8), np.array([0, 0, 1, 1, 0, 0, 0, 0, 0], dtype=np.uint8)
    if rule == "random_bs_null":
        b = (rng.random(9) < 0.25).astype(np.uint8)
        b[0] = 0
        s = (rng.random(9) < 0.35).astype(np.uint8)
        return b, s
    return None, None


def evolve_with_spec(g0: np.ndarray, rule: str, n_steps: int, b_mask: np.ndarray | None, s_mask: np.ndarray | None, start_step: int = 0) -> np.ndarray:
    if rule in ("margolus_critters", "margolus_gas"):
        return evolve_reversible_ca(g0, rule, n_steps, start_step=start_step)
    assert b_mask is not None and s_mask is not None
    H, W = g0.shape
    traj = np.empty((n_steps + 1, H, W), dtype=np.uint8)
    curr = g0.astype(np.uint8).copy()
    traj[0] = curr
    for t in range(n_steps):
        curr = _totalistic_step(curr, b_mask, s_mask)
        traj[t + 1] = curr
    return traj


def track_dual_phase_split(traj: np.ndarray, start_step: int = 40) -> dict[str, Any]:
    """Dual-phase stride=4 tracking returning separate glider and static track lists for clean perturbation testing."""
    def _extract_lists(st: int) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
        res = _track_single_phase(traj, stride=4, start_step=st)
        # Re-split returned tracks_for_pert or gather clean gliders vs static
        trks = res.pop("tracks_for_pert")
        gl = [t for t in trks if t["net_disp"] >= 8.0 and t["straightness"] >= 0.85]
        stat = [t for t in trks if t["net_disp"] < 1.5]
        return res, gl, stat

    r0, gl0, st0 = _extract_lists(start_step)
    r2, gl2, st2 = _extract_lists(start_step + 2)
    if (r0["n_coherent_mobile_gliders"], r0["n_coherent_persistent"]) >= (r2["n_coherent_mobile_gliders"], r2["n_coherent_persistent"]):
        return {**r0, "glider_tracks": gl0, "static_tracks": st0}
    return {**r2, "glider_tracks": gl2, "static_tracks": st2}


def eval_perturbation_iou(
    traj: np.ndarray,
    rule: str,
    b_mask: np.ndarray | None,
    s_mask: np.ndarray | None,
    tracks: list[dict[str, Any]],
    mode: str,
    seed: int,
) -> tuple[float, float]:
    """Evaluate strict IoU >= 0.50 survival vs empty-point null (with fg <= 0.25 filter!).

    mode:
      - 'near_field_r3': flip 1 bit 3 cells away from glider (tests resilience against near-field vacuum noise)
      - 'internal_1bit': flip 1 bit inside static structure
    """
    if not tracks or rule == "iid_white_noise_null":
        return float("nan"), float("nan")
    T, H, W = traj.shape
    surv, null_s, tested = 0, 0, 0
    rng_null = np.random.default_rng(seed + 77777)

    for tr in tracks:
        t0 = tr["sample_frame"] if tr["sample_frame"] >= 0 else tr["last_frame"]
        cells = tr["sample_cells"] if tr["sample_cells"] else tr["last_cells"]
        if t0 + 20 >= T or not cells:
            continue

        u_frame = traj[t0 + 20]
        fg_u = (u_frame if u_frame.mean() <= 0.5 else (1 - u_frame)).astype(np.uint8)
        if float(fg_u.mean()) > 0.25:
            continue  # Enforce pre-registered sparse-object fg <= 0.25 gate!

        g_pert = traj[t0].copy()
        if mode == "internal_1bit":
            r0, c0 = cells[0]
            g_pert[r0, c0] = 1 - g_pert[r0, c0]
        else:
            # Near-field r=3 background perturbation perpendicular/behind glider centroid
            pr = int(round(tr["sample_y"] + 3.0)) % H
            pc = int(round(tr["sample_x"] + 3.0)) % W
            # Ensure perturbed bit is not inside the glider itself
            if (pr, pc) in set(cells):
                pr = (pr + 2) % H
            g_pert[pr, pc] = 1 - g_pert[pr, pc]

        g_after = evolve_with_spec(g_pert, rule, n_steps=20, b_mask=b_mask, s_mask=s_mask, start_step=t0)[-1]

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
        return float("nan"), float("nan")
    return float(surv / tested), float(null_s / tested)


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-007e"
    res_dir.mkdir(parents=True, exist_ok=True)

    rules = ["margolus_critters", "margolus_gas", "conway_life", "highlife", "random_bs_null", "iid_white_noise_null"]
    regimes = [("vacuum_droplet", 64, 240), ("uniform_soup_d12", 48, 220)]
    n_seeds = 15
    rows: list[dict[str, Any]] = []

    print("=== EXP-007e (H030): Explicit B/S Replay + fg<=0.25 + Near-Field r=3 Glider Survival ===", flush=True)
    for rule in rules:
        tr_t = time.perf_counter()
        for regime, L, T in regimes:
            for seed in range(n_seeds):
                rng = np.random.default_rng(seed * 389 + (17 if regime == "vacuum_droplet" else 83))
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

                res = track_dual_phase_split(traj, start_step=40)
                gl_trks = res.pop("glider_tracks")
                st_trks = res.pop("static_tracks")
                nf_surv, nf_null = eval_perturbation_iou(traj, rule, b_mask, s_mask, gl_trks, "near_field_r3", seed)
                in_surv, in_null = eval_perturbation_iou(traj, rule, b_mask, s_mask, st_trks, "internal_1bit", seed + 100)
                rows.append(
                    {
                        "rule": rule,
                        "regime": regime,
                        "seed": seed,
                        "near_field_r3_glider_surv": nf_surv,
                        "near_field_r3_null": nf_null,
                        "internal_1bit_static_surv": in_surv,
                        "internal_1bit_null": in_null,
                        **res,
                    }
                )
        sub_v = [r for r in rows if r["rule"] == rule and r["regime"] == "vacuum_droplet"]
        sub_u = [r for r in rows if r["rule"] == rule and r["regime"] == "uniform_soup_d12"]
        print(
            f"  {rule:20s}: droplet gliders={np.mean([r['n_coherent_mobile_gliders'] for r in sub_v]):4.2f} "
            f"(nf_r3={np.nanmean([r['near_field_r3_glider_surv'] for r in sub_v]):.3f} vs {np.nanmean([r['near_field_r3_null'] for r in sub_v]):.3f}) | "
            f"soup gliders={np.mean([r['n_coherent_mobile_gliders'] for r in sub_u]):4.2f} "
            f"(static_int={np.nanmean([r['internal_1bit_static_surv'] for r in sub_u]):.3f} vs {np.nanmean([r['internal_1bit_null'] for r in sub_u]):.3f}) ({time.perf_counter()-tr_t:.1f}s)",
            flush=True,
        )

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp007e_trials.csv", index=False)
    agg = df.groupby(["rule", "regime"]).mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-007e", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-007e", "elapsed_seconds": elapsed}))
    print(f"\nEXP-007e COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
