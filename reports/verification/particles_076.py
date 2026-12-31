"""Record two short runs of the EXP-076 rule for the notebook film. They enter no count.

Left, two particles meet head-on on the closed sheet of 144 dots and leave at right angles.
Right, one particle on an open network of 144 dots runs until it meets a link that is not flat.
"""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-076"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
import run_exp076 as study


def record(A, before, now, ticks):
    M, frames = study.close(A), []
    for _ in range(ticks+1):
        frames.append(dict(now=np.flatnonzero(now).tolist(), before=np.flatnonzero(before).tolist()))
        before, now = study.tick(before, now, M)
    return dict(edges=np.argwhere(np.triu(A)).tolist(), frames=frames)


def main():
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]["large"]
    closed = next(r["start"] for r in runs if r["closed"])
    lives = {r["name"]: r["life"] for r in json.loads((ROOT/"results/EXP-076/summary.json").read_text(encoding="utf-8"))["networks"]}
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        A = z[f"A_large_{closed}"].astype(int)
        states, _ = study.grid_run(("head-on", 4, 1, (1, 4), (0, -1)))
        near = sorted(map(int, np.flatnonzero(A[0])))
        shared = A @ A
        second = next(b for b in near[1:] if shared[near[0], b] == 2)
        P = study.unroll(study.compass(A), 0, near[0], second)
        before, now = np.zeros(144, bool), np.zeros(144, bool)
        before[[P[q] for q in states[0][0]]] = True
        now[[P[q] for q in states[0][1]]] = True
        panels = [dict(name=f"large_{closed}", **record(A, before, now, 16))]
        # The open network and the particle whose life comes first after eight ticks, so that the run fits the film.
        name, i = next((f"large_{r['start']}", i) for t in range(8, 40) for r in runs if not r["closed"] for i, q in enumerate(lives[f"large_{r['start']}"]) if q == t)
        B = z[f"A_{name}"].astype(int)
        u, x, v, y = study.dominoes(B)[i]
        before, now = np.zeros(144, bool), np.zeros(144, bool)
        before[[u, x]] = now[[v, y]] = True
        panels.append(dict(name=name, life=lives[name][i], **record(B, before, now, 16)))
    (ROOT/"reports/verification/particles_076.json").write_text(json.dumps(panels, separators=(",", ":"))+"\n", encoding="utf-8")
    print([(p["name"], [len(f["now"]) for f in p["frames"]]) for p in panels], panels[1]["life"])


if __name__ == "__main__":
    main()
