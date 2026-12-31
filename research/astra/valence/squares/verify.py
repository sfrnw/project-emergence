"""Independently recover the candidate matrices, solve support assignments, and check every survivor."""
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
import runpy

import networkx as nx

HERE = Path(__file__).parent
DUAL = runpy.run_path(str(HERE.parent/"shell/compare.py"))
FLOW = DUAL["transport"]


def independent_inputs():
    for d, e in product((3, 4), (4, 5)):
        budget = 4-(d == 3)-(e == 5)
        m, n = d-1, e-1
        for bits in product((0, 1), repeat=m*n):
            adj = [set() for _ in range(m+n)]
            for j in range(n):
                for i in range(m):
                    if bits[m*j+i]:
                        adj[i].add(m+j)
                        adj[m+j].add(i)
            if any(len(s) > 2 for s in adj) or any(len(s&t) > 1 for s,t in combinations(adj, 2)):
                continue
            for z in range(budget+1):
                for exc in combinations(range(m+n), z):
                    for y in range(budget-z+1):
                        x = budget-z-y
                        parts = DUAL["evaluate"](d, e, adj, exc, [3]*x+[5]*y)
                        if sum(parts) < 720:
                            rows = tuple(sum(2**(j-m) for j in js) for js in adj[:m])
                            a = tuple(5 if i in exc else 4 for i in range(m))
                            b = tuple(3 if j in exc else 4 for j in range(m, m+n))
                            yield sum(parts), rows, a, b, x, y, parts[0]+parts[3]


def core(record):
    _, rows, a, b, *_ = record
    g = nx.Graph([("v", "p"), ("v", "q")])
    for i, mask in enumerate(rows):
        g.add_edge("p", i)
        for j in range(len(b)):
            if mask >> j & 1:
                g.add_edge(i, len(a)+j)
    for j in range(len(b)):
        g.add_edge("q", len(a)+j)
    # Private leaves represent unnamed slots. Identification creates a square
    # between arms, represented at that center by an optional adjacency.
    for i, d in enumerate(a+b):
        for j in range(d-g.degree[i]):
            g.add_edge(i, (i, j))
    return g


def choices(g, i, j):
    left = [x for x in g[i] if x != j]
    right = [y for y in g[j] if y != i]
    fixed, two = [], []
    for u, x in enumerate(left):
        for v, y in enumerate(right):
            dist = nx.shortest_path_length(g, x, y)
            if dist == 1:
                fixed.append((u, v))
            if dist == 2:
                two.append((u, v))
    free = [[k for k, x in enumerate(group) if x not in ("p", "q", "v")
             and k not in [pair[side] for pair in fixed]]
            for side, group in enumerate((left, right))]
    out = {}
    for size in range(min(map(len, free))+1):
        more = tuple(zip(free[0][:size], free[1][:size]))
        # The unmatched pentagon targets on a spoke are already in the core.
        # Only a private slot can be the new target.
        if i in ("p", "q"):
            extra = [v for v in free[1] if isinstance(right[v], tuple)]
            if len(extra) < size:
                continue
            more = tuple(zip(free[0][:size], extra[:size]))
        out[len(fixed)+size] = FLOW(len(left)+1, len(right)+1, tuple(fixed)+more, tuple(two))
    return out


@cache
def incidence(n, required, prohibited, desired):
    # Solve the constrained degree sequence by exhausting neighbors of one
    # vertex at a time, independently of the direct adjacency-mask test.
    def fill(i, degrees):
        if i == n:
            return True
        rest = range(i+1, n)
        needed = {j for j in rest if (i, j) in required}
        free = [j for j in rest if (i, j) not in prohibited and j not in needed]
        for target in desired[i]:
            missing = target-degrees[i]-len(needed)
            if missing < 0:
                continue
            for extra in combinations(free, missing):
                updated = list(degrees)
                for j in needed.union(extra):
                    updated[j] += 1
                if fill(i+1, updated):
                    return True
        return False
    return fill(0, [0]*n)


def link_ok(g, i, counts, m):
    ns = list(g[i])
    required, banned, want = [], [], []
    for u, v in combinations(range(len(ns)), 2):
        x, y = ns[u], ns[v]
        if (set(g[x]) & set(g[y]))-{i}:
            required.append((u, v))
        elif "v" in (x, y) or (isinstance(i, int) and not any(isinstance(j, tuple) for j in (x, y))):
            banned.append((u, v))
    for j in ns:
        if isinstance(j, tuple):
            want.append((2, 3) if g.degree[i] == 5 or (g.degree[i] == 4 and i >= m) else (2,))
        else:
            want.append((0,) if j == "v" else (counts[frozenset((i, j))],))
    return incidence(len(ns), tuple(required), tuple(banned), tuple(want))


def solve(record):
    score, rows, a, b, x, y, base = record
    g = core(record)
    es = [("p", i) for i in range(len(a))]+[("q", len(a)+j) for j in range(len(b))]
    es += sorted((min(i, j), max(i, j)) for i, j in g.edges if isinstance(i, int) and isinstance(j, int))
    prices = [choices(g, *edge) for edge in es]
    assert base+sum(min(z.values()) for z in prices) == score
    possible = [[t for t, v in z.items() if score+v-min(z.values()) < 720] for z in prices]
    for pick in product(*possible):
        price = base+sum(z[t] for t, z in zip(pick, prices))
        ct = {frozenset(edge): t for edge, t in zip(es, pick)}
        if price < 720 and all(link_ok(g, i, ct, len(a)) for i in ["p", "q", *range(len(a)+len(b))]):
            yield price, pick


def signature(record, choice):
    # Canonicalize jointly, including the square counts on each named link.
    price, t = choice
    _, rows, a, b, x, y, _ = record
    m, n = len(a), len(b)
    edges = [(i, j) for i in range(m) for j in range(n) if rows[i] >> j & 1]
    central = dict(zip(edges, t[m+n:]))
    return min((price, x, y, tuple((a[i], t[i]) for i in left),
                tuple((b[j], t[m+j]) for j in right),
                tuple(tuple(central.get((i, j), -1) for j in right) for i in left))
               for left in permutations(range(m)) for right in permutations(range(n)))


def check():
    screen = runpy.run_path(str(HERE/"screen.py"))
    original = list(screen["candidates"]())
    own = list(independent_inputs())
    assert len(set(own)) == len(own) == len(original) == 816 and set(original) == set(own)
    kept, types = Counter(), Counter()
    for rec in own:
        predicted = sorted((total, tuple(s[k] for k in sorted(s))) for total, s in screen["solutions"](rec))
        direct = sorted(solve(rec))
        assert direct == predicted, rec
        if direct:
            kept[rec[0]] += 1
        for option in direct:
            types[signature(rec, option)] += 1
    print("Passing the first filter", dict(kept))
    for k, v in sorted(types.items()):
        print(v, k)
    result = dict(total=len(own), first_filter=sum(kept.values()),
                  groups=[dict(count=v, units=k[0], outside=list(k[1:3]), A=k[3], B=k[4],
                               cross=k[5]) for k, v in sorted(types.items())])
    target = HERE/"checked.json"
    if target.exists():
        assert json.loads(target.read_text()) == json.loads(json.dumps(result))
    else:
        with target.open("x") as f:
            json.dump(result, f, indent=2)
            f.write("\n")


if __name__ == "__main__":
    check()
