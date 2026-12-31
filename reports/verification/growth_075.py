"""Replay the closed 144-dot run of EXP-075 with snapshots for the notebook film.

Snapshots follow the clock: the start, the end of the hot stages, then every tenth of the waiting time up to closure.
The closed links must equal the archive. The film enters no estimate. It takes about 40 minutes.
"""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-075"), str(ROOT/"src")]
import run_exp075 as study
from emergence.compute import full_speed


def shot(net, step, label):
    u, v = np.nonzero(np.triu(net.A))
    return dict(step=step, stage=label, edges=[[int(a), int(b)] for a, b in zip(u, v)], edge_flat=[bool(abs(q) < 1e-9) for q in net.k[u, v]], spin0=[int(q) for q in net.S[0]])


def main():
    full_speed()
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]["large"]
    j = next(r["start"] for r in runs if r["closed"])
    closed = runs[j]["closed"]
    arm, _, start, later = next(q for q in study.plan() if q[:2] == ("large", j))
    law = __import__("run_exp048")
    first = law.make_initial_connected_er(144, np.random.default_rng(start))
    k = law._compute_full_state(first)[3]
    net = study.Growth(144, start, later, False)
    u, v = np.nonzero(np.triu(first))
    frames = [dict(step=0, stage="start", edges=[[int(a), int(b)] for a, b in zip(u, v)], edge_flat=[bool(abs(q) < 1e-9) for q in k[u, v]],
                   spin0=[int(q) for q in np.random.default_rng(later).choice([-1, 1], size=144)]),
              shot(net, 0, "hot")]
    blocks = closed//study.BLOCK
    marks = {round(blocks*i/10) for i in range(1, 11)}
    for b in range(1, blocks+1):
        net.run(study.T, study.BLOCK)
        if b in marks:
            frames.append(shot(net, b*study.BLOCK, "wait"))
    if (net.A != np.load(ROOT/"results/EXP-075/runs.npz")[f"A_large_{j}"]).any():
        raise ValueError("The replay differs from the archive")
    (ROOT/"reports/verification/growth_075.json").write_text(json.dumps(dict(n=144, start=j, frames=frames), separators=(",", ":"))+"\n", encoding="utf-8")
    print(j, closed, [round(float(np.mean(f["edge_flat"])), 3) for f in frames])


if __name__ == "__main__":
    main()
