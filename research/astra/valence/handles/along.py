"""Extra handles along the 36 fixed-sign runs of EXP-075, repeated from their seeds, once per million steps.

along.py run numbers... writes along/<run>.json. along.py alone joins them into along.json."""
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE), str(ROOT/"experiments/EXP-075"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
from read import Unclear, read, squares

EVERY = 20


def look(A):
    """[h, large faces, squares], or None when some dot does not have four links or the reading is unclear."""
    try:
        r = read(A)
    except Unclear:
        return None
    return [-r["chi"], r["faces"], r["squares"]]


def networks(run):
    from emergence import fast_growth
    import run_exp075 as study
    _, _, start, later = next(q for q in study.plan() if q[:2] == ("fixed", run))
    net = study.Growth(100, start, later, True)
    for _ in range(study.ARMS["fixed"][2]//study.BLOCK):
        net.k2, net.c, _, _, net.rng = fast_growth.run(net.S, net.A, net.A2, net.adj, net.deg, net.k, net.k2, net.c, -3., 10., 7.5, 2., study.T, study.BLOCK, .005, .96, np.uint64(net.rng))
        yield net.A
        if net.bent() == 0:
            return


def trace(stream):
    rows, last, b = [], None, 0
    for b, A in enumerate(stream, 1):
        last = A.copy()
        if b % EVERY == 0:
            rows.append([b/EVERY, look(A)])
    if b % EVERY:
        rows.append([b/EVERY, look(last)])
    return rows


if __name__ == "__main__":
    if len(sys.argv) > 1:
        from emergence.compute import full_speed
        full_speed()
        (HERE/"along").mkdir(exist_ok=True)
        for run in map(int, sys.argv[1:]):
            (HERE/"along"/f"{run}.json").write_text(json.dumps(trace(networks(run))), encoding="utf-8")
    else:
        rows = {str(j): json.loads((HERE/"along"/f"{j}.json").read_text(encoding="utf-8")) for j in range(36)}
        (HERE/"along.json").write_text("{\n"+",\n".join(f'"{k}": {json.dumps(v, separators=(",", ":"))}' for k, v in rows.items())+"\n}\n", encoding="utf-8")
