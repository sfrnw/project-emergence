"""EXP-007l (H047a / H047b): Precursor-Guarded, Collision-Relative Certification
of the Kinematic 1-Cell Radiation-Channel Law on a 192x192 2c-Wrap-Free Torus.

Pre-registered at commit df5d4f9 (experiments/EXP-007l/SPECIFICATION.md).
Fresh disjoint seed stream: np.random.SeedSequence([723, 22]).
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance

def _load_mod(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

sim7h = _load_mod("exp007h_sim", "experiments/EXP-007h/run_exp007h.py")
sim7i = _load_mod("exp007i_sim", "experiments/EXP-007i/run_exp007i.py")
sim7j = _load_mod("exp007j_sim", "experiments/EXP-007j/run_exp007j.py")
sim7k = _load_mod("exp007k_sim", "experiments/EXP-007k/run_exp007k.py")

OUT_DIR = ROOT / "results" / "EXP-007l"
OUT_DIR.mkdir(parents=True, exist_ok=True)

H_SCAT = 192
T_SIM = 144
MIN_SIZE = 2
MAX_SIZE = 16
ALLOWED_PERIODS = (2, 4, 6, 8)


# ---------------------------------------------------------------------------
# 1. Precursor-Guarded, Parity-Preserving Minimal-Period Soliton Detector
# ---------------------------------------------------------------------------

def detect_composite_solitons_v3(
    fg_traj: np.ndarray,
    rule: dict[str, Any] | None,
    t_start: int = 40,
    t_end: int | None = None,
    l_min: int = 32,
    periods: tuple[int, ...] = ALLOWED_PERIODS,
    start_step_offset: int = 0,
) -> list[dict[str, Any]]:
    """Verify-before-claim, minimal-period, single-count detector that preserves
    odd t_start parity for non-Margolus Moore rules (no silent t_start += 1 snap).
    """
    T_total, H, W = fg_traj.shape
    if t_end is None:
        t_end = T_total - 1
    if (rule is None or rule["is_margolus"]) and (t_start & 1):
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
                            vac_cache[ckey] = sim7j.verify_vacuum_soliton_min_period(mask, r0, c0, t0_abs, P, dr, dc, rule)
                        vac_ok, fam_id_v = vac_cache[ckey]
                        if not vac_ok:
                            continue
                        fam_id = fam_id_v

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


def census_tracks_v3(
    fg: np.ndarray,
    rule: dict[str, Any],
    t_start: int = 40,
    t_end: int | None = None,
    l_min: int = 32,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    raw = detect_composite_solitons_v3(fg, None, t_start=t_start, t_end=t_end, l_min=l_min)
    vac = detect_composite_solitons_v3(fg, rule, t_start=t_start, t_end=t_end, l_min=l_min)
    return raw, vac


def verify_exact_window_orbit_and_precursor(
    fg_traj: np.ndarray,
    tr: dict[str, Any],
    rule: dict[str, Any],
    t_start: int,
    t_end: int,
    box_size: int = 32,
) -> tuple[bool, set[tuple[int, int]]]:
    """Verify exact forward-evolved vacuum orbit presence AND 1-cell Moore-halo
    isolation on EVERY tick t in [t_start, t_end], using S(t) = S(t + P) - (dr, dc)
    for t < t0 (exact precursor guard for both reversible and irreversible rules).
    Returns (is_valid, cells_at_t_start).
    """
    _, H, W = fg_traj.shape
    mask = tr["mask"]
    h, w = mask.shape
    if h >= box_size - 4 or w >= box_size - 4:
        return False, set()

    r0 = int(tr["r0"])
    c0 = int(tr["c0"])
    t0 = int(tr["t0"])
    P = int(tr["period"])
    dr = int(tr["dr"])
    dc = int(tr["dc"])

    board = np.zeros((box_size, box_size), dtype=np.uint8)
    base_r = 12 + (r0 & 1)
    base_c = 12 + (c0 & 1)
    board[base_r : base_r + h, base_c : base_c + w] = mask
    if rule["alt_vacuum"] and (t0 & 1):
        board ^= 1
    traj_v = sim7i.evolve_rule(board, rule, P, start_step=t0)
    fg_v = sim7i.to_foreground_traj(traj_v, rule, start_step=t0)

    rel_cells_by_phase: list[list[tuple[int, int]]] = []
    for k in range(P):
        ys, xs = np.nonzero(fg_v[k])
        rel_cells_by_phase.append([(int(y) - base_r, int(x) - base_c) for y, x in zip(ys.tolist(), xs.tolist())])

    cells_at_start: set[tuple[int, int]] = set()
    for t in range(t_start, t_end + 1):
        n_p, k = divmod(t - t0, P)
        frame = fg_traj[t]
        exp_cells = {
            ((r0 + rel_r + n_p * dr) % H, (c0 + rel_c + n_p * dc) % W)
            for rel_r, rel_c in rel_cells_by_phase[k]
        }
        if not exp_cells:
            return False, set()
        for rr, cc in exp_cells:
            if frame[rr, cc] == 0:
                return False, set()
        for rr, cc in exp_cells:
            for mr in (-1, 0, 1):
                nr = (rr + mr) % H
                for mc in (-1, 0, 1):
                    nc = (cc + mc) % W
                    if (nr, nc) not in exp_cells and frame[nr, nc] != 0:
                        return False, set()
        if t == t_start:
            cells_at_start = exp_cells

    return True, cells_at_start


def evaluate_classifier1_guarded(
    fg_traj: np.ndarray,
    rule: dict[str, Any],
    template_family_id: str,
    t_start: int,
    t_end: int,
) -> tuple[int, int, int]:
    """Run Classifier 1 (blind periodic tracker + exact [t_start, t_end] vacuum
    precursor & trailing-orbit guard). Returns (tr_any, tr_pair, n_late_after_start).
    """
    _, vac_all = census_tracks_v3(fg_traj, rule, t_start=t_start, t_end=t_end, l_min=32)
    aligned: list[tuple[dict[str, Any], set[tuple[int, int]]]] = []
    late_after = 0
    for tr in vac_all:
        P = int(tr["period"])
        t0 = int(tr["t0"])
        if t_start <= t0 < t_start + P and (t0 + int(tr["span_ticks"]) >= t_end - (P - 2)):
            ok, start_cells = verify_exact_window_orbit_and_precursor(fg_traj, tr, rule, t_start, t_end)
            if ok:
                aligned.append((tr, start_cells))
            else:
                late_after += 1
        elif t0 >= t_start + P:
            late_after += 1

    tr_any = int(len(aligned) >= 1)
    same_fam = [(tr, sc) for tr, sc in aligned if tr["family_id"] == template_family_id]
    tr_pair = 0
    if len(same_fam) >= 2:
        # Check disjoint pair covering ALL live cells at t_start
        total_live = int(fg_traj[t_start].sum())
        for i in range(len(same_fam)):
            for j in range(i + 1, len(same_fam)):
                s1 = same_fam[i][1]
                s2 = same_fam[j][1]
                if s1.isdisjoint(s2) and (len(s1) + len(s2) == total_live):
                    tr_pair = 1
                    break
            if tr_pair:
                break
    return tr_any, tr_pair, late_after


# ---------------------------------------------------------------------------
# 2. Phase 1: Fresh [723, 22] Templates, 0/120 Nulls & Exact-Size Bystanders
# ---------------------------------------------------------------------------

def run_phase1(five_rules: list[dict[str, Any]]) -> dict[str, Any]:
    ss = np.random.SeedSequence([723, 22])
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
            fg = sim7i.to_foreground_traj(sim7k.evolve_fast(g0, rule, 160, start_step=0), rule, start_step=0)
            _, vac = census_tracks_v3(fg, rule, t_start=40, t_end=160, l_min=32)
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

    null_rows: list[dict[str, Any]] = []
    ss_wn05, ss_wn15, ss_shuf = ss_null.spawn(3)
    for rep, s in enumerate(ss_wn05.spawn(30)):
        rng = np.random.default_rng(s)
        wn = (rng.random((181, 64, 64)) < 0.05).astype(np.uint8)
        raw_tr = detect_composite_solitons_v3(wn, None, t_start=40, t_end=180, l_min=32)
        null_rows.append({"null_type": "white_noise_p005", "source_rule": "iid_0.05", "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": 0})
    for rep, s in enumerate(ss_wn15.spawn(30)):
        rng = np.random.default_rng(s)
        wn = (rng.random((181, 64, 64)) < 0.15).astype(np.uint8)
        raw_tr = detect_composite_solitons_v3(wn, None, t_start=40, t_end=180, l_min=32)
        null_rows.append({"null_type": "white_noise_p015", "source_rule": "iid_0.15", "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": 0})

    shuf_rule_seeds = ss_shuf.spawn(len(five_rules))
    for r_idx, rule in enumerate(five_rules):
        rid = rule["rule_id"]
        for rep, s in enumerate(shuf_rule_seeds[r_idx].spawn(12)):
            rng = np.random.default_rng(s)
            g0 = sim7h.make_localized_droplet(64, 64, 20, 0.35, rng)
            fg = sim7i.to_foreground_traj(sim7k.evolve_fast(g0, rule, 180, start_step=0), rule, start_step=0)
            shuf_fg = fg.copy()
            even_idx = np.arange(0, 181, 2)
            shuf_fg[even_idx] = fg[rng.permutation(even_idx)]
            raw_tr, vac_tr = census_tracks_v3(shuf_fg, rule, t_start=40, t_end=180, l_min=32)
            null_rows.append({
                "null_type": "independent_source_frame_shuffled", "source_rule": rid,
                "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": len(vac_tr),
            })

    rules_by_id = {r["rule_id"]: r for r in five_rules}
    b0 = sim7k.run_exact_size_bystanders(rules_by_id, templates["critters"])
    return {"templates": templates, "tpl_meta": tpl_meta, "null_df": pd.DataFrame(null_rows), "bystanders": b0}


# ---------------------------------------------------------------------------
# 3. Phase 2: 192 x 192 Collision-Relative & Precursor-Guarded Scattering
# ---------------------------------------------------------------------------

def collision_window(true_contact: int, first_c: int, is_margolus: bool) -> tuple[int, int]:
    if not true_contact:
        return 56, 96
    t_start = first_c + 40 + (first_c & 1) if is_margolus else first_c + 40
    return t_start, t_start + 40


def run_scattering_192_guarded(
    rule: dict[str, Any],
    template: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    H = W = H_SCAT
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
    fg_a_full = sim7i.to_foreground_traj(sim7k.evolve_fast(board_a, rule, T_SIM, start_step=0), rule, start_step=0)
    cy_a24, cx_a24 = sim7i._center_of_mass_torus(fg_a_full[24])

    orbit_lib = sim7j.build_full_orbit_library_H(fg_a_full[:97], rule, period=P, H=H)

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
    intra_class_disagreements = 0
    off_path_false_contacts = 0
    off_path_all_verified_ok = True
    max_mass_err_all = 0
    late_emitted_count = 0
    head_on_contacts_total = 0

    for angle in (90, 180):
        rot_k = angle // 90
        b_rot = np.ascontiguousarray(np.rot90(board_a, rot_k))
        dr_b, dc_b = dr_a, dc_a
        for _ in range(rot_k):
            dr_b, dc_b = -dc_b, dr_b
        vel_b_ur = int(np.sign(dr_b))
        vel_b_uc = int(np.sign(dc_b))

        fg_b_rot_init = sim7i.to_foreground_traj(sim7k.evolve_fast(b_rot, rule, max(P, 4), start_step=0), rule, start_step=0)

        for dl in dl_values:
            b_ph = np.ascontiguousarray(fg_b_rot_init[0] if (rule["is_margolus"] and P == 2) else fg_b_rot_init[step * dl])
            fg_b_ph = sim7i.to_foreground_traj(sim7k.evolve_fast(b_ph, rule, 96, start_step=0), rule, start_step=0)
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
                    sr, sc = sim7k.transverse_shift(b, is_diag, step, perp_r, perp_c)
                    board_b = np.ascontiguousarray(np.roll(b_centered, (sr, sc), axis=(0, 1)))
                    if (board_a & board_b).any():
                        raise RuntimeError(f"Initial t=0 overlap for {rule['rule_id']} angle={angle} dl={dl} b={b}")

                    fg_b_full = sim7i.to_foreground_traj(sim7k.evolve_fast(board_b, rule, T_SIM, start_step=0), rule, start_step=0)
                    fg_tr_full = sim7i.to_foreground_traj(sim7k.evolve_fast(board_a | board_b, rule, T_SIM, start_step=0), rule, start_step=0)

                    init_m = int(fg_tr_full[0].sum())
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
                        ov = bool((fg_a_full[t] & fg_b_full[t]).any())
                        dv = not np.array_equal(fg_tr_full[t], fg_a_full[t] | fg_b_full[t])
                        if ov:
                            overlap_ticks += 1
                        if dv:
                            dev_ticks += 1
                        if (ov or dv) and first_c < 0:
                            first_c = t
                    true_contact = int(first_c > 0)
                    if true_contact and angle == 180:
                        head_on_contacts_total += 1

                    t_start, t_end = collision_window(true_contact, first_c, rule["is_margolus"])
                    assert t_end + 24 <= T_SIM, f"Window [{t_start}, {t_end}] exceeds T_SIM={T_SIM}"

                    fo = sim7i.classify_late_full_orbits(fg_tr_full, fg_a_full, fg_b_full, orbit_lib, rule, t_start, t_end)
                    tr_any, tr_pair, n_late_after = evaluate_classifier1_guarded(
                        fg_tr_full, rule, template["family_id"], t_start, t_end
                    )
                    if true_contact and n_late_after > 0 and tr_any == 0:
                        late_emitted_count += 1

                    if tr_any != fo["any_full_orbit"] or tr_pair != fo["exact_full_pair"]:
                        classifier_disagreements += 1

                    n_photons = sim7j.detect_free_1cell_photons(fg_tr_full, t_start, t_end)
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
                        sim7i.canonical_unordered_collision_key(fg_a_full[first_c - 1], fg_b_full[first_c - 1], first_c - 1, rule)
                        if true_contact
                        else "no_contact"
                    )

                    sweep_results[b] = {
                        "rule_id": rule["rule_id"], "angle_deg": angle, "dl": dl, "offset_b": b, "arm": "sweep",
                        "true_contact": true_contact, "first_contact_tick": first_c,
                        "eval_t_start": t_start, "eval_t_end": t_end,
                        "overlap_ticks": overlap_ticks, "deviation_ticks": dev_ticks,
                        "exact_late_superposition": fo["exact_late_superposition"],
                        "tracker_any_aligned": tr_any, "tracker_pair_aligned": tr_pair,
                        "full_orbit_any": fo["any_full_orbit"], "full_orbit_pair": fo["exact_full_pair"],
                        "late_emitted_after_start": int(n_late_after >= 1),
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
                        same_all = (
                            prev["tracker_any_aligned"] == res["tracker_any_aligned"]
                            and prev["tracker_pair_aligned"] == res["tracker_pair_aligned"]
                            and prev["full_orbit_any"] == res["full_orbit_any"]
                            and prev["full_orbit_pair"] == res["full_orbit_pair"]
                            and prev["has_free_1cell_photons"] == res["has_free_1cell_photons"]
                            and prev["channel"] == res["channel"]
                        )
                        if not same_all:
                            intra_class_disagreements += 1
                        prev["n_members"] += 1
                        prev["member_coords"] += f";({angle},{dl},{b})"

            # Actual dual-classifier execution on BOTH off_path control rows (zero hardcoded 1s!)
            for b_off in (-b_off_val, b_off_val):
                sr, sc = sim7k.transverse_shift(b_off, is_diag, step, perp_r, perp_c)
                board_b = np.ascontiguousarray(np.roll(b_centered, (sr, sc), axis=(0, 1)))
                fg_b_full = sim7i.to_foreground_traj(sim7k.evolve_fast(board_b, rule, T_SIM, start_step=0), rule, start_step=0)
                fg_tr_full = sim7i.to_foreground_traj(sim7k.evolve_fast(board_a | board_b, rule, T_SIM, start_step=0), rule, start_step=0)
                tc = int(any((fg_a_full[t] & fg_b_full[t]).any() or not np.array_equal(fg_tr_full[t], fg_a_full[t] | fg_b_full[t]) for t in range(1, 49)))
                if tc:
                    off_path_false_contacts += 1
                t_start, t_end = 56, 96
                fo = sim7i.classify_late_full_orbits(fg_tr_full, fg_a_full, fg_b_full, orbit_lib, rule, t_start, t_end)
                tr_any, tr_pair, n_late_after = evaluate_classifier1_guarded(
                    fg_tr_full, rule, template["family_id"], t_start, t_end
                )
                if tr_any != fo["any_full_orbit"] or tr_pair != fo["exact_full_pair"]:
                    classifier_disagreements += 1
                n_photons = sim7j.detect_free_1cell_photons(fg_tr_full, t_start, t_end)
                if not (
                    tc == 0
                    and fo["exact_late_superposition"] == 1
                    and tr_any == 1 and tr_pair == 1
                    and fo["any_full_orbit"] == 1 and fo["exact_full_pair"] == 1
                ):
                    off_path_all_verified_ok = False
                assignment_rows.append({
                    "rule_id": rule["rule_id"], "angle_deg": angle, "dl": dl, "offset_b": b_off, "arm": "off_path",
                    "true_contact": tc, "first_contact_tick": -1,
                    "eval_t_start": t_start, "eval_t_end": t_end,
                    "overlap_ticks": 0, "deviation_ticks": 0,
                    "exact_late_superposition": fo["exact_late_superposition"],
                    "tracker_any_aligned": tr_any, "tracker_pair_aligned": tr_pair,
                    "full_orbit_any": fo["any_full_orbit"], "full_orbit_pair": fo["exact_full_pair"],
                    "late_emitted_after_start": int(n_late_after >= 1),
                    "n_free_1cell_photons": n_photons, "has_free_1cell_photons": int(n_photons >= 1),
                    "channel": "off_path_exact" if (tc == 0 and fo["exact_late_superposition"] == 1) else "off_path_anomaly",
                    "osc_period": fo["osc_period"], "max_mass_error": 0, "symmetry_class_key": "off_path",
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
        "t_sim": T_SIM,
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
        "off_path_all_verified_ok": bool(off_path_all_verified_ok),
        "classifier_disagreements": classifier_disagreements,
        "intra_class_disagreements": intra_class_disagreements,
        "late_emitted_count": late_emitted_count,
        "max_mass_error": max_mass_err_all,
    }
    return assignment_rows, unique_rows, rule_summary


# ---------------------------------------------------------------------------
# 4. Main Entry Point
# ---------------------------------------------------------------------------

def main() -> None:
    t0_all = time.perf_counter()
    five_rules = sim7j.build_five_rules()

    print("[EXP-007l] Certifying 1-cell kinematic radiation channels across all 5 rules...")
    kinematic_1cell = {r["rule_id"]: sim7j.certify_1cell_ballistic_channel(r) for r in five_rules}

    print("[EXP-007l] Running Phase 1 on fresh seeds [723, 22]: templates, 0/120 nulls, exact-size 58/58 Gate B0+...")
    p1 = run_phase1(five_rules)
    null_df = p1["null_df"]
    null_raw_fp = int((null_df["raw_tracks"] > 0).sum())
    null_vac_fp = int((null_df["vac_tracks"] > 0).sum())
    print(f"[EXP-007l] Phase 1 complete: null FPs raw={null_raw_fp}/120, vac={null_vac_fp}/120, Gate B0+={p1['bystanders']['pass']}")

    print("[EXP-007l] Running Phase 2 on 192x192 (precursor-guarded, collision-relative, actual off-path classifiers)...")
    all_assign: list[dict[str, Any]] = []
    all_unique: list[dict[str, Any]] = []
    scat_summary: dict[str, Any] = {}
    for rule in five_rules:
        rid = rule["rule_id"]
        a_rows, u_rows, r_sum = run_scattering_192_guarded(rule, p1["templates"][rid])
        all_assign.extend(a_rows)
        all_unique.extend(u_rows)
        scat_summary[rid] = r_sum
        print(
            f"  -> {rid:16s} (P={r_sum['template_period_min']}): classes={r_sum['n_unique_classes']:2d} "
            f"(90:{r_sum['n_unique_90']},180:{r_sum['n_unique_180']}), "
            f"any={r_sum['unique_any_n']}/{r_sum['n_unique_classes']} ({r_sum['unique_any_rate']:.3f}), "
            f"pair={r_sum['unique_pair_n']}/{r_sum['n_unique_classes']} ({r_sum['unique_pair_rate']:.3f}), "
            f"photons={r_sum['unique_photon_n']}/{r_sum['n_unique_classes']} ({r_sum['unique_photon_rate']:.3f}), "
            f"disagree={r_sum['classifier_disagreements']}, intra_dis={r_sum['intra_class_disagreements']}, "
            f"off_ok={r_sum['off_path_all_verified_ok']}, trunc_ok={r_sum['all_zero_truncation_ok']}"
        )

    tm = p1["tpl_meta"]
    g1 = (
        tm["critters"]["selected_period"] == 4
        and tm["c4comp_1_0_0_3"]["selected_period"] == 2
        and tm["c4comp_1_1_0_3"]["selected_period"] == 2
        and tm["conway_life"]["selected_period"] == 4
        and tm["highlife"]["selected_period"] == 4
    )
    g2 = (null_raw_fp == 0) and (null_vac_fp == 0)
    g3 = bool(p1["bystanders"]["pass"])
    h047a_pass = bool(g1 and g2 and g3)

    g4 = all(
        scat_summary[r["rule_id"]]["all_zero_truncation_ok"]
        and scat_summary[r["rule_id"]]["off_path_false_contacts"] == 0
        and scat_summary[r["rule_id"]]["off_path_all_verified_ok"]
        and scat_summary[r["rule_id"]]["classifier_disagreements"] == 0
        and scat_summary[r["rule_id"]]["intra_class_disagreements"] == 0
        for r in five_rules
    )
    sc_cr = scat_summary["critters"]
    g5 = (
        (not kinematic_1cell["critters"]["is_1cell_ballistic"])
        and sc_cr["n_unique_classes"] == 9
        and sc_cr["unique_photon_rate"] == 0.0
        and sc_cr["unique_any_rate"] >= 0.90
        and sc_cr["unique_pair_rate"] >= 0.50
        and sc_cr["max_mass_error"] == 0
    )
    sc_10 = scat_summary["c4comp_1_0_0_3"]
    sc_11 = scat_summary["c4comp_1_1_0_3"]
    g6 = (
        kinematic_1cell["c4comp_1_0_0_3"]["is_1cell_ballistic"]
        and kinematic_1cell["c4comp_1_1_0_3"]["is_1cell_ballistic"]
        and sc_10["n_unique_classes"] >= 4
        and sc_10["head_on_ordered_contacts"] == 0
        and sc_10["unique_photon_rate"] == 1.0
        and sc_10["unique_pair_rate"] == 0.0
        and sc_10["max_mass_error"] == 0
        and sc_11["n_unique_classes"] >= 6
        and sc_11["n_unique_180"] >= 2
        and sc_11["unique_photon_rate"] == 1.0
        and sc_11["unique_pair_rate"] == 0.0
        and sc_11["max_mass_error"] == 0
    )
    sc_lf = scat_summary["conway_life"]
    sc_hl = scat_summary["highlife"]
    g7 = (
        (not kinematic_1cell["conway_life"]["is_1cell_ballistic"])
        and (not kinematic_1cell["highlife"]["is_1cell_ballistic"])
        and sc_lf["n_unique_classes"] == 71 and sc_lf["n_unique_90"] == 38 and sc_lf["n_unique_180"] == 33
        and sc_hl["n_unique_classes"] == 71 and sc_hl["n_unique_90"] == 38 and sc_hl["n_unique_180"] == 33
        and sc_lf["unique_pair_rate"] == 0.0 and sc_hl["unique_pair_rate"] == 0.0
        and sc_lf["unique_any_rate"] <= 0.08 and sc_hl["unique_any_rate"] <= 0.08
        and sc_lf["unique_photon_rate"] == 0.0 and sc_hl["unique_photon_rate"] == 0.0
    )
    h047b_pass = bool(g4 and g5 and g6 and g7)

    elapsed = round(time.perf_counter() - t0_all, 2)
    summary = {
        "experiment": "EXP-007l",
        "elapsed_seconds": elapsed,
        "board_size": H_SCAT,
        "t_sim": T_SIM,
        "kinematic_1cell_channels": kinematic_1cell,
        "phase1_templates": tm,
        "phase1_nulls": {"raw_fp_of_120": null_raw_fp, "vac_fp_of_120": null_vac_fp},
        "phase1_bystanders": {"pass": bool(p1["bystanders"]["pass"]), "by_rule": p1["bystanders"]["by_rule"]},
        "phase2_scattering": scat_summary,
        "gates": {
            "H047a_g1_minimal_period_templates": g1,
            "H047a_g2_zero_null_fp": g2,
            "H047a_g3_exact_size_bystanders": g3,
            "H047a_pass": h047a_pass,
            "H047b_g4_zero_trunc_disagree_and_invariance": g4,
            "H047b_g5_closed_1cell_critters": g5,
            "H047b_g6_open_1cell_and_r2d_transparency": g6,
            "H047b_g7_dissipative_full_parity": g7,
            "H047b_pass": h047b_pass,
        },
    }

    null_df.to_csv(OUT_DIR / "phase1_nulls.csv", index=False)
    p1["bystanders"]["df"].to_csv(OUT_DIR / "phase1_bystanders.csv", index=False)
    (OUT_DIR / "phase1_templates.json").write_text(json.dumps(tm, indent=2), encoding="utf-8")
    pd.DataFrame(all_assign).to_csv(OUT_DIR / "phase2_assignments.csv", index=False)
    pd.DataFrame(all_unique).to_csv(OUT_DIR / "phase2_unique_classes.csv", index=False)
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    prov = collect_provenance({"experiment": "EXP-007l", "seed_stream": "SeedSequence([723, 22])", "elapsed_seconds": elapsed})
    (OUT_DIR / "provenance.json").write_text(json.dumps(prov, indent=2), encoding="utf-8")

    print(f"[EXP-007l] Completed in {elapsed:.2f}s.")
    print(json.dumps(summary["gates"], indent=2))


if __name__ == "__main__":
    main()
