"""EXP-016 audit. Own lattice count, coordinate patches with dictionaries, own squares and decisions."""
import csv
import json
from math import pi
from pathlib import Path

import numpy as np

from check_011 import check
from check_014 import audit
from emergence.compute import full_speed

DATA = Path(__file__).resolve().parents[2]/"results/EXP-016"


def widths(n):
    """Widths of all even sublattices of index n, from reduced bases in rotated coordinates.

    With p = (x+y)/2 and q = (x-y)/2 even vectors become all integer pairs and |x|+|y| = 2 max(|p|,|q|).
    Sublattices of index n in the grid become sublattices of index n/2 here, listed as (a, 0), (s, b).
    """
    m, out = n//2, []
    for b in range(1, m+1):
        if m % b:
            continue
        a = m//b
        s = np.arange(a)
        best = np.full(a, a)
        for j in range(1, a//b+2):
            r = (j*s) % a
            best = np.minimum(best, np.maximum(j*b, np.minimum(r, a-r)))
        out.append(2*best)
    w = np.concatenate(out)
    return w[w >= 6]


def block(nb):
    """Largest embedded block of flat vertices, by laying out coordinates from every corner."""
    n = len(nb)
    near = [set(map(int, r)) for r in nb]
    share = lambda a, b: len(near[a] & near[b]) == 2
    flat = [all(sum(share(a, b) for b in near[v] if b != a) == 2 for a in near[v]) for v in range(n)]
    best = 0

    def across(v, a):
        return next(b for b in near[v] if b != a and not share(a, b))

    def corner(a, b, not_v):
        return next(iter((near[a] & near[b])-{not_v}))
    for v in range(n):
        if not flat[v]:
            continue
        for right in near[v]:
            for up in near[v]:
                if up == right or not share(right, up):
                    continue
                size = 1
                rows = [[v]]
                # Grow the block by one column and one row while everything stays flat and distinct.
                place = {(0, 0): v}

                def at(x, y):
                    if (x, y) in place:
                        return place[x, y]
                    if y == 0:
                        c = at(x-1, 0)
                        w = right if x == 1 else (across(c, at(x-2, 0)) if c is not None and flat[c] else None)
                    elif x == 0:
                        c = at(0, y-1)
                        w = up if y == 1 else (across(c, at(0, y-2)) if c is not None and flat[c] else None)
                    else:
                        a, b, c = at(x-1, y), at(x, y-1), at(x-1, y-1)
                        w = corner(a, b, c) if None not in (a, b, c) and len(near[a] & near[b]) == 2 else None
                    place[x, y] = w
                    return w
                while size**2 < n:
                    cells = [at(x, y) for x in range(size+1) for y in range(size+1)]
                    if None in cells or len(set(cells)) < len(cells) or not all(flat[c] for c in cells):
                        break
                    size += 1
                best = max(best, size)
    return best, float(np.mean(flat))


def run():
    summary = json.loads((DATA/"summary.json").read_text())
    cuts, worst = (.5, .75, 1.), 0.
    for name, ns in (("4000-4198", range(4000, 4200, 2)), ("16000-16038", range(16000, 16040, 2))):
        mine = np.mean([[float((w*w >= c*c*n).mean()) for c in cuts] for n in ns for w in [widths(n)]], axis=0)
        worst = max(worst, float(abs(mine-summary["H063a"]["ranges"][name]["mean"]).max()))
        check((abs(mine-[1-6*c*c/pi**2 for c in cuts]) <= .015).all() == summary["H063a"]["ranges"][name]["passed"], name)
    check(worst < 1e-12, worst)
    rows = list(csv.DictReader((DATA/"decisions.csv").open()))
    small, zero, flat = {100: 0, 196: 0, 400: 0}, 0, {100: [], 196: [], 400: []}
    with np.load(DATA/"graphs.npz") as z:
        check(len(z.files) == len(rows) == 18, "coverage")
        for r in rows:
            nb, n = z[f"{r['n']}_{r['seed']}"].astype(int), int(r["n"])
            m = audit(nb)
            size, share = block(nb)
            check(size == int(r["block"]) and abs(share-float(r["flat"])) < 1e-12, (r["n"], r["seed"], size))
            check(abs(m["distance"]-float(r["distance"])) < 1e-9 and abs(m["exactly_two"]-float(r["two"])) < 1e-12, "measures")
            check(abs(m["action"]+2*n*m["three"]-float(r["energy"])) < 1e-9, "energy")
            small[n] += size <= n**.5/2
            zero += float(r["energy"]) < 1e-9
            flat[n].append(share)
    old = {n: [float(r["flat"]) for r in csv.DictReader((DATA/"archived_blocks.csv").open())
               if r["source"] == "EXP-014" and r["n"] == str(n) and r["sweeps"] == "8000"] for n in small}
    seen = {}
    for r in csv.DictReader((DATA/"visits.csv").open()):
        seen[r["kind"]] = seen.get(r["kind"], 0)+int(r["visits"])
    torus = seen.get("torus", 0)/sum(seen.values())
    verdict = dict(H063a=worst < 1e-12 and summary["H063a"]["passed"], H063b=seen.get("other", 0) == 0 and abs(torus-23/47) <= .08,
                   H063c=min(small.values()) >= 5 and zero <= 2,
                   H063d=all(np.median(flat[n]) > np.median(old[n]) for n in (196, 400)))
    for h, v in verdict.items():
        check(bool(v) == summary[h]["passed"], h)
    return dict(lattice_difference=worst, visits=seen, torus_share=torus, small_blocks=small, zero_energy=zero,
                **{k: bool(v) for k, v in verdict.items()})


if __name__ == "__main__":
    full_speed()
    print(json.dumps(run(), indent=2, default=float))
