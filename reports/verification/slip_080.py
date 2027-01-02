"""Record two films from archived starts of EXP-080. A lone walker slips a closed sheet, and a pair without contact runs beside one of the two alone.

The places are only a drawing. The closed line of the first walker becomes the middle row, and the other rows follow from it link by link.
"""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"experiments/EXP-080"))
import run_exp080 as e


def drawing(partner, sign, good, a):
    """Column and row of every dot. The line through port a is the middle row, and rows above and below follow from it."""
    n, row, h = len(good), [], 1
    for _ in range(e.loop(partner, good, a)):
        row.append((a, h))
        h *= sign[a]
        a = e.ahead(partner[a], good)
    place, rows = {b//8: (i, 0) for i, (b, _) in enumerate(row)}, n//len(row)
    for way, count in ((1, rows//2), (-1, (rows-1)//2)):
        port = [8*(b//8)+(b % 8+way*h) % 4 for b, h in row]
        for j in range(1, count+1):
            port = [int(e.ahead(partner[b], good)) for b in port]
            for i, b in enumerate(port):
                place.setdefault(b//8, (i, way*j))
    return [place[v] for v in range(n)] if len(place) == n else None


def film(ports, A, walkers, ticks):
    partner, sign, good = ports
    P, S, W, far, frames = partner.copy(), sign.copy(), np.array(walkers), e.distances(A), []
    for t in range(ticks+1):
        B = e.links(P)
        frames.append(dict(at=(W[:, 0]//8).tolist(), cut=np.argwhere(np.triu(A-B) > 0).tolist(), added=np.argwhere(np.triu(B-A) > 0).tolist(), corners=int(e.corners(P, good))))
        e.tick(P, S, good, W, np.ones(len(W), bool), far, 0)
    return frames


def main():
    with np.load(ROOT/"results/EXP-080/runs.npz") as z, np.load(ROOT/"results/EXP-075/runs.npz") as y:
        best = None    # the pair with the largest gap, then the earliest second change
        for name in sorted(k[10:] for k in z.files if k.startswith("two_sided_") and z[k]):
            A = y["A_"+name].astype(np.int64)
            ports = e.ports(A)
            for k, (start, r) in enumerate(zip(z["starts_"+name], z["free_"+name])):
                later = int(max(r[:2]))
                if min(r[:2]) < 0 or r[2] < 4 or not 10 <= later <= 24:
                    continue
                L = e.loop(ports[0], ports[2], start[0, 0])
                place = drawing(*ports, start[0, 0]) if L == 20 and len(A) == 100 else None
                if place and (best is None or (-r[2], later) < best[0]):
                    best = (-r[2], later), name, k, place, start, r
    _, name, k, place, start, r = best
    with np.load(ROOT/"results/EXP-075/runs.npz") as y:
        A = y["A_"+name].astype(np.int64)
    ports, ticks = e.ports(A), int(max(r[:2]))+10
    alone, pair = film(ports, A, start[:1], ticks), film(ports, A, start, ticks)
    if next(t for t, (p, q) in enumerate(zip(pair, alone)) if p["at"][0] != q["at"][0]) != r[0]:
        raise ValueError("The replay differs from the archive")
    out = dict(sheet=name, pair=k, n=len(A), flat=place, edges=np.argwhere(np.triu(A)).tolist(), change=r[:2].tolist(), gap=int(r[2]), slip=film(ports, A, start[:1], 21), alone=alone, together=pair)
    (ROOT/"reports/verification/slip_080.json").write_text(json.dumps(out)+"\n", encoding="utf-8")
    print(name, k, "changes", r[:2], "gap", r[2], "flat again", [t for t, f in enumerate(out["slip"]) if f["corners"] == 4*len(A)])


if __name__ == "__main__":
    main()
