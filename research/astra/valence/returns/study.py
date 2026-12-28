"""One deterministic benchmark. Run with the project interpreter from the repository root."""
import csv
from collections import Counter
from functools import lru_cache
import io
import json
from math import comb, isqrt
from pathlib import Path
import subprocess

import igraph as ig
import numpy as np
from scipy.sparse import csr_matrix

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BASE = "658b5f2854bbdee986c985b293757d9b90a4b2d4"


def reference(file):
    buf = subprocess.check_output(
        ["git", "show", f"{BASE}:research/astra/A01/{file}.csv"], cwd=ROOT)
    return list(csv.DictReader(io.StringIO(buf.decode("utf8"))))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def cell(row):
    """Translations in triangular form. A Klein row adds a free affine involution."""
    a, b, c = (int(row[k]) for k in ("tx", "shear", "ty"))
    kind, p, q, k = row["deck"].split("-")
    p, q, k = map(int, (p, q, k))
    def reduce(x, y):
        j, rem = divmod(y, c)
        return rem*a+(x-j*b) % a

    shift = []
    for z in range(a*c):
        y, x = divmod(z, a)
        if kind == "axial":
            shift.append(reduce(p, k-2*y))
        elif kind == "diagonal":
            shift.append(reduce(y+p-x, x-y))
        else:
            require(kind == "torus", kind)
    return a, c, reduce, shift


def graph(row):
    a, c, reduce, shift = cell(row)
    fold = []
    for z in range(a*c):
        y, x = divmod(z, a)
        if shift:
            dy, dx = divmod(shift[z], a)
            fold.append(reduce(x+dx, y+dy))
        else:
            fold.append(z)
    if shift:
        require(all(fold[j] == i and j != i for i, j in enumerate(fold)), "bad involution")
    keys = [min(i, j) for i, j in enumerate(fold)]
    index = {x: i for i, x in enumerate(sorted(set(keys)))}
    n = len(index)
    require(n == int(row["n"]), "wrong order")
    adj = np.zeros((n, n), dtype=np.int64)
    for z, key in enumerate(keys):
        y, x = divmod(z, a)
        for neighbor in (reduce(x+1, y), reduce(x, y+1)):
            u, v = index[key], index[keys[neighbor]]
            adj[u, v] = adj[v, u] = 1
    return adj


