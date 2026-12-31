"""Reverse labels, anchored dual potentials and shortest paths on retained edges."""
from itertools import combinations
import json
from pathlib import Path
import runpy

import networkx as nx
import numpy as np

HERE = Path(__file__).parent
DUAL = runpy.run_path(str(HERE.parent/"paired/check.py"))["dual"]
# Clockwise order in the side-eight route labels.
NAMES = (2, 9, 16, 15, 6, 63, 48, 57)
HUB = frozenset((2, 9, 15))


def key(near):
    return str(sum(1 << NAMES.index(i) for i in near))


def cost(g, positive):
    assert nx.is_connected(g)
    n = len(g)
    w = 32*n + 2*sum(z*(z-1) for _,z in g.degree)
    w += 28*sum(1 if (i in positive) == (j in positive) else -1 for i,j in g.edges)
    a = nx.to_numpy_array(g, nodelist=range(n), dtype=np.int16)
    common = a @ a
    c = int(np.triu(np.maximum(common-2, 0)**2, 1).sum())
    dist = np.where(a, 1, np.where(common, 2, 3)).astype(np.uint8)
    np.fill_diagonal(dist, 0)
    k = 0
    for i, j in g.edges:
        src = list(g[i])
        tri = tuple((u, v) for u, v in combinations(range(len(src)), 2) if a[src[u], src[v]])
        table = dist[np.ix_([i]+src, [j, *g[j]])]
        k += DUAL(len(src), len(g[j]), tri, table.tobytes())
    return [w, k, c]


def check(side):
    saved = json.loads((HERE/f"side{side}.json").read_text())
    core = nx.grid_2d_graph(side, side, periodic=True)
    top = side**2-1
    core = nx.relabel_nodes(core, {v: top-v[0]*side-v[1] for v in core})
    def index(i):
        x, y = divmod(i, 8)
        return top-((x-8 if x > 4 else x)%side)*side-(y-8 if y > 4 else y)%side
    assert {index(i) for i in NAMES} == {v for v, d in nx.single_source_shortest_path_length(
        core, top, cutoff=2).items() if d == 2}
    odd = {v for v in core if sum(divmod(v, side))%2}
    core.remove_node(top)
    def make(near, cut):
        g = core.copy()
        if cut:
            g.remove_edge(index(1), index(9))
        g.add_edges_from((top,index(i)) for i in near)
        return g
    net = nx.Graph()
    costs = {}
    links = set()
    for count in (2, 3, 4):
        for near in combinations(NAMES, count):
            g = make(near, False)
            w, k, c = costs[key(near)] = cost(g, odd | {top})
            assert 1440*(w+2*c)+k <= 107480
            net.add_node(key(near))
            if count > 2:
                for i in near:
                    g.remove_edge(top, index(i))
                    if nx.shortest_path_length(g, top, index(i)) in (2, 3):
                        pair = (key(near), key(set(near)-{i}))
                        net.add_edge(*pair)
                        links.add(tuple(sorted(map(int, pair))))
                    g.add_edge(top, index(i))
    assert costs == saved["costs"]
    assert sorted(links) == list(map(tuple, sorted(saved["edges"])))
    assert set(saved["routes"]) == {key(t) for t in combinations(NAMES, 3)}
    for start, route in saved["routes"].items():
        assert str(route[0]) == start and str(route[-1]) == key(HUB)
        assert nx.is_simple_path(net, list(map(str, route)))
        assert len(route)-1 == nx.shortest_path_length(net, start, key(HUB))
    prev = make(HUB, False)
    last = True
    path = json.loads((HERE.parent/"paired/route.json").read_text())
    assert len(path) == len(saved["tail"]) == 11
    for step, (near, cut, plus, _) in enumerate(path):
        g = make(near, cut)
        common = nx.intersection(prev, g)
        diff = nx.symmetric_difference(prev, g)
        if not step or last != plus:
            assert not diff.size()
        else:
            (e,) = list(diff.edges)
            assert nx.shortest_path_length(common, *e) in (2,3)
        assert cost(g, odd | {top} if plus else odd) == saved["tail"][step]
        last, prev = plus, g
    assert not last and saved["tail"][-1] == [0,0,0]
    assert max(1440*(w+2*c)+k for w,k,c in saved["tail"]) == 107480
    print(side, len(costs), len(links), len(saved["routes"]), len(path), flush=True)


if __name__ == "__main__":
    for side in (6, 8, 10, 12):
        check(side)
