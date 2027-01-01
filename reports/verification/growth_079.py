"""Replay the fastest closed run of EXP-079 with snapshots for the notebook film.

The run is the earliest closure at 64 dots. It grew the twisted square, the commonest shape.
Snapshots follow the clock. The closed links must equal the archive. The film enters no count.
"""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-075"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
import run_exp048 as law
from run_exp075 import Growth

PARTS = 24


def shot(A, k, S, step, label):
    u, v = np.nonzero(np.triu(A))
    return dict(step=step, stage=label, edges=[[int(a), int(b)] for a, b in zip(u, v)],
                edge_flat=[bool(abs(q) < 1e-9) for q in k[u, v]], spin0=[int(q) for q in S[0]])


def main():
    runs = json.loads((ROOT/"results/EXP-079/summary.json").read_text(encoding="utf-8"))["runs"]["64"]
    best = min(runs, key=lambda r: r["closed"])
    seeds = np.random.SeedSequence([79079, 6, 64, best["j"]]).spawn(2)
    first = law.make_initial_connected_er(64, np.random.default_rng(seeds[0]))
    net = Growth(64, *seeds, True)
    frames = [shot(first, law._compute_full_state(first)[3], net.S, 0, "start"), shot(net.A, net.k, net.S, 0, "hot")]
    marks, at = [round(best["closed"]*i/PARTS) for i in range(1, PARTS+1)], 0
    for mark in marks:
        net.run(.43, mark-at)
        at = mark
        frames.append(shot(net.A, net.k, net.S, at, "wait"))
    with np.load(ROOT/"results/EXP-079/graphs.npz") as z:
        if (net.A != z[f"A_64_{best['j']}"]).any():
            raise ValueError("The replay differs from the archive")
    (ROOT/"reports/verification/growth_079.json").write_text(
        json.dumps(dict(n=64, run=best["j"], shape=best["shape"], frames=frames), separators=(",", ":"))+"\n", encoding="utf-8")
    print(best, [round(float(np.mean(f["edge_flat"])), 2) for f in frames])


if __name__ == "__main__":
    main()
