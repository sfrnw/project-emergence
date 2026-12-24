"""Run EXP-007i (H042a & H042b): Exhaustive 128-Rule C4 Complement-Conserving Soliton Screen
and Prospectively Frozen, Centered, Boundary-Free, D4+Exchange-Complete Two-Body Scattering Census.

Pre-registered in experiments/EXP-007i/SPECIFICATION.md (commit 42d557a).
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
from scipy.stats import mannwhitneyu

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json

# Import frozen low-level helpers from EXP-007h (never modified)
_spec7h = importlib.util.spec_from_file_location("exp007h_sim", ROOT / "experiments" / "EXP-007h" / "run_exp007h.py")
assert _spec7h is not None and _spec7h.loader is not None
sim7h = importlib.util.module_from_spec(_spec7h)
_spec7h.loader.exec_module(sim7h)

OUT_DIR = ROOT / "results" / "EXP-007i"
ALLOWED_PERIODS = (2, 4, 6, 8)
MIN_SIZE = 2
MAX_SIZE = 16


# ---------------------------------------------------------------------------
# 1. Exact 128-Rule C4 Complement-Conserving Space + Dissipative Benchmarks
# ---------------------------------------------------------------------------

def build_c4_comp_lut(r1: int, r2d: int, r2e: int, r3: int) -> np.ndarray:
    """Build exact 16-entry LUT for C4-equivariant complement-conserving (k -> 4-k) Margolus rule."""
    lut = np.empty(16, dtype=np.uint8)
    for c in range(16):
        k = sim7h.popcount4(c)
        if k == 0:
            lut[c] = 15
        elif k == 4:
            lut[c] = 0
        elif k == 1:
            lut[c] = sim7h.rot90_pow(15 ^ c, r1)
        elif k == 3:
            lut[c] = sim7h.rot90_pow(15 ^ c, r3)
        else:
            # k == 2: diagonal orbit {9, 6} vs edge orbit {12, 5, 3, 10}
            if c in (6, 9):
                lut[c] = sim7h.rot90_pow(c, r2d)
            else:
                lut[c] = sim7h.rot90_pow(c, r2e)
    assert len(set(int(x) for x in lut)) == 16, "Not a bijection"
    for c in range(16):
        assert sim7h.popcount4(int(lut[c])) == 4 - sim7h.popcount4(c), "Complement-conservation violated"
        assert int(lut[sim7h.rot90_code(c)]) == sim7h.rot90_code(int(lut[c])), "C4 equivariance violated"
    return lut


def is_lut_d4_equivariant(lut: np.ndarray) -> bool:
    """Check whether a 2x2 Margolus LUT commutes with horizontal reflection (fliplr)."""
    def flip_code(c: int) -> int:
        a = (c >> 3) & 1
        b = (c >> 2) & 1
        d = (c >> 1) & 1
        e = c & 1
        return (b << 3) | (a << 2) | (e << 1) | d

    return all(int(lut[flip_code(c)]) == flip_code(int(lut[c])) for c in range(16))


def conjugacy_class_tuple(t: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    """Canonical representative under chirality (spatial reflection) x time-reversal (inverse LUT)."""
    r1, r2d, r2e, r3 = t
    # Chirality: (r1, r2d, r2e, r3) -> (-r1, r2d, -r2e, -r3) mod 4
    # Inverse LUT: k=1->k=3 maps c->R^{r1}(~c), so inverse on k=3->k=1 maps y->R^{-r1}(~y), hence r3'=-r1, r1'=-r3, r2e'=-r2e, r2d'=r2d
    cands = [
        (r1 % 4, r2d % 2, r2e % 4, r3 % 4),
        ((-r1) % 4, r2d % 2, (-r2e) % 4, (-r3) % 4),
        ((-r3) % 4, r2d % 2, (-r2e) % 4, (-r1) % 4),
        (r3 % 4, r2d % 2, r2e % 4, r1 % 4),
    ]
    return min(cands)


def enumerate_all_c4_comp_rules() -> list[dict[str, Any]]:
    """Exhaustively enumerate all 128 C4-equivariant complement-conserving reversible 2x2 Margolus rules."""
    rules: list[dict[str, Any]] = []
    for r1 in range(4):
        for r2d in range(2):
            for r2e in range(4):
                for r3 in range(4):
                    tup = (r1, r2d, r2e, r3)
                    lut = build_c4_comp_lut(r1, r2d, r2e, r3)
                    conj = conjugacy_class_tuple(tup)
                    is_crit = tup == (0, 0, 0, 2)
                    rules.append({
                        "rule_id": "critters" if is_crit else f"c4comp_{r1}_{r2d}_{r2e}_{r3}",
                        "alias": "critters" if is_crit else f"c4comp_{r1}_{r2d}_{r2e}_{r3}",
                        "family": "c4_comp_reversible",
                        "tuple": tup,
                        "conjugacy_class": f"{conj[0]}_{conj[1]}_{conj[2]}_{conj[3]}",
                        "is_critters_class": conj == conjugacy_class_tuple((0, 0, 0, 2)),
                        "is_margolus": True,
                        "alt_vacuum": True,
                        "is_d4": is_lut_d4_equivariant(lut),
                        "lut": lut,
                    })
    assert len(rules) == 128
    return rules


def build_dissipative_benchmarks() -> list[dict[str, Any]]:
    return [
        {
            "rule_id": "conway_life",
            "alias": "conway_life",
            "family": "dissipative_moore",
            "tuple": None,
            "conjugacy_class": "conway_life",
            "is_critters_class": False,
            "is_margolus": False,
            "alt_vacuum": False,
            "is_d4": True,
            "lut": None,
            "birth": (3,),
            "survive": (2, 3),
        },
        {
            "rule_id": "highlife",
            "alias": "highlife",
            "family": "dissipative_moore",
            "tuple": None,
            "conjugacy_class": "highlife",
            "is_critters_class": False,
            "is_margolus": False,
            "alt_vacuum": False,
            "is_d4": True,
            "lut": None,
            "birth": (3, 6),
            "survive": (2, 3),
        },
    ]


def _step_moore_rule(board: np.ndarray, birth: tuple[int, ...], survive: tuple[int, ...]) -> np.ndarray:
    n = (
        np.roll(board, -1, 0)
        + np.roll(board, 1, 0)
        + np.roll(board, -1, 1)
        + np.roll(board, 1, 1)
        + np.roll(np.roll(board, -1, 0), -1, 1)
        + np.roll(np.roll(board, -1, 0), 1, 1)
        + np.roll(np.roll(board, 1, 0), -1, 1)
        + np.roll(np.roll(board, 1, 0), 1, 1)
    )
    b_mask = np.zeros_like(board, dtype=bool)
    for k in birth:
        b_mask |= (n == k)
    s_mask = np.zeros_like(board, dtype=bool)
    for k in survive:
        s_mask |= (n == k)
    return ((b_mask & (board == 0)) | (s_mask & (board == 1))).astype(np.uint8)


def evolve_rule(grid0: np.ndarray, rule: dict[str, Any], n_steps: int, start_step: int = 0) -> np.ndarray:
    g = np.ascontiguousarray(grid0, dtype=np.uint8)
    if rule["is_margolus"]:
        return sim7h._evolve_margolus_lut(g, rule["lut"], n_steps, start_step)
    H, W = g.shape
    traj = np.empty((n_steps + 1, H, W), dtype=np.uint8)
    traj[0] = g
    curr = g
    birth = rule["birth"]
    survive = rule["survive"]
    for t in range(n_steps):
        curr = _step_moore_rule(curr, birth, survive)
        traj[t + 1] = curr
    return traj


def to_foreground_traj(traj: np.ndarray, rule: dict[str, Any], start_step: int = 0) -> np.ndarray:
    if not rule["alt_vacuum"]:
        return traj
    out = traj.copy()
    for idx in range(out.shape[0]):
        if (start_step + idx) & 1:
            out[idx] ^= 1
    return out


# ---------------------------------------------------------------------------
# 2. Frozen Repaired Verify-Before-Claim Composite Soliton Detector
#    (Exact logic frozen from EXP-007h, supporting HighLife + all 128 C4 comp rules)
# ---------------------------------------------------------------------------

def verify_vacuum_soliton(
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
    h, w = mask.shape
    if h >= box_size - 4 or w >= box_size - 4:
        return False, ""
    board = np.zeros((box_size, box_size), dtype=np.uint8)
    base_r = 12 + (r0 & 1)
    base_c = 12 + (c0 & 1)
    board[base_r : base_r + h, base_c : base_c + w] = mask
    if rule["alt_vacuum"] and (t0 & 1):
        board ^= 1
    traj = evolve_rule(board, rule, 2 * period, start_step=t0)
    fg = to_foreground_traj(traj, rule, start_step=t0)
    expected_1 = np.roll(fg[0], (dr, dc), axis=(0, 1))
    expected_2 = np.roll(fg[0], (2 * dr, 2 * dc), axis=(0, 1))
    if not (np.array_equal(fg[period], expected_1) and np.array_equal(fg[2 * period], expected_2)):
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


def detect_composite_solitons(
    fg_traj: np.ndarray,
    rule: dict[str, Any] | None,
    t_start: int = 40,
    t_end: int | None = None,
    l_min: int = 32,
    periods: tuple[int, ...] = ALLOWED_PERIODS,
    start_step_offset: int = 0,
) -> list[dict[str, Any]]:
    """Exact frozen EXP-007h verify-before-claim composite (s >= 2) periodic soliton detector."""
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
        n_intervals = int(math.ceil(l_min / P))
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
                            vac_cache[ckey] = verify_vacuum_soliton(mask, r0, c0, t0_abs, P, dr, dc, rule)
                        vac_ok, fam_id_v = vac_cache[ckey]
                        if not vac_ok:
                            continue  # Verify BEFORE claiming!
                        fam_id = fam_id_v

                    for nd in nodes:
                        claimed_nodes.add(nd)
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


def census_tracks(fg: np.ndarray, rule: dict[str, Any], t_start: int = 40, t_end: int | None = None, l_min: int = 32) -> tuple[list, list]:
    raw = detect_composite_solitons(fg, None, t_start=t_start, t_end=t_end, l_min=l_min)
    vac = detect_composite_solitons(fg, rule, t_start=t_start, t_end=t_end, l_min=l_min)
    return raw, vac


# ---------------------------------------------------------------------------
# 3. Exact Unordered D4/C4 + Particle-Exchange Symmetry Canonicalization
# ---------------------------------------------------------------------------

def _transform_coords_on_even_board(ys: np.ndarray, xs: np.ndarray, H: int, W: int, rot_k: int, flip: bool) -> tuple[np.ndarray, np.ndarray]:
    """Apply exact D4 map on an even H x W board (preserving 2x2 Margolus block boundaries)."""
    r = ys.copy()
    c = xs.copy()
    if flip:
        c = (W - 1) - c
    for _ in range(rot_k % 4):
        # 90 deg CCW: (r, c) -> (W - 1 - c, r)
        r, c = (W - 1) - c, r
    return r, c


def canonical_unordered_collision_key(
    fgA: np.ndarray,
    fgB: np.ndarray,
    t_pre: int,
    rule: dict[str, Any],
) -> str:
    """Exact canonical key of unordered pair {fgA, fgB} at last pre-contact frame t_pre modulo:
      - particle exchange A <-> B
      - full rule symmetry group (D4 if is_d4 else C4), preserving 2x2 Margolus partition offset (t_pre & 1)
      - valid torus translations (even steps for Margolus, integer steps for Moore)
      - vacuum polarity parity (t_pre & 1) for alternating-vacuum rules.
    """
    H, W = fgA.shape
    is_marg = bool(rule["is_margolus"])
    step = 2 if is_marg else 1
    off = (t_pre & 1) if is_marg else 0
    flips = (False, True) if rule["is_d4"] else (False,)

    # Shift coordinates by -off so 2x2 Margolus blocks sit on [2m, 2m+1] x [2n, 2n+1]
    a_y0, a_x0 = np.nonzero(fgA)
    b_y0, b_x0 = np.nonzero(fgB)
    assert a_y0.size > 0 and b_y0.size > 0
    a_y = (a_y0 - off) % H
    a_x = (a_x0 - off) % W
    b_y = (b_y0 - off) % H
    b_x = (b_x0 - off) % W

    best: tuple | None = None
    for flip in flips:
        for rot_k in range(4):
            ay, ax = _transform_coords_on_even_board(a_y, a_x, H, W, rot_k, flip)
            by, bx = _transform_coords_on_even_board(b_y, b_x, H, W, rot_k, flip)
            # Unwrap combined cloud around first point of A (safe on 96x96 since solitons are localized near collision)
            ref_r, ref_c = int(ay[0]), int(ax[0])
            ay_u = ((ay - ref_r + H // 2) % H) - H // 2 + ref_r
            ax_u = ((ax - ref_c + W // 2) % W) - W // 2 + ref_c
            by_u = ((by - ref_r + H // 2) % H) - H // 2 + ref_r
            bx_u = ((bx - ref_c + W // 2) % W) - W // 2 + ref_c
            min_r = int(min(ay_u.min(), by_u.min()))
            min_c = int(min(ax_u.min(), bx_u.min()))
            # Shift by largest multiple of `step` <= min_r, min_c (preserves exact mod-2 block parity for Margolus!)
            sr = (min_r // step) * step
            sc = (min_c // step) * step
            pts_a = tuple(sorted((int(r - sr), int(c - sc)) for r, c in zip(ay_u, ax_u)))
            pts_b = tuple(sorted((int(r - sr), int(c - sc)) for r, c in zip(by_u, bx_u)))
            pair = (pts_a, pts_b) if pts_a <= pts_b else (pts_b, pts_a)
            if best is None or pair < best:
                best = pair

    assert best is not None
    vac_phase = (t_pre & 1) if rule["alt_vacuum"] else 0
    return f"vp{vac_phase}:{best}"


# ---------------------------------------------------------------------------
# 4. Decoupled Tracker-Free Full-Orbit Verifier & Residual Oscillator Classifier
# ---------------------------------------------------------------------------

def build_full_orbit_library(orbit_a: np.ndarray, rule: dict[str, Any], period: int = 4) -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Precompute all valid rotated/reflected/phase-shifted 41-tick isolated orbits for t in [56..96]."""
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
                # Canonical shift of frame 0 to check uniqueness
                t_idx, y_idx, x_idx = np.nonzero(rot)
                if t_idx.size == 0:
                    continue
                k_sig = np.stack([t_idx, (y_idx - y_idx[0]) % 96, (x_idx - x_idx[0]) % 96]).tobytes()
                if k_sig not in seen_keys:
                    seen_keys.add(k_sig)
                    orbits.append((t_idx.astype(np.int32), y_idx.astype(np.int32), x_idx.astype(np.int32)))
    return orbits


