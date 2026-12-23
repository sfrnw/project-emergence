"""Explicitly bijective 2D Margolus reversible cellular automata and thermodynamic/causal observables for EXP-003."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from numba import njit


@njit
def _margolus_block_step(grid: np.ndarray, rule_id: int, offset: int, inverse: bool) -> np.ndarray:
    """Apply one exact 2x2 Margolus partition pass.

    rule_id:
      0 = margolus_gas (exact particle-conserving elastic block gas; self-inverse involution)
      1 = margolus_critters (Toffoli-Margolus Critters; exact bijection)
    offset: 0 (even grid) or 1 (odd shifted grid, periodic)
    """
    H, W = grid.shape
    out = np.empty_like(grid)
    for r in range(0, H, 2):
        r0 = (r + offset) % H
        r1 = (r + 1 + offset) % H
        for c in range(0, W, 2):
            c0 = (c + offset) % W
            c1 = (c + 1 + offset) % W
            a = grid[r0, c0]
            b = grid[r0, c1]
            d = grid[r1, c0]
            e = grid[r1, c1]
            k = a + b + d + e

            if rule_id == 0:
                # Strict particle-conserving elastic block gas (self-inverse involution!)
                if k == 0 or k == 4:
                    na, nb, nd, ne = a, b, d, e
                elif k == 1 or k == 3:
                    # 180-degree rotation (ballistic move across block)
                    na, nb, nd, ne = e, d, b, a
                else:
                    # k == 2: diagonal pair rotates 90 deg (elastic head-on collision); adjacent pair rotates 180 deg
                    if (a == 1 and e == 1) or (b == 1 and d == 1):
                        na, nb, nd, ne = d, a, e, b  # 90 deg CW (on diagonal pair this swaps the two diagonals => involution!)
                    else:
                        na, nb, nd, ne = e, d, b, a  # 180 deg
            else:
                # True Toffoli-Margolus (1987) Critters exact bijection:
                # k == 2 is strictly invariant (identity); k in {0, 1, 4} flips all 4 bits;
                # forward k == 3 (inverse k == 1) flips all 4 bits AND rotates 180 deg.
                # Satisfies k' = 4 - k for every k in {0..4}, preserving exact 2-step particle conservation!
                if k == 2:
                    na, nb, nd, ne = a, b, d, e
                elif not inverse:
                    if k == 3:
                        na, nb, nd, ne = 1 - e, 1 - d, 1 - b, 1 - a
                    else:
                        na, nb, nd, ne = 1 - a, 1 - b, 1 - d, 1 - e
                else:
                    if k == 1:
                        na, nb, nd, ne = 1 - e, 1 - d, 1 - b, 1 - a
                    else:
                        na, nb, nd, ne = 1 - a, 1 - b, 1 - d, 1 - e

            out[r0, c0] = na
            out[r0, c1] = nb
            out[r1, c0] = nd
            out[r1, c1] = ne
    return out


def step_forward(grid: np.ndarray, rule: str, step_idx: int) -> np.ndarray:
    H, W = grid.shape
    if (H % 2 != 0) or (W % 2 != 0):
        raise ValueError(f"Margolus 2x2 partition requires even lattice dimensions, got ({H}, {W})")
    rule_id = 0 if rule == "margolus_gas" else 1
    return _margolus_block_step(grid, rule_id, step_idx & 1, False)


def step_backward(grid: np.ndarray, rule: str, prev_step_idx: int) -> np.ndarray:
    """Invert the forward step that was executed at step_idx = prev_step_idx."""
    H, W = grid.shape
    if (H % 2 != 0) or (W % 2 != 0):
        raise ValueError(f"Margolus 2x2 partition requires even lattice dimensions, got ({H}, {W})")
    rule_id = 0 if rule == "margolus_gas" else 1
    return _margolus_block_step(grid, rule_id, prev_step_idx & 1, True)


def evolve_reversible_ca(grid_init: np.ndarray, rule: str, n_steps: int, start_step: int = 0) -> np.ndarray:
    """Evolve forward for n_steps, returning trajectory of shape (n_steps + 1, H, W)."""
    H, W = grid_init.shape
    traj = np.empty((n_steps + 1, H, W), dtype=np.uint8)
    curr = grid_init.astype(np.uint8).copy()
    traj[0] = curr
    for t in range(n_steps):
        curr = step_forward(curr, rule, start_step + t)
        traj[t + 1] = curr
    return traj


def rewind_reversible_ca(grid_end: np.ndarray, rule: str, n_steps: int, last_step_idx: int) -> np.ndarray:
    """Evolve backward for n_steps starting by inverting last_step_idx down to last_step_idx - n_steps + 1."""
    H, W = grid_end.shape
    traj = np.empty((n_steps + 1, H, W), dtype=np.uint8)
    curr = grid_end.astype(np.uint8).copy()
    traj[0] = curr
    for k in range(n_steps):
        curr = step_backward(curr, rule, last_step_idx - k)
        traj[k + 1] = curr
    return traj


def boltzmann_coarse_entropy(grid: np.ndarray, block_size: int) -> float:
    """Exact Boltzmann macrostate entropy S_B = sum_c log2(C(b^2, n_c)) normalized per site (bits/site)."""
    H, W = grid.shape
    b = block_size
    n_cells_h = H // b
    n_cells_w = W // b
    b2 = b * b
    blocks = grid[: n_cells_h * b, : n_cells_w * b].reshape(n_cells_h, b, n_cells_w, b)
    counts = blocks.sum(axis=(1, 3))
    total_bits = 0.0
    for cnt in counts.ravel():
        c = int(cnt)
        # log2(comb(b2, c)) via lgamma
        log2_w = (math.lgamma(b2 + 1) - math.lgamma(c + 1) - math.lgamma(b2 - c + 1)) / math.log(2.0)
        total_bits += log2_w
    return float(total_bits / (n_cells_h * n_cells_w * b2))


def local_2x2_pattern_entropy(grid: np.ndarray) -> float:
    """Shannon entropy (in bits, max 4.0) of empirical 2x2 block patterns across the lattice."""
    H, W = grid.shape
    b = grid.reshape(H // 2, 2, W // 2, 2)
    codes = (b[:, 0, :, 0] << 3) | (b[:, 0, :, 1] << 2) | (b[:, 1, :, 0] << 1) | b[:, 1, :, 1]
    counts = np.bincount(codes.ravel(), minlength=16).astype(np.float64)
    p = counts / counts.sum()
    nz = p[p > 0]
    return float(-np.sum(nz * np.log2(nz)))


def adjacent_block_mutual_information(grid: np.ndarray) -> float:
    """Empirical mutual information (bits) between horizontally adjacent 2x2 block states (spatial correlation)."""
    H, W = grid.shape
    b = grid.reshape(H // 2, 2, W // 2, 2)
    codes = (b[:, 0, :, 0] << 3) | (b[:, 0, :, 1] << 2) | (b[:, 1, :, 0] << 1) | b[:, 1, :, 1]
    left = codes.ravel()
    right = np.roll(codes, shift=-1, axis=1).ravel()
    joint = np.zeros((16, 16), dtype=np.float64)
    np.add.at(joint, (left, right), 1.0)
    joint /= joint.sum()
    px = joint.sum(axis=1)
    py = joint.sum(axis=0)
    mi = 0.0
    for i in range(16):
        for j in range(16):
            if joint[i, j] > 0:
                mi += joint[i, j] * math.log2(joint[i, j] / (px[i] * py[j]))
    return float(max(0.0, mi))


def make_initial_state(L: int, mode: str, seed: int = 0, patch_density: float = 0.80) -> np.ndarray:
    """Generate either a localized low-entropy droplet or a particle-matched equilibrium control."""
    rng = np.random.default_rng(seed)
    grid = np.zeros((L, L), dtype=np.uint8)
    half = L // 2
    r0 = L // 4
    n_patch = half * half
    n_particles = int(round(patch_density * n_patch))

    if mode == "low_entropy_quadrant":
        flat = np.zeros(n_patch, dtype=np.uint8)
        flat[:n_particles] = 1
        rng.shuffle(flat)
        grid[r0 : r0 + half, r0 : r0 + half] = flat.reshape(half, half)
        return grid

    if mode == "equilibrium_control":
        flat = np.zeros(L * L, dtype=np.uint8)
        flat[:n_particles] = 1
        rng.shuffle(flat)
        return flat.reshape(L, L)

    raise ValueError(f"Unknown initial mode: {mode}")


def measure_damage_spreading(grid_init: np.ndarray, rule: str, n_steps: int) -> dict[str, Any]:
    """Flip 1 bit at the lattice center and track Hamming damage and causal light-cone front radius."""
    H, W = grid_init.shape
    cy, cx = H // 2, W // 2
    g2 = grid_init.copy()
    g2[cy, cx] = 1 - g2[cy, cx]

    traj1 = evolve_reversible_ca(grid_init, rule, n_steps)
    traj2 = evolve_reversible_ca(g2, rule, n_steps)
    diff = traj1 ^ traj2

    # Precompute periodic Chebyshev distance from (cy, cx)
    ys = np.arange(H)
    xs = np.arange(W)
    dy = np.minimum(np.abs(ys - cy), H - np.abs(ys - cy))
    dx = np.minimum(np.abs(xs - cx), W - np.abs(xs - cx))
    cheb_dist = np.maximum(dy[:, None], dx[None, :])

    hamming_frac = diff.mean(axis=(1, 2)).tolist()
    max_radius = []
    for t in range(n_steps + 1):
        nz = cheb_dist[diff[t] > 0]
        max_radius.append(int(np.max(nz)) if nz.size > 0 else 0)

    # Estimate ballistic front velocity before boundary wrap-around (r < L/2 - 2)
    valid_t = [t for t in range(1, n_steps + 1) if max_radius[t] < (H // 2 - 2)]
    v_front = float(max_radius[valid_t[-1]] / valid_t[-1]) if valid_t else float("nan")
    exceeds_lightcone = any(max_radius[t] > t + 1 for t in range(n_steps + 1))

    return {
        "hamming_frac": hamming_frac,
        "max_radius": max_radius,
        "v_front_chebyshev": v_front,
        "exceeds_lightcone_bound": bool(exceeds_lightcone),
        "final_hamming_frac": float(hamming_frac[-1]),
    }


def find_exact_recurrence(L: int, rule: str, seed: int = 0, max_steps: int = 50000) -> dict[str, Any]:
    """Find exact microscopic Poincare recurrence period on small lattice LxL (even L)."""
    rng = np.random.default_rng(seed)
    g0 = rng.integers(0, 2, size=(L, L), dtype=np.uint8)
    target_bytes = g0.tobytes()
    curr = g0.copy()
    for t in range(1, max_steps + 1):
        curr = step_forward(curr, rule, t - 1)
        # Full phase-space recurrence must match both state AND Margolus parity (t even)
        if (t % 2 == 0) and curr.tobytes() == target_bytes:
            return {"recurred": True, "period_steps": t}
    return {"recurred": False, "period_steps": -1}
