"""Run EXP-007k (H046a & H046b): H=192 2c-Wrap-Free & Full-Checkerboard-Parity Confirmation
of the Kinematic 1-Cell Radiation-Channel & r2d Head-On Transparency Law.

Pre-registered in experiments/EXP-007k/SPECIFICATION.md (commit c71a0cc).
"""

from __future__ import annotations

from collections import Counter
import importlib.util
import json
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np
from numba import njit
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json

_spec7h = importlib.util.spec_from_file_location("exp007h_sim", ROOT / "experiments" / "EXP-007h" / "run_exp007h.py")
assert _spec7h is not None and _spec7h.loader is not None
sim7h = importlib.util.module_from_spec(_spec7h)
_spec7h.loader.exec_module(sim7h)

_spec7i = importlib.util.spec_from_file_location("exp007i_sim", ROOT / "experiments" / "EXP-007i" / "run_exp007i.py")
assert _spec7i is not None and _spec7i.loader is not None
sim7i = importlib.util.module_from_spec(_spec7i)
_spec7i.loader.exec_module(sim7i)

_spec7j = importlib.util.spec_from_file_location("exp007j_sim", ROOT / "experiments" / "EXP-007j" / "run_exp007j.py")
assert _spec7j is not None and _spec7j.loader is not None
sim7j = importlib.util.module_from_spec(_spec7j)
_spec7j.loader.exec_module(sim7j)

OUT_DIR = ROOT / "results" / "EXP-007k"
H_SCAT = 192


# ---------------------------------------------------------------------------
# 1. Fast Exact Numba Moore Stepper (Conway Life B3/S23 & HighLife B36/S23)
# ---------------------------------------------------------------------------

@njit
def _evolve_moore_numba(grid0: np.ndarray, highlife: bool, n_steps: int) -> np.ndarray:
    H, W = grid0.shape
    traj = np.empty((n_steps + 1, H, W), dtype=np.uint8)
    for r in range(H):
        for c in range(W):
            traj[0, r, c] = grid0[r, c]
    for t in range(n_steps):
        prev = traj[t]
        nxt = traj[t + 1]
        for r in range(H):
            rm = r - 1 if r > 0 else H - 1
            rp = r + 1 if r + 1 < H else 0
            for c in range(W):
                cm = c - 1 if c > 0 else W - 1
                cp = c + 1 if c + 1 < W else 0
                nb = (
                    int(prev[rm, cm]) + int(prev[rm, c]) + int(prev[rm, cp])
                    + int(prev[r, cm]) + int(prev[r, cp])
                    + int(prev[rp, cm]) + int(prev[rp, c]) + int(prev[rp, cp])
                )
                alive = prev[r, c] == 1
                if alive:
                    nxt[r, c] = 1 if (nb == 2 or nb == 3) else 0
                else:
                    if highlife:
                        nxt[r, c] = 1 if (nb == 3 or nb == 6) else 0
                    else:
                        nxt[r, c] = 1 if nb == 3 else 0
    return traj


def evolve_fast(grid0: np.ndarray, rule: dict[str, Any], n_steps: int, start_step: int = 0) -> np.ndarray:
    g = np.ascontiguousarray(grid0, dtype=np.uint8)
    if rule["is_margolus"]:
        return sim7h._evolve_margolus_lut(g, rule["lut"], n_steps, start_step)
    return _evolve_moore_numba(g, rule["rule_id"] == "highlife", n_steps)


# ---------------------------------------------------------------------------
# 2. Exact-Size Multi-Rule Bystander Immunity Gate B0+
#    (23 Life & 23 HighLife on 96x96 + 12 Critters directly on 192x192!)
# ---------------------------------------------------------------------------

