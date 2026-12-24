"""EXP-007h (H041a / H041b): Exhaustive C4 Mass-Conservative Reversible Block-CA Soliton Discovery
& Bystander-Safe, Shift-Tolerant Multi-Geometry Two-Body Scattering.

Pre-registered in experiments/EXP-007h/SPECIFICATION.md (commit 079f3a6).
"""

from __future__ import annotations

import csv
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from numba import njit
from scipy.stats import fisher_exact, mannwhitneyu

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from emergence.provenance import collect_provenance, save_json

# Preserve the original registration and results. The corrected detector is post hoc.
OUT_DIR = ROOT / "reports" / "verification" / "objects" / "corrected"
ALLOWED_PERIODS = (2, 4, 6, 8)
MIN_SIZE = 2
MAX_SIZE = 16
MAX_FG_DENSITY = 0.25


# ---------------------------------------------------------------------------
# 1. Exact 128 C4-Equivariant Mass-Conservative Margolus LUTs + Benchmarks
# ---------------------------------------------------------------------------

def rot90_code(code: int) -> int:
    """90-degree clockwise rotation of 2x2 block (a,b,d,e) -> (d,a,e,b)."""
    a = (code >> 3) & 1
    b = (code >> 2) & 1
    d = (code >> 1) & 1
    e = code & 1
    return (d << 3) | (a << 2) | (e << 1) | b


def rot90_pow(code: int, k: int) -> int:
    out = code
    for _ in range(k % 4):
        out = rot90_code(out)
    return out


def popcount4(code: int) -> int:
    return ((code >> 3) & 1) + ((code >> 2) & 1) + ((code >> 1) & 1) + (code & 1)


def build_c4_lut(r1: int, r2d: int, r2e: int, r3: int) -> np.ndarray:
    """Build exact 16-entry LUT for C4-equivariant mass-conserving 2x2 Margolus rule."""
    lut = np.empty(16, dtype=np.uint8)
    for code in range(16):
        k = popcount4(code)
        if k == 0 or k == 4:
            lut[code] = code
        elif k == 1:
            lut[code] = rot90_pow(code, r1)
        elif k == 2:
            if code in (9, 6):  # diagonals: 1001, 0110
                lut[code] = rot90_pow(code, r2d)
            else:  # edges: 1100, 0101, 0011, 1010
                lut[code] = rot90_pow(code, r2e)
        else:  # k == 3
            lut[code] = rot90_pow(code, r3)
    # Mathematical invariants: bijection, mass conservation, C4 equivariance
    assert len(set(lut.tolist())) == 16
    for c in range(16):
        assert popcount4(int(lut[c])) == popcount4(c)
        assert int(lut[rot90_code(c)]) == rot90_code(int(lut[c]))
    return lut


def build_critters_lut() -> np.ndarray:
    """Exact Toffoli-Margolus (1987) Critters forward 16-entry LUT."""
    lut = np.empty(16, dtype=np.uint8)
    for code in range(16):
        k = popcount4(code)
        if k == 2:
            lut[code] = code
        elif k == 3:
            lut[code] = 15 ^ rot90_pow(code, 2)
        else:
            lut[code] = 15 ^ code
    assert len(set(lut.tolist())) == 16
    return lut


CRITTERS_LUT = build_critters_lut()

KNOWN_C4_NAMES: dict[tuple[int, int, int, int], str] = {
    (2, 1, 2, 2): "margolus_gas",
    (2, 1, 0, 0): "margolus_bbm",
    (1, 0, 0, 0): "single_rotation_cw",
    (3, 0, 0, 0): "single_rotation_ccw",
    (0, 0, 0, 0): "identity",
    (2, 0, 2, 2): "free_streaming_180",
}


