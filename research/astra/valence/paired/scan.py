"""Generate by editing the core first. Price by assignment of replicated masses."""
from collections import Counter
from functools import cache
from itertools import product
from pathlib import Path
import json

import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).parent
P = {i for i in range(1, 64) if sum(divmod(i, 8)) % 2}
Q = set(range(1, 64))-P
CORE = {(p, q) for p in P for q in Q if sum(min((u-v)%8, (v-u)%8)
        for u, v in zip(divmod(p, 8), divmod(q, 8))) == 1}
ALL = set(product(P, Q))
D4 = [tuple(8*((a*(i%8 if swap else i//8))%8)+(b*(i//8 if swap else i%8))%8
            for i in range(64)) for a, b, swap in product((-1, 1), (-1, 1), (0, 1))]
LIMIT = 13559*8
NONE = (0, 0)
CLASSES = ("original", "delete", "insert", "both")


def candidates(deletion, insertion):
    changes = [0]*64
    for p, q in CORE:
        changes[p] += 1
        changes[q] += 1
    for cut in sorted(CORE) if deletion else [NONE]:
        for add in sorted(ALL-CORE) if insertion else [NONE]:
            deg = changes.copy()
            for i in cut:
                deg[i] -= 1
            for i in add:
                deg[i] += 1
            def slots(side, low):
                if any(deg[i] < low-1 or deg[i] > low+1 for i in side):
                    return []
                need = [i for i in side if deg[i] == low-1]
                if need:
                    return need if len(need) == 1 else []
                return [i for i in side if deg[i] == low]
            pos = slots(P, 3)
            if pos:
                for p, q in product(pos, slots(Q, 4)):
                    yield (p, q, *cut, *add)


def canonical(key):
    return min(tuple(g[i] for i in key) for g in D4)


def adjacency(key):
    p, q, a, b, c, d = key
    adj = [set() for _ in range(64)]
    for i, j in CORE-{(a, b)} | ({(c, d)} if c else set()) | {(0, p), (0, q)}:
        adj[i].add(j)
        adj[j].add(i)
    return adj


@cache
def curvature(d, e, table):
    cost = np.frombuffer(table, dtype=np.uint8).reshape(d+1, e+1)
    left = [0]*(d*e)+list(range(1, d+1))*e
    right = [0]*(d*e)+list(range(1, e+1))*d
    mat = cost[np.ix_(left, right)]
    r, c = linear_sum_assignment(mat)
    units, rem = divmod(int(mat[r, c].sum())*120, len(left))
    assert not rem
    return 120-units


def score(adj):
    reached = {0}
    queue = [0]
    for i in queue:
        for j in adj[i]-reached:
            reached.add(j)
            queue.append(j)
    assert len(reached) == 64
    edges = [(i, j) for i in range(64) for j in adj[i] if j > i]
    W = []
    for plus in (P | {0}, P):
        w = 2*sum((len(n)-4)**2 for n in adj)+56*sum((i in plus) == (j in plus) for i, j in edges)
        W.append(w)
    two = [set.union(*(adj[j] for j in ns)) for ns in adj]
    C = sum(max(0, len(adj[i] & adj[j])-2)**2 for i in range(64) for j in two[i] if j > i)
    costs = []
    for i, j in edges:
        left = [i, j, *sorted(adj[i]-{j})]
        right = [j, i, *sorted(adj[j]-{i})]
        data = bytes(0 if x == y else 1 if y in adj[x] else 2 if y in two[x] else 3
                     for x in left for y in right)
        costs.append(curvature(len(adj[i]), len(adj[j]), data)**2)
    return W, sum(costs), C


def census(kind):
    reps = Counter(map(canonical, candidates(kind in ("delete", "both"), kind in ("insert", "both"))))
    out = []
    for key, n in sorted(reps.items()):
        assert n == len({tuple(g[i] for i in key) for g in D4})
        w, k, c = score(adjacency(key))
        assert w == [72, 72]
        out.append([*key, n, k, c])
    return out


def describe(rows):
    vals = Counter()
    for *_, n, k, c in rows:
        vals[72*1440+k+2880*c] += n
    return dict(graphs=vals.total(), orbits=len(rows), minimum=min(vals),
                ties=vals[min(vals)], below=sum(v for t, v in vals.items() if t < LIMIT))


if __name__ == "__main__":
    assert len(CORE) == 124 and len(ALL) == 992
    for kind in CLASSES:
        rows = census(kind)
        report = describe(rows)
        if kind == "original":
            assert report["minimum"] == LIMIT
        print(kind, report, flush=True)
        path = ROOT/(kind+".json")
        if path.exists():
            assert json.loads(path.read_text()) == rows
        else:
            with path.open("x") as f:
                f.write("[\n"+",\n".join(json.dumps(r) for r in rows)+"\n]\n")
