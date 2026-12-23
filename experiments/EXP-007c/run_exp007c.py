"""Run EXP-007c: True Toffoli-Margolus Critters Gliders + Strict >=50% Cell-Overlap Perturbation Survival vs Empty-Point Null."""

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
from simulations.cellular_automata.reversible_ca import step_forward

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
track_coherent_objects = _mod7b.track_coherent_objects


def strict_overlap_perturbation_survival(
    traj: np.ndarray,
    rule: str,
    tracks: list[dict[str, Any]],
    rule_seed: int,
) -> tuple[float, float]:
    """Compare strict >=50% cell-overlap survival after 1-bit flip vs uniformly random empty-point null."""
    if not tracks or rule == "iid_white_noise_null":
        return float("nan"), float("nan")
    T, H, W = traj.shape
    survived = 0
    null_hits = 0
    tested = 0
    rng_null = np.random.default_rng(rule_seed + 424242)

    for tr in tracks:
        t0 = tr["sample_frame"] if tr["sample_frame"] >= 0 else tr["last_frame"]
        cells = tr["sample_cells"] if tr["sample_cells"] else tr["last_cells"]
        if t0 + 20 >= T or not cells:
            continue

        # Identify the EXACT unperturbed object's cells at t0 + 20 by matching nearest object to extrapolated position
        # (for static objects, cells at t0 + 20 overlap cells at t0; for moving gliders, compare exact track presence!)
        # Step 1: evolve perturbed grid 20 steps with exact rule
        g_pert = traj[t0].copy()
        r0, c0 = cells[0]
        g_pert[r0, c0] = 1 - g_pert[r0, c0]
        if rule in ("margolus_critters", "margolus_gas"):
            curr = g_pert
            for k in range(20):
                curr = step_forward(curr, rule, t0 + k)
            g_after = curr
        else:
            rng_rule = np.random.default_rng(rule_seed)
            _ = rng_rule.random((H, W))
            g_after = evolve_ca_rule(g_pert, rule, n_steps=20, rng=rng_rule)[-1]

        # Extract unperturbed foreground at t0+20 and perturbed foreground at t0+20
        u_frame = traj[t0 + 20]
        fg_u = (u_frame if u_frame.mean() <= 0.5 else (1 - u_frame)).astype(np.uint8)
        fg_p = (g_after if g_after.mean() <= 0.5 else (1 - g_after)).astype(np.uint8)

        # Find the reference unperturbed cells at t0+20 (nearest unperturbed object within 6 cells of t0 position)
        u_objs = extract_torus_objects(u_frame, min_size=3, max_size=20)
        ref_y = tr["sample_y"] if tr["sample_frame"] >= 0 else tr["y"]
        ref_x = tr["sample_x"] if tr["sample_frame"] >= 0 else tr["x"]
        best_u = None
        best_d = 6.0
        for o in u_objs:
            d = math.hypot(min(abs(o["y"] - ref_y), H - abs(o["y"] - ref_y)), min(abs(o["x"] - ref_x), W - abs(o["x"] - ref_x)))
            if d < best_d:
                best_d = d
                best_u = o
        if best_u is None:
            continue

        ref_cells = best_u["cells"]
        # Strict >=50% exact cell overlap in perturbed grid at t0 + 20!
        hit_cnt = sum(int(fg_p[r, c] == 1) for r, c in ref_cells)
        survived += int(hit_cnt >= math.ceil(0.5 * len(ref_cells)))

        # Uniformly random empty-point null: translate the EXACT same shape template to a random location on fg_p!
        dr = int(rng_null.integers(0, H))
        dc = int(rng_null.integers(0, W))
        null_cnt = sum(int(fg_p[(r + dr) % H, (c + dc) % W] == 1) for r, c in ref_cells)
        null_hits += int(null_cnt >= math.ceil(0.5 * len(ref_cells)))
        tested += 1

    if tested == 0:
        return float("nan"), float("nan")
    return float(survived / tested), float(null_hits / tested)


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-007c"
    res_dir.mkdir(parents=True, exist_ok=True)

    rules = ["conway_life", "highlife", "margolus_critters", "margolus_gas", "random_bs_null", "iid_white_noise_null"]
    densities = [0.04, 0.12, 0.25]
    L, T = 48, 220
    n_seeds = 20
    rows: list[dict[str, Any]] = []

    print("=== EXP-007c: True Critters Gliders + Strict >=50% Overlap Perturbation Survival (6 rules x 3 densities x 20 seeds) ===", flush=True)
    for rule in rules:
        tr = time.perf_counter()
        for dens in densities:
            for seed in range(n_seeds):
                rule_seed = seed * 313 + int(round(dens * 1000))
                rng = np.random.default_rng(rule_seed)
                if rule == "iid_white_noise_null":
                    traj = (rng.random((T + 1, L, L)) < dens).astype(np.uint8)
                else:
                    g0 = (rng.random((L, L)) < dens).astype(np.uint8)
                    traj = evolve_ca_rule(g0, rule, n_steps=T, rng=rng)
                res = track_coherent_objects(traj, stride=2, start_step=40)
                tracks = res.pop("tracks_for_pert")
                # Fix conditional straightness: NaN when 0 gliders detected (NOT 0.0!)
                if res["n_coherent_mobile_gliders"] == 0.0:
                    res["cond_glider_straightness"] = float("nan")
                else:
                    res["cond_glider_straightness"] = res["mean_glider_straightness"]
                surv, null_surv = strict_overlap_perturbation_survival(traj, rule, tracks, rule_seed)
                rows.append(
                    {
                        "rule": rule,
                        "init_density": dens,
                        "seed": seed,
                        "strict_overlap_survival": surv,
                        "empty_point_null_survival": null_surv,
                        **res,
                    }
                )
        print(f"  Completed {rule} in {time.perf_counter() - tr:.2f}s", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "exp007c_trials.csv", index=False)
    agg = df.groupby(["rule", "init_density"]).mean(numeric_only=True).reset_index()
    agg.to_csv(res_dir / "summary_table.csv", index=False)

    for _, r in agg.iterrows():
        print(
            f"  {r['rule']:20s} d={r['init_density']:.2f}: gliders={r['n_coherent_mobile_gliders']:.2f} "
            f"pers={r['n_coherent_persistent']:5.2f} cond_str={r['cond_glider_straightness']:.3f} "
            f"surv={r['strict_overlap_survival']:.3f} vs null={r['empty_point_null_survival']:.3f}",
            flush=True,
        )

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-007c", "elapsed_seconds": elapsed, "summary": agg.to_dict(orient="records")})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-007c", "elapsed_seconds": elapsed}))
    print(f"\nEXP-007c COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