def plane(t):
    # Choose the moving steps. The two diagonal coordinates then change by independent signs.
    return sum(comb(t, j)*4**(t-j)*comb(j, j//2)**2 for j in range(0, t+1, 2))


@lru_cache(None)
def kernel(t):
    # Propagate integer masses in a box large enough to have no boundary effect.
    size = 2*t+3
    x = np.zeros((size, size), dtype=object)
    x[t+1, t+1] = 1
    for _ in range(t):
        x[1:-1, 1:-1] = (4*x[1:-1, 1:-1] + x[:-2, 1:-1]+x[2:, 1:-1]
                          + x[1:-1, :-2]+x[1:-1, 2:])
    require(x.sum() == 8**t and x[t+1, t+1] == plane(t), "plane kernel")
    return [(i, j, x[i+t+1, j+t+1]) for i in range(-t, t+1)
            for j in range(-t+abs(i), t-abs(i)+1)]


def image_trace(row, t):
    a, c, reduce, shift = cell(row)
    z = [0]*(a*c)
    for x, y, weight in kernel(t):
        z[reduce(x, y)] += weight
    # The translation cell counts each Klein vertex twice.
    total = a*c*z[0]+sum(z[i] for i in shift)
    count, rem = divmod(total, 2 if shift else 1)
    require(not rem, "fractional trace")
    return count


def prefix(adj, end):
    """Traces of (4I+A)^t via row inner products. See proof for the int64 bound."""
    n = len(adj)
    require(end <= 21 and np.array_equal(adj, adj.T) and not adj.diagonal().any()
            and np.isin(adj, (0, 1)).all() and (adj.sum(axis=1) == 4).all(), "invalid prefix input")
    power = np.eye(n, dtype=np.int64)
    lazy = csr_matrix(adj + 4*power)
    ans = []
    for _ in range((end+1)//2):
        nxt = lazy @ power
        ans.append(sum(map(int, np.einsum("ij,ij->i", power, nxt))))
        if len(ans) < end:
            ans.append(sum(map(int, np.einsum("ij,ij->i", nxt, nxt))))
        power = nxt
    return ans


def signature(adj):
    n = len(adj)
    h = isqrt(n-1)
    diffs = [val-n*plane(t) for t, val in enumerate(prefix(adj, h), 1)]
    require(min(diffs) >= 0, "negative excess")
    def classify(scale):
        for t, d in enumerate(diffs, 1):
            if (d > 0 if scale == 0 else d*scale > n*8**t):
                return t, "thin" if 16*t*t <= 9*n else "intermediate"
        return None, "compact"
    return classify(0), classify(10**12), diffs


def exact_direct(adj, t):
    """Integer recurrence for representatives of graph automorphism orbits."""
    n = len(adj)
    g = ig.Graph(n=n, edges=list(zip(*np.nonzero(np.triu(adj)))))
    links = [(i, j) for gen in g.automorphism_group() for i, j in enumerate(gen) if i != j]
    orbits = ig.Graph(n=n, edges=links).connected_components()
    nbr = [tuple(map(int, np.flatnonzero(row))) for row in adj]
    total = 0
    for orbit in orbits:
        root = orbit[0]
        v = [0]*n
        v[root] = 1
        for _ in range(t):
            v = [4*w+v[i]+v[j]+v[k]+v[l] for w, (i, j, k, l) in zip(v, nbr)]
        total += len(orbit)*v[root]
    return total


def archives(by_key):
    out = []
    for r in reference("archive"):
        n = int(r["n"])
        key = "A_"+r["run"]
        with np.load(ROOT/"results"/r["experiment"]/"final_graphs.npz") as data:
            a = data[key].astype(np.int64)
        exact, floor, diffs = signature(a)
        late = exact_direct(a, n//4)
        match = by_key[r["deck"]]
        require(diffs == match["prefix"] and late == match["trace"], key)
        order = np.random.default_rng(20261228).permutation(n)
        b = a[np.ix_(order, order)]
        require(signature(b) == (exact, floor, diffs) and exact_direct(b, n//4) == late, key)
        out.append(dict(experiment=r["experiment"], key=key, deck=r["deck"], n=n,
                        shape=exact[1], floor_shape=floor[1], prefix=diffs, trace=late,
                        D=late/(n*8**(n//4))-plane(n//4)/8**(n//4)))
    require(len(out) == 4, "archive coverage")
    return out


def evaluate():
    rows = reference("classes")
    require(len(rows) == len({r["deck"] for r in rows}) == 1048, "catalog coverage")
    by_key = {}
    max_error = 0.
    for r in rows:
        n = int(r["n"])
        t = n//4
        a = graph(r)
        exact, floor, diffs = signature(a)
        val = image_trace(r, t)
        expected = val/(n*8**t)
        eig = np.linalg.eigvalsh(a)
        err = abs(float(np.mean(((eig+4)/8)**t))-expected)
        require(err <= 1e-10, r["deck"])
        max_error = max(max_error, err)
        by_key[r["deck"]] = dict(n=n, bip=int(r["bipartite"]), shape=r["shape"],
                                L=int(r["systole"]), exact=exact[1], first=exact[0],
                                floor=floor[1], floor_first=floor[0], prefix=diffs, trace=val,
                                excess=val-n*plane(t))
    original = {r["deck"]: r for r in rows}
    checked = set()
    groups = []
    for bip in (True, False):
        for n in sorted({v["n"] for v in by_key.values()}):
            data = {k:v for k,v in by_key.items() if v["n"] == n and (not bip or v["bip"])}
            counts = Counter(v["shape"] for v in data.values())
            group = dict(sector="bipartite" if bip else "all", n=n, count=len(data),
                         thin=counts["thin"], compact=counts["compact"],
                         exact_errors=sum(v["shape"] != v["exact"] for v in data.values()),
                         floor_errors=sum(v["shape"] != v["floor"] for v in data.values()),
                         onset_errors=sum(v["first"] != (v["L"] if v["L"]**2 < n else None)
                                          for v in data.values()))
            if counts["thin"] and counts["compact"]:
                for s, sign in (("thin", 1), ("compact", -1)):
                    opt = min(sign*v["excess"] for v in data.values() if v["shape"] == s)
                    names = sorted(k for k,v in data.items() if v["shape"] == s and sign*v["excess"] == opt)
                    group[s+"_ties"] = names
                    for k in names:
                        if k not in checked:
                            require(exact_direct(graph(original[k]), n//4) == by_key[k]["trace"], k)
                            checked.add(k)
                delta = (by_key[group["thin_ties"][0]]["excess"] -
                         by_key[group["compact_ties"][0]]["excess"])
                group.update(gap_numerator=delta, gap=delta/(n*8**(n//4)),
                             separation="pass" if delta > 0 else "tie" if not delta else "reversal")
            groups.append(group)
    return dict(base=BASE, groups=groups, archives=archives(by_key),
                exact_extrema=sorted(checked), spectral_check="absolute error <= 1e-10",
                rows=by_key), max_error


if __name__ == "__main__":
    result, error = evaluate()
    target = HERE/"measurements.json"
    if target.exists():
        require(json.loads(target.read_text(encoding="utf-8")) == result, "archive mismatch")
    else:
        with target.open("x", encoding="utf-8") as f:
            json.dump(result, f, indent=1)
            f.write("\n")
    print("Maximum spectral error", error)
    for row in result["groups"]:
        print(row["sector"], row["n"], row["exact_errors"], row["floor_errors"],
              row.get("gap"), row.get("thin_ties"), row.get("compact_ties"))