def chiral_canonical_tuple(t: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    """Canonical representative under reflection (r1, r2d, r2e, r3) <-> (-r1, r2d, -r2e, -r3) mod 4."""
    r1, r2d, r2e, r3 = t
    mirror = ((-r1) % 4, r2d, (-r2e) % 4, (-r3) % 4)
    return min(t, mirror)


def enumerate_all_c4_rules() -> list[dict[str, Any]]:
    rules: list[dict[str, Any]] = []
    for r1 in range(4):
        for r2d in range(2):
            for r2e in range(4):
                for r3 in range(4):
                    tup = (r1, r2d, r2e, r3)
                    base_id = f"c4_{r1}_{r2d}_{r2e}_{r3}"
                    rules.append(
                        {
                            "rule_id": base_id,
                            "alias": KNOWN_C4_NAMES.get(tup, ""),
                            "family": "c4_mass_conserving",
                            "params": tup,
                            "chiral_key": chiral_canonical_tuple(tup),
                            "lut": build_c4_lut(r1, r2d, r2e, r3),
                            "alt_vacuum": False,
                            "is_margolus": True,
                        }
                    )
    assert len(rules) == 128
    return rules


def build_benchmark_rules() -> list[dict[str, Any]]:
    return [
        {
            "rule_id": "critters",
            "alias": "critters",
            "family": "reversible_alt_vacuum",
            "params": None,
            "chiral_key": None,
            "lut": CRITTERS_LUT,
            "alt_vacuum": True,
            "is_margolus": True,
        },
        {
            "rule_id": "conway_life",
            "alias": "conway_life",
            "family": "dissipative_benchmark",
            "params": None,
            "chiral_key": None,
            "lut": None,
            "alt_vacuum": False,
            "is_margolus": False,
        },
    ]


@njit
def _evolve_margolus_lut(grid0: np.ndarray, lut: np.ndarray, n_steps: int, start_step: int) -> np.ndarray:
    H, W = grid0.shape
    traj = np.empty((n_steps + 1, H, W), dtype=np.uint8)
    for r in range(H):
        for c in range(W):
            traj[0, r, c] = grid0[r, c]
    for t in range(n_steps):
        offset = (start_step + t) & 1
        prev = traj[t]
        nxt = traj[t + 1]
        for r in range(0, H, 2):
            r0 = (r + offset) % H
            r1 = (r + 1 + offset) % H
            for c in range(0, W, 2):
                c0 = (c + offset) % W
                c1 = (c + 1 + offset) % W
                code = (prev[r0, c0] << 3) | (prev[r0, c1] << 2) | (prev[r1, c0] << 1) | prev[r1, c1]
                out = lut[code]
                nxt[r0, c0] = (out >> 3) & 1
                nxt[r0, c1] = (out >> 2) & 1
                nxt[r1, c0] = (out >> 1) & 1
                nxt[r1, c1] = out & 1
    return traj


def _step_life(board: np.ndarray) -> np.ndarray:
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
    return ((n == 3) | ((n == 2) & (board == 1))).astype(np.uint8)


def evolve_rule(grid0: np.ndarray, rule: dict[str, Any], n_steps: int, start_step: int = 0) -> np.ndarray:
    g = np.ascontiguousarray(grid0, dtype=np.uint8)
    if rule["is_margolus"]:
        return _evolve_margolus_lut(g, rule["lut"], n_steps, start_step)
    H, W = g.shape
    traj = np.empty((n_steps + 1, H, W), dtype=np.uint8)
    traj[0] = g
    curr = g
    for t in range(n_steps):
        curr = _step_life(curr)
        traj[t + 1] = curr
    return traj


def to_foreground_traj(traj: np.ndarray, rule: dict[str, Any], start_step: int = 0) -> np.ndarray:
    """Exact vacuum subtraction (Critters vacuum alternates v(t) = t & 1; all others v(t) = 0)."""
    if not rule["alt_vacuum"]:
        return traj
    out = traj.copy()
    for idx in range(out.shape[0]):
        if (start_step + idx) & 1:
            out[idx] ^= 1
    return out


# ---------------------------------------------------------------------------
# 2. Exact Torus Isolated Component Extraction & Periodic Soliton Detector
# ---------------------------------------------------------------------------

def extract_isolated_components(
    fg: np.ndarray,
    min_size: int = MIN_SIZE,
    max_size: int = MAX_SIZE,
) -> list[tuple[tuple[int, int, bytes], int, int, int, int, int, np.ndarray]]:
    """Return isolated 8-connected components with zero other live cells in 1-cell Chebyshev halo.

    Each element: (mask_key, r0, c0, h, w, size, mask_array).
    """
    H, W = fg.shape
    if float(fg.mean()) > MAX_FG_DENSITY:
        return []
    visited = np.zeros((H, W), dtype=np.uint8)
    ys, xs = np.nonzero(fg)
    comps: list[tuple[tuple[int, int, bytes], int, int, int, int, int, np.ndarray]] = []
    half_h = H // 2
    half_w = W // 2

    for r_start, c_start in zip(ys.tolist(), xs.tolist()):
        if visited[r_start, c_start]:
            continue
        visited[r_start, c_start] = 1
        stack = [(r_start, c_start)]
        pixels = [(r_start, c_start)]
        too_big = False
        while stack:
            r, c = stack.pop()
            for dr in (-1, 0, 1):
                nr = (r + dr) % H
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    nc = (c + dc) % W
                    if fg[nr, nc] and not visited[nr, nc]:
                        visited[nr, nc] = 1
                        stack.append((nr, nc))
                        if len(pixels) <= max_size:
                            pixels.append((nr, nc))
                        else:
                            too_big = True
        size = len(pixels)
        if too_big or size < min_size or size > max_size:
            continue

        # Unwrap relative to first pixel (safe since size <= 16 and H, W >= 32)
        r_ref, c_ref = pixels[0]
        drs = [((pr - r_ref + half_h) % H) - half_h for pr, _ in pixels]
        dcs = [((pc - c_ref + half_w) % W) - half_w for _, pc in pixels]
        min_dr, max_dr = min(drs), max(drs)
        min_dc, max_dc = min(dcs), max(dcs)
        h = max_dr - min_dr + 1
        w = max_dc - min_dc + 1
        if h + 2 >= H or w + 2 >= W:
            continue
        r0 = (r_ref + min_dr) % H
        c0 = (c_ref + min_dc) % W

        # 1-cell Chebyshev halo isolation check
        box_sum = 0
        for rr in range(-1, h + 1):
            gr = (r0 + rr) % H
            for cc in range(-1, w + 1):
                box_sum += int(fg[gr, (c0 + cc) % W])
        if box_sum != size:
            continue

        mask = np.zeros((h, w), dtype=np.uint8)
        for dr_i, dc_i in zip(drs, dcs):
            mask[dr_i - min_dr, dc_i - min_dc] = 1
        mask_key = (h, w, mask.tobytes())
        comps.append((mask_key, r0, c0, h, w, size, mask))
    return comps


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
    """Verify exact self-propagation in an empty torus preserving exact Margolus spatial+temporal parity."""
    h, w = mask.shape
    if h >= box_size - 4 or w >= box_size - 4:
        return False, ""
    board = np.zeros((box_size, box_size), dtype=np.uint8)
    base_r = 12 + (r0 & 1)
    base_c = 12 + (c0 & 1)
    board[base_r : base_r + h, base_c : base_c + w] = mask
    # For alternating vacuum rules, t0 is always even here (t0 & 1 == 0), so vacuum == 0
    if rule["alt_vacuum"] and (t0 & 1):
        board ^= 1
    traj = evolve_rule(board, rule, 2 * period, start_step=t0)
    fg = to_foreground_traj(traj, rule, start_step=t0)
    expected_1 = np.roll(fg[0], (dr, dc), axis=(0, 1))
    expected_2 = np.roll(fg[0], (2 * dr, 2 * dc), axis=(0, 1))
    if not (np.array_equal(fg[period], expected_1) and np.array_equal(fg[2 * period], expected_2)):
        return False, ""

    # Canonical D4-phase family identifier across all P single-tick phases
    best_sig: tuple[int, int, bytes] | None = None
    for k in range(period):
        frame_k = fg[k]
        ys, xs = np.nonzero(frame_k)
        if ys.size == 0:
            return False, ""
        # Unwrap on 32x32 torus
        r_ref, c_ref = int(ys[0]), int(xs[0])
        drs = [((int(pr) - r_ref + box_size // 2) % box_size) - box_size // 2 for pr in ys]
        dcs = [((int(pc) - c_ref + box_size // 2) % box_size) - box_size // 2 for pc in xs]
        min_dr, max_dr = min(drs), max(drs)
        min_dc, max_dc = min(dcs), max(dcs)
        hk = max_dr - min_dr + 1
        wk = max_dc - min_dc + 1
        mk = np.zeros((hk, wk), dtype=np.uint8)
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
    fam_id = f"{best_sig[0]}x{best_sig[1]}:{best_sig[2].hex()}"
    return True, fam_id


def detect_composite_solitons(
    fg_traj: np.ndarray,
    rule: dict[str, Any] | None,
    t_start: int = 40,
    t_end: int | None = None,
    l_min: int = 32,
    periods: tuple[int, ...] = ALLOWED_PERIODS,
    start_step_offset: int = 0,
) -> list[dict[str, Any]]:
    """Exact morphology-locked, constant-velocity composite (s >= 2) periodic soliton detector.

    With no rule, return raw candidates. With a rule, verify before claiming
    any nodes so that disconnected phases cannot suppress valid tracks.
    """
    T_total, H, W = fg_traj.shape
    if t_end is None:
        t_end = T_total - 1
    # Align t_start to even parity so every sampled frame shares identical Margolus parity
    if t_start & 1:
        t_start += 1
    t_list = list(range(t_start, min(t_end, T_total - 1) + 1, 2))
    n_frames = len(t_list)
    if n_frames < 2:
        return []

    comps_per_frame = [extract_isolated_components(fg_traj[t]) for t in t_list]
    by_key: list[dict[tuple[int, int, bytes], set[tuple[int, int]]]] = []
    mask_lookup: list[dict[tuple[int, int, bytes], np.ndarray]] = []
    anchors_per_frame: list[list[tuple[int, int]]] = []

    for comps in comps_per_frame:
        d: dict[tuple[int, int, bytes], set[tuple[int, int]]] = {}
        ml: dict[tuple[int, int, bytes], np.ndarray] = {}
        anc: list[tuple[int, int]] = []
        for mask_key, r0, c0, h, w, size, mask in comps:
            d.setdefault(mask_key, set()).add((r0, c0))
            ml[mask_key] = mask
            anc.append((r0, c0))
        by_key.append(d)
        mask_lookup.append(ml)
        anchors_per_frame.append(anc)

    half_h = H // 2
    half_w = W // 2
    claimed_nodes: set[tuple[int, int, int]] = set()  # (frame_idx, r0, c0)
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
                    if dr == 0 and dc == 0:
                        continue
                    if max(abs(dr), abs(dc)) > P:
                        continue

                    # Verify exact bitmask + exact integer anchor at all required periodic checkpoints
                    ok = True
                    for m in range(2, n_intervals + 1):
                        rr = (r0 + m * dr) % H
                        cc = (c0 + m * dc) % W
                        if (rr, cc) not in by_key[i0 + m * step_idx].get(mask_key, ()):
                            ok = False
                            break
                    if not ok:
                        continue

                    # Verify intermediate even-frame light-cone continuity across the minimum span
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

                    # Extend forward along exact (P, dr, dc) chain as far as it persists
                    m_max = n_intervals
                    while i0 + (m_max + 1) * step_idx < n_frames:
                        rr = (r0 + (m_max + 1) * dr) % H
                        cc = (c0 + (m_max + 1) * dc) % W
                        if (rr, cc) in by_key[i0 + (m_max + 1) * step_idx].get(mask_key, ()):
                            m_max += 1
                        else:
                            break

                    # Claim all periodic checkpoint nodes along this worldline (and intermediate matches)
                    nodes = [
                        (i0 + m * step_idx, (r0 + m * dr) % H, (c0 + m * dc) % W)
                        for m in range(m_max + 1)
                    ]
                    if sum(1 for nd in nodes if nd in claimed_nodes) >= 2:
                        continue
                    t0_abs = t_list[i0] + start_step_offset
                    vac_ok = False
                    fam_id = ""
                    if rule is not None:
                        ckey = (mask_key[2], h, w, r0 & 1, c0 & 1, t0_abs & 1, P, dr, dc)
                        if ckey not in vac_cache:
                            vac_cache[ckey] = verify_vacuum_soliton(
                                mask, r0, c0, t0_abs, P, dr, dc, rule
                            )
                        vac_ok, fam_id = vac_cache[ckey]
                        if not vac_ok:
                            continue

                    for nd in nodes:
                        claimed_nodes.add(nd)
                    # Also claim intermediate frames along the same ray so larger P does not double-count
                    for j in range(i0, i0 + m_max * step_idx + 1):
                        frac = (j - i0) / float(step_idx)
                        rexp = (r0 + frac * dr) % H
                        cexp = (c0 + frac * dc) % W
                        for ar, ac in anchors_per_frame[j]:
                            ddr = abs(((ar - rexp + half_h) % H) - half_h)
                            ddc = abs(((ac - cexp + half_w) % W) - half_w)
                            if max(ddr, ddc) <= 2.5:
                                claimed_nodes.add((j, ar, ac))

                    tracks.append(
                        {
                            "period": int(P),
                            "dr": int(dr),
                            "dc": int(dc),
                            "size": int(size),
                            "h": int(h),
                            "w": int(w),
                            "r0": int(r0),
                            "c0": int(c0),
                            "t0": int(t0_abs),
                            "duration_ticks": int(m_max * P),
                            "n_checkpoints": int(m_max + 1),
                            "vacuum_verified": bool(vac_ok),
                            "family_id": fam_id,
                            "mask_hex": mask_key[2].hex(),
                            "mask": mask,
                        }
                    )
                    break  # matched this component at i0
    return tracks


def census_tracks(fg: np.ndarray, rule: dict[str, Any]) -> tuple[list, list]:
    """Keep the raw detector blind to the rule and count verified tracks independently."""
    raw = detect_composite_solitons(fg, rule=None)
    # The first candidate has no prior claims to obstruct it.
    verified = detect_composite_solitons(fg, rule=rule) if raw else []
    return raw, verified


# ---------------------------------------------------------------------------
# 3. Initial Condition Generators (Disjoint SeedSequence([717, ...]))
# ---------------------------------------------------------------------------

def make_localized_droplet(H: int, W: int, patch: int, density: float, rng: np.random.Generator) -> np.ndarray:
    grid = np.zeros((H, W), dtype=np.uint8)
    r0 = (H - patch) // 2
    c0 = (W - patch) // 2
    n_cells = patch * patch
    n_ones = int(round(density * n_cells))
    flat = np.zeros(n_cells, dtype=np.uint8)
    flat[:n_ones] = 1
    rng.shuffle(flat)
    grid[r0 : r0 + patch, c0 : c0 + patch] = flat.reshape(patch, patch)
    return grid


def make_matched_uniform(H: int, W: int, n_ones: int, rng: np.random.Generator) -> np.ndarray:
    flat = np.zeros(H * W, dtype=np.uint8)
    flat[:n_ones] = 1
    rng.shuffle(flat)
    return flat.reshape(H, W)


def holm_bonferroni(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    adj = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, pvals[idx] * (m - rank))
        running_max = max(running_max, val)
        adj[idx] = running_max
    return adj


# ---------------------------------------------------------------------------
# 4. Phase 3: Bystander-Safe, Shift-Tolerant Calibration & Two-Body Scattering
# ---------------------------------------------------------------------------

def life_canonical_glider(H: int = 96, W: int = 96) -> np.ndarray:
    board = np.zeros((H, W), dtype=np.uint8)
    board[32:35, 32:35] = [[0, 1, 0], [0, 0, 1], [1, 1, 1]]
    return board


def measure_bystander_safe_collision(
    fg_ref: np.ndarray,
    fg_obs: np.ndarray,
    fg_trial: np.ndarray,
    rule: dict[str, Any],
    contact_t_max: int,
    late_t_start: int,
    late_t_end: int,
    l_min_late: int,
    target_family_id: str,
    start_step_offset: int = 0,
) -> dict[str, Any]:
    """Bystander-safe superposition-difference contact + shift-tolerant late-window soliton recovery."""
    # Exact superposition deviation in [1..contact_t_max]
    sup = fg_ref[1 : contact_t_max + 1] | fg_obs[1 : contact_t_max + 1]
    overlap = (fg_ref[1 : contact_t_max + 1] & fg_obs[1 : contact_t_max + 1]).any(axis=(1, 2))
    diff_sup = (fg_trial[1 : contact_t_max + 1] != sup).any(axis=(1, 2))
    contact_ticks = np.flatnonzero(overlap | diff_sup) + 1
    true_contact = int(contact_ticks.size > 0)
    first_contact = int(contact_ticks[0]) if true_contact else None

    # Late-window exact superposition check (exact unperturbed recovery of target+obstacle)
    late_sup = fg_ref[late_t_start : late_t_end + 1] | fg_obs[late_t_start : late_t_end + 1]
    exact_superposition_late = bool(np.array_equal(fg_trial[late_t_start : late_t_end + 1], late_sup))

    # Late-window exact periodic composite soliton detection (handles shifted/deflected survivors)
    late_tracks = detect_composite_solitons(
        fg_trial,
        rule=rule,
        t_start=late_t_start,
        t_end=late_t_end,
        l_min=l_min_late,
        start_step_offset=start_step_offset,
    )
    vac_tracks = [tr for tr in late_tracks if tr["vacuum_verified"]]
    same_fam = [tr for tr in vac_tracks if tr["family_id"] == target_family_id]

    if exact_superposition_late and len(same_fam) >= 1:
        outcome = "exact_unperturbed"
    elif len(same_fam) >= 1:
        outcome = "elastic_shifted_or_deflected"
    elif len(vac_tracks) >= 1:
        outcome = "inelastic_soliton"
    else:
        outcome = "annihilation_or_trapping"

    # Mass conservation error across entire trajectory (for Critters, check even ticks)
    init_mass = int(fg_trial[0].sum())
    if rule["alt_vacuum"]:
        masses = [int(fg_trial[t].sum()) for t in range(0, fg_trial.shape[0], 2)]
    else:
        masses = [int(fg_trial[t].sum()) for t in range(fg_trial.shape[0])]
    max_mass_err = max(abs(m - init_mass) for m in masses)

    return {
        "true_contact": true_contact,
        "first_contact_tick": first_contact,
        "exact_superposition_late": int(exact_superposition_late),
        "same_family_survivor_count": len(same_fam),
        "total_mobile_soliton_count": len(vac_tracks),
        "any_mobile_soliton_survived": int(len(vac_tracks) >= 1),
        "two_body_elastic_pair_survival": int(len(same_fam) >= 2),
        "outcome_class": outcome,
        "max_mass_error": int(max_mass_err),
    }


def run_phase3_bystander_calibration(life_rule: dict[str, Any]) -> dict[str, Any]:
    """Calibration Gate B0: Session 11's 23 inert Life bystanders + 5 EXP-007g arms."""
    glider0 = life_canonical_glider(96, 96)
    ref0 = evolve_rule(glider0, life_rule, 48)
    # Identify canonical family ID directly from ref0
    ref_tracks = detect_composite_solitons(ref0, life_rule, t_start=0, t_end=48, l_min=16)
    vac_ref = [tr for tr in ref_tracks if tr["vacuum_verified"]]
    assert len(vac_ref) >= 1
    life_fam = vac_ref[0]["family_id"]

    # Reproduce Session 11 Role 6 exact scan of [35..48]^2 to find the exact 23 inert bystanders
    # (placements where trial == ref | block for all ticks 0..48, yet block enters +-2 ref box in [32..48])
    bystander_coords: list[tuple[int, int]] = []
    for r in range(35, 49):
        for c in range(35, 49):
            blk = np.zeros((96, 96), dtype=np.uint8)
            blk[r : r + 2, c : c + 2] = 1
            if (glider0 & blk).any():
                continue
            trial = evolve_rule(glider0 | blk, life_rule, 48)
            ref_blk = np.broadcast_to(blk[None, :, :], ref0.shape)
            sup = ref0 | ref_blk
            if not np.array_equal(trial, sup):
                continue
            # Check whether legacy EXP-007g +-2 box flagged recovered=0 in ticks 32..48
            legacy_box_hit = False
            for t in range(32, 49):
                ys, xs = np.nonzero(ref0[t])
                box = np.s_[ys.min() - 2 : ys.max() + 3, xs.min() - 2 : xs.max() + 3]
                if not np.array_equal(ref0[t][box], trial[t][box]):
                    legacy_box_hit = True
                    break
            if legacy_box_hit:
                bystander_coords.append((r, c))

    assert len(bystander_coords) == 23, f"Expected exact 23 Session 11 bystanders, got {len(bystander_coords)}"

    rows: list[dict[str, Any]] = []
    # 1. All 23 Session 11 bystanders
    for r, c in bystander_coords:
        blk = np.zeros((96, 96), dtype=np.uint8)
        blk[r : r + 2, c : c + 2] = 1
        obs_traj = evolve_rule(blk, life_rule, 48)
        trial = evolve_rule(glider0 | blk, life_rule, 48)
        res = measure_bystander_safe_collision(
            ref0, obs_traj, trial, life_rule,
            contact_t_max=31, late_t_start=32, late_t_end=48, l_min_late=12,
            target_family_id=life_fam,
        )
        rows.append({"arm": "session11_bystander", "phase": 0, "r": r, "c": c, **res})

    # 2. All 5 EXP-007g arms across 4 phases
    phases = evolve_rule(glider0, life_rule, 7)
    for phase in range(4):
        g_p = phases[phase]
        ref_p = evolve_rule(g_p, life_rule, 48)
        for arm in ("sham", "off_path", "single", "internal", "block"):
            obs0 = np.zeros((96, 96), dtype=np.uint8)
            if arm == "sham":
                start = g_p.copy()
            elif arm == "internal":
                start = g_p.copy()
                r_del, c_del = tuple(int(v) for v in np.argwhere(g_p)[0])
                start[r_del, c_del] = 0
            elif arm == "single":
                obs0[39, 39] = 1
                start = g_p | obs0
            elif arm == "block":
                obs0[39:41, 39:41] = 1
                start = g_p | obs0
            elif arm == "off_path":
                obs0[39:41, 65:67] = 1
                start = g_p | obs0
            obs_traj = evolve_rule(obs0, life_rule, 48)
            trial = evolve_rule(start, life_rule, 48)
            res = measure_bystander_safe_collision(
                ref_p, obs_traj, trial, life_rule,
                contact_t_max=31, late_t_start=32, late_t_end=48, l_min_late=12,
                target_family_id=life_fam,
            )
            rows.append({"arm": arm, "phase": phase, "r": -1, "c": -1, **res})

    bys_rows = [row for row in rows if row["arm"] == "session11_bystander"]
    bys_false_contacts = sum(row["true_contact"] for row in bys_rows)
    bys_exact_recov = sum(1 for row in bys_rows if row["outcome_class"] == "exact_unperturbed")

    arm_summary: dict[str, dict[str, Any]] = {}
    for arm in ("session11_bystander", "sham", "off_path", "single", "internal", "block"):
        sub = [row for row in rows if row["arm"] == arm]
        arm_summary[arm] = {
            "n": len(sub),
            "true_contacts": sum(row["true_contact"] for row in sub),
            "exact_unperturbed": sum(1 for row in sub if row["outcome_class"] == "exact_unperturbed"),
            "any_mobile_survived": sum(row["any_mobile_soliton_survived"] for row in sub),
        }

    gate_b0_pass = (
        len(bys_rows) == 23
        and bys_false_contacts == 0
        and bys_exact_recov == 23
        and all(
            arm_summary[a]["true_contacts"] == 0 and arm_summary[a]["exact_unperturbed"] == 4
            for a in ("sham", "off_path", "single")
        )
        and all(
            arm_summary[a]["true_contacts"] == 4 and arm_summary[a]["any_mobile_survived"] == 0
            for a in ("internal", "block")
        )
    )
    return {
        "gate_b0_pass": bool(gate_b0_pass),
        "bystander_coords": bystander_coords,
        "arm_summary": arm_summary,
        "rows": rows,
    }


def _place_soliton_on_96(
    mask: np.ndarray,
    r0_par: int,
    c0_par: int,
    dr: int,
    dc: int,
    P: int,
    rule: dict[str, Any],
    H: int = 96,
    W: int = 96,
    target_tick: int = 24,
) -> np.ndarray:
    """Place soliton A so its trajectory passes near (48, 48) around target_tick, preserving exact parity."""
    h, w = mask.shape
    k_back = max(1, int(round(target_tick / float(P))))
    r_start = (H // 2 - k_back * dr - h // 2) % H
    c_start = (W // 2 - k_back * dc - w // 2) % W
    # Adjust by 0 or 1 to match exact Margolus spatial parity (r0_par, c0_par)
    if (r_start & 1) != (r0_par & 1):
        r_start = (r_start + 1) % H
    if (c_start & 1) != (c0_par & 1):
        c_start = (c_start + 1) % W
    board = np.zeros((H, W), dtype=np.uint8)
    for rr in range(h):
        for cc in range(w):
            if mask[rr, cc]:
                board[(r_start + rr) % H, (c_start + cc) % W] = 1
    # Verify exact vacuum propagation before returning
    t_check = evolve_rule(board, rule, P, start_step=0)
    fg_check = to_foreground_traj(t_check, rule, start_step=0)
    assert np.array_equal(fg_check[P], np.roll(fg_check[0], (dr, dc), axis=(0, 1))), (
        f"Soliton placement failed vacuum check for {rule['rule_id']}"
    )
    return board


def _canonical_pair_key(boardA: np.ndarray, boardB: np.ndarray, is_margolus: bool) -> bytes:
    """Translation-invariant signature (modulo 2x2 parity for Margolus) to deduplicate spacetime shifts."""
    ys, xs = np.nonzero(boardA)
    r_ref = int(ys.min())
    c_ref = int(xs.min())
    if is_margolus:
        # Shift by even multiples only
        sr = -(r_ref - (r_ref & 1))
        sc = -(c_ref - (c_ref & 1))
    else:
        sr = -r_ref
        sc = -c_ref
    a_norm = np.roll(boardA, (sr, sc), axis=(0, 1))
    b_norm = np.roll(boardB, (sr, sc), axis=(0, 1))
    # Combine with role tag (1 for A, 2 for B, 3 for overlap)
    comb = (a_norm + 2 * b_norm).astype(np.uint8)
    return comb.tobytes()


def run_two_body_scattering_for_rule(
    rule: dict[str, Any],
    template: dict[str, Any],
) -> list[dict[str, Any]]:
    """Run multi-offset moving two-body soliton-soliton scattering (90-deg and 180-deg)."""
    H, W = 96, 96
    T_total = 96
    mask = template["mask"]
    P = int(template["period"])
    dr = int(template["dr"])
    dc = int(template["dc"])
    r0_par = int(template["r0"] & 1)
    c0_par = int(template["c0"] & 1)
    fam_id = str(template["family_id"])

    boardA = _place_soliton_on_96(mask, r0_par, c0_par, dr, dc, P, rule, H=H, W=W, target_tick=24)
    trajA = evolve_rule(boardA, rule, T_total, start_step=0)
    fgA = to_foreground_traj(trajA, rule, start_step=0)

    # Transverse integer unit vector orthogonal to velocity (dr, dc)
    # If diagonal (|dr|==|dc|), orthogonal is (-sign(dc), sign(dr)); if axial, (-sign(dc), sign(dr)) works too!
    sdr = 0 if dr == 0 else (1 if dr > 0 else -1)
    sdc = 0 if dc == 0 else (1 if dc > 0 else -1)
    perp_r, perp_c = -sdc, sdr
    shift_step = 2 if rule["is_margolus"] else 1

    # Deduplicate initial pair configurations AND exact spacetime translations (t_shift up to 16)
    seen_keys: set[bytes] = set()
    rows: list[dict[str, Any]] = []

    for angle_deg, rot_k in ((90, 1), (180, 2)):
        baseB0 = np.ascontiguousarray(np.rot90(boardA, rot_k))
        # Verify rot90 equivariance preserves exact vacuum soliton
        drB, dcB = dr, dc
        for _ in range(rot_k):
            # np.rot90(k=1) maps (r, c) -> (W-1-c, r), so displacement (dr, dc) -> (-dc, dr)
            drB, dcB = -dcB, drB
        chkB = to_foreground_traj(evolve_rule(baseB0, rule, P, start_step=0), rule, start_step=0)
        assert np.array_equal(chkB[P], np.roll(chkB[0], (drB, dcB), axis=(0, 1))), (
            f"Rotated soliton B failed vacuum check for {rule['rule_id']} rot={rot_k}"
        )

        # Two longitudinal phase shifts dl in {0, 1}: advance B by 2*dl ticks (strictly valid even parity!)
        baseB_by_dl = {
            0: baseB0,
            1: to_foreground_traj(evolve_rule(baseB0, rule, 2, start_step=0), rule, start_step=0)[2],
        }

        # 2 non-colliding off_path controls + 11 transverse offsets b in {-5..+5}
        offset_list: list[tuple[str, int, int]] = [
            ("off_path", -20, 0),
            ("off_path", 20, 0),
        ]
        for b in range(-5, 6):
            for dl in (0, 1):
                offset_list.append(("collision_sweep", b, dl))

        for arm_kind, b, dl in offset_list:
            sr = shift_step * b * perp_r
            sc = shift_step * b * perp_c
            boardB = np.roll(baseB_by_dl[dl], (sr, sc), axis=(0, 1))

            # Skip initial overlap at t=0 (not a separated two-body scattering initial state)
            if (boardA & boardB).any():
                continue

            # Deduplicate exact spatial/time-shifted twins for collision_sweep
            if arm_kind == "collision_sweep":
                # Check if (boardA, boardB) matches any previously tested pair shifted by 0..16 even ticks
                pair_k = _canonical_pair_key(boardA, boardB, rule["is_margolus"])
                if pair_k in seen_keys:
                    continue
                seen_keys.add(pair_k)

            trajB = evolve_rule(boardB, rule, T_total, start_step=0)
            fgB = to_foreground_traj(trajB, rule, start_step=0)

            # Register future non-interacting pair keys up to 16 ticks so pure time-shifts of the SAME
            # collision are also deduplicated!
            if arm_kind == "collision_sweep":
                for t_sh in range(2, 18, 2):
                    if (fgA[t_sh] & fgB[t_sh]).any():
                        break
                    seen_keys.add(_canonical_pair_key(fgA[t_sh], fgB[t_sh], rule["is_margolus"]))

            trial_init = (boardA | boardB).astype(np.uint8)
            traj_trial = evolve_rule(trial_init, rule, T_total, start_step=0)
            fg_trial = to_foreground_traj(traj_trial, rule, start_step=0)

            res = measure_bystander_safe_collision(
                fgA, fgB, fg_trial, rule,
                contact_t_max=48, late_t_start=56, late_t_end=96, l_min_late=32,
                target_family_id=fam_id,
            )
            rows.append(
                {
                    "rule_id": rule["rule_id"],
                    "alias": rule["alias"],
                    "family": rule["family"],
                    "template_family_id": fam_id,
                    "template_period": P,
                    "template_size": int(template["size"]),
                    "angle_deg": angle_deg,
                    "arm_kind": arm_kind,
                    "offset_b": b,
                    "shift_cells_r": sr,
                    "shift_cells_c": sc,
                    "dl": dl,
                    **res,
                }
            )
    return rows


# ---------------------------------------------------------------------------
# 5. Main Pipeline
# ---------------------------------------------------------------------------

def main() -> None:
    t_wall0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    c4_rules = enumerate_all_c4_rules()
    bench_rules = build_benchmark_rules()
    all_rules = c4_rules + bench_rules
    rule_by_id = {r["rule_id"]: r for r in all_rules}

    # Pre-warm Numba JIT
    _ = evolve_rule(np.zeros((16, 16), dtype=np.uint8), c4_rules[0], 4)

    # Disjoint master seed stream for Session 17 (EXP-007h)
    ss_master = np.random.SeedSequence([717, 17])
    ss_p1, ss_p2_drop, ss_p2_eq, ss_null_w05, ss_null_w15, ss_null_shuf = ss_master.spawn(6)

    # =======================================================================
    # PHASE 1: Exhaustive 130-Rule ASAL Discovery Screen (4 shared droplets)
    # =======================================================================
    print("[Phase 1] Running exhaustive 130-rule composite soliton discovery screen...")
    p1_seeds = ss_p1.spawn(4)
    p1_droplets = [
        make_localized_droplet(64, 64, patch=20, density=0.35, rng=np.random.default_rng(s))
        for s in p1_seeds
    ]

    p1_rows: list[dict[str, Any]] = []
    discovered_templates: dict[str, list[dict[str, Any]]] = {}

    for idx_r, rule in enumerate(all_rules):
        raw_total = 0
        vac_total = 0
        seeds_with_vac = 0
        fam_counts: dict[str, int] = {}
        fam_exemplar: dict[str, dict[str, Any]] = {}
        periods_seen: set[int] = set()
        sizes_seen: set[int] = set()

        for s_idx, init_g in enumerate(p1_droplets):
            traj = evolve_rule(init_g, rule, n_steps=160, start_step=0)
            fg = to_foreground_traj(traj, rule, start_step=0)
            tracks, vac = census_tracks(fg, rule)
            raw_total += len(tracks)
            vac_total += len(vac)
            if vac:
                seeds_with_vac += 1
            for tr in vac:
                fid = tr["family_id"]
                fam_counts[fid] = fam_counts.get(fid, 0) + 1
                if fid not in fam_exemplar:
                    fam_exemplar[fid] = tr
                periods_seen.add(tr["period"])
                sizes_seen.add(tr["size"])

        top_fam = ""
        top_fam_count = 0
        top_size = 0
        top_period = 0
        if fam_counts:
            top_fam = sorted(fam_counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            top_fam_count = fam_counts[top_fam]
            ex = fam_exemplar[top_fam]
            top_size = int(ex["size"])
            top_period = int(ex["period"])
            discovered_templates[rule["rule_id"]] = [
                fam_exemplar[fid]
                for fid, _ in sorted(fam_counts.items(), key=lambda kv: (-kv[1], kv[0]))
            ]

        p1_rows.append(
            {
                "rule_id": rule["rule_id"],
                "alias": rule["alias"],
                "family": rule["family"],
                "chiral_key": str(rule["chiral_key"]) if rule["chiral_key"] is not None else "",
                "raw_tracks_4seeds": raw_total,
                "vac_tracks_4seeds": vac_total,
                "seeds_with_vac": seeds_with_vac,
                "n_distinct_families": len(fam_counts),
                "top_family_id": top_fam,
                "top_family_count": top_fam_count,
                "top_soliton_size": top_size,
                "top_soliton_period": top_period,
                "periods_seen": ",".join(str(p) for p in sorted(periods_seen)),
                "sizes_seen": ",".join(str(s) for s in sorted(sizes_seen)),
            }
        )

    df_p1 = pd.DataFrame(p1_rows)
    df_p1.to_csv(OUT_DIR / "phase1_c4_census.csv", index=False)

    # Identify chiral-distinct C4 rules with >= 1 vacuum-verified composite soliton
    c4_hits = [
        row for row in p1_rows
        if row["family"] == "c4_mass_conserving" and row["vac_tracks_4seeds"] >= 1
    ]
    c4_hits_sorted = sorted(c4_hits, key=lambda r: (-r["vac_tracks_4seeds"], r["rule_id"]))
    selected_c4_ids: list[str] = []
    seen_chiral: set[str] = set()
    for row in c4_hits_sorted:
        ck = row["chiral_key"]
        if ck in seen_chiral:
            continue
        seen_chiral.add(ck)
        selected_c4_ids.append(row["rule_id"])
        if len(selected_c4_ids) >= 6:
            break

    print(
        f"[Phase 1 done in {time.perf_counter() - t_wall0:.1f}s] "
        f"C4 hits: {len(c4_hits)}/128 rules ({len(seen_chiral)} chiral-distinct); "
        f"selected top C4: {selected_c4_ids}"
    )

    # =======================================================================
    # PHASE 2: Out-of-Sample Confirmation (20 droplets vs 20 matched uniform)
    #          & 120 Null Trajectories (60 white noise + 60 frame-shuffled)
    # =======================================================================
    print("[Phase 2] Running out-of-sample confirmation and 120-run null suite...")
    confirmed_rule_ids = selected_c4_ids + ["critters", "conway_life"]
    n_p2 = 20
    p2_drop_seeds = ss_p2_drop.spawn(n_p2)
    p2_eq_seeds = ss_p2_eq.spawn(n_p2)
    p2_droplets = [
        make_localized_droplet(64, 64, patch=20, density=0.35, rng=np.random.default_rng(s))
        for s in p2_drop_seeds
    ]
    p2_uniforms = [
        make_matched_uniform(64, 64, int(p2_droplets[i].sum()), rng=np.random.default_rng(p2_eq_seeds[i]))
        for i in range(n_p2)
    ]

    p2_rows: list[dict[str, Any]] = []
    saved_for_shuffle: list[tuple[str, int, np.ndarray]] = []
    p2_rule_summary: dict[str, dict[str, Any]] = {}

    for rid in confirmed_rule_ids:
        rule = rule_by_id[rid]
        drop_vac_counts: list[int] = []
        eq_vac_counts: list[int] = []
        for arm_name, grids in (("localized_droplet", p2_droplets), ("matched_uniform", p2_uniforms)):
            for s_idx, g0 in enumerate(grids):
                traj = evolve_rule(g0, rule, n_steps=180, start_step=0)
                fg = to_foreground_traj(traj, rule, start_step=0)
                tracks, vac = census_tracks(fg, rule)
                # Also record any newly seen templates in case Phase 1 missed (only for reporting)
                p2_rows.append(
                    {
                        "rule_id": rid,
                        "alias": rule["alias"],
                        "family": rule["family"],
                        "condition": arm_name,
                        "seed_idx": s_idx,
                        "raw_tracks": len(tracks),
                        "vac_tracks": len(vac),
                        "n_families": len({tr["family_id"] for tr in vac}),
                    }
                )
                if arm_name == "localized_droplet":
                    drop_vac_counts.append(len(vac))
                    if s_idx < 10:
                        saved_for_shuffle.append((rid, s_idx, fg[40:181:2].copy()))
                else:
                    eq_vac_counts.append(len(vac))

        u_stat, p_val = mannwhitneyu(drop_vac_counts, eq_vac_counts, alternative="greater")
        p2_rule_summary[rid] = {
            "alias": rule["alias"],
            "family": rule["family"],
            "droplet_mean_vac": float(np.mean(drop_vac_counts)),
            "droplet_median_vac": float(np.median(drop_vac_counts)),
            "droplet_nonzero_frac": float(np.mean([c > 0 for c in drop_vac_counts])),
            "uniform_mean_vac": float(np.mean(eq_vac_counts)),
            "uniform_nonzero_frac": float(np.mean([c > 0 for c in eq_vac_counts])),
            "mwu_u": float(u_stat),
            "mwu_p_raw": float(p_val),
        }

    # Holm-Bonferroni correction across confirmed rules
    raw_ps = [p2_rule_summary[rid]["mwu_p_raw"] for rid in confirmed_rule_ids]
    adj_ps = holm_bonferroni(raw_ps)
    for rid, ap in zip(confirmed_rule_ids, adj_ps):
        p2_rule_summary[rid]["mwu_p_holm"] = float(ap)

    df_p2 = pd.DataFrame(p2_rows)
    df_p2.to_csv(OUT_DIR / "phase2_confirmation.csv", index=False)

    # Null suite: 30 white noise p=0.05, 30 white noise p=0.15, 60 frame-shuffled real trajectories
    null_rows: list[dict[str, Any]] = []
    for label, dens, ss_sub in (
        ("white_noise_p005", 0.05, ss_null_w05),
        ("white_noise_p015", 0.15, ss_null_w15),
    ):
        for i, s in enumerate(ss_sub.spawn(30)):
            rng = np.random.default_rng(s)
            fg_null = (rng.random((181, 64, 64)) < dens).astype(np.uint8)
            tracks = detect_composite_solitons(fg_null, rule=None, t_start=40, t_end=180, l_min=32)
            null_rows.append(
                {
                    "null_type": label,
                    "run_idx": i,
                    "source_rule": "none",
                    "raw_tracks": len(tracks),
                    "vac_tracks": 0,
                }
            )

    shuf_seeds = ss_null_shuf.spawn(60)
    for i in range(60):
        src_rid, src_sidx, even_frames = saved_for_shuffle[i % len(saved_for_shuffle)]
        rng = np.random.default_rng(shuf_seeds[i])
        perm = rng.permutation(even_frames.shape[0])
        shuf_even = even_frames[perm]
        # Place shuffled even frames into a 181-frame trajectory at t = 40, 42, ..., 180
        fg_shuf = np.zeros((181, 64, 64), dtype=np.uint8)
        fg_shuf[40:181:2] = shuf_even
        src_rule = rule_by_id[src_rid]
        tracks, vac = census_tracks(fg_shuf, src_rule)
        null_rows.append(
            {
                "null_type": "frame_shuffled_real",
                "run_idx": i,
                "source_rule": src_rid,
                "source_seed_idx": src_sidx,
                "raw_tracks": len(tracks),
                "vac_tracks": len(vac),
            }
        )

    df_null = pd.DataFrame(null_rows)
    df_null.to_csv(OUT_DIR / "phase2_nulls.csv", index=False)

    wn_raw_fp = int(df_null[df_null["null_type"].str.startswith("white_noise")]["raw_tracks"].gt(0).sum())
    shuf_raw_fp = int(df_null[df_null["null_type"] == "frame_shuffled_real"]["raw_tracks"].gt(0).sum())
    total_null_raw_fp = int(df_null["raw_tracks"].gt(0).sum())
    total_null_vac_fp = int(df_null["vac_tracks"].gt(0).sum())

    print(
        f"[Phase 2 done in {time.perf_counter() - t_wall0:.1f}s] "
        f"Null FPs: white_noise={wn_raw_fp}/60, frame_shuffled={shuf_raw_fp}/60, vac={total_null_vac_fp}/120"
    )

    # =======================================================================
    # PHASE 3: Bystander Calibration (Gate B0) & Multi-Geometry Two-Body Scattering
    # =======================================================================
    print("[Phase 3] Running Session 11 bystander calibration (Gate B0) & two-body scattering...")
    life_rule = rule_by_id["conway_life"]
    cal_b0 = run_phase3_bystander_calibration(life_rule)
    pd.DataFrame(cal_b0["rows"]).to_csv(OUT_DIR / "phase3_bystander_calibration.csv", index=False)

    # Select rules for Protocol B1: Conway Life, Critters, and up to top 4 chiral-distinct C4 rules
    scatter_rule_ids = ["conway_life", "critters"] + selected_c4_ids[:4]
    scatter_rows: list[dict[str, Any]] = []
    scatter_summary: dict[str, dict[str, Any]] = {}

    for rid in scatter_rule_ids:
        if rid not in discovered_templates or not discovered_templates[rid]:
            scatter_summary[rid] = {"status": "no_phase1_template_discovered"}
            continue
        rule = rule_by_id[rid]
        template = discovered_templates[rid][0]
        r_rows = run_two_body_scattering_for_rule(rule, template)
        scatter_rows.extend(r_rows)

        off_rows = [r for r in r_rows if r["arm_kind"] == "off_path"]
        col_rows = [r for r in r_rows if r["arm_kind"] == "collision_sweep" and r["true_contact"] == 1]
        n_col = len(col_rows)
        n_surv = sum(r["any_mobile_soliton_survived"] for r in col_rows)
        n_same = sum(1 for r in col_rows if r["same_family_survivor_count"] >= 1)
        n_pair = sum(r["two_body_elastic_pair_survival"] for r in col_rows)
        n_inel = sum(1 for r in col_rows if r["outcome_class"] == "inelastic_soliton")
        n_ann = sum(1 for r in col_rows if r["outcome_class"] == "annihilation_or_trapping")
        max_merr = max((r["max_mass_error"] for r in r_rows), default=0)

        scatter_summary[rid] = {
            "alias": rule["alias"],
            "family": rule["family"],
            "template_family_id": template["family_id"],
            "template_period": int(template["period"]),
            "template_size": int(template["size"]),
            "template_dr_dc": [int(template["dr"]), int(template["dc"])],
            "off_path_n": len(off_rows),
            "off_path_false_contacts": sum(r["true_contact"] for r in off_rows),
            "distinct_colliding_geometries": n_col,
            "any_mobile_survived_n": n_surv,
            "any_mobile_survived_rate": float(n_surv / n_col) if n_col else 0.0,
            "same_family_survived_n": n_same,
            "same_family_survived_rate": float(n_same / n_col) if n_col else 0.0,
            "elastic_pair_survived_n": n_pair,
            "elastic_pair_survived_rate": float(n_pair / n_col) if n_col else 0.0,
            "inelastic_soliton_n": n_inel,
            "annihilation_or_trapping_n": n_ann,
            "max_mass_error": int(max_merr),
        }

    df_scat = pd.DataFrame(scatter_rows)
    df_scat.to_csv(OUT_DIR / "phase3_scattering.csv", index=False)

    # Fisher exact comparisons of reversible rules vs Conway Life
    life_sc = scatter_summary.get("conway_life", {})
    life_s = int(life_sc.get("any_mobile_survived_n", 0))
    life_n = int(life_sc.get("distinct_colliding_geometries", 0))
    rev_ids = [rid for rid in scatter_rule_ids if rid != "conway_life" and "distinct_colliding_geometries" in scatter_summary.get(rid, {})]
    fisher_raw_ps: list[float] = []
    for rid in rev_ids:
        sc = scatter_summary[rid]
        rs = int(sc["any_mobile_survived_n"])
        rn = int(sc["distinct_colliding_geometries"])
        table = [[rs, rn - rs], [life_s, life_n - life_s]]
        _, p_two = fisher_exact(table, alternative="two-sided")
        sc["fisher_vs_life_p_raw"] = float(p_two)
        fisher_raw_ps.append(float(p_two))
    if rev_ids:
        for rid, ap in zip(rev_ids, holm_bonferroni(fisher_raw_ps)):
            scatter_summary[rid]["fisher_vs_life_p_holm"] = float(ap)

    # =======================================================================
    # Evaluate Pre-Registered Gates H041a & H041b
    # =======================================================================
    h041a_gate1_nulls = (total_null_raw_fp == 0 and total_null_vac_fp == 0)
    top_c4_id = selected_c4_ids[0] if selected_c4_ids else None
    h041a_gate2_c4_disc = bool(
        top_c4_id is not None and p2_rule_summary[top_c4_id]["droplet_nonzero_frac"] >= 0.50
    )
    req_enrich_ids = ["conway_life", "critters"] + ([top_c4_id] if top_c4_id is not None else [])
    h041a_gate3_enrich = bool(
        top_c4_id is not None
        and all(p2_rule_summary[rid]["mwu_p_holm"] < 0.005 for rid in req_enrich_ids)
    )
    h041a_pass = bool(h041a_gate1_nulls and h041a_gate2_c4_disc and h041a_gate3_enrich)

    h041b_gate1_b0 = bool(cal_b0["gate_b0_pass"])
    h041b_gate2_geom = bool(
        len(rev_ids) >= 1 and len(rev_ids) == len(scatter_rule_ids) - 1
        and life_n >= 9
        and life_sc.get("off_path_false_contacts", 1) == 0
        and all(
            scatter_summary[rid]["distinct_colliding_geometries"] >= 9
            and scatter_summary[rid]["off_path_false_contacts"] == 0
            for rid in rev_ids
        )
    )
    winning_rev_rules = [
        rid for rid in rev_ids
        if scatter_summary[rid]["any_mobile_survived_rate"] >= 0.30
        and scatter_summary[rid]["any_mobile_survived_rate"] > life_sc.get("any_mobile_survived_rate", 1.0)
        and scatter_summary[rid].get("fisher_vs_life_p_holm", 1.0) < 0.01
        and scatter_summary[rid]["max_mass_error"] == 0
    ]
    h041b_gate3_adv = len(winning_rev_rules) >= 1
    h041b_pass = bool(h041b_gate1_b0 and h041b_gate2_geom and h041b_gate3_adv)

    elapsed = time.perf_counter() - t_wall0
    summary = {
        "experiment": "EXP-007h",
        "analysis": "post hoc verification before track deduplication",
        "elapsed_seconds": round(elapsed, 2),
        "phase1_summary": {
            "total_rules_screened": len(all_rules),
            "c4_rules_screened": 128,
            "c4_rules_with_composite_solitons": len(c4_hits),
            "c4_chiral_distinct_with_composite_solitons": len(seen_chiral),
            "selected_top_c4_rules": selected_c4_ids,
            "critters_p1_vac_tracks": int(df_p1.loc[df_p1["rule_id"] == "critters", "vac_tracks_4seeds"].iloc[0]),
            "life_p1_vac_tracks": int(df_p1.loc[df_p1["rule_id"] == "conway_life", "vac_tracks_4seeds"].iloc[0]),
        },
        "phase2_confirmation": p2_rule_summary,
        "phase2_nulls": {
            "white_noise_p005_raw_fp": int(df_null[df_null["null_type"] == "white_noise_p005"]["raw_tracks"].gt(0).sum()),
            "white_noise_p015_raw_fp": int(df_null[df_null["null_type"] == "white_noise_p015"]["raw_tracks"].gt(0).sum()),
            "frame_shuffled_raw_fp": shuf_raw_fp,
            "unique_shuffle_sources": len({(rid, idx) for rid, idx, _ in saved_for_shuffle[:60]}),
            "total_raw_fp_of_120": total_null_raw_fp,
            "total_vac_fp_of_120": total_null_vac_fp,
        },
        "phase3_gate_b0_calibration": {
            "gate_b0_pass": h041b_gate1_b0,
            "n_session11_bystanders": len(cal_b0["bystander_coords"]),
            "arm_summary": cal_b0["arm_summary"],
        },
        "phase3_scattering": scatter_summary,
        "hypotheses": {
            "H041a": {
                "pass": h041a_pass,
                "gate1_zero_null_fp": h041a_gate1_nulls,
                "gate2_c4_discovery_and_replication": h041a_gate2_c4_disc,
                "gate3_droplet_vs_uniform_enrichment": h041a_gate3_enrich,
                "top_c4_rule": top_c4_id,
            },
            "H041b": {
                "pass": h041b_pass,
                "comparison_evaluable": h041b_gate2_geom,
                "missing_templates": [r for r in scatter_rule_ids if r not in discovered_templates],
                "gate1_bystander_calibration_b0": h041b_gate1_b0,
                "gate2_nondegenerate_geometries": h041b_gate2_geom,
                "gate3_reversible_survival_advantage": h041b_gate3_adv,
                "winning_reversible_rules": winning_rev_rules,
            },
        },
    }

    save_json(OUT_DIR / "summary.json", summary)
    save_json(
        OUT_DIR / "provenance.json",
        collect_provenance(
            extra={
                "experiment": "EXP-007h",
                "master_seed": [717, 17],
                "c4_rules": 128,
                "allowed_periods": list(ALLOWED_PERIODS),
                "min_size": MIN_SIZE,
                "max_size": MAX_SIZE,
                "l_min": 32,
                "elapsed_seconds": round(elapsed, 2),
            }
        ),
    )
    print(json.dumps(summary["hypotheses"], indent=2))
    print(f"EXP-007h complete in {elapsed:.2f}s -> {OUT_DIR}")


if __name__ == "__main__":
    main()
