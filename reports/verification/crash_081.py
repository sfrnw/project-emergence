"""Record two head-on crashes on the closed sheet of 144 dots for the notebook film. They enter no count.

Left, lines of 3 and 5 dots whose ends both fit. Right, the same lines with the second moved over by one dot.
For the drawing the closed sheet is cut open around the place of the crash.
"""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-081"), str(ROOT/"experiments/EXP-076"), str(ROOT/"reports/verification"), str(ROOT/"src")]
import collisions as study
import run_exp076 as old

LENGTHS, FREE, TICKS = (3, 5), 4, 12


def main():
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]["large"]
    name = f"large_{next(r['start'] for r in runs if r['closed'])}"
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        A = z[f"A_{name}"].astype(int)
    shared = A @ A
    a = int(np.flatnonzero(A[0])[0])
    b = next(int(q) for q in np.flatnonzero(A[0]) if q != a and shared[a, q] == 2)
    P, M, panels = old.unroll(old.compass(A), 0, a, b, span=12), old.close(A), []
    spots = {}
    for q, v in P.items():
        far = [abs(q[0]-2.5), abs(q[1]-1)]
        spots[v] = min(spots.get(v, ((99.,),)), ((max(far), sum(far)), q))
    for off in (-1, -2):
        x, y = np.zeros(144, bool), np.zeros(144, bool)
        before, now = study.start(*LENGTHS, off, FREE)
        x[[P[q] for q in before]] = y[[P[q] for q in now]] = True
        frames = []
        for _ in range(TICKS+1):
            frames.append(dict(now=np.flatnonzero(y).tolist(), before=np.flatnonzero(x).tolist()))
            x, y = old.tick(x, y, M)
        panels.append(dict(off=off, good=study.ends_good(*LENGTHS, off, FREE % 2), frames=frames))
    data = dict(name=name, edges=np.argwhere(np.triu(A)).tolist(), flat=[list(spots[v][1]) for v in range(144)], panels=panels)
    (ROOT/"reports/verification/crash_081.json").write_text(json.dumps(data, separators=(",", ":"))+"\n", encoding="utf-8")
    print([(p["off"], p["good"], [len(f["now"]) for f in p["frames"]]) for p in panels])


if __name__ == "__main__":
    main()
