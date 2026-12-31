"""Finite path certificates. Each site is given by its signed offset from zero."""
from collections import deque
from itertools import combinations
import json
from pathlib import Path
import runpy

HERE = Path(__file__).parent
PREV = HERE.parent/"paired"
KAPPA = runpy.run_path(str(PREV/"scan.py"))["curvature"]
RING = [(0,2), (1,1), (2,0), (1,-1), (0,-2), (-1,-1), (-2,0), (-1,1)]
TARGET = 1+2+8
PEAK = 107480


def suffix():
    for ids, cut, plus, _ in json.loads((PREV/"route.json").read_text()):
        yield [(x if x < 4 else x-8, y if y < 4 else y-8)
               for x, y in (divmod(i, 8) for i in ids)], cut, plus


def create(side, near, cut):
    adj = [set() for _ in range(side**2)]
    def edge(i, j):
        adj[i].add(j)
        adj[j].add(i)
    for i in range(1, side**2):
        x, y = divmod(i, side)
        for j in [((x+1)%side)*side+y, x*side+(y+1)%side]:
            if j and not (cut and i == 1 and j == side+1):
                edge(i, j)
    for x, y in near:
        edge((x%side)*side+y%side, 0)
    return adj


def price(adj, side, sign):
    plus = [bool(sum(divmod(i,side))%2) for i in range(side**2)]
    plus[0] = sign
    w = 2*sum((len(ns)-4)**2 for ns in adj)
    two = [set.union(*(adj[v] for v in ns)) for ns in adj]
    c = sum(max(0,len(adj[i] & adj[j])-2)**2 for i, js in enumerate(two) for j in js if i < j)
    k = 0
    for i, ns in enumerate(adj):
        for j in ns:
            if j <= i:
                continue
            w += 56*(plus[i] == plus[j])
            data = bytes(0 if x == y else 1 if y in adj[x] else 2 if y in two[x] else 3
                         for x in [i,j,*sorted(ns-{j})] for y in [j,i,*sorted(adj[j]-{i})])
            k += KAPPA(len(ns), len(adj[j]), data)**2
    return [w, k, c]


def energy(row):
    w, k, c = row
    return 1440*(w+2*c)+k


def legal(before, after):
    changes = [(i,j) for i, (x, y) in enumerate(zip(before, after))
               for j in x ^ y if i < j]
    (i, j), = changes
    return any(u == v or v in before[u] & after[u]
               for u in before[i] & after[i] for v in before[j] & after[j])


def certify(side):
    graphs, costs = {}, {}
    for mask in range(256):
        if 2 <= mask.bit_count() <= 4:
            near = [p for k, p in enumerate(RING) if mask >> k & 1]
            graphs[mask] = create(side, near, False)
            costs[mask] = price(graphs[mask], side, True)
    edges = []
    for i, j in combinations(graphs, 2):
        if (i ^ j).bit_count() == 1 and legal(graphs[i], graphs[j]):
            assert legal(graphs[j], graphs[i])
            edges.append([i, j])
    todo = deque([TARGET])
    paths = {TARGET: [TARGET]}
    while todo:
        head = todo.popleft()
        for i, j in edges:
            if head not in (i, j):
                continue
            other = i+j-head
            if other not in paths and energy(costs[other]) <= PEAK:
                paths[other] = [other]+paths[head]
                todo.append(other)
    starts = [i for i in graphs if i.bit_count() == 3]
    routes = {str(i): paths.get(i, []) for i in starts}
    tail = []
    prev, old = graphs[TARGET], True
    for step, (near, cut, plus) in enumerate(suffix()):
        g = create(side, near, cut)
        if not step or plus != old:
            assert prev == g
        else:
            assert legal(prev, g) and legal(g, prev)
        tail.append(price(g, side, plus))
        prev, old = g, plus
    print(side, "prefix max", max(map(energy, costs.values())), "legal pairs", len(edges),
          "reached", sum(map(bool, routes.values())), "max prefix moves",
          max(map(len, routes.values()))-1, "suffix", list(map(energy,tail)), flush=True)
    return dict(costs={str(i): v for i, v in costs.items()}, edges=edges, routes=routes, tail=tail)


if __name__ == "__main__":
    for side in (8, 10, 12, 6):
        cert = certify(side)
        target = HERE/f"side{side}.json"
        if target.exists():
            assert json.loads(target.read_text()) == cert
        else:
            with target.open("x") as f:
                json.dump(cert, f)
                f.write("\n")
