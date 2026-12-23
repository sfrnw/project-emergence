"""F1 Falsification Follow-Up (from Role 6 Adversarial Review):
Test whether breaking Griffiths' Second Inequality via a frustrated +/-J spin glass
exposes triangle-inequality violations in d_corr_naive (1 - |rho|) and d_TV_ind,
while proven metrics remain strictly violation-free.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulations.graph_rewriting.dimension import box_covering_dimension
from simulations.information_geometry.distances import (
    OBSERVER_METRICS,
    THEORETICALLY_METRIC,
    check_metric_axioms,
    compute_all_observer_distances,
)


def main() -> None:
    bc = box_covering_dimension(nx.cycle_graph(180), seed=0)
    print("Fixed 1D ring box covering:", {k: v for k, v in bc.items() if k != "box_counts"}, "counts:", bc["box_counts"])

    rng = np.random.default_rng(42)
    G = nx.convert_node_labels_to_integers(nx.grid_2d_graph(5, 5, periodic=False))
    n = G.number_of_nodes()
    J = np.zeros((n, n), dtype=np.float64)
    for u, v in G.edges():
        J[u, v] = J[v, u] = 1.0 if rng.random() < 0.5 else -1.0

    beta = 0.70
    spins = rng.choice([-1, 1], size=n)
    T = 2500
    hist = np.zeros((T, n), dtype=np.uint8)
    for step in range(300 + T * 2):
        for _ in range(n):
            u = int(rng.integers(0, n))
            h = float(np.dot(J[u], spins))
            p = 1.0 / (1.0 + np.exp(-2.0 * beta * h))
            spins[u] = 1 if rng.random() < p else -1
        if step >= 300 and (step - 300) % 2 == 0:
            hist[(step - 300) // 2] = (spins > 0).astype(np.uint8)

    dists, meta = compute_all_observer_distances(hist)
    f1_res = {}
    print("\n=== F1 FALSIFICATION TEST: Frustrated +/-J Spin Glass (5x5, beta=0.70, T=2500) ===")
    for m in OBSERVER_METRICS:
        au = check_metric_axioms(dists[m])
        f1_res[m] = {
            "theoretically_metric": THEORETICALLY_METRIC[m],
            "is_pseudometric": au["is_pseudometric"],
            "triangle_violations": au["triangle_violations"],
            "triangle_violation_rate": round(au["triangle_violation_rate"], 6),
            "max_rel_excess": round(au["triangle_max_rel_excess"], 4),
        }
        print(
            f"  {m:15s} (theory={str(THEORETICALLY_METRIC[m]):5s}): "
            f"pass={str(au['is_pseudometric']):5s}  viols={au['triangle_violations']:5d}  "
            f"rate={au['triangle_violation_rate']:.5f}  max_excess={au['triangle_max_rel_excess']:.4f}"
        )

    out = ROOT / "results" / "EXP-001" / "f1_frustrated_check.json"
    out.write_text(json.dumps({"mean_entropy": meta["mean_entropy"], "metrics": f1_res}, indent=2), encoding="utf-8")
    print(f"Saved F1 results to {out}")


if __name__ == "__main__":
    main()