def run_exact_size_bystanders(rules_by_id: dict[str, dict[str, Any]], critters_tpl: dict[str, Any]) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []

    # 1. Conway Life & HighLife: exact 23 Session-11 bystanders on 96x96 (48 ticks)
    glider0 = sim7h.life_canonical_glider(96, 96)
    life_rule = rules_by_id["conway_life"]
    ref_life = evolve_fast(glider0, life_rule, 48, start_step=0)
    s11_coords: list[tuple[int, int]] = []
    for r in range(35, 49):
        for c in range(35, 49):
            blk = np.zeros((96, 96), dtype=np.uint8)
            blk[r : r + 2, c : c + 2] = 1
            if (glider0 & blk).any():
                continue
            trial = evolve_fast(glider0 | blk, life_rule, 48, start_step=0)
            if not np.array_equal(trial, ref_life | blk[None, :, :]):
                continue
            hit_legacy = False
            for t in range(32, 49):
                ys, xs = np.nonzero(ref_life[t])
                box = np.s_[ys.min() - 2 : ys.max() + 3, xs.min() - 2 : xs.max() + 3]
                if not np.array_equal(ref_life[t][box], trial[t][box]):
                    hit_legacy = True
                    break
            if hit_legacy:
                s11_coords.append((r, c))
    assert len(s11_coords) == 23

    for rname in ("conway_life", "highlife"):
        rule = rules_by_id[rname]
        ref_a = evolve_fast(glider0, rule, 48, start_step=0)
        for r, c in s11_coords:
            blk = np.zeros((96, 96), dtype=np.uint8)
            blk[r : r + 2, c : c + 2] = 1
            ref_b = evolve_fast(blk, rule, 48, start_step=0)
            trial = evolve_fast(glider0 | blk, rule, 48, start_step=0)
            ov = any((ref_a[t] & ref_b[t]).any() for t in range(1, 32))
            dv = any(not np.array_equal(trial[t], ref_a[t] | ref_b[t]) for t in range(1, 32))
            tc = int(ov or dv)
            exact_recov = int(np.array_equal(trial[32:49], ref_a[32:49] | ref_b[32:49]))
            rows.append({
                "rule_id": rname, "board_size": 96, "bystander_type": "session11_2x2_block",
                "r": r, "c": c, "true_contact": tc, "exact_unperturbed": exact_recov,
            })

    # 2. Critters: 12 inert odd-corner stationary breathing 2x2 blocks directly on 192x192 (96 ticks)!
    crit = rules_by_id["critters"]
    a_crit = sim7j.place_soliton_centered(critters_tpl, crit, H=H_SCAT, target_tick=24)
    fg_a_crit = sim7i.to_foreground_traj(evolve_fast(a_crit, crit, 96, start_step=0), crit, start_step=0)
    dr_a, dc_a = int(critters_tpl["dr"]), int(critters_tpl["dc"])
    perp_r, perp_c = (0, 1) if (dr_a != 0 and dc_a == 0) else (1, 0)

    crit_coords: list[tuple[int, int]] = []
    for t_ref in (60, 68, 76, 84, 90, 94):
        cy, cx = sim7i._center_of_mass_torus(fg_a_crit[t_ref])
        for sgn in (-1, 1):
            for dist in (4, 6, 8):
                r_c = int(round(cy + sgn * dist * perp_r)) % H_SCAT
                c_c = int(round(cx + sgn * dist * perp_c)) % H_SCAT
                if (r_c & 1) == 0:
                    r_c = (r_c + 1) % H_SCAT
                if (c_c & 1) == 0:
                    c_c = (c_c + 1) % H_SCAT
                if (r_c, c_c) in crit_coords:
                    continue
                blk = np.zeros((H_SCAT, H_SCAT), dtype=np.uint8)
                blk[r_c : r_c + 2, c_c : c_c + 2] = 1
                if (a_crit & blk).any():
                    continue
                fg_b = sim7i.to_foreground_traj(evolve_fast(blk, crit, 96, start_step=0), crit, start_step=0)
                fg_tr = sim7i.to_foreground_traj(evolve_fast(a_crit | blk, crit, 96, start_step=0), crit, start_step=0)
                if np.array_equal(fg_tr, fg_a_crit | fg_b) and not (fg_a_crit & fg_b).any():
                    crit_coords.append((r_c, c_c))
                    rows.append({
                        "rule_id": "critters", "board_size": H_SCAT, "bystander_type": "odd_breathing_2x2_block",
                        "r": r_c, "c": c_c, "true_contact": 0, "exact_unperturbed": 1,
                    })
                    break
        if len(crit_coords) >= 12:
            break
    assert len(crit_coords) == 12, f"Expected 12 Critters bystanders on 192x192, got {len(crit_coords)}"

    df_b0 = pd.DataFrame(rows)
    by_rule = {
        str(rid): {
            "n": int(len(grp)),
            "board_size": int(grp["board_size"].iloc[0]),
            "false_contacts": int(grp["true_contact"].sum()),
            "exact_unperturbed": int(grp["exact_unperturbed"].sum()),
        }
        for rid, grp in df_b0.groupby("rule_id")
    }
    passed = (
        by_rule["conway_life"]["n"] == 23 and by_rule["conway_life"]["false_contacts"] == 0 and by_rule["conway_life"]["exact_unperturbed"] == 23
        and by_rule["highlife"]["n"] == 23 and by_rule["highlife"]["false_contacts"] == 0 and by_rule["highlife"]["exact_unperturbed"] == 23
        and by_rule["critters"]["n"] == 12 and by_rule["critters"]["board_size"] == H_SCAT and by_rule["critters"]["false_contacts"] == 0 and by_rule["critters"]["exact_unperturbed"] == 12
    )
    return {"pass": bool(passed), "by_rule": by_rule, "df": df_b0}


