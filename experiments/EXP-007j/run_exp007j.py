"""Run EXP-007j (H045a & H045b): Pre-Registered Test of the Kinematic 1-Cell Radiation-Channel
Mechanism & Clean Minimal-Period Wrap-Free Soliton Scattering Across All 5 Rules.

Pre-registered in experiments/EXP-007j/SPECIFICATION.md (commits 053fffc, 659416b).
"""

from __future__ import annotations

from collections import Counter
import importlib.util
from itertools import combinations
import json
import math
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json

# Import frozen low-level helpers from EXP-007h & EXP-007i
_spec7h = importlib.util.spec_from_file_location("exp007h_sim", ROOT / "experiments" / "EXP-007h" / "run_exp007h.py")
assert _spec7h is not None and _spec7h.loader is not None
sim7h = importlib.util.module_from_spec(_spec7h)
_spec7h.loader.exec_module(sim7h)

_spec7i = importlib.util.spec_from_file_location("exp007i_sim", ROOT / "experiments" / "EXP-007i" / "run_exp007i.py")
assert _spec7i is not None and _spec7i.loader is not None
sim7i = importlib.util.module_from_spec(_spec7i)
_spec7i.loader.exec_module(sim7i)

OUT_DIR = ROOT / "results" / "EXP-007j"
ALLOWED_PERIODS = (2, 4, 6, 8)
MIN_SIZE = 2
MAX_SIZE = 16


# ---------------------------------------------------------------------------
# 1. Five-Rule Panel & Programmatic 1-Cell Kinematic Channel Certification
# ---------------------------------------------------------------------------

def build_five_rules() -> list[dict[str, Any]]:
    all_c4 = {r["rule_id"]: r for r in sim7i.enumerate_all_c4_comp_rules()}
    diss = {r["rule_id"]: r for r in sim7i.build_dissipative_benchmarks()}
    return [
        all_c4["critters"],
        all_c4["c4comp_1_0_0_3"],
        all_c4["c4comp_1_1_0_3"],
        diss["conway_life"],
        diss["highlife"],
    ]