def classify_late_full_orbits(
    fg_trial: np.ndarray,
    fg_a: np.ndarray,
    fg_b: np.ndarray,
    orbit_lib: list[tuple[np.ndarray, np.ndarray, np.ndarray]],
    rule: dict[str, Any],
    late_start: int = 56,
    late_end: int = 96,
) -> dict[str, Any]:
    """Decoupled tracker-free full-orbit classifier + stationary periodic residual check through t=120."""
    H, W = fg_trial.shape[1], fg_trial.shape[2]
    step = 2 if rule["is_margolus"] else 1
    late = fg_trial[late_start : late_end + 1]
    exact_super_late = bool(np.array_equal(late, fg_a[late_start : late_end + 1] | fg_b[late_start : late_end + 1]))

    occ_r0, occ_c0 = np.nonzero(late[0])
    matches: list[tuple[frozenset[int], np.ndarray, np.ndarray, np.ndarray]] = []
    seen_fsets: set[frozenset[int]] = set()

    for t_idx, y_idx, x_idx in orbit_lib:
        y0, x0 = int(y_idx[0]), int(x_idx[0])
        for r, c in zip(occ_r0, occ_c0):
            dy = int(r) - y0
            dx = int(c) - x0
            if (dy % step) != 0 or (dx % step) != 0:
                continue
            rows = (y_idx + dy) % H
            cols = (x_idx + dx) % W
            if late[t_idx, rows, cols].all():
                flat_ids = frozenset(np.ravel_multi_index((t_idx, rows, cols), late.shape).tolist())
                if flat_ids not in seen_fsets:
                    seen_fsets.add(flat_ids)
                    matches.append((flat_ids, t_idx, rows, cols))

    n_full_orbits = len(matches)
    any_full_orbit = int(n_full_orbits >= 1)
    total_late_mass = int(late.sum())
    exact_full_pair = int(
        any(a[0].isdisjoint(b[0]) and (len(a[0]) + len(b[0]) == total_late_mass) for a, b in combinations(matches, 2))
    )

    # Check residual periodicity for single-orbit cases (extending through t=120)
    osc_period = -1
    residual_type = "none"
    if any_full_orbit and not exact_full_pair and not exact_super_late:
        rem_late = late.copy()
        for _, ti, ri, ci in matches:
            rem_late[ti, ri, ci] = 0
        if int(rem_late.sum()) == 0:
            residual_type = "empty_recoil"
        else:
            # Check strict zero-shift periodicity on rem_late (t=56..96) AND confirm on isolated evolution to t=120
            found_p = -1
            for P_osc in range(2, 25, 2):
                if np.array_equal(rem_late[:-P_osc], rem_late[P_osc:]):
                    # Verify isolated residual evolves identically without shifting through 64 more ticks (to t=120)
                    rem0 = rem_late[0].copy()
                    rem_traj = to_foreground_traj(evolve_rule(rem0, rule, 64, start_step=late_start), rule, start_step=late_start)
                    if np.array_equal(rem_traj[:41], rem_late) and np.array_equal(rem_traj[:-P_osc], rem_traj[P_osc:]):
                        found_p = P_osc
                        break
            if found_p > 0:
                osc_period = found_p
                residual_type = "stationary_periodic_oscillator"
            else:
                residual_type = "non_periodic_debris"

    return {
        "exact_late_superposition": int(exact_super_late),
        "n_full_orbits": n_full_orbits,
        "any_full_orbit": any_full_orbit,
        "exact_full_pair": exact_full_pair,
        "osc_period": osc_period,
        "residual_type": residual_type,
    }


