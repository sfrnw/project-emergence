"""Exploratory control asked for by the reviewer, after the registered result was known.

Each readable open network of 100 dots from EXP-074 gets a partner. A closed sheet of 100 dots from EXP-075 is damaged by
swaps of links two steps apart until it reads the same number h of extra handles. Then the numbers of large faces and bent
links are compared. Damaged sheets have never been at a temperature, so nothing pulls their flaws together."""
import json
from pathlib import Path
import sys

import networkx as nx
import numpy as np
from scipy.stats import rankdata, wilcoxon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE), str(ROOT/"src")]
from measure import bent
from read import Unclear, read, spread


def damage(A, rng):
    """One local swap. Links a-c and b-d with a and b next to the same dot become a-d and b-c."""
    while True:
        z = rng.integers(len(A))
        a, b = rng.choice(np.flatnonzero(A[z]), 2, replace=False)
        c = rng.choice(np.setdiff1d(np.flatnonzero(A[a]), [z]))
        d = rng.choice(np.setdiff1d(np.flatnonzero(A[b]), [z]))
        if c == d or A[a, d] or A[b, c]:
            continue
        B = A.copy()
        B[a, c] = B[c, a] = B[b, d] = B[d, b] = 0
        B[a, d] = B[d, a] = B[b, c] = B[c, b] = 1
        if nx.is_connected(nx.from_numpy_array(B)):
            return B


def partner(h, sheets, rng):
    for _ in range(400):
        A = sheets[rng.integers(len(sheets))].copy()
        while True:
            A = damage(A, rng)
            try:
                r = read(A, limit=16)
            except Unclear:
                break
            if -r["chi"] == h:
                return r, A
            if -r["chi"] > h:
                break
    return None


def held(x, y, z):
    """Rank correlation of x and y with the rank of z held fixed."""
    a, b, c = np.corrcoef([rankdata(v) for v in (x, y, z)])[np.triu_indices(3, 1)]
    return float((a-b*c)/np.sqrt((1-b*b)*(1-c*c)))


if __name__ == "__main__":
    from emergence.compute import full_speed
    full_speed()
    rng, rows = np.random.default_rng(98003), []
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        sheets = [z[f"A_{arm}_{r['start']}"].astype(int) for arm in ("moving", "fixed") for r in runs[arm] if r["closed"]]
    every = json.loads((HERE/"measured.json").read_text(encoding="utf-8"))["networks"]
    for net in (r for r in every if r["study"] == "074" and r["n"] == 100):
        found = partner(net["h"][0], sheets, rng)
        if found:
            r, A = found
            rows.append(dict(key=net["key"], h=net["h"][0], faces=len(net["faces"]), bent=net["bent"], swapped_faces=len(r["faces"]), swapped_bent=bent(A), distance=net["distance"], swapped_distance=spread(A)))
    out = dict(pairs=len(rows), of=61)
    for k in ("faces", "bent", "distance"):
        a, b = np.array([r[k] for r in rows]), np.array([r["swapped_"+k] for r in rows])
        out[k] = dict(grown=float(a.mean()), swapped=float(b.mean()), lower=int((a < b).sum()), higher=int((a > b).sum()), p=float(wilcoxon(a, b).pvalue))
    out["held"] = {}
    for name, g in (("144 dots", [r for r in every if r["study"] == "073" and r["n"] == 144]), ("100 dots", [r for r in every if r["study"] == "074" and r["n"] == 100])):
        out["held"][name] = held([r["h"][0] for r in g], [r["distance"] for r in g], [r["bent"] for r in g])
    print(json.dumps(out, indent=1))
    (HERE/"swapped.json").write_text(json.dumps(dict(out, rows=rows), indent=1)+"\n", encoding="utf-8")
