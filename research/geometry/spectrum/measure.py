"""Finite-size development panel. Run from the repository root with PYTHONPATH=src."""
from emergence.compute import full_speed
full_speed()

import csv
from itertools import product
import json
from pathlib import Path
import numpy as np
from scipy.sparse.csgraph import shortest_path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[2] / "results"
EPS = 1e-9


def graph(edges, n):
    a = np.zeros((n, n), dtype=float)
    u, v = np.array(edges).T
    a[u, v] = a[v, u] = 1
    assert np.all(a.sum(1) == 4)
    return a


def torus(h, w):
    idx = np.arange(h*w).reshape(h, w)
    return graph([(int(v), int(u)) for axis in (0, 1)
                  for v, u in zip(idx.flat, np.roll(idx, 1, axis).flat)], h*w)


def diamond(a, b, c):
    # FCC sublattice and its translate. Four tetrahedral neighbors per site.
    box = np.array([a, b, c])*4
    left = [4*np.array(cell) + offset for cell in product(range(a), range(b), range(c))
            for offset in product((0, 2), repeat=3) if sum(offset) % 4 == 0]
    right = {tuple(p+1): len(left)+i for i, p in enumerate(left)}
    edges = [(i, right[tuple((p+d) % box)]) for i, p in enumerate(left)
             for d in product((-1, 1), repeat=3) if np.prod(d) == 1]
    return graph(edges, 2*len(left))


def switched(source, count, parity, rng):
    a = source.copy()
    w = int(np.sqrt(len(a)))
    def color(i):
        return (i//w+i%w) % 2
    for _ in range(count):
        edges = np.argwhere(np.triu(a))
        for _attempt in range(10000):
            (u,v), (x,y) = edges[rng.choice(len(edges), 2, replace=False)]
            if rng.integers(2):
                x,y = y,x
            if len({u,v,x,y}) != 4 or a[u,y] or a[x,v]:
                continue
            if parity and color(u) == color(y):
                continue
            a[u,v] = a[v,u] = a[x,y] = a[y,x] = 0
            a[u,y] = a[y,u] = a[x,v] = a[v,x] = 1
            break
        else:
            raise RuntimeError("No legal switch found")
    return a


def gaps(levels):
    g = np.diff(levels)
    g[g < EPS] = 0
    a,b = np.minimum(g[1:],g[:-1]), np.maximum(g[1:],g[:-1])
    ok = b > 0
    return (float(np.mean(a[ok]/b[ok])) if ok.any() else "", int((~ok).sum()))


def measure(a):
    a = np.asarray(a, dtype=float)
    assert np.array_equal(a,a.T) and not a.trace() and np.isin(a,[0,1]).all()
    n, d = len(a), a.sum(1)
    lam = np.linalg.eigvalsh(np.diag(d)-a)
    if lam[1] < EPS:
        raise ValueError("Disconnected network")
    adj = 4-lam[::-1] if np.all(d==4) else np.linalg.eigvalsh(a)
    bulk = adj[n//4:3*n//4]
    ties = np.diff(bulk) < EPS
    ratio, skipped = gaps(bulk)
    distinct, _ = gaps(bulk[np.r_[True,~ties]])
    # Three-edge walks between endpoints minus immediate reversals at either end.
    q = a@a@a - d[:,None]-d[None,:]+1
    return dict(regular=int(np.all(d==4)), low8=lam[1:9].mean(),
                distance=shortest_path(a,unweighted=True).sum()/(n*(n-1)),
                ties=ties.mean(), ratio=ratio, skipped=skipped, distinct=distinct,
                squares=(q[a==1]==2).mean())


def archived():
    def summary(k):
        return json.loads((RESULTS/f"EXP-{k}/summary.json").read_bytes())
    closed = {(71,r["n"],r["seed"]):r["used"] for r in summary("071")["census"]}
    closed.update({(73,r["n"],r["seed"]):r["closed_flat"] for r in summary("073")["networks"]})
    arms = summary("074")["runs"]
    for k, file, group in [(73,"graphs","grown"),(73,"twins","twin"),
                            (71,"graphs","071"),(72,"twins","072"),(74,"graphs","074")]:
        with np.load(RESULTS/f"EXP-{k:03}/{file}.npz") as z:
            for name in z.files:
                if not name.startswith("A_"):
                    continue
                a = z[name]
                if len(a)<64:
                    continue
                arm, seed = name[2:].rsplit("_",1)
                i = int(seed)
                if k==74:
                    assert arms[arm][i]["start"]==i
                    yield arm,i,arms[arm][i]["closed"],a
                else:
                    yield group,i,closed.get((k,len(a),i), "") if file=="graphs" else "",a


def panel():
    yield from archived()
    rng = np.random.default_rng(790731)
    for w in [8,10,12,16]:
        a = torus(w,w)
        yield "square",0,"",a
        if w<16:
            yield "tube",0,"",torus(4,w*w//4)
        if w in (8,12):
            yield "aspect",0,"",torus(w//2,2*w)
            yield "solid",0,"",diamond(2,w//4,w//4)
        for rate in [2,4]:
            for parity in [False,True]:
                for i in range(96):
                    yield ("parity" if parity else "swap")+str(rate),i,"",switched(
                        a, round(rate*len(a)/64),parity,rng)


if __name__ == "__main__":
    with (HERE/"features.csv").open("w",encoding="utf-8",newline="") as out:
        for idx,(group,i,closed,a) in enumerate(panel()):
            row = dict(group=group,n=len(a),i=i,closed=closed,**measure(a))
            if idx==0:
                writer = csv.DictWriter(out,fieldnames=row,lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
            if idx%64==0:
                out.flush()
        print(idx+1,"networks")