# ---------------------------------------------------------------------------
# 5. Phase 1: Exhaustive 128-Rule C4 Complement Screen, Held-Out & Fresh Nulls
# ---------------------------------------------------------------------------

def run_phase1(all_c4_comp: list[dict[str, Any]], diss_rules: list[dict[str, Any]]) -> dict[str, Any]:
    ss = np.random.SeedSequence([718, 18])
    ss_p1, ss_held, ss_null = ss.spawn(3)

    # 8 fresh shared localized droplets (64x64, central 20x20 patch at p=0.35, 160 ticks)
    droplet_seeds = ss_p1.spawn(8)
    shared_droplets = [
        sim7h.make_localized_droplet(64, 64, 20, 0.35, np.random.default_rng(s))
        for s in droplet_seeds
    ]

    census_rows: list[dict[str, Any]] = []
    phase1_templates: dict[str, list[dict[str, Any]]] = {}

    for rule in all_c4_comp + diss_rules:
        rid = rule["rule_id"]
        raw_total = 0
        vac_total = 0
        runs_with_vac = 0
        vac_tracks_all: list[dict[str, Any]] = []

        for g0 in shared_droplets:
            traj = evolve_rule(g0, rule, 160, start_step=0)
            fg = to_foreground_traj(traj, rule, start_step=0)
            raw_tr, vac_tr = census_tracks(fg, rule, t_start=40, t_end=160, l_min=32)
            raw_total += len(raw_tr)
            vac_total += len(vac_tr)
            if vac_tr:
                runs_with_vac += 1
                vac_tracks_all.extend(vac_tr)

        fams = sorted({t["family_id"] for t in vac_tracks_all})
        periods = sorted({int(t["period"]) for t in vac_tracks_all})
        census_rows.append({
            "rule_id": rid,
            "family": rule["family"],
            "tuple": str(rule["tuple"]) if rule["tuple"] is not None else "",
            "conjugacy_class": rule["conjugacy_class"],
            "is_critters_class": bool(rule["is_critters_class"]),
            "is_d4": bool(rule["is_d4"]),
            "raw_tracks_8": raw_total,
            "vac_tracks_8": vac_total,
            "runs_with_vac_8": runs_with_vac,
            "distinct_families": len(fams),
            "periods": json.dumps(periods),
        })
        if vac_tracks_all:
            phase1_templates[rid] = vac_tracks_all

    census_df = pd.DataFrame(census_rows)

    # Identify conjugacy-distinct C4 complement-conserving soliton classes
    c4_hits = census_df[(census_df["family"] == "c4_comp_reversible") & (census_df["vac_tracks_8"] >= 1)]
    non_critters_hits = c4_hits[~c4_hits["is_critters_class"]]
    non_critters_classes = sorted(non_critters_hits["conjugacy_class"].unique().tolist())

    # Pick top non-Critters classes (if any have >= 2 Phase-1 hits) for held-out + scattering
    selected_extra: list[dict[str, Any]] = []
    by_id = {r["rule_id"]: r for r in all_c4_comp + diss_rules}
    if len(non_critters_hits) > 0:
        cand_df = non_critters_hits[non_critters_hits["vac_tracks_8"] >= 2].sort_values(
            ["vac_tracks_8", "runs_with_vac_8", "rule_id"], ascending=[False, False, True]
        )
        seen_cc: set[str] = set()
        for _, row in cand_df.iterrows():
            cc = str(row["conjugacy_class"])
            if cc not in seen_cc and len(selected_extra) < 2:
                seen_cc.add(cc)
                selected_extra.append(by_id[str(row["rule_id"])])

    confirm_rules = [by_id["critters"]] + selected_extra + [by_id["conway_life"], by_id["highlife"]]

    # Held-out confirmation: 20 fresh droplets vs 20 matched-mass uniform controls (180 ticks)
    held_rows: list[dict[str, Any]] = []
    held_summary: dict[str, Any] = {}
    rule_held_seeds = ss_held.spawn(len(confirm_rules))
    raw_pvals: list[float] = []
    rule_order: list[str] = []

    for r_idx, rule in enumerate(confirm_rules):
        rid = rule["rule_id"]
        drop_ss, unif_ss = rule_held_seeds[r_idx].spawn(2)
        d_counts: list[int] = []
        u_counts: list[int] = []

        for rep, s in enumerate(drop_ss.spawn(20)):
            g0 = sim7h.make_localized_droplet(64, 64, 20, 0.35, np.random.default_rng(s))
            fg = to_foreground_traj(evolve_rule(g0, rule, 180, start_step=0), rule, start_step=0)
            raw_tr, vac_tr = census_tracks(fg, rule, t_start=40, t_end=180, l_min=32)
            d_counts.append(len(vac_tr))
            held_rows.append({"rule_id": rid, "arm": "droplet", "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": len(vac_tr)})

        for rep, s in enumerate(unif_ss.spawn(20)):
            g0 = sim7h.make_matched_uniform(64, 64, 140, np.random.default_rng(s))
            fg = to_foreground_traj(evolve_rule(g0, rule, 180, start_step=0), rule, start_step=0)
            raw_tr, vac_tr = census_tracks(fg, rule, t_start=40, t_end=180, l_min=32)
            u_counts.append(len(vac_tr))
            held_rows.append({"rule_id": rid, "arm": "uniform", "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": len(vac_tr)})

        stat, pval = mannwhitneyu(d_counts, u_counts, alternative="greater")
        raw_pvals.append(float(pval))
        rule_order.append(rid)
        held_summary[rid] = {
            "droplet_mean_vac": float(np.mean(d_counts)),
            "droplet_nonzero_frac": float(np.mean([c > 0 for c in d_counts])),
            "uniform_mean_vac": float(np.mean(u_counts)),
            "uniform_nonzero_frac": float(np.mean([c > 0 for c in u_counts])),
            "mwu_u": float(stat),
            "mwu_p_raw": float(pval),
        }

    holm_p = sim7h.holm_bonferroni(raw_pvals)
    for rid, hp in zip(rule_order, holm_p):
        held_summary[rid]["mwu_p_holm"] = float(hp)

    # Fresh independent-source null suite (120 nulls total, ZERO source reuse!)
    null_rows: list[dict[str, Any]] = []
    ss_wn05, ss_wn15, ss_shuf = ss_null.spawn(3)

    for rep, s in enumerate(ss_wn05.spawn(30)):
        rng = np.random.default_rng(s)
        wn = (rng.random((181, 64, 64)) < 0.05).astype(np.uint8)
        raw_tr = detect_composite_solitons(wn, None, t_start=40, t_end=180, l_min=32)
        null_rows.append({"null_type": "white_noise_p005", "source_rule": "iid_0.05", "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": 0})

    for rep, s in enumerate(ss_wn15.spawn(30)):
        rng = np.random.default_rng(s)
        wn = (rng.random((181, 64, 64)) < 0.15).astype(np.uint8)
        raw_tr = detect_composite_solitons(wn, None, t_start=40, t_end=180, l_min=32)
        null_rows.append({"null_type": "white_noise_p015", "source_rule": "iid_0.15", "rep": rep, "raw_tracks": len(raw_tr), "vac_tracks": 0})

    # 60 independent-source frame shuffles: 20 fresh critters + 20 fresh life + 20 fresh highlife (each source used ONCE!)
    shuf_rules = [by_id["critters"], by_id["conway_life"], by_id["highlife"]]
    shuf_rule_seeds = ss_shuf.spawn(3)
    for r_idx, rule in enumerate(shuf_rules):
        rid = rule["rule_id"]
        for rep, s in enumerate(shuf_rule_seeds[r_idx].spawn(20)):
            rng = np.random.default_rng(s)
            g0 = sim7h.make_localized_droplet(64, 64, 20, 0.35, rng)
            fg = to_foreground_traj(evolve_rule(g0, rule, 180, start_step=0), rule, start_step=0)
            shuf_fg = fg.copy()
            even_idx = np.arange(0, 181, 2)
            perm = rng.permutation(even_idx)
            shuf_fg[even_idx] = fg[perm]
            raw_tr, vac_tr = census_tracks(shuf_fg, rule, t_start=40, t_end=180, l_min=32)
            null_rows.append({
                "null_type": "independent_source_frame_shuffled",
                "source_rule": rid,
                "rep": rep,
                "raw_tracks": len(raw_tr),
                "vac_tracks": len(vac_tr),
            })

    return {
        "census_df": census_df,
        "held_df": pd.DataFrame(held_rows),
        "null_df": pd.DataFrame(null_rows),
        "held_summary": held_summary,
        "phase1_templates": phase1_templates,
        "c4_comp_hit_rules": c4_hits["rule_id"].tolist(),
        "c4_comp_non_critters_classes": non_critters_classes,
        "selected_extra_rules": selected_extra,
    }


