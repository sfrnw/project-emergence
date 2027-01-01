"""Registered comparison. See SPECIFICATION.md."""
import json
from pathlib import Path
import sys

import networkx as nx
import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE))
from read import Unclear, pair, read, spread, squares


def twin(A, rng):
    A = A.astype(bool).copy()
    side = nx.bipartite.color(nx.from_numpy_array(A.astype(int)))
    links = [(u, int(v)) for u in range(len(A)) if side[u] == 0 for v in np.flatnonzero(A[u])]
    for _ in range(20*len(links)):
        i, j = rng.integers(len(links), size=2)
        (a, c), (b, d) = links[i], links[j]
        if a != b and c != d and not A[a, d] and not A[b, c]:
            A[a, c] = A[c, a] = A[b, d] = A[d, b] = False
            A[a, d] = A[d, a] = A[b, c] = A[c, b] = True
            links[i], links[j] = (a, d), (b, c)
    return A


def bent(A):
    """Links that do not lie on exactly two squares."""
    count = {pair(int(u), int(v)): 0 for u, v in np.argwhere(np.triu(A))}
    for c in squares(A)[0]:
        for i in range(4):
            count[pair(c[i], c[(i+1) % 4])] += 1
    return sum(k != 2 for k in count.values())


def attempt(A, rng=None):
    try:
        return read(A, rng)
    except Unclear:
        return None


def networks():
    with np.load(ROOT/"results/EXP-073/graphs.npz") as z:
        for k in z.files:
            if k.startswith("A_"):
                yield "073", k[2:].rsplit("_", 1)[0], k, z[k]
    with np.load(ROOT/"results/EXP-074/graphs.npz") as z:
        for k in z.files:
            if k.startswith("A_") and "control" not in k:
                yield "074", k[2:].rsplit("_", 1)[0], k, z[k]


def main():
    rng, rows, left = np.random.default_rng(98001), [], {}
    for study, arm, key, A in networks():
        n, g = len(A), nx.from_numpy_array(A.astype(int))
        why = ("links" if (A.sum(1) != 4).any() else "colors" if not nx.is_bipartite(g) else "closed" if bent(A) == 0 else "")
        if why:
            left[f"{study} {arm} {why}"] = left.get(f"{study} {arm} {why}", 0)+1
            continue
        first, again = attempt(A), [attempt(A, rng) for _ in range(6)]
        other = attempt(twin(A, rng))
        good = first is not None and first["doubtful"] <= .05*n
        h = [None if r is None else -r["chi"] for r in [first, *again]]
        rows.append(dict(study=study, arm=arm, key=key, n=n, good=good, doubtful=None if first is None else first["doubtful"], h=h, faces=first and first["faces"],
                         distance=spread(A), bent=bent(A), twin=other is not None and other["doubtful"] <= .05*n))
    good = [r for r in rows if r["good"]]
    steady = [None not in r["h"] and max(r["h"])-min(r["h"]) <= 2 for r in good]
    trips = {}
    for name, study, n in (("144 dots", "073", 144), ("100 dots", "074", 100)):
        g = [r for r in good if r["study"] == study and r["n"] == n]
        a, b = (spearmanr([r[k] if k == "bent" else r["h"][0] for r in g], [r["distance"] for r in g], alternative="less") for k in ("h", "bent"))
        trips[name] = dict(networks=len(g), rho=float(a.statistic), p=float(a.pvalue), rho_bent=float(b.statistic))
    result = dict(eligible=len(rows), readable=len(good), steady=sum(steady), twins=sum(r["twin"] for r in rows), left=left, trips=trips,
                  reading=len(good) >= .9*len(rows) and sum(steady) >= .9*len(good) and sum(r["twin"] for r in rows) <= .1*len(rows),
                  shorter=all(t["rho"] <= -.4 and t["p"] < .01 for t in trips.values()), networks=rows)
    (HERE/"measured.json").write_text(json.dumps(result, indent=1)+"\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "networks"}, indent=1))


if __name__ == "__main__":
    main()