# ---------------------------------------------------------------------------
# 3. Phase 1: Fresh [722, 22] Templates, 0/120 Nulls & Exact-Size Bystanders
# ---------------------------------------------------------------------------

def run_phase1(five_rules: list[dict[str, Any]]) -> dict[str, Any]:
    ss = np.random.SeedSequence([722, 22])
    ss_tpl, ss_null = ss.spawn(2)
    shared_droplets = [
        sim7h.make_localized_droplet(64, 64, 20, 0.35, np.random.default_rng(s))
        for s in ss_tpl.spawn(12)
    ]

    templates: dict[str, dict[str, Any]] = {}
    tpl_meta: dict[str, Any] = {}
    for rule in five_rules:
        rid = rule["rule_id"]
        all_vac: list[dict[str, Any]] = []
        for g0 in shared_droplets:
            fg = sim7i.to_foreground_traj(evolve_fast(g0, rule, 160, start_step=0), rule, start_step=0)
            _, vac = sim7j.census_tracks_clean(fg, rule, t_start=40, t_end=160, l_min=32)
            all_vac.extend(vac)
        even_vac = [t for t in all_vac if (int(t["t0_abs"]) & 1) == 0]
        assert len(even_vac) >= 1, f"No template discovered in 12 droplets for {rid}"
        counts = Counter(t["family_id"] for t in even_vac)
        best_fid = min(counts, key=lambda fid: (-counts[fid], fid))
        best = next(t for t in even_vac if t["family_id"] == best_fid)
        templates[rid] = best
        tpl_meta[rid] = {
            "n_vac_tracks_12": len(all_vac),
            "periods_observed": sorted({int(t["period"]) for t in all_vac}),
            "selected_family_id": best["family_id"],
            "selected_period": int(best["period"]),
            "selected_size": int(best["size"]),
            "selected_dr_dc": [int(best["dr"]), int(best["dc"])],
        }

    # 120 fresh independent-source nulls (zero reuse)
    null_rows: list[dict[str, Any]] = []
    ss_wn05, ss_wn15, ss_shuf = ss_null.spawn(3)
    for rep, s in enumerate(ss_wn05.spawn(30)):
        rng = np.random.default_rng(s)
        wn = (rng.random((181, 64, 64)) < 0.05).astype(np.uint8)
        raw_tr = sim7j.detect_composite_solitons_clean(wn, None, t_start=40, t_end=180, l_min=32)
        null_rows.append({"null_type": "white_noise_p005", "source_rule": "iid_0.05", "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": 0})
    for rep, s in enumerate(ss_wn15.spawn(30)):
        rng = np.random.default_rng(s)
        wn = (rng.random((181, 64, 64)) < 0.15).astype(np.uint8)
        raw_tr = sim7j.detect_composite_solitons_clean(wn, None, t_start=40, t_end=180, l_min=32)
        null_rows.append({"null_type": "white_noise_p015", "source_rule": "iid_0.15", "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": 0})

    shuf_rule_seeds = ss_shuf.spawn(len(five_rules))
    for r_idx, rule in enumerate(five_rules):
        rid = rule["rule_id"]
        for rep, s in enumerate(shuf_rule_seeds[r_idx].spawn(12)):
            rng = np.random.default_rng(s)
            g0 = sim7h.make_localized_droplet(64, 64, 20, 0.35, rng)
            fg = sim7i.to_foreground_traj(evolve_fast(g0, rule, 180, start_step=0), rule, start_step=0)
            shuf_fg = fg.copy()
            even_idx = np.arange(0, 181, 2)
            shuf_fg[even_idx] = fg[rng.permutation(even_idx)]
            raw_tr, vac_tr = sim7j.census_tracks_clean(shuf_fg, rule, t_start=40, t_end=180, l_min=32)
            null_rows.append({
                "null_type": "independent_source_frame_shuffled", "source_rule": rid,
                "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": len(vac_tr),
            })

    rules_by_id = {r["rule_id"]: r for r in five_rules}
    b0 = run_exact_size_bystanders(rules_by_id, templates["critters"])
    return {"templates": templates, "tpl_meta": tpl_meta, "null_df": pd.DataFrame(null_rows), "bystanders": b0}


