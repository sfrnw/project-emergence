"""Record one reader of EXP-078 twice for the notebook film. Both runs enter no count.

Left, a walker on the closed sheet of 144 dots. Right, the same walker with links that another
walker wrote before its dots were taken away. We take the first reader in the archive order
that stays 12 steps on its course on the unmarked sheet and meets a mark at its third step.
For the drawing the closed sheet is cut open around the place of the meeting.
"""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-078"), str(ROOT/"experiments/EXP-076"), str(ROOT/"src")]
import run_exp078 as study
from run_exp076 import compass, unroll

TICKS, EVERY = 48, 2


def record(G, H, place):
    """Every second state with the links that differ from the sheet G."""
    n, out = len(G), []
    before, now = study.begin(n, place)
    for t in range(TICKS+1):
        if t % EVERY == 0:
            pairs = lambda M: np.argwhere(np.triu(M)).tolist()
            out.append(dict(now=np.flatnonzero(now).tolist(), before=np.flatnonzero(before).tolist(),
                            added=pairs((H == 1) & (G == 0)), cut=pairs((H == 0) & (G == 1))))
        S, H, _ = study.run(H, before, now, 1)
        before, now = S[1], S[2]
    return out


def lay_flat(A, place, middle=(3, 3)):
    """A grid place for every dot, the nearest to the middle among its copies on the unrolled sheet."""
    spots = {}
    for q, v in unroll(compass(A), *place, span=12).items():
        far = [abs(q[0]-middle[0]), abs(q[1]-middle[1])]
        spots[v] = min(spots.get(v, ((99,),)), ((max(far), sum(far)), q))
    return [list(spots[v][1]) for v in range(len(A))]


def choose(A):
    C, P = A @ A, study.places(A)
    plain = [study.run(A, *study.begin(len(A), q), 8*study.REACH)[0] for q in P]
    far = [study.steps(A, C, q, S, 8*study.REACH) for q, S in zip(P, plain)]
    for w, writer in enumerate(P):
        if far[w] < study.WRITE:
            continue
        H = study.run(A, *study.begin(len(A), writer), 8*study.WRITE)[1]
        marks = {frozenset(map(int, e)) for e in np.argwhere(H != A)}
        shut = np.zeros(len(A), bool)
        shut[[x for e in marks for x in e]] = True
        shut |= A[shut].any(0)
        for i, reader in enumerate(P):
            if far[i] >= study.REACH and not shut[list(reader)].any():
                if study.predict(study.chain(study.ahead, A, C, reader, study.REACH), marks, study.REACH) == (1, 2):
                    return writer, reader, H


def main():
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]["large"]
    name = f"large_{next(r['start'] for r in runs if r['closed'])}"
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        A = z[f"A_{name}"].astype(np.int64)
    writer, reader, H = choose(A)
    data = dict(name=name, every=EVERY, writer=writer, reader=reader, edges=np.argwhere(np.triu(A)).tolist(),
                marks=np.argwhere(np.triu(H != A)).tolist(), flat=lay_flat(A, reader),
                clean=record(A, A.copy(), reader), marked=record(A, H.copy(), reader))
    (ROOT/"reports/verification/walkers_078.json").write_text(json.dumps(data, separators=(",", ":"))+"\n", encoding="utf-8")
    for key in ("clean", "marked"):
        print(key, [(2*t, f["before"], f["now"], len(f["added"]), len(f["cut"])) for t, f in enumerate(data[key]) if t % 4 == 0])


if __name__ == "__main__":
    main()
