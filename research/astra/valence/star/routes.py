"""Replay a common crossing and construct legal prefixes for the 56 starts."""
from collections import deque
from functools import lru_cache
from itertools import combinations
from fractions import Fraction as Q
import json
import networkx as nx
import star_check as s

THRESHOLD = Q(751, 10)
# Connect the singleton {7} to the target via one of the four cheaper reversals.
BRIDGE = [(1, (7,)), (1, (7, 19)), (1, (1, 7, 19)), (1, (1, 19)),
          (-1, (1, 19)), (-1, (1, 13, 19)), (-1, (1, 13)), (-1, (1, 6, 13)),
          (-1, (1, 6)), (-1, (1, 6, 30)), (-1, s.ORIGINAL)]


@lru_cache(None)
def energy(nodes):
    d = s.evaluate(nodes)
    geom = 10*Q(d["K"])+2*d["congestion"]
    return {1: d["Wplus"]+geom, -1: d["Wminus"]+geom}


def supported(x, y, core):
    if len(set(x) ^ set(y)) != 1:
        return False
    site, = set(x) ^ set(y)
    return any(nx.shortest_path_length(core, 35-site, 35-i) <= 2 for i in set(x) & set(y))


def check_step(first, second):
    # Directly enumerate retained simple paths in both full graphs.
    sign, x = first
    other, y = second
    if sign != other:
        assert sign == -other and x == y
        assert energy(x)[1] == energy(x)[-1]
        return [0]
    assert len(set(x) ^ set(y)) == 1
    site, = set(x) ^ set(y)
    witnesses = []
    for z in (x, y):
        A = s.torus.CORE.copy()
        A[0, list(z)] = A[list(z), 0] = 1
        G = nx.from_numpy_array(A)
        assert nx.is_connected(G)
        paths = {tuple(p) for p in nx.all_simple_paths(G, 0, site, cutoff=3)
                 if len(p) in (3, 4)}
        assert paths
        witnesses.append(paths)
    assert witnesses[0] == witnesses[1]
    return list(min(witnesses[0], key=lambda p: (len(p), p)))


def check_route(route, start):
    assert route[0] == (1, start) and route[-1] == (-1, s.ORIGINAL)
    for sign, nodes in route:
        assert nodes == tuple(sorted(set(nodes))) and 0 < min(nodes) <= max(nodes) <= 35
        assert sign in (-1, 1)
    levels = [energy(x)[sign] for sign, x in route]
    assert max(levels) == THRESHOLD and levels[-1] == 0
    witnesses = [check_step(a, b) for a, b in zip(route, route[1:])]
    return dict(path=route, levels=list(map(str, levels)), witnesses=witnesses)


def run():
    core, _ = s.other.rebuilt()
    shell = [2, 4, 7, 11, 12, 24, 31, 35]
    starts = set(combinations(shell, 3))
    remaining = starts.copy()
    todo = deque([(7,)])
    parent = {(7,): None}
    while remaining and todo:
        x = todo.popleft()
        for i in shell:
            y = tuple(sorted(set(x) ^ {i}))
            if not y or len(y) > 4 or y in parent or not supported(x, y, core):
                continue
            if energy(y)[1] > THRESHOLD:
                continue
            parent[y] = x
            todo.append(y)
            remaining.discard(y)
    assert not remaining
    details = []
    for start in sorted(starts):
        v = start
        prefix = []
        while v != (7,):
            prefix.append((1, v))
            v = parent[v]
        details.append(check_route(prefix + BRIDGE, start))
    assert len(details) == 56
    return details


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    data = run()
    path = s.HERE/"routes.json"
    if path.exists():
        assert json.loads(path.read_text(encoding="utf8")) == json.loads(json.dumps(data))
    else:
        with path.open("x", encoding="utf8") as file:
            json.dump(data, file, separators=(",", ":"))
            file.write("\n")
    print(len(data), energy.cache_info())
    print(next(d for d in data if d["path"][0][1] == (7, 11, 31)))