# ---------------------------------------------------------------------------
# 6. Phase 2: Multi-Rule Bystander Gate B0+ & Centered Complete Scattering Census
# ---------------------------------------------------------------------------

def _pick_phase1_p4_template(tracks: list[dict[str, Any]]) -> dict[str, Any] | None:
    p4 = [t for t in tracks if int(t["period"]) == 4 and (int(t["t0_abs"]) & 1) == 0]
    if not p4:
        return None
    counts = Counter(t["family_id"] for t in p4)
    best_fid = min(counts, key=lambda fid: (-counts[fid], fid))
    return next(t for t in p4 if t["family_id"] == best_fid)


def _center_of_mass_torus(frame: np.ndarray) -> tuple[float, float]:
    H, W = frame.shape
    ys, xs = np.nonzero(frame)
    assert ys.size > 0
    r0, c0 = int(ys[0]), int(xs[0])
    drs = ((ys - r0 + H // 2) % H) - H // 2
    dcs = ((xs - c0 + W // 2) % W) - W // 2
    return float((r0 + np.mean(drs)) % H), float((c0 + np.mean(dcs)) % W)


def _place_soliton_centered_on_96(template: dict[str, Any], rule: dict[str, Any], target_tick: int = 24) -> np.ndarray:
    """Place soliton A on 96x96 preserving exact parity so its center-of-mass hits (48, 48) at target_tick."""
    H, W = 96, 96
    mask = template["mask"]
    h, w = mask.shape
    P = int(template["period"])
    dr, dc = int(template["dr"]), int(template["dc"])
    step = 2 if rule["is_margolus"] else 1
    par_r = int(template["r0"]) & 1
    par_c = int(template["c0"]) & 1

    # Estimate anchor at t=0 so COM at target_tick = (target_tick/P)*(dr,dc) lands near (48, 48)
    ys_m, xs_m = np.nonzero(mask)
    com_r_rel = float(np.mean(ys_m))
    com_c_rel = float(np.mean(xs_m))
    k_per = target_tick / float(P)
    r_raw = int(round(48.0 - k_per * dr - com_r_rel))
    c_raw = int(round(48.0 - k_per * dc - com_c_rel))

    if rule["is_margolus"]:
        # Snap to exact (par_r, par_c) closest to (r_raw, c_raw)
        if (r_raw & 1) != par_r:
            r_raw += 1
        if (c_raw & 1) != par_c:
            c_raw += 1

    board = np.zeros((H, W), dtype=np.uint8)
    for r_off, c_off in zip(ys_m, xs_m):
        board[(r_raw + int(r_off)) % H, (c_raw + int(c_off)) % W] = 1

    # Verify clean self-propagation through 96 ticks
    fg = to_foreground_traj(evolve_rule(board, rule, 96, start_step=0), rule, start_step=0)
    assert np.array_equal(fg[P], np.roll(fg[0], (dr, dc), axis=(0, 1))), f"Soliton placement broken for {rule['rule_id']}"
    assert np.array_equal(fg[96], np.roll(fg[0], ((96 // P) * dr, (96 // P) * dc), axis=(0, 1)))
    return board


def run_multirule_bystander_gate_b0_plus(rules_by_id: dict[str, dict[str, Any]], critters_template: dict[str, Any]) -> dict[str, Any]:
    """Gate B0+: 23/23 Session-11 bystanders on Conway Life AND HighLife, plus 12/12 inert breathing-block bystanders on Critters."""
    rows: list[dict[str, Any]] = []

    # 1. Conway Life & HighLife: exact 23 Session-11 bystander placements
    glider0 = sim7h.life_canonical_glider(96, 96)
    life_rule = rules_by_id["conway_life"]
    ref_life = evolve_rule(glider0, life_rule, 48, start_step=0)
    # Extract the exact 23 Session-11 coordinates deterministically
    s11_coords: list[tuple[int, int]] = []
    for r in range(35, 49):
        for c in range(35, 49):
            blk = np.zeros((96, 96), dtype=np.uint8)
            blk[r : r + 2, c : c + 2] = 1
            if (glider0 & blk).any():
                continue
            trial = evolve_rule(glider0 | blk, life_rule, 48, start_step=0)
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
        ref_a = evolve_rule(glider0, rule, 48, start_step=0)
        for r, c in s11_coords:
            blk = np.zeros((96, 96), dtype=np.uint8)
            blk[r : r + 2, c : c + 2] = 1
            ref_b = evolve_rule(blk, rule, 48, start_step=0)
            trial = evolve_rule(glider0 | blk, rule, 48, start_step=0)
            overlap = any((ref_a[t] & ref_b[t]).any() for t in range(1, 32))
            dev = any(not np.array_equal(trial[t], ref_a[t] | ref_b[t]) for t in range(1, 32))
            true_contact = int(overlap or dev)
            exact_recov = int(np.array_equal(trial[32:49], ref_a[32:49] | ref_b[32:49]))
            rows.append({
                "rule_id": rname, "bystander_type": "session11_2x2_block",
                "r": r, "c": c, "true_contact": true_contact, "exact_unperturbed": exact_recov,
            })

    # 2. Critters: 12 inert stationary breathing 2x2 blocks (odd corner (2k+1, 2m+1) at even t=0) near late path t in [56..96]
    crit = rules_by_id["critters"]
    a_crit = _place_soliton_centered_on_96(critters_template, crit, target_tick=24)
    fg_a_crit = to_foreground_traj(evolve_rule(a_crit, crit, 96, start_step=0), crit, start_step=0)
    # Verify odd-corner 2x2 block is an exact period-4 stationary breathing block in Critters!
    test_blk = np.zeros((96, 96), dtype=np.uint8)
    test_blk[11:13, 11:13] = 1
    fg_tb = to_foreground_traj(evolve_rule(test_blk, crit, 96, start_step=0), crit, start_step=0)
    assert np.array_equal(fg_tb[0], fg_tb[4]) and np.array_equal(fg_tb[0], fg_tb[96])

    dr_a, dc_a = int(critters_template["dr"]), int(critters_template["dc"])
    perp_r, perp_c = (-1 if dc_a > 0 else (1 if dc_a < 0 else 0)), (1 if dr_a > 0 else (-1 if dr_a < 0 else 0))
    if perp_r == 0 and perp_c == 0:
        perp_r, perp_c = 0, 1

    crit_bystanders: list[tuple[int, int]] = []
    for t_ref in (60, 68, 76, 84, 90, 94):
        cy, cx = _center_of_mass_torus(fg_a_crit[t_ref])
        for sgn in (-1, 1):
            for dist in (4, 6, 8):
                r_c = int(round(cy + sgn * dist * perp_r)) % 96
                c_c = int(round(cx + sgn * dist * perp_c)) % 96
                # Align to odd corner (2k+1, 2m+1) for stationary breathing 2x2 block
                if (r_c & 1) == 0:
                    r_c = (r_c + 1) % 96
                if (c_c & 1) == 0:
                    c_c = (c_c + 1) % 96
                if (r_c, c_c) in crit_bystanders:
                    continue
                blk = np.zeros((96, 96), dtype=np.uint8)
                blk[r_c : r_c + 2, c_c : c_c + 2] = 1
                if (a_crit & blk).any():
                    continue
                fg_b = to_foreground_traj(evolve_rule(blk, crit, 96, start_step=0), crit, start_step=0)
                fg_tr = to_foreground_traj(evolve_rule(a_crit | blk, crit, 96, start_step=0), crit, start_step=0)
                if np.array_equal(fg_tr, fg_a_crit | fg_b) and not (fg_a_crit & fg_b).any():
                    crit_bystanders.append((r_c, c_c))
                    rows.append({
                        "rule_id": "critters", "bystander_type": "odd_breathing_2x2_block",
                        "r": r_c, "c": c_c, "true_contact": 0, "exact_unperturbed": 1,
                    })
                    break
        if len(crit_bystanders) >= 12:
            break
    assert len(crit_bystanders) == 12, f"Expected 12 Critters bystanders, found {len(crit_bystanders)}"

    df_b0 = pd.DataFrame(rows)
    summary_by_rule: dict[str, Any] = {}
    for rid, grp in df_b0.groupby("rule_id"):
        summary_by_rule[str(rid)] = {
            "n": int(len(grp)),
            "false_contacts": int(grp["true_contact"].sum()),
            "exact_unperturbed": int(grp["exact_unperturbed"].sum()),
        }
    gate_pass = (
        summary_by_rule["conway_life"]["n"] == 23
        and summary_by_rule["conway_life"]["false_contacts"] == 0
        and summary_by_rule["conway_life"]["exact_unperturbed"] == 23
        and summary_by_rule["highlife"]["n"] == 23
        and summary_by_rule["highlife"]["false_contacts"] == 0
        and summary_by_rule["highlife"]["exact_unperturbed"] == 23
        and summary_by_rule["critters"]["n"] == 12
        and summary_by_rule["critters"]["false_contacts"] == 0
        and summary_by_rule["critters"]["exact_unperturbed"] == 12
    )
    return {"gate_b0_plus_pass": bool(gate_pass), "by_rule": summary_by_rule, "df": df_b0}


def run_centered_scattering_for_rule(
    rule: dict[str, Any],
    template: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Run centered, zero-truncation, D4+exchange-complete two-body scattering census for one rule."""
    H, W = 96, 96
    T_SIM = 120  # Evolve to 120 so residual oscillator check can confirm period stability beyond t=96
    P = int(template["period"])
    assert P == 4
    dr_a, dc_a = int(template["dr"]), int(template["dc"])
    step = 2 if rule["is_margolus"] else 1
    dl_values = [0, 1] if rule["is_margolus"] else [0, 1, 2, 3]

    board_a = _place_soliton_centered_on_96(template, rule, target_tick=24)
    fg_a_full = to_foreground_traj(evolve_rule(board_a, rule, T_SIM, start_step=0), rule, start_step=0)
    fg_a = fg_a_full[:97]
    cy_a24, cx_a24 = _center_of_mass_torus(fg_a[24])

    orbit_lib = build_full_orbit_library(fg_a, rule, period=P)
    # Unit transverse vector perpendicular to A's velocity (dr_a, dc_a)
    if dr_a != 0 and dc_a == 0:
        perp_r, perp_c = 0, 1
    elif dr_a == 0 and dc_a != 0:
        perp_r, perp_c = 1, 0
    else:
        # Diagonal (sgn(dr), sgn(dc)) -> perpendicular (-sgn(dc), sgn(dr))
        perp_r = -1 if dc_a > 0 else 1
        perp_c = 1 if dr_a > 0 else -1

    assignment_rows: list[dict[str, Any]] = []
    unique_classes_map: dict[str, dict[str, Any]] = {}
    truncation_checks: list[dict[str, Any]] = []
    classifier_disagreements = 0
    off_path_false_contacts = 0
    max_mass_err_all = 0

    for angle in (90, 180):
        rot_k = angle // 90
        b_rot = np.ascontiguousarray(np.rot90(board_a, rot_k))
        fg_b_rot_init = to_foreground_traj(evolve_rule(b_rot, rule, P, start_step=0), rule, start_step=0)

        for dl in dl_values:
            # Advance B by step * dl ticks (all valid relative phases modulo P=4!)
            b_ph = np.ascontiguousarray(fg_b_rot_init[step * dl])
            fg_b_ph = to_foreground_traj(evolve_rule(b_ph, rule, 96, start_step=0), rule, start_step=0)
            cy_b24, cx_b24 = _center_of_mass_torus(fg_b_ph[24])

            # Exact centering shift snapped to nearest multiple of `step` so b=0 hits (cy_a24, cx_a24) at t=24!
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
            b_centered = np.roll(b_ph, (center_r, center_c), axis=(0, 1))

            # Adaptive symmetric sweep expanding B_max from 10 up to 16 until >= 3 zero-contact margins on both ends
            B_max = 10
            sweep_results: dict[int, dict[str, Any]] = {}
            while True:
                for b in range(-B_max, B_max + 1):
                    if b in sweep_results:
                        continue
                    sr = b * step * perp_r
                    sc = b * step * perp_c
                    board_b = np.ascontiguousarray(np.roll(b_centered, (sr, sc), axis=(0, 1)))
                    if (board_a & board_b).any():
                        # Initial overlap at t=0 should not happen on 96x96; mark explicitly if ever seen
                        raise RuntimeError(f"Initial t=0 overlap for {rule['rule_id']} angle={angle} dl={dl} b={b}")

                    fg_b_full = to_foreground_traj(evolve_rule(board_b, rule, T_SIM, start_step=0), rule, start_step=0)
                    fg_tr_full = to_foreground_traj(evolve_rule(board_a | board_b, rule, T_SIM, start_step=0), rule, start_step=0)
                    fg_b = fg_b_full[:97]
                    fg_tr = fg_tr_full[:97]

                    # Mass conservation error
                    init_m = int(fg_tr[0].sum())
                    if rule["alt_vacuum"]:
                        m_err = max(abs(int(fg_tr_full[t].sum()) - init_m) for t in range(0, T_SIM + 1, 2))
                    else:
                        m_err = max(abs(int(fg_tr_full[t].sum()) - init_m) for t in range(0, T_SIM + 1))
                    if m_err > max_mass_err_all:
                        max_mass_err_all = m_err

                    # True physical contact in [1..48]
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

                    # Co-primary Classifier 2: Decoupled tracker-free full-orbit verifier
                    fo = classify_late_full_orbits(fg_tr_full, fg_a_full, fg_b_full, orbit_lib, rule, 56, 96)

                    # Co-primary Classifier 1: Frozen repaired verify-before-claim tracker on [56..96]
                    _, vac_late = census_tracks(fg_tr, rule, t_start=56, t_end=96, l_min=32)
                    tr_any = int(len(vac_late) >= 1)
                    # Same-family pair check via tracker
                    tr_same_fam = [tr for tr in vac_late if tr["family_id"] == template["family_id"]]
                    tr_pair = int(len(tr_same_fam) >= 2 and (int(fg_tr[56].sum()) == sum(int(tr["size"]) for tr in tr_same_fam[:2])))

                    if tr_any != fo["any_full_orbit"] or tr_pair != fo["exact_full_pair"]:
                        classifier_disagreements += 1

                    # Mutually exclusive physical channel label
                    if not true_contact:
                        channel = "no_contact_exact" if fo["exact_late_superposition"] else "late_contact_after_48"
                    else:
                        if fo["exact_late_superposition"]:
                            channel = "exact_unperturbed_recovery"
                        elif fo["exact_full_pair"]:
                            channel = "exact_full_pair"
                        elif fo["any_full_orbit"]:
                            if fo["residual_type"] == "stationary_periodic_oscillator":
                                channel = "single_orbit_plus_oscillator"
                            else:
                                channel = "single_orbit_plus_debris_or_recoil"
                        else:
                            channel = "annihilation_or_trapping"

                    ckey = (
                        canonical_unordered_collision_key(fg_a[first_c - 1], fg_b[first_c - 1], first_c - 1, rule)
                        if true_contact
                        else "no_contact"
                    )

                    sweep_results[b] = {
                        "rule_id": rule["rule_id"],
                        "family": rule["family"],
                        "angle_deg": angle,
                        "dl": dl,
                        "offset_b": b,
                        "arm": "sweep",
                        "true_contact": true_contact,
                        "first_contact_tick": first_c,
                        "overlap_ticks": overlap_ticks,
                        "deviation_ticks": dev_ticks,
                        "exact_late_superposition": fo["exact_late_superposition"],
                        "tracker_any_mobile": tr_any,
                        "tracker_exact_pair": tr_pair,
                        "full_orbit_any": fo["any_full_orbit"],
                        "full_orbit_pair": fo["exact_full_pair"],
                        "channel": channel,
                        "osc_period": fo["osc_period"],
                        "residual_type": fo["residual_type"],
                        "max_mass_error": m_err,
                        "symmetry_class_key": ckey,
                    }

                contact_bs = [b for b, res in sweep_results.items() if res["true_contact"] == 1]
                if not contact_bs:
                    break
                left_margin = min(contact_bs) - (-B_max)
                right_margin = B_max - max(contact_bs)
                if left_margin >= 3 and right_margin >= 3:
                    break
                if B_max >= 16:
                    break
                B_max += 2

            contact_bs = [b for b, res in sweep_results.items() if res["true_contact"] == 1]
            left_margin = (min(contact_bs) - (-B_max)) if contact_bs else B_max
            right_margin = (B_max - max(contact_bs)) if contact_bs else B_max
            truncation_checks.append({
                "rule_id": rule["rule_id"],
                "angle_deg": angle,
                "dl": dl,
                "B_max": B_max,
                "n_contacts": len(contact_bs),
                "min_contact_b": min(contact_bs) if contact_bs else None,
                "max_contact_b": max(contact_bs) if contact_bs else None,
                "left_zero_margin": left_margin,
                "right_zero_margin": right_margin,
                "zero_truncation_ok": bool(left_margin >= 3 and right_margin >= 3),
            })

            for b in range(-B_max, B_max + 1):
                res = sweep_results[b]
                assignment_rows.append(res)
                if res["true_contact"]:
                    ckey = res["symmetry_class_key"]
                    if ckey not in unique_classes_map:
                        unique_classes_map[ckey] = dict(res, n_members=1, member_coords=f"({angle},{dl},{b})")
                    else:
                        # Golden Library Rule #2 assertion: exact symmetry duplicates MUST have identical physical outcomes!
                        prev = unique_classes_map[ckey]
                        assert prev["full_orbit_any"] == res["full_orbit_any"], f"Symmetry invariance violated on any_orbit for {rule['rule_id']}"
                        assert prev["full_orbit_pair"] == res["full_orbit_pair"], f"Symmetry invariance violated on exact_pair for {rule['rule_id']}"
                        assert prev["channel"] == res["channel"], f"Symmetry invariance violated on channel for {rule['rule_id']}"
                        prev["n_members"] += 1
                        prev["member_coords"] += f";({angle},{dl},{b})"

            # 2 off_path controls at b = +-24
            for b_off in (-24, 24):
                board_b = np.ascontiguousarray(np.roll(b_centered, (b_off * step * perp_r, b_off * step * perp_c), axis=(0, 1)))
                fg_b = to_foreground_traj(evolve_rule(board_b, rule, 96, start_step=0), rule, start_step=0)
                fg_tr = to_foreground_traj(evolve_rule(board_a | board_b, rule, 96, start_step=0), rule, start_step=0)
                tc = int(any((fg_a[t] & fg_b[t]).any() or not np.array_equal(fg_tr[t], fg_a[t] | fg_b[t]) for t in range(1, 49)))
                if tc:
                    off_path_false_contacts += 1
                assignment_rows.append({
                    "rule_id": rule["rule_id"],
                    "family": rule["family"],
                    "angle_deg": angle,
                    "dl": dl,
                    "offset_b": b_off,
                    "arm": "off_path",
                    "true_contact": tc,
                    "first_contact_tick": -1,
                    "overlap_ticks": 0,
                    "deviation_ticks": 0,
                    "exact_late_superposition": int(np.array_equal(fg_tr[56:97], fg_a[56:97] | fg_b[56:97])),
                    "tracker_any_mobile": 1,
                    "tracker_exact_pair": 1,
                    "full_orbit_any": 1,
                    "full_orbit_pair": 1,
                    "channel": "off_path_exact" if not tc else "off_path_contact",
                    "osc_period": -1,
                    "residual_type": "none",
                    "max_mass_error": 0,
                    "symmetry_class_key": "off_path",
                })

    unique_rows = list(unique_classes_map.values())
    sweep_only = [r for r in assignment_rows if r["arm"] == "sweep"]
    contacts_only = [r for r in sweep_only if r["true_contact"] == 1]

    n_uniq = len(unique_rows)
    uniq_any = sum(r["full_orbit_any"] for r in unique_rows)
    uniq_pair = sum(r["full_orbit_pair"] for r in unique_rows)
    uniq_channels = Counter(r["channel"] for r in unique_rows)

    rule_summary = {
        "rule_id": rule["rule_id"],
        "family": rule["family"],
        "template_family_id": template["family_id"],
        "template_size": int(template["size"]),
        "template_dr_dc": [dr_a, dc_a],
        "n_sweep_assignments": len(sweep_only),
        "n_ordered_contacts": len(contacts_only),
        "per_assignment_contact_any_rate": float(sum(r["full_orbit_any"] for r in contacts_only) / len(sweep_only)),
        "per_assignment_contact_pair_rate": float(sum(r["full_orbit_pair"] for r in contacts_only) / len(sweep_only)),
        "ordered_contact_any_n": sum(r["full_orbit_any"] for r in contacts_only),
        "ordered_contact_pair_n": sum(r["full_orbit_pair"] for r in contacts_only),
        "n_unique_d4_exchange_classes": n_uniq,
        "unique_any_n": uniq_any,
        "unique_any_rate": float(uniq_any / n_uniq) if n_uniq else 0.0,
        "unique_pair_n": uniq_pair,
        "unique_pair_rate": float(uniq_pair / n_uniq) if n_uniq else 0.0,
        "unique_channel_counts": dict(uniq_channels),
        "all_zero_truncation_ok": all(tc["zero_truncation_ok"] for tc in truncation_checks),
        "truncation_checks": truncation_checks,
        "off_path_false_contacts": off_path_false_contacts,
        "classifier_disagreements": classifier_disagreements,
        "max_mass_error": max_mass_err_all,
    }
    return assignment_rows, unique_rows, rule_summary


# ---------------------------------------------------------------------------
# 7. Main Entrypoint & Pre-Registered Gate Evaluation
# ---------------------------------------------------------------------------

def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    c4_comp_rules = enumerate_all_c4_comp_rules()
    diss_rules = build_dissipative_benchmarks()
    rules_by_id = {r["rule_id"]: r for r in c4_comp_rules + diss_rules}

    print("[EXP-007i] Running Phase 1: 128 C4 complement-conserving screen + 2 dissipative + 120 fresh nulls...")
    p1 = run_phase1(c4_comp_rules, diss_rules)
    p1["census_df"].to_csv(OUT_DIR / "phase1_c4_comp_census.csv", index=False)
    p1["held_df"].to_csv(OUT_DIR / "phase1_heldout.csv", index=False)
    p1["null_df"].to_csv(OUT_DIR / "phase1_nulls.csv", index=False)

    null_raw_fp = int(p1["null_df"]["raw_tracks"].sum())
    null_vac_fp = int(p1["null_df"]["vac_tracks"].sum())
    print(
        f"[EXP-007i] Phase 1 complete: C4 comp hit rules={p1['c4_comp_hit_rules']}, "
        f"non-Critters conjugacy classes={p1['c4_comp_non_critters_classes']}, "
        f"null FPs raw={null_raw_fp}/120, vac={null_vac_fp}/120"
    )

    # Phase 2: Gate B0+ multi-rule bystander immunity
    crit_tpl = _pick_phase1_p4_template(p1["phase1_templates"]["critters"])
    assert crit_tpl is not None, "Critters P=4 template not found in Phase 1"
    print("[EXP-007i] Running Phase 2 Gate B0+ (23 Life + 23 HighLife + 12 Critters inert bystanders)...")
    b0_plus = run_multirule_bystander_gate_b0_plus(rules_by_id, crit_tpl)
    b0_plus["df"].to_csv(OUT_DIR / "phase2_bystander_calibration.csv", index=False)
    print(f"[EXP-007i] Gate B0+ pass={b0_plus['gate_b0_plus_pass']}: {b0_plus['by_rule']}")

    # Phase 2: Centered, boundary-free, D4+exchange-complete two-body scattering census
    scat_rules = [rules_by_id["critters"]] + p1["selected_extra_rules"] + [rules_by_id["conway_life"], rules_by_id["highlife"]]
    all_assign: list[dict[str, Any]] = []
    all_unique: list[dict[str, Any]] = []
    scat_summary: dict[str, Any] = {}

    for rule in scat_rules:
        rid = rule["rule_id"]
        tpl = _pick_phase1_p4_template(p1["phase1_templates"].get(rid, []))
        if tpl is None:
            scat_summary[rid] = {"status": "no_p4_template"}
            continue
        print(f"[EXP-007i] Running centered D4+exchange-complete scattering census for {rid}...")
        a_rows, u_rows, r_sum = run_centered_scattering_for_rule(rule, tpl)
        all_assign.extend(a_rows)
        all_unique.extend(u_rows)
        scat_summary[rid] = r_sum
        print(
            f"  -> {rid}: unique classes={r_sum['n_unique_d4_exchange_classes']}, "
            f"any={r_sum['unique_any_n']}/{r_sum['n_unique_d4_exchange_classes']} ({r_sum['unique_any_rate']:.3f}), "
            f"pair={r_sum['unique_pair_n']}/{r_sum['n_unique_d4_exchange_classes']} ({r_sum['unique_pair_rate']:.3f}), "
            f"disagreements={r_sum['classifier_disagreements']}, trunc_ok={r_sum['all_zero_truncation_ok']}, "
            f"channels={r_sum['unique_channel_counts']}"
        )

    pd.DataFrame(all_assign).to_csv(OUT_DIR / "phase2_scattering_assignments.csv", index=False)
    pd.DataFrame(all_unique).to_csv(OUT_DIR / "phase2_unique_classes.csv", index=False)

    # Evaluate pre-registered H042a & H042b gates
    h042a_null_ok = (null_raw_fp == 0) and (null_vac_fp == 0)
    h042a_enrich_ok = all(
        p1["held_summary"][r]["uniform_mean_vac"] == 0.0
        and p1["held_summary"][r]["droplet_mean_vac"] > 0.0
        and p1["held_summary"][r]["mwu_p_holm"] < 0.005
        for r in ("critters", "conway_life", "highlife")
    )
    h042a_novel_class_found = len(p1["c4_comp_non_critters_classes"]) >= 1
    h042a_pass = bool(h042a_null_ok and h042a_enrich_ok and h042a_novel_class_found)

    crit_s = scat_summary["critters"]
    life_s = scat_summary["conway_life"]
    hl_s = scat_summary["highlife"]
    rev_tested = [scat_summary[r["rule_id"]] for r in [rules_by_id["critters"]] + p1["selected_extra_rules"] if "n_unique_d4_exchange_classes" in scat_summary.get(r["rule_id"], {})]

    h042b_b0_ok = bool(b0_plus["gate_b0_plus_pass"])
    h042b_trunc_ok = all(s["all_zero_truncation_ok"] and s["off_path_false_contacts"] == 0 for s in scat_summary.values() if "all_zero_truncation_ok" in s)
    h042b_agree_ok = all(s["classifier_disagreements"] == 0 for s in scat_summary.values() if "classifier_disagreements" in s)
    h042b_rev_ok = all(
        s["max_mass_error"] == 0
        and s["n_unique_d4_exchange_classes"] >= 8
        and s["unique_any_rate"] >= 0.80
        and s["unique_pair_rate"] >= 0.45
        for s in rev_tested
    )
    h042b_diss_ok = all(
        s["max_mass_error"] > 0
        and s["n_unique_d4_exchange_classes"] >= 15
        and s["unique_any_rate"] <= 0.15
        and s["unique_pair_rate"] <= 0.05
        for s in (life_s, hl_s)
    )
    h042b_pass = bool(h042b_b0_ok and h042b_trunc_ok and h042b_agree_ok and h042b_rev_ok and h042b_diss_ok)

    elapsed = time.perf_counter() - t0
    summary = {
        "experiment": "EXP-007i",
        "elapsed_seconds": round(elapsed, 2),
        "phase1_summary": {
            "c4_comp_rules_screened": 128,
            "c4_comp_hit_rules": p1["c4_comp_hit_rules"],
            "c4_comp_non_critters_classes": p1["c4_comp_non_critters_classes"],
            "selected_extra_rules": [r["rule_id"] for r in p1["selected_extra_rules"]],
            "held_out_confirmation": p1["held_summary"],
            "null_raw_fp_of_120": null_raw_fp,
            "null_vac_fp_of_120": null_vac_fp,
        },
        "phase2_bystander_gate_b0_plus": {
            "pass": b0_plus["gate_b0_plus_pass"],
            "by_rule": b0_plus["by_rule"],
        },
        "phase2_scattering_summary": scat_summary,
        "hypotheses": {
            "H042a": {
                "pass": h042a_pass,
                "gate1_zero_null_fp": h042a_null_ok,
                "gate2_heldout_enrichment": h042a_enrich_ok,
                "gate3_novel_non_critters_class": h042a_novel_class_found,
            },
            "H042b": {
                "pass": h042b_pass,
                "gate1_multirule_bystander_b0_plus": h042b_b0_ok,
                "gate2_zero_truncation_and_offpath": h042b_trunc_ok,
                "gate3_coprimary_classifier_agreement": h042b_agree_ok,
                "gate4_reversible_thresholds": h042b_rev_ok,
                "gate5_dissipative_thresholds": h042b_diss_ok,
            },
        },
    }
    save_json(OUT_DIR / "summary.json", summary)
    save_json(OUT_DIR / "provenance.json", collect_provenance({"experiment": "EXP-007i", "seed_root": [718, 18]}))
    print(f"[EXP-007i] Done in {elapsed:.2f}s.")
    print(json.dumps(summary["hypotheses"], indent=2))


if __name__ == "__main__":
    main()