def certify_1cell_ballistic_channel(rule: dict[str, Any]) -> dict[str, Any]:
    """Programmatically certify whether an isolated 1-cell foreground particle propagates ballistically."""
    H = W = 32
    ballistic_parities: list[dict[str, Any]] = []
    for pr in (0, 1):
        for pc in (0, 1):
            g0 = np.zeros((H, W), dtype=np.uint8)
            g0[16 + pr, 16 + pc] = 1
            fg = sim7i.to_foreground_traj(sim7i.evolve_rule(g0, rule, 16, start_step=0), rule, start_step=0)
            # Check whether fg[2] has mass == 1 at a shifted position and repeats cleanly for m = 1..8
            if int(fg[2].sum()) == 1:
                ys, xs = np.nonzero(fg[2])
                dr = ((int(ys[0]) - (16 + pr) + H // 2) % H) - H // 2
                dc = ((int(xs[0]) - (16 + pc) + W // 2) % W) - W // 2
                if dr != 0 or dc != 0:
                    ok = all(np.array_equal(fg[2 * m], np.roll(fg[0], (m * dr, m * dc), axis=(0, 1))) for m in range(1, 9))
                    if ok:
                        ballistic_parities.append({"par_r": pr, "par_c": pc, "dr_per_2": dr, "dc_per_2": dc})
    return {
        "rule_id": rule["rule_id"],
        "is_1cell_ballistic": bool(len(ballistic_parities) > 0),
        "n_ballistic_parities": len(ballistic_parities),
        "ballistic_parities": ballistic_parities,
    }


# ---------------------------------------------------------------------------
# 2. Repaired Minimal-Period, Single-Count Composite Soliton Detector
#    (Restores intermediate-frame claiming + enforces strict minimal period P_min!)
# ---------------------------------------------------------------------------

def verify_vacuum_soliton_min_period(
    mask: np.ndarray,
    r0: int,
    c0: int,
    t0: int,
    period: int,
    dr: int,
    dc: int,
    rule: dict[str, Any],
    box_size: int = 32,
) -> tuple[bool, str]:
    """Verify exact vacuum self-propagation AND enforce strict minimal even period P_min."""
    h, w = mask.shape
    if h >= box_size - 4 or w >= box_size - 4:
        return False, ""
    board = np.zeros((box_size, box_size), dtype=np.uint8)
    base_r = 12 + (r0 & 1)
    base_c = 12 + (c0 & 1)
    board[base_r : base_r + h, base_c : base_c + w] = mask
    if rule["alt_vacuum"] and (t0 & 1):
        board ^= 1
    traj = sim7i.evolve_rule(board, rule, 2 * period, start_step=t0)
    fg = sim7i.to_foreground_traj(traj, rule, start_step=t0)
    expected_1 = np.roll(fg[0], (dr, dc), axis=(0, 1))
    expected_2 = np.roll(fg[0], (2 * dr, 2 * dc), axis=(0, 1))
    if not (np.array_equal(fg[period], expected_1) and np.array_equal(fg[2 * period], expected_2)):
        return False, ""

    # Strict minimal period enforcement: reject if any strictly smaller even divisor p_sub < period self-propagates!
    for p_sub in (2, 4):
        if p_sub < period and (period % p_sub == 0):
            # Check if fg[p_sub] is ANY translation of fg[0] within causal cone [-p_sub..p_sub]^2
            ys0, xs0 = np.nonzero(fg[0])
            yss, xss = np.nonzero(fg[p_sub])
            if yss.size == ys0.size:
                for sr in range(-p_sub, p_sub + 1):
                    for sc in range(-p_sub, p_sub + 1):
                        if np.array_equal(fg[p_sub], np.roll(fg[0], (sr, sc), axis=(0, 1))):
                            return False, ""

    best_sig: tuple[int, int, bytes] | None = None
    for k in range(period):
        frame_k = fg[k]
        ys, xs = np.nonzero(frame_k)
        if ys.size == 0:
            return False, ""
        r_ref, c_ref = int(ys[0]), int(xs[0])
        drs = [((int(pr) - r_ref + box_size // 2) % box_size) - box_size // 2 for pr in ys]
        dcs = [((int(pc) - c_ref + box_size // 2) % box_size) - box_size // 2 for pc in xs]
        min_dr, max_dr = min(drs), max(drs)
        min_dc, max_dc = min(dcs), max(dcs)
        mk = np.zeros((max_dr - min_dr + 1, max_dc - min_dc + 1), dtype=np.uint8)
        for dri, dci in zip(drs, dcs):
            mk[dri - min_dr, dci - min_dc] = 1
        for flip in (False, True):
            base_m = np.fliplr(mk) if flip else mk
            for rot in range(4):
                m_rot = np.ascontiguousarray(np.rot90(base_m, rot))
                sig = (int(m_rot.shape[0]), int(m_rot.shape[1]), m_rot.tobytes())
                if best_sig is None or sig < best_sig:
                    best_sig = sig
    assert best_sig is not None
    return True, f"{best_sig[0]}x{best_sig[1]}:{best_sig[2].hex()}"


def detect_composite_solitons_clean(
    fg_traj: np.ndarray,
    rule: dict[str, Any] | None,
    t_start: int = 40,
    t_end: int | None = None,
    l_min: int = 32,
    periods: tuple[int, ...] = ALLOWED_PERIODS,
    start_step_offset: int = 0,
) -> list[dict[str, Any]]:
    """Clean verify-before-claim, minimal-period, single-count (with intermediate-frame claiming) detector."""
    T_total, H, W = fg_traj.shape
    if t_end is None:
        t_end = T_total - 1
    if t_start & 1:
        t_start += 1
    t_list = list(range(t_start, min(t_end, T_total - 1) + 1, 2))
    n_frames = len(t_list)
    if n_frames < 2:
        return []

    comps_per_frame = [sim7h.extract_isolated_components(fg_traj[t], MIN_SIZE, MAX_SIZE) for t in t_list]
    by_key: list[dict[tuple[int, int, bytes], set[tuple[int, int]]]] = []
    anchors_per_frame: list[list[tuple[int, int]]] = []
    for comps in comps_per_frame:
        d: dict[tuple[int, int, bytes], set[tuple[int, int]]] = {}
        anc: list[tuple[int, int]] = []
        for mask_key, r0, c0, h, w, size, mask in comps:
            d.setdefault(mask_key, set()).add((r0, c0))
            anc.append((r0, c0))
        by_key.append(d)
        anchors_per_frame.append(anc)

    half_h, half_w = H // 2, W // 2
    claimed_nodes: set[tuple[int, int, int]] = set()
    tracks: list[dict[str, Any]] = []
    vac_cache: dict[tuple[bytes, int, int, int, int, int, int, int, int], tuple[bool, str]] = {}

    for P in periods:
        step_idx = P // 2
        eff_l_min = 16 if P == 2 else l_min
        n_intervals = int(math.ceil(eff_l_min / P))
        max_i0 = n_frames - 1 - n_intervals * step_idx
        if max_i0 < 0:
            continue

        for i0 in range(max_i0 + 1):
            for mask_key, r0, c0, h, w, size, mask in comps_per_frame[i0]:
                if (i0, r0, c0) in claimed_nodes:
                    continue
                cand_next = by_key[i0 + step_idx].get(mask_key)
                if not cand_next:
                    continue

                for r1, c1 in cand_next:
                    dr = ((r1 - r0 + half_h) % H) - half_h
                    dc = ((c1 - c0 + half_w) % W) - half_w
                    if (dr == 0 and dc == 0) or max(abs(dr), abs(dc)) > P:
                        continue

                    ok = True
                    for m in range(2, n_intervals + 1):
                        rr = (r0 + m * dr) % H
                        cc = (c0 + m * dc) % W
                        if (rr, cc) not in by_key[i0 + m * step_idx].get(mask_key, ()):
                            ok = False
                            break
                    if not ok:
                        continue

                    if step_idx > 1:
                        for j in range(i0 + 1, i0 + n_intervals * step_idx):
                            if (j - i0) % step_idx == 0:
                                continue
                            frac = (j - i0) / float(step_idx)
                            rexp = (r0 + frac * dr) % H
                            cexp = (c0 + frac * dc) % W
                            found_inter = False
                            for ar, ac in anchors_per_frame[j]:
                                ddr = abs(((ar - rexp + half_h) % H) - half_h)
                                ddc = abs(((ac - cexp + half_w) % W) - half_w)
                                if max(ddr, ddc) <= 3.0:
                                    found_inter = True
                                    break
                            if not found_inter:
                                ok = False
                                break
                    if not ok:
                        continue

                    m_max = n_intervals
                    while i0 + (m_max + 1) * step_idx < n_frames:
                        rr = (r0 + (m_max + 1) * dr) % H
                        cc = (c0 + (m_max + 1) * dc) % W
                        if (rr, cc) in by_key[i0 + (m_max + 1) * step_idx].get(mask_key, ()):
                            m_max += 1
                        else:
                            break

                    nodes = [
                        (i0 + m * step_idx, (r0 + m * dr) % H, (c0 + m * dc) % W)
                        for m in range(m_max + 1)
                    ]
                    if sum(1 for nd in nodes if nd in claimed_nodes) >= 2:
                        continue

                    t0_abs = t_list[i0] + start_step_offset
                    vac_ok = False
                    fam_id = f"raw:{h}x{w}:{mask_key[2].hex()}"
                    if rule is not None:
                        ckey = (mask_key[2], h, w, r0 & 1, c0 & 1, t0_abs & 1, P, dr, dc)
                        if ckey not in vac_cache:
                            vac_cache[ckey] = verify_vacuum_soliton_min_period(mask, r0, c0, t0_abs, P, dr, dc, rule)
                        vac_ok, fam_id_v = vac_cache[ckey]
                        if not vac_ok:
                            continue  # Verify BEFORE claiming!
                        fam_id = fam_id_v

                    # Claim checkpoint nodes AND intermediate even-frame nodes (restores exact 1x glider counting!)
                    for nd in nodes:
                        claimed_nodes.add(nd)
                    if step_idx > 1:
                        for j in range(i0 + 1, i0 + m_max * step_idx):
                            if (j - i0) % step_idx == 0:
                                continue
                            frac = (j - i0) / float(step_idx)
                            rexp = (r0 + frac * dr) % H
                            cexp = (c0 + frac * dc) % W
                            for ar, ac in anchors_per_frame[j]:
                                ddr = abs(((ar - rexp + half_h) % H) - half_h)
                                ddc = abs(((ac - cexp + half_w) % W) - half_w)
                                if max(ddr, ddc) <= 3.0:
                                    claimed_nodes.add((j, ar, ac))

                    tracks.append({
                        "t0": t_list[i0],
                        "t0_abs": t0_abs,
                        "period": P,
                        "dr": dr,
                        "dc": dc,
                        "r0": r0,
                        "c0": c0,
                        "size": size,
                        "mask": mask.copy(),
                        "span_ticks": m_max * P,
                        "vacuum_verified": bool(vac_ok),
                        "family_id": fam_id,
                    })
                    break
    return tracks


def census_tracks_clean(fg: np.ndarray, rule: dict[str, Any], t_start: int = 40, t_end: int | None = None, l_min: int = 32) -> tuple[list, list]:
    raw = detect_composite_solitons_clean(fg, None, t_start=t_start, t_end=t_end, l_min=l_min)
    vac = detect_composite_solitons_clean(fg, rule, t_start=t_start, t_end=t_end, l_min=l_min)
    return raw, vac


# ---------------------------------------------------------------------------
# 3. Free 1-Cell Ballistic Photon Detector (Direct Radiation-Channel Measurement)
# ---------------------------------------------------------------------------

def _extract_isolated_1cells(fg: np.ndarray) -> set[tuple[int, int]]:
    """Return all (r, c) where fg[r, c] == 1 and all 8 Moore neighbors are 0."""
    H, W = fg.shape
    ys, xs = np.nonzero(fg)
    out: set[tuple[int, int]] = set()
    for r, c in zip(ys.tolist(), xs.tolist()):
        isolated = True
        for dr in (-1, 0, 1):
            nr = (r + dr) % H
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                if fg[nr, (c + dc) % W]:
                    isolated = False
                    break
            if not isolated:
                break
        if isolated:
            out.add((r, c))
    return out


def detect_free_1cell_photons(fg_traj: np.ndarray, late_start: int = 56, late_end: int = 96) -> int:
    """Count isolated 1-cell ballistic particles translating cleanly at nonzero velocity across every even tick in [late_start..late_end]."""
    H, W = fg_traj.shape[1], fg_traj.shape[2]
    even_frames = list(range(late_start, late_end + 1, 2))
    iso_sets = [_extract_isolated_1cells(fg_traj[t]) for t in even_frames]
    if not iso_sets[0]:
        return 0
    n_steps = len(even_frames) - 1  # 20 intervals = 40 ticks
    found = 0
    for r0, c0 in iso_sets[0]:
        matched = False
        for dr in (-2, -1, 0, 1, 2):
            for dc in (-2, -1, 0, 1, 2):
                if dr == 0 and dc == 0:
                    continue
                if all(((r0 + m * dr) % H, (c0 + m * dc) % W) in iso_sets[m] for m in range(1, n_steps + 1)):
                    found += 1
                    matched = True
                    break
            if matched:
                break
    return found


# ---------------------------------------------------------------------------
# 4. Full-Orbit Library & Scattering Helpers on 128 x 128 Wrap-Free Torus
# ---------------------------------------------------------------------------

def build_full_orbit_library_H(orbit_a: np.ndarray, rule: dict[str, Any], period: int, H: int) -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    step = 2 if rule["is_margolus"] else 1
    flips = (False, True) if rule["is_d4"] else (False,)
    orbits: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []
    seen_keys: set[bytes] = set()
    for p in range(0, period, step):
        seg = orbit_a[p : p + 41]
        for flip in flips:
            base = np.flip(seg, axis=2) if flip else seg
            for k in range(4):
                rot = np.ascontiguousarray(np.rot90(base, k, axes=(1, 2)))
                t_idx, y_idx, x_idx = np.nonzero(rot)
                if t_idx.size == 0:
                    continue
                k_sig = np.stack([t_idx, (y_idx - y_idx[0]) % H, (x_idx - x_idx[0]) % H]).tobytes()
                if k_sig not in seen_keys:
                    seen_keys.add(k_sig)
                    orbits.append((t_idx.astype(np.int32), y_idx.astype(np.int32), x_idx.astype(np.int32)))
    return orbits


def place_soliton_centered(template: dict[str, Any], rule: dict[str, Any], H: int = 128, target_tick: int = 24) -> np.ndarray:
    W = H
    mask = template["mask"]
    P = int(template["period"])
    dr, dc = int(template["dr"]), int(template["dc"])
    par_r = int(template["r0"]) & 1
    par_c = int(template["c0"]) & 1

    ys_m, xs_m = np.nonzero(mask)
    com_r_rel = float(np.mean(ys_m))
    com_c_rel = float(np.mean(xs_m))
    k_per = target_tick / float(P)
    r_raw = int(round(H / 2.0 - k_per * dr - com_r_rel))
    c_raw = int(round(W / 2.0 - k_per * dc - com_c_rel))

    if rule["is_margolus"]:
        if (r_raw & 1) != par_r:
            r_raw += 1
        if (c_raw & 1) != par_c:
            c_raw += 1

    board = np.zeros((H, W), dtype=np.uint8)
    for r_off, c_off in zip(ys_m, xs_m):
        board[(r_raw + int(r_off)) % H, (c_raw + int(c_off)) % W] = 1

    fg = sim7i.to_foreground_traj(sim7i.evolve_rule(board, rule, 96, start_step=0), rule, start_step=0)
    assert np.array_equal(fg[P], np.roll(fg[0], (dr, dc), axis=(0, 1))), f"Placement check failed for {rule['rule_id']}"
    assert np.array_equal(fg[96], np.roll(fg[0], ((96 // P) * dr, (96 // P) * dc), axis=(0, 1)))
    return board


# ---------------------------------------------------------------------------
# 5. Phase 1: Minimal-Period Templates, 0/120 Fresh Nulls, 58/58 Bystanders
# ---------------------------------------------------------------------------

def run_phase1(five_rules: list[dict[str, Any]]) -> dict[str, Any]:
    ss = np.random.SeedSequence([721, 22])
    ss_tpl, ss_null = ss.spawn(2)
    tpl_seeds = ss_tpl.spawn(12)
    shared_droplets = [
        sim7h.make_localized_droplet(64, 64, 20, 0.35, np.random.default_rng(s))
        for s in tpl_seeds
    ]

    templates: dict[str, dict[str, Any]] = {}
    tpl_meta: dict[str, Any] = {}
    for rule in five_rules:
        rid = rule["rule_id"]
        all_vac: list[dict[str, Any]] = []
        for g0 in shared_droplets:
            fg = sim7i.to_foreground_traj(sim7i.evolve_rule(g0, rule, 160, start_step=0), rule, start_step=0)
            _, vac = census_tracks_clean(fg, rule, t_start=40, t_end=160, l_min=32)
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

    # Fresh independent-source null suite: 60 white noise + 60 shuffles (12 per rule, zero reuse!)
    null_rows: list[dict[str, Any]] = []
    ss_wn05, ss_wn15, ss_shuf = ss_null.spawn(3)
    for rep, s in enumerate(ss_wn05.spawn(30)):
        rng = np.random.default_rng(s)
        wn = (rng.random((181, 64, 64)) < 0.05).astype(np.uint8)
        raw_tr = detect_composite_solitons_clean(wn, None, t_start=40, t_end=180, l_min=32)
        null_rows.append({"null_type": "white_noise_p005", "source_rule": "iid_0.05", "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": 0})
    for rep, s in enumerate(ss_wn15.spawn(30)):
        rng = np.random.default_rng(s)
        wn = (rng.random((181, 64, 64)) < 0.15).astype(np.uint8)
        raw_tr = detect_composite_solitons_clean(wn, None, t_start=40, t_end=180, l_min=32)
        null_rows.append({"null_type": "white_noise_p015", "source_rule": "iid_0.15", "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": 0})

    shuf_rule_seeds = ss_shuf.spawn(len(five_rules))
    for r_idx, rule in enumerate(five_rules):
        rid = rule["rule_id"]
        for rep, s in enumerate(shuf_rule_seeds[r_idx].spawn(12)):
            rng = np.random.default_rng(s)
            g0 = sim7h.make_localized_droplet(64, 64, 20, 0.35, rng)
            fg = sim7i.to_foreground_traj(sim7i.evolve_rule(g0, rule, 180, start_step=0), rule, start_step=0)
            shuf_fg = fg.copy()
            even_idx = np.arange(0, 181, 2)
            shuf_fg[even_idx] = fg[rng.permutation(even_idx)]
            raw_tr, vac_tr = census_tracks_clean(shuf_fg, rule, t_start=40, t_end=180, l_min=32)
            null_rows.append({
                "null_type": "independent_source_frame_shuffled",
                "source_rule": rid,
                "rep": rep,
                "raw_tracks": len(raw_tr),
                "vac_tracks": len(vac_tr),
            })

    # Gate B0+ (23 Life + 23 HighLife + 12 Critters on 128x128)
    rules_by_id = {r["rule_id"]: r for r in five_rules}
    b0 = sim7i.run_multirule_bystander_gate_b0_plus(rules_by_id, templates["critters"])

    return {
        "templates": templates,
        "tpl_meta": tpl_meta,
        "null_df": pd.DataFrame(null_rows),
        "bystanders": b0,
    }


# ---------------------------------------------------------------------------
# 6. Phase 2: Centered Wrap-Free 128x128 Scattering Census Across All 5 Rules
# ---------------------------------------------------------------------------

def run_scattering_128(rule: dict[str, Any], template: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    H = W = 128
    T_SIM = 120
    P = int(template["period"])
    dr_a, dc_a = int(template["dr"]), int(template["dc"])
    step = 2 if rule["is_margolus"] else 1
    dl_values = [0, 1] if rule["is_margolus"] else [0, 1, 2, 3]

    board_a = place_soliton_centered(template, rule, H=H, target_tick=24)
    fg_a_full = sim7i.to_foreground_traj(sim7i.evolve_rule(board_a, rule, T_SIM, start_step=0), rule, start_step=0)
    fg_a = fg_a_full[:97]
    cy_a24, cx_a24 = sim7i._center_of_mass_torus(fg_a[24])

    orbit_lib = build_full_orbit_library_H(fg_a, rule, period=P, H=H)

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

    for angle in (90, 180):
        rot_k = angle // 90
        b_rot = np.ascontiguousarray(np.rot90(board_a, rot_k))
        # Determine B's unit velocity direction for P_min=2 longitudinal parity shift
        # rot90 k times maps (dr, dc) -> (-dc, dr) per CCW step
        dr_b, dc_b = dr_a, dc_a
        for _ in range(rot_k):
            dr_b, dc_b = -dc_b, dr_b
        vel_b_ur = int(np.sign(dr_b))
        vel_b_uc = int(np.sign(dc_b))

        fg_b_rot_init = sim7i.to_foreground_traj(sim7i.evolve_rule(b_rot, rule, max(P, 4), start_step=0), rule, start_step=0)

        for dl in dl_values:
            if rule["is_margolus"] and P == 2:
                # Speed-c P_min=2 Margolus rule: center first, then apply longitudinal offset 2*dl along B's velocity
                b_ph = np.ascontiguousarray(fg_b_rot_init[0])
            else:
                b_ph = np.ascontiguousarray(fg_b_rot_init[step * dl])

            fg_b_ph = sim7i.to_foreground_traj(sim7i.evolve_rule(b_ph, rule, 96, start_step=0), rule, start_step=0)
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

            B_max = 10
            sweep_results: dict[int, dict[str, Any]] = {}
            while True:
                for b in range(-B_max, B_max + 1):
                    if b in sweep_results:
                        continue
                    board_b = np.ascontiguousarray(np.roll(b_centered, (b * step * perp_r, b * step * perp_c), axis=(0, 1)))
                    if (board_a & board_b).any():
                        raise RuntimeError(f"Initial t=0 overlap for {rule['rule_id']} angle={angle} dl={dl} b={b}")

                    fg_b_full = sim7i.to_foreground_traj(sim7i.evolve_rule(board_b, rule, T_SIM, start_step=0), rule, start_step=0)
                    fg_tr_full = sim7i.to_foreground_traj(sim7i.evolve_rule(board_a | board_b, rule, T_SIM, start_step=0), rule, start_step=0)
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

                    # Co-primary Classifier 2: Decoupled tracker-free full-orbit verifier on [56..96]
                    fo = sim7i.classify_late_full_orbits(fg_tr_full, fg_a_full, fg_b_full, orbit_lib, rule, 56, 96)

                    # Co-primary Classifier 1: Aligned minimal-period single-count tracker on [56..96]
                    _, vac_late_all = census_tracks_clean(fg_tr, rule, t_start=56, t_end=96, l_min=32)
                    # Unbroken window criterion: starts in first period [56, 56+P) AND persists to >= 96 - (P - 2)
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
                    # Pair check: two distinct aligned same-family tracks whose mass equals late board mass at t=56 (or t=58)
                    t_chk = 56 if int(fg_tr[56].sum()) > 0 else 58
                    tr_pair = int(len(tr_same_fam) >= 2 and (int(fg_tr[t_chk].sum()) == sum(int(tr["size"]) for tr in tr_same_fam[:2])))

                    if tr_any != fo["any_full_orbit"] or tr_pair != fo["exact_full_pair"]:
                        classifier_disagreements += 1

                    # Direct measurement of free 1-cell ballistic photons in [56..96]
                    n_photons = detect_free_1cell_photons(fg_tr, 56, 96)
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
                        "rule_id": rule["rule_id"],
                        "angle_deg": angle,
                        "dl": dl,
                        "offset_b": b,
                        "arm": "sweep",
                        "true_contact": true_contact,
                        "first_contact_tick": first_c,
                        "overlap_ticks": overlap_ticks,
                        "deviation_ticks": dev_ticks,
                        "exact_late_superposition": fo["exact_late_superposition"],
                        "tracker_any_aligned": tr_any,
                        "tracker_pair_aligned": tr_pair,
                        "full_orbit_any": fo["any_full_orbit"],
                        "full_orbit_pair": fo["exact_full_pair"],
                        "late_emitted_after_56": int(len(late_after_56) >= 1),
                        "n_free_1cell_photons": n_photons,
                        "has_free_1cell_photons": has_photons,
                        "channel": channel,
                        "osc_period": fo["osc_period"],
                        "max_mass_error": m_err,
                        "symmetry_class_key": ckey,
                    }

                contact_bs = [b for b, res in sweep_results.items() if res["true_contact"] == 1]
                if not contact_bs:
                    break
                if (min(contact_bs) - (-B_max) >= 3) and (B_max - max(contact_bs) >= 3):
                    break
                if B_max >= 16:
                    break
                B_max += 2

            contact_bs = [b for b, res in sweep_results.items() if res["true_contact"] == 1]
            left_m = (min(contact_bs) - (-B_max)) if contact_bs else B_max
            right_m = (B_max - max(contact_bs)) if contact_bs else B_max
            truncation_checks.append({
                "rule_id": rule["rule_id"], "angle_deg": angle, "dl": dl, "B_max": B_max,
                "n_contacts": len(contact_bs), "left_zero_margin": left_m, "right_zero_margin": right_m,
                "zero_truncation_ok": bool(left_m >= 3 and right_m >= 3),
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

            # 2 off_path controls at b = +-28
            for b_off in (-28, 28):
                board_b = np.ascontiguousarray(np.roll(b_centered, (b_off * step * perp_r, b_off * step * perp_c), axis=(0, 1)))
                fg_b = sim7i.to_foreground_traj(sim7i.evolve_rule(board_b, rule, 96, start_step=0), rule, start_step=0)
                fg_tr = sim7i.to_foreground_traj(sim7i.evolve_rule(board_a | board_b, rule, 96, start_step=0), rule, start_step=0)
                tc = int(any((fg_a[t] & fg_b[t]).any() or not np.array_equal(fg_tr[t], fg_a[t] | fg_b[t]) for t in range(1, 49)))
                if tc:
                    off_path_false_contacts += 1
                assignment_rows.append({
                    "rule_id": rule["rule_id"], "angle_deg": angle, "dl": dl, "offset_b": b_off,
                    "arm": "off_path", "true_contact": tc, "first_contact_tick": -1,
                    "overlap_ticks": 0, "deviation_ticks": 0,
                    "exact_late_superposition": int(np.array_equal(fg_tr[56:97], fg_a[56:97] | fg_b[56:97])),
                    "tracker_any_aligned": 1, "tracker_pair_aligned": 1, "full_orbit_any": 1, "full_orbit_pair": 1,
                    "late_emitted_after_56": 0, "n_free_1cell_photons": 0, "has_free_1cell_photons": 0,
                    "channel": "off_path_exact" if not tc else "off_path_contact",
                    "osc_period": -1, "max_mass_error": 0, "symmetry_class_key": "off_path",
                })

    unique_rows = list(unique_classes_map.values())
    n_uniq = len(unique_rows)
    uniq_any = sum(r["full_orbit_any"] for r in unique_rows)
    uniq_pair = sum(r["full_orbit_pair"] for r in unique_rows)
    uniq_phot = sum(r["has_free_1cell_photons"] for r in unique_rows)
    uniq_channels = Counter(r["channel"] for r in unique_rows)

    rule_summary = {
        "rule_id": rule["rule_id"],
        "template_period_min": P,
        "template_size": int(template["size"]),
        "template_dr_dc": [dr_a, dc_a],
        "n_unique_classes": n_uniq,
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
    five_rules = build_five_rules()

    print("[EXP-007j] Certifying 1-cell kinematic radiation channels across all 5 rules...")
    ch1_cert = {r["rule_id"]: certify_1cell_ballistic_channel(r) for r in five_rules}
    for rid, c in ch1_cert.items():
        print(f"  1-cell channel {rid:16s}: ballistic={c['is_1cell_ballistic']} ({c['n_ballistic_parities']}/4 parities)")

    print("[EXP-007j] Running Phase 1: minimal-period templates, 120 fresh nulls, 58/58 Gate B0+ bystanders...")
    p1 = run_phase1(five_rules)
    save_json(OUT_DIR / "phase1_templates.json", p1["tpl_meta"])
    p1["null_df"].to_csv(OUT_DIR / "phase1_nulls.csv", index=False)
    p1["bystanders"]["df"].to_csv(OUT_DIR / "phase1_bystanders.csv", index=False)

    null_raw_fp = int(p1["null_df"]["raw_tracks"].sum())
    null_vac_fp = int(p1["null_df"]["vac_tracks"].sum())
    print(f"[EXP-007j] Phase 1 complete: null FPs raw={null_raw_fp}/120, vac={null_vac_fp}/120, Gate B0+={p1['bystanders']['gate_b0_plus_pass']}")

    print("[EXP-007j] Running Phase 2: wrap-free 128x128 centered complete scattering across all 5 rules...")
    all_assign: list[dict[str, Any]] = []
    all_unique: list[dict[str, Any]] = []
    scat_sum: dict[str, Any] = {}
    for rule in five_rules:
        rid = rule["rule_id"]
        a_rows, u_rows, r_sum = run_scattering_128(rule, p1["templates"][rid])
        all_assign.extend(a_rows)
        all_unique.extend(u_rows)
        scat_sum[rid] = r_sum
        print(
            f"  -> {rid:16s} (P={r_sum['template_period_min']}): classes={r_sum['n_unique_classes']:2d}, "
            f"any={r_sum['unique_any_n']}/{r_sum['n_unique_classes']} ({r_sum['unique_any_rate']:.3f}), "
            f"pair={r_sum['unique_pair_n']}/{r_sum['n_unique_classes']} ({r_sum['unique_pair_rate']:.3f}), "
            f"photons={r_sum['unique_photon_n']}/{r_sum['n_unique_classes']} ({r_sum['unique_photon_rate']:.3f}), "
            f"disagree={r_sum['classifier_disagreements']}, trunc_ok={r_sum['all_zero_truncation_ok']}"
        )

    pd.DataFrame(all_assign).to_csv(OUT_DIR / "phase2_assignments.csv", index=False)
    pd.DataFrame(all_unique).to_csv(OUT_DIR / "phase2_unique_classes.csv", index=False)

    # Evaluate Pre-Registered H045a & H045b Gates
    expected_p = {"critters": 4, "c4comp_1_0_0_3": 2, "c4comp_1_1_0_3": 2, "conway_life": 4, "highlife": 4}
    g1_pmin_ok = all(p1["tpl_meta"][r]["selected_period"] == expected_p[r] for r in expected_p)
    g2_null_ok = (null_raw_fp == 0) and (null_vac_fp == 0)
    g3_b0_ok = bool(p1["bystanders"]["gate_b0_plus_pass"])
    h045a_pass = bool(g1_pmin_ok and g2_null_ok and g3_b0_ok)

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
    g6_open_ok = all(
        ch1_cert[r]["is_1cell_ballistic"]
        and scat_sum[r]["max_mass_error"] == 0
        and scat_sum[r]["n_unique_classes"] >= 6
        and scat_sum[r]["unique_photon_rate"] >= 0.80
        and scat_sum[r]["unique_pair_rate"] <= 0.10
        for r in ("c4comp_1_0_0_3", "c4comp_1_1_0_3")
    )
    g7_diss_ok = all(
        scat_sum[r]["max_mass_error"] > 0
        and scat_sum[r]["n_unique_classes"] >= 40
        and scat_sum[r]["unique_any_rate"] <= 0.05
        and scat_sum[r]["unique_pair_rate"] == 0.0
        for r in ("conway_life", "highlife")
    )
    h045b_pass = bool(h045a_pass and g4_trunc_agree_ok and g5_closed_ok and g6_open_ok and g7_diss_ok)

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-007j",
        "elapsed_seconds": round(elapsed, 2),
        "kinematic_1cell_channels": ch1_cert,
        "phase1_templates": p1["tpl_meta"],
        "phase1_nulls": {"raw_fp_of_120": null_raw_fp, "vac_fp_of_120": null_vac_fp},
        "phase1_bystanders": {"pass": g3_b0_ok, "by_rule": p1["bystanders"]["by_rule"]},
        "phase2_scattering": scat_sum,
        "gates": {
            "H045a_g1_minimal_period_templates": g1_pmin_ok,
            "H045a_g2_zero_null_fp": g2_null_ok,
            "H045a_g3_multirule_bystanders": g3_b0_ok,
            "H045a_pass": h045a_pass,
            "H045b_g4_zero_trunc_and_zero_disagree": g4_trunc_agree_ok,
            "H045b_g5_closed_1cell_critters": g5_closed_ok,
            "H045b_g6_open_1cell_photon_dissociation": g6_open_ok,
            "H045b_g7_dissipative_benchmarks": g7_diss_ok,
            "H045b_pass": h045b_pass,
        },
    }
    save_json(OUT_DIR / "summary.json", summary)
    save_json(OUT_DIR / "provenance.json", collect_provenance({"experiment": "EXP-007j", "seed_root": [721, 22]}))
    print(f"[EXP-007j] Completed in {elapsed:.2f}s.")
    print(json.dumps(summary["gates"], indent=2))


if __name__ == "__main__":
    main()