# ---------------------------------------------------------------------------
# 4. Phase 2: 192 x 192 2c-Wrap-Free & Full-Checkerboard-Parity Scattering
# ---------------------------------------------------------------------------

def transverse_shift(b: int, is_diag: bool, step: int, perp_r: int, perp_c: int) -> tuple[int, int]:
    """Full checkerboard-parity transverse shift for diagonal Moore gliders; standard step shift for axial rules."""
    if not is_diag:
        return b * step * perp_r, b * step * perp_c
    k = b // 2
    rem = b & 1
    return (k + rem) * perp_r, k * perp_c


def run_scattering_192(rule: dict[str, Any], template: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    H = W = H_SCAT
    T_SIM = 120
    P = int(template["period"])
    dr_a, dc_a = int(template["dr"]), int(template["dc"])
    step = 2 if rule["is_margolus"] else 1
    is_diag = (dr_a != 0) and (dc_a != 0)
    dl_values = [0, 1] if rule["is_margolus"] else [0, 1, 2, 3]
    req_margin = 4 if is_diag else 3
    init_bmax = 18 if is_diag else 10
    cap_bmax = 26 if is_diag else 16
    b_off_val = 48 if is_diag else 32

    board_a = sim7j.place_soliton_centered(template, rule, H=H, target_tick=24)
    fg_a_full = sim7i.to_foreground_traj(evolve_fast(board_a, rule, T_SIM, start_step=0), rule, start_step=0)
    fg_a = fg_a_full[:97]
    cy_a24, cx_a24 = sim7i._center_of_mass_torus(fg_a[24])

    orbit_lib = sim7j.build_full_orbit_library_H(fg_a, rule, period=P, H=H)

    if dr_a != 0 and dc_a == 0:
        perp_r, perp_c = 0, 1
    elif dr_a == 0 and dc_a != 0:
        perp_r, perp_c = 1, 0
    else:
        perp_r = -1 if dc_a > 0 else 1
        perp_c = 1 if dr_a > 0 else -1

    assignment_rows: list[dict[str, Any]] = []
    unique_classes_map: dict[str, dict[str, Any]] = {}
    truncation_checks: list[dict[str, Any]] = []
    classifier_disagreements = 0
    off_path_false_contacts = 0
    max_mass_err_all = 0
    late_emitted_after_56_count = 0
    head_on_contacts_total = 0

    for angle in (90, 180):
        rot_k = angle // 90
        b_rot = np.ascontiguousarray(np.rot90(board_a, rot_k))
        dr_b, dc_b = dr_a, dc_a
        for _ in range(rot_k):
            dr_b, dc_b = -dc_b, dr_b
        vel_b_ur = int(np.sign(dr_b))
        vel_b_uc = int(np.sign(dc_b))

        fg_b_rot_init = sim7i.to_foreground_traj(evolve_fast(b_rot, rule, max(P, 4), start_step=0), rule, start_step=0)

        for dl in dl_values:
            b_ph = np.ascontiguousarray(fg_b_rot_init[0] if (rule["is_margolus"] and P == 2) else fg_b_rot_init[step * dl])
            fg_b_ph = sim7i.to_foreground_traj(evolve_fast(b_ph, rule, 96, start_step=0), rule, start_step=0)
            cy_b24, cx_b24 = sim7i._center_of_mass_torus(fg_b_ph[24])

            raw_shift_r = cy_a24 - cy_b24
            raw_shift_c = cx_a24 - cx_b24
            if raw_shift_r > H / 2:
                raw_shift_r -= H
            elif raw_shift_r < -H / 2:
                raw_shift_r += H
            if raw_shift_c > W / 2:
                raw_shift_c -= W
            elif raw_shift_c < -W / 2:
                raw_shift_c += W
            center_r = int(round(raw_shift_r / step)) * step
            center_c = int(round(raw_shift_c / step)) * step
            if rule["is_margolus"] and P == 2 and dl == 1:
                center_r += step * vel_b_ur
                center_c += step * vel_b_uc
            b_centered = np.roll(b_ph, (center_r, center_c), axis=(0, 1))

            B_max = init_bmax
            sweep_results: dict[int, dict[str, Any]] = {}
            while True:
                for b in range(-B_max, B_max + 1):
                    if b in sweep_results:
                        continue
                    sr, sc = transverse_shift(b, is_diag, step, perp_r, perp_c)
                    board_b = np.ascontiguousarray(np.roll(b_centered, (sr, sc), axis=(0, 1)))
                    if (board_a & board_b).any():
                        raise RuntimeError(f"Initial t=0 overlap for {rule['rule_id']} angle={angle} dl={dl} b={b}")

                    fg_b_full = sim7i.to_foreground_traj(evolve_fast(board_b, rule, T_SIM, start_step=0), rule, start_step=0)
                    fg_tr_full = sim7i.to_foreground_traj(evolve_fast(board_a | board_b, rule, T_SIM, start_step=0), rule, start_step=0)
                    fg_b = fg_b_full[:97]
                    fg_tr = fg_tr_full[:97]

                    init_m = int(fg_tr[0].sum())
                    if rule["alt_vacuum"]:
                        m_err = max(abs(int(fg_tr_full[t].sum()) - init_m) for t in range(0, T_SIM + 1, 2))
                    else:
                        m_err = max(abs(int(fg_tr_full[t].sum()) - init_m) for t in range(0, T_SIM + 1))
                    if m_err > max_mass_err_all:
                        max_mass_err_all = m_err

                    first_c = -1
                    overlap_ticks = 0
                    dev_ticks = 0
                    for t in range(1, 49):
                        ov = bool((fg_a[t] & fg_b[t]).any())
                        dv = not np.array_equal(fg_tr[t], fg_a[t] | fg_b[t])
                        if ov:
                            overlap_ticks += 1
                        if dv:
                            dev_ticks += 1
                        if (ov or dv) and first_c < 0:
                            first_c = t
                    true_contact = int(first_c > 0)
                    if true_contact and angle == 180:
                        head_on_contacts_total += 1

                    fo = sim7i.classify_late_full_orbits(fg_tr_full, fg_a_full, fg_b_full, orbit_lib, rule, 56, 96)

                    _, vac_late_all = sim7j.census_tracks_clean(fg_tr, rule, t_start=56, t_end=96, l_min=32)
                    aligned_tracks = [
                        tr for tr in vac_late_all
                        if (56 <= int(tr["t0"]) < 56 + int(tr["period"]))
                        and (int(tr["t0"]) + int(tr["span_ticks"]) >= 96 - (int(tr["period"]) - 2))
                    ]
                    late_after_56 = [tr for tr in vac_late_all if int(tr["t0"]) >= 56 + int(tr["period"])]
                    if true_contact and late_after_56 and not aligned_tracks:
                        late_emitted_after_56_count += 1

                    tr_any = int(len(aligned_tracks) >= 1)
                    tr_same_fam = [tr for tr in aligned_tracks if tr["family_id"] == template["family_id"]]
                    t_chk = 56 if int(fg_tr[56].sum()) > 0 else 58
                    tr_pair = int(len(tr_same_fam) >= 2 and (int(fg_tr[t_chk].sum()) == sum(int(tr["size"]) for tr in tr_same_fam[:2])))

                    if tr_any != fo["any_full_orbit"] or tr_pair != fo["exact_full_pair"]:
                        classifier_disagreements += 1

                    n_photons = sim7j.detect_free_1cell_photons(fg_tr, 56, 96)
                    has_photons = int(n_photons >= 1)

                    if not true_contact:
                        channel = "no_contact_exact" if fo["exact_late_superposition"] else "late_contact_after_48"
                    else:
                        if fo["exact_late_superposition"]:
                            channel = "exact_unperturbed_recovery"
                        elif fo["exact_full_pair"]:
                            channel = "exact_full_pair"
                        elif fo["any_full_orbit"]:
                            if has_photons:
                                channel = "single_orbit_plus_1cell_photons"
                            elif fo["residual_type"] == "stationary_periodic_oscillator":
                                channel = "single_orbit_plus_oscillator"
                            else:
                                channel = "single_orbit_plus_recoil_or_debris"
                        else:
                            channel = "dissociation_into_1cell_photons" if has_photons else "annihilation_or_trapping"

                    ckey = (
                        sim7i.canonical_unordered_collision_key(fg_a[first_c - 1], fg_b[first_c - 1], first_c - 1, rule)
                        if true_contact
                        else "no_contact"
                    )

                    sweep_results[b] = {
                        "rule_id": rule["rule_id"], "angle_deg": angle, "dl": dl, "offset_b": b, "arm": "sweep",
                        "true_contact": true_contact, "first_contact_tick": first_c,
                        "overlap_ticks": overlap_ticks, "deviation_ticks": dev_ticks,
                        "exact_late_superposition": fo["exact_late_superposition"],
                        "tracker_any_aligned": tr_any, "tracker_pair_aligned": tr_pair,
                        "full_orbit_any": fo["any_full_orbit"], "full_orbit_pair": fo["exact_full_pair"],
                        "late_emitted_after_56": int(len(late_after_56) >= 1),
                        "n_free_1cell_photons": n_photons, "has_free_1cell_photons": has_photons,
                        "channel": channel, "osc_period": fo["osc_period"], "max_mass_error": m_err,
                        "symmetry_class_key": ckey,
                    }

                contact_bs = [b for b, res in sweep_results.items() if res["true_contact"] == 1]
                if not contact_bs:
                    break
                if (min(contact_bs) - (-B_max) >= req_margin) and (B_max - max(contact_bs) >= req_margin):
                    break
                if B_max >= cap_bmax:
                    break
                B_max += 2

            contact_bs = [b for b, res in sweep_results.items() if res["true_contact"] == 1]
            left_m = (min(contact_bs) - (-B_max)) if contact_bs else B_max
            right_m = (B_max - max(contact_bs)) if contact_bs else B_max
            truncation_checks.append({
                "rule_id": rule["rule_id"], "angle_deg": angle, "dl": dl, "B_max": B_max,
                "n_contacts": len(contact_bs), "left_zero_margin": left_m, "right_zero_margin": right_m,
                "zero_truncation_ok": bool(left_m >= req_margin and right_m >= req_margin),
            })

            for b in range(-B_max, B_max + 1):
                res = sweep_results[b]
                assignment_rows.append(res)
                if res["true_contact"]:
                    ckey = res["symmetry_class_key"]
                    if ckey not in unique_classes_map:
                        unique_classes_map[ckey] = dict(res, n_members=1, member_coords=f"({angle},{dl},{b})")
                    else:
                        prev = unique_classes_map[ckey]
                        assert prev["full_orbit_any"] == res["full_orbit_any"]
                        assert prev["full_orbit_pair"] == res["full_orbit_pair"]
                        assert prev["has_free_1cell_photons"] == res["has_free_1cell_photons"]
                        assert prev["channel"] == res["channel"]
                        prev["n_members"] += 1
                        prev["member_coords"] += f";({angle},{dl},{b})"

            for b_off in (-b_off_val, b_off_val):
                sr, sc = transverse_shift(b_off, is_diag, step, perp_r, perp_c)
                board_b = np.ascontiguousarray(np.roll(b_centered, (sr, sc), axis=(0, 1)))
                fg_b = sim7i.to_foreground_traj(evolve_fast(board_b, rule, 96, start_step=0), rule, start_step=0)
                fg_tr = sim7i.to_foreground_traj(evolve_fast(board_a | board_b, rule, 96, start_step=0), rule, start_step=0)
                tc = int(any((fg_a[t] & fg_b[t]).any() or not np.array_equal(fg_tr[t], fg_a[t] | fg_b[t]) for t in range(1, 49)))
                if tc:
                    off_path_false_contacts += 1
                assignment_rows.append({
                    "rule_id": rule["rule_id"], "angle_deg": angle, "dl": dl, "offset_b": b_off, "arm": "off_path",
                    "true_contact": tc, "first_contact_tick": -1, "overlap_ticks": 0, "deviation_ticks": 0,
                    "exact_late_superposition": int(np.array_equal(fg_tr[56:97], fg_a[56:97] | fg_b[56:97])),
                    "tracker_any_aligned": 1, "tracker_pair_aligned": 1, "full_orbit_any": 1, "full_orbit_pair": 1,
                    "late_emitted_after_56": 0, "n_free_1cell_photons": 0, "has_free_1cell_photons": 0,
                    "channel": "off_path_exact" if not tc else "off_path_contact",
                    "osc_period": -1, "max_mass_error": 0, "symmetry_class_key": "off_path",
                })

    unique_rows = list(unique_classes_map.values())
    n_uniq = len(unique_rows)
    n_uniq_90 = sum(1 for r in unique_rows if r["angle_deg"] == 90)
    n_uniq_180 = sum(1 for r in unique_rows if r["angle_deg"] == 180)
    uniq_any = sum(r["full_orbit_any"] for r in unique_rows)
    uniq_pair = sum(r["full_orbit_pair"] for r in unique_rows)
    uniq_phot = sum(r["has_free_1cell_photons"] for r in unique_rows)
    uniq_channels = Counter(r["channel"] for r in unique_rows)

    rule_summary = {
        "rule_id": rule["rule_id"],
        "board_size": H,
        "template_period_min": P,
        "template_size": int(template["size"]),
        "template_dr_dc": [dr_a, dc_a],
        "n_unique_classes": n_uniq,
        "n_unique_90": n_uniq_90,
        "n_unique_180": n_uniq_180,
        "head_on_ordered_contacts": head_on_contacts_total,
        "unique_any_n": uniq_any,
        "unique_any_rate": float(uniq_any / n_uniq) if n_uniq else 0.0,
        "unique_pair_n": uniq_pair,
        "unique_pair_rate": float(uniq_pair / n_uniq) if n_uniq else 0.0,
        "unique_photon_n": uniq_phot,
        "unique_photon_rate": float(uniq_phot / n_uniq) if n_uniq else 0.0,
        "unique_channel_counts": dict(uniq_channels),
        "all_zero_truncation_ok": all(tc["zero_truncation_ok"] for tc in truncation_checks),
        "off_path_false_contacts": off_path_false_contacts,
        "classifier_disagreements": classifier_disagreements,
        "late_emitted_after_56_count": late_emitted_after_56_count,
        "max_mass_error": max_mass_err_all,
    }
    return assignment_rows, unique_rows, rule_summary


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    five_rules = sim7j.build_five_rules()

    print("[EXP-007k] Certifying 1-cell kinematic radiation channels across all 5 rules...")
    ch1_cert = {r["rule_id"]: sim7j.certify_1cell_ballistic_channel(r) for r in five_rules}

    print("[EXP-007k] Running Phase 1 on fresh seeds [722, 22]: templates, 0/120 nulls, exact-size 58/58 Gate B0+...")
    p1 = run_phase1(five_rules)
    save_json(OUT_DIR / "phase1_templates.json", p1["tpl_meta"])
    p1["null_df"].to_csv(OUT_DIR / "phase1_nulls.csv", index=False)
    p1["bystanders"]["df"].to_csv(OUT_DIR / "phase1_bystanders.csv", index=False)

    null_raw_fp = int(p1["null_df"]["raw_tracks"].sum())
    null_vac_fp = int(p1["null_df"]["vac_tracks"].sum())
    print(f"[EXP-007k] Phase 1 complete: null FPs raw={null_raw_fp}/120, vac={null_vac_fp}/120, Gate B0+={p1['bystanders']['pass']}")

    print("[EXP-007k] Running Phase 2 on 192x192 (2c-wrap-free + full checkerboard diagonal parity)...")
    all_assign: list[dict[str, Any]] = []
    all_unique: list[dict[str, Any]] = []
    scat_sum: dict[str, Any] = {}
    for rule in five_rules:
        rid = rule["rule_id"]
        a_rows, u_rows, r_sum = run_scattering_192(rule, p1["templates"][rid])
        all_assign.extend(a_rows)
        all_unique.extend(u_rows)
        scat_sum[rid] = r_sum
        print(
            f"  -> {rid:16s} (P={r_sum['template_period_min']}): classes={r_sum['n_unique_classes']:2d} "
            f"(90:{r_sum['n_unique_90']},180:{r_sum['n_unique_180']}), "
            f"any={r_sum['unique_any_n']}/{r_sum['n_unique_classes']} ({r_sum['unique_any_rate']:.3f}), "
            f"pair={r_sum['unique_pair_n']}/{r_sum['n_unique_classes']} ({r_sum['unique_pair_rate']:.3f}), "
            f"photons={r_sum['unique_photon_n']}/{r_sum['n_unique_classes']} ({r_sum['unique_photon_rate']:.3f}), "
            f"disagree={r_sum['classifier_disagreements']}, trunc_ok={r_sum['all_zero_truncation_ok']}"
        )

    pd.DataFrame(all_assign).to_csv(OUT_DIR / "phase2_assignments.csv", index=False)
    pd.DataFrame(all_unique).to_csv(OUT_DIR / "phase2_unique_classes.csv", index=False)

    # Evaluate Pre-Registered H046a & H046b Gates
    expected_p = {"critters": 4, "c4comp_1_0_0_3": 2, "c4comp_1_1_0_3": 2, "conway_life": 4, "highlife": 4}
    g1_pmin_ok = all(p1["tpl_meta"][r]["selected_period"] == expected_p[r] for r in expected_p)
    g2_null_ok = (null_raw_fp == 0) and (null_vac_fp == 0)
    g3_b0_ok = bool(p1["bystanders"]["pass"])
    h046a_pass = bool(g1_pmin_ok and g2_null_ok and g3_b0_ok)

    g4_trunc_agree_ok = all(
        s["all_zero_truncation_ok"] and s["off_path_false_contacts"] == 0 and s["classifier_disagreements"] == 0
        for s in scat_sum.values()
    )
    cs = scat_sum["critters"]
    g5_closed_ok = (
        (not ch1_cert["critters"]["is_1cell_ballistic"])
        and cs["max_mass_error"] == 0
        and cs["n_unique_classes"] >= 8
        and cs["unique_photon_rate"] == 0.0
        and cs["unique_any_rate"] >= 0.90
        and cs["unique_pair_rate"] >= 0.50
    )
    s1003 = scat_sum["c4comp_1_0_0_3"]
    s1103 = scat_sum["c4comp_1_1_0_3"]
    g6_open_r2d_ok = (
        ch1_cert["c4comp_1_0_0_3"]["is_1cell_ballistic"]
        and ch1_cert["c4comp_1_1_0_3"]["is_1cell_ballistic"]
        and s1003["max_mass_error"] == 0 and s1103["max_mass_error"] == 0
        and s1003["n_unique_classes"] >= 4 and s1003["head_on_ordered_contacts"] == 0
        and s1003["unique_photon_rate"] == 1.0 and s1003["unique_pair_rate"] == 0.0
        and s1103["n_unique_classes"] >= 6 and s1103["n_unique_180"] >= 2
        and s1103["unique_photon_rate"] == 1.0 and s1103["unique_pair_rate"] == 0.0
    )
    g7_diss_ok = all(
        scat_sum[r]["max_mass_error"] > 0
        and scat_sum[r]["n_unique_classes"] >= 65
        and scat_sum[r]["unique_any_rate"] <= 0.05
        and scat_sum[r]["unique_pair_rate"] == 0.0
        and scat_sum[r]["unique_photon_rate"] == 0.0
        for r in ("conway_life", "highlife")
    )
    h046b_pass = bool(h046a_pass and g4_trunc_agree_ok and g5_closed_ok and g6_open_r2d_ok and g7_diss_ok)

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-007k",
        "elapsed_seconds": round(elapsed, 2),
        "board_size": H_SCAT,
        "kinematic_1cell_channels": ch1_cert,
        "phase1_templates": p1["tpl_meta"],
        "phase1_nulls": {"raw_fp_of_120": null_raw_fp, "vac_fp_of_120": null_vac_fp},
        "phase1_bystanders": {"pass": g3_b0_ok, "by_rule": p1["bystanders"]["by_rule"]},
        "phase2_scattering": scat_sum,
        "gates": {
            "H046a_g1_minimal_period_templates": g1_pmin_ok,
            "H046a_g2_zero_null_fp": g2_null_ok,
            "H046a_g3_exact_size_bystanders": g3_b0_ok,
            "H046a_pass": h046a_pass,
            "H046b_g4_zero_trunc_and_zero_disagree": g4_trunc_agree_ok,
            "H046b_g5_closed_1cell_critters": g5_closed_ok,
            "H046b_g6_open_1cell_and_r2d_transparency": g6_open_r2d_ok,
            "H046b_g7_dissipative_full_parity": g7_diss_ok,
            "H046b_pass": h046b_pass,
        },
    }
    save_json(OUT_DIR / "summary.json", summary)
    save_json(OUT_DIR / "provenance.json", collect_provenance({"experiment": "EXP-007k", "seed_root": [722, 22]}))
    print(f"[EXP-007k] Completed in {elapsed:.2f}s.")
    print(json.dumps(summary["gates"], indent=2))


if __name__ == "__main__":
    main()
