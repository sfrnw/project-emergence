"""Path through the least endpoint pair. Use one fixed sign on each side."""
from collections import deque
from functools import cache
from itertools import combinations
import json
from pathlib import Path
from scan import CORE, P, ROOT, score

ORIGINAL = (1, 7, 8, 56)
SECOND = (2, 6, 9, 15, 16, 48, 57, 63)
POOL = ORIGINAL+SECOND
FLIP = ((1, 9), True)
PEAK = 107480


def graph(near, cut):
    adj = [set() for _ in range(64)]
    for i, j in CORE-({(1, 9)} if cut else set()):
        adj[i].add(j)
        adj[j].add(i)
    for i in near:
        adj[i].add(0)
        adj[0].add(i)
    return adj


@cache
def price(near, cut, plus):
    adj = graph(near, cut)
    same = sum((i in P) == plus for i in near)
    if 2*sum((len(z)-4)**2 for z in adj)+56*same > 74:
        return None
    w, k, c = score(adj)
    return 1440*(w[0 if plus else 1]+2*c)+k


def supported(adj, i, j):
    return any(x == y or x in adj[y] for x in adj[i]-{j} for y in adj[j]-{i})


def options(near, cut):
    adj = graph(near, cut)
    if supported(adj, 1, 9):
        yield near, not cut
    for v in POOL:
        new = tuple(sorted(set(near) ^ {v}))
        if 1 <= len(new) <= 5 and supported(adj, 0, v):
            yield new, cut


def branch(plus):
    todo = deque([FLIP])
    seen = {FLIP: None}
    while todo:
        key = todo.popleft()
        near, cut = key
        if not cut and ((plus and len(near) == 3 and set(near) <= set(SECOND))
                        or (not plus and near == ORIGINAL)):
            path = []
            while key is not None:
                path.append([list(key[0]), key[1], plus, price(*key, plus)])
                key = seen[key]
            return path if plus else path[::-1]
        for move in options(near, cut):
            if move in seen:
                continue
            cost = price(*move, plus)
            if cost is not None and cost <= PEAK:
                seen[move] = key
                todo.append(move)
    print("Reachable from flip", plus, len(seen))
    return []


if __name__ == "__main__":
    start, finish = branch(True), branch(False)
    print(start, finish)
    if start and finish:
        route = start+finish
        assert max(row[-1] for row in route) == PEAK
        path = ROOT/"route.json"
        if path.exists():
            assert json.loads(path.read_text()) == route
        else:
            with path.open("x") as f:
                json.dump(route, f)
                f.write("\n")
