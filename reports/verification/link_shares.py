"""Count clumped, flat and bridging links behind each average curvature. Needs no project code.

The networks are the corrected replays of EXP-008k at 100 dots and the closed sheets of EXP-075.
Curvature is one minus the exact transport cost between the neighbors of both ends of a link.

Usage: python reports/verification/link_shares.py
"""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_suffix(".json")
ARMS = {"none": "birkhoff_box_cap_mi_ep120", "medium": "ricci_flow_mi_mild", "strong": "ricci_flow_mi_strong"}
FLAT = Fraction(3, 20)  # the band of 0.15 registered in EXP-008l


def strongest(w, m):
    """The m heaviest links of a symmetric weight matrix."""
    i, j = np.triu_indices(len(w), 1)
    order = np.argsort(-w[i, j], kind="stable")
    if w[i, j][order[m-1]] <= w[i, j][order[m]]:
        raise ValueError("Tie at the cut")
    a = np.zeros(w.shape, int)
    a[i[order[:m]], j[order[:m]]] = 1
    return a + a.T


def curvatures(a):
    near = [np.flatnonzero(r) for r in a]
    two = a @ a
    d = np.where(np.eye(len(a), dtype=bool), 0, np.where(a > 0, 1, np.where(two > 0, 2, 3)))
    out = []
    for u, v in zip(*np.nonzero(np.triu(a))):
        # Split both neighborhoods into equal shares. The transport problem is then an assignment.
        m = int(np.lcm(len(near[u]), len(near[v])))
        cost = d[np.ix_(np.repeat(near[u], m//len(near[u])), np.repeat(near[v], m//len(near[v])))]
        out.append(1 - Fraction(int(cost[linear_sum_assignment(cost)].sum()), m))
    return out


def shares(graphs):
    k = [v for a in graphs for v in curvatures(a)]
    return dict(networks=len(graphs), links=len(k), clump=sum(v > FLAT for v in k), flat=sum(abs(v) <= FLAT for v in k),
                bridge=sum(v < -FLAT for v in k), exactly_zero=sum(v == 0 for v in k), mean=float(sum(k)/len(k)))


def measure():
    out = {}
    for name, arm in ARMS.items():
        graphs = []
        for seed in range(6):
            with np.load(ROOT/f"reports/verification/ricci/EXP-008k/weights/{arm}_100_{seed}.npz") as z:
                graphs.append(strongest(z["ep120"], 300))
        out[name] = shares(graphs)
    # Every network of 100 dots with moving signs that closed while held at one temperature.
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]["moving"]
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        out["sheets"] = shares([z[f"A_moving_{i}"].astype(int) for i, r in enumerate(runs) if r["closed"]])
    return out


if __name__ == "__main__":
    out = measure()
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
