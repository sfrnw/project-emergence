"""Extra handles of flawed networks in equilibrium at T = 0.50, by size. No gate. python flaws.py size

A chain that refuses perfect sheets starts from a random network, settles for 40,000 steps per dot and gives 40 networks,
10,000 steps per dot apart. They are read with the rules of ../handles/read.py."""
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"handles"), str(HERE.parents[3]/"src")]
from branch import SHAPE
from emergence.compute import full_speed
from foam import State, torus
from read import Unclear, pair, read, spread, squares

if __name__ == "__main__":
    full_speed()
    n = int(sys.argv[1])
    net, skip, rows = State(torus(*SHAPE[n])), np.zeros(60*n, np.int64), []
    net.go(1e9, 4000*n, 0., skip, 97_000+n)
    for T in (1., .7, .6):
        net.go(T, 4000*n, .1, skip, flawed=True)
    net.go(.5, 40_000*n, .1, skip, flawed=True)
    for _ in range(40):
        net.go(.5, 10_000*n, .1, skip, flawed=True)
        try:
            r = read(net.A, limit=256)
            h, faces = -r["chi"], len(r["faces"])
        except Unclear:
            h = faces = None
        rows.append(dict(h=h, faces=faces, missing=n-len(squares(net.A)[0]), energy=net.e/40, distance=spread(net.A)))
    (HERE/f"flaws_{n}.json").write_text(json.dumps(rows, separators=(",", ":"))+"\n", encoding="utf-8")
    got = [r["h"] for r in rows if r["h"] is not None]
    print(n, "read", len(got), "h", np.mean(got) if got else None, "missing squares", np.mean([r["missing"] for r in rows]), "energy", np.mean([r["energy"] for r in rows]), "distance", np.mean([r["distance"] for r in rows]))
