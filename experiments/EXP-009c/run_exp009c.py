"""Run EXP-009c (H029): True Asymptotic Kesten-Stigum Phase Transition via Exact Global Tree Belief Propagation."""

from __future__ import annotations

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


def exact_tree_bp_root_reconstruction(p: int, depth: int, beta: float, n_samples: int = 4000, seed: int = 0) -> dict[str, float]:
    """Exact i.i.d. Boltzmann broadcast sampling + exact bottom-up Belief Propagation on T_{p, depth}."""
    rng = np.random.default_rng(seed)
    theta = math.tanh(beta)
    p_keep = 0.5 * (1.0 + theta)

    # Sample root spins: shape (n_samples, 1)
    roots = rng.choice(np.array([-1.0, 1.0], dtype=np.float64), size=(n_samples, 1))
    curr = roots
    # Broadcast top-down through `depth` levels (exact Boltzmann equilibrium on trees!)
    for _ in range(depth):
        # Repeat each parent p times -> shape (n_samples, width * p)
        parents = np.repeat(curr, p, axis=1)
        flips = np.where(rng.random(parents.shape) < p_keep, 1.0, -1.0)
        curr = parents * flips

    # Now `curr` holds exact boundary leaf spins of shape (n_samples, p^depth).
    # Exact bottom-up Belief Propagation from leaves to root!
    m = curr.copy()
    for _ in range(depth):
        # Reshape into groups of p children: (n_samples, width // p, p)
        m_grp = m.reshape(n_samples, -1, p)
        # Clip slightly inside (-1, 1) for numerical safety in arctanh
        msgs = np.arctanh(np.clip(theta * m_grp, -1.0 + 1e-12, 1.0 - 1e-12))
        m = np.tanh(np.sum(msgs, axis=2))

    m_root = m[:, 0]
    root_true = roots[:, 0]
    # Exact posterior P(root = +1 | leaves)
    p_pos = np.clip(0.5 * (1.0 + m_root), 1e-12, 1.0 - 1e-12)
    h_cond = -(p_pos * np.log2(p_pos) + (1.0 - p_pos) * np.log2(1.0 - p_pos))
    mi_bp_bits = float(1.0 - np.mean(h_cond))

    # MAP prediction accuracy (tie-break at 0 randomly/fairly)
    pred = np.where(m_root > 1e-12, 1.0, np.where(m_root < -1e-12, -1.0, rng.choice(np.array([-1.0, 1.0]), size=n_samples)))
    map_acc = float(np.mean(pred == root_true))

    # Exact analytical single-leaf pairwise MI upper bound: rho_leaf = tanh(beta)^depth
    rho_single = theta**depth
    p_s = np.clip(0.5 * (1.0 + rho_single), 1e-12, 1.0 - 1e-12)
    mi_single_leaf_bits = float(1.0 + p_s * math.log2(p_s) + (1.0 - p_s) * math.log2(1.0 - p_s))

    return {
        "p": p,
        "depth": depth,
        "n_leaves": p**depth,
        "beta": beta,
        "beta_c_ks": math.atanh(1.0 / math.sqrt(p)),
        "p_tanh2": p * (theta**2),
        "bp_map_accuracy": map_acc,
        "bp_root_mi_bits": mi_bp_bits,
        "single_leaf_mi_bits": mi_single_leaf_bits,
        "collective_over_pairwise_ratio": float(mi_bp_bits / max(mi_single_leaf_bits, 1e-12)),
    }


def main() -> None:
    t0 = time.perf_counter()
    res_dir = ROOT / "results" / "EXP-009c"
    res_dir.mkdir(parents=True, exist_ok=True)

    betas = [0.50, 0.66, 0.78, 0.88, 1.00, 1.15]
    depths = [2, 3, 4, 5, 6]
    rows: list[dict[str, Any]] = []

    print("=== EXP-009c (H029): True Asymptotic Kesten-Stigum Transition via Exact Global Tree BP ===", flush=True)
    for p in [2, 3]:
        print(f"  --- Branching p={p} (exact beta_c^KS = {math.atanh(1.0/math.sqrt(p)):.4f}) ---", flush=True)
        for beta in betas:
            mi_by_h = []
            for h in depths:
                r = exact_tree_bp_root_reconstruction(p=p, depth=h, beta=beta, n_samples=4000, seed=p * 1000 + h * 37 + int(beta * 100))
                rows.append(r)
                mi_by_h.append(r["bp_root_mi_bits"])
            last = rows[-1]
            print(
                f"    beta={beta:.2f} (p*tanh^2={last['p_tanh2']:.3f}): "
                f"I_BP(h=2..6) = [{', '.join(f'{v:.3f}' for v in mi_by_h)}] bits | "
                f"h=6 acc={last['bp_map_accuracy']:.3f} | 1-leaf={last['single_leaf_mi_bits']:.5f} ({last['collective_over_pairwise_ratio']:.1f}x)",
                flush=True,
            )

    df = pd.DataFrame(rows)
    df.to_csv(res_dir / "kesten_stigum_bp.csv", index=False)

    elapsed = time.perf_counter() - t0
    save_json(res_dir / "summary.json", {"experiment": "EXP-009c", "elapsed_seconds": elapsed, "table": rows})
    save_json(res_dir / "provenance.json", collect_provenance({"experiment": "EXP-009c", "elapsed_seconds": elapsed}))
    print(f"\nEXP-009c COMPLETE in {elapsed:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
