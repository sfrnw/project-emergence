"""Full degree-moment filtering, expansion by group generators and independent dual prices."""
from collections import Counter
import json
from pathlib import Path
import runpy

import networkx as nx
import numpy as np

HERE = Path(__file__).parent
DUAL = runpy.run_path(str(HERE.parent/"lift/compare.py"))["cost"]


def read(side):
    return json.loads((HERE/f"side{side}.json").read_text())


def expand(side, rows):
    labelled = {}
    for a,b,p,m,k,c in rows:
        key = (a,b,p)
        orbit = set()
        for _ in range(4):
            orbit.add(key)
            orbit.add(tuple((v%side)*side+v//side for v in key))
            key = tuple(((v%side)*side+(-int(v//side))%side) for v in key)
        assert len(orbit) == m and orbit.isdisjoint(labelled)
        labelled.update(dict.fromkeys(orbit, (k,c)))
    return labelled


def check(side):
    top = side**2-1
    grid = nx.grid_2d_graph(side, side, periodic=True)
    core = nx.relabel_nodes(grid, {(x,y): top-x*side-y for x,y in grid})
    core.remove_node(top)
    plus = [i for i in core if sum(divmod(i,side))%2]
    neg = list(set(core)-set(plus))
    expected = set()
    for a,b in list(core.edges):
        if a in neg:
            a,b = b,a
        deg = np.array([core.degree[i]-4 for i in range(top)])
        deg[a] -= 1
        deg[b] -= 1
        # Try all choices at 0. No forced endpoint or first-shell assumption.
        norm = (deg @ deg)+2+2*(deg[plus,None]+deg[neg])
        for i,j in zip(*np.nonzero(norm == 4)):
            expected.add((top-a,top-b,top-plus[i],top-neg[j]))
    data = read(side)
    labelled = expand(side, data)
    assert {(a,b,p,b) for a,b,p in labelled} == expected
    for a,b,p,_,k,c in data:
        g = core.copy()
        g.remove_edge(top-a,top-b)
        g.add_edges_from([(top,top-p),(top,top-b)])
        for positive in (set(plus),set(plus)|{top}):
            assert DUAL(g, positive) == [72,k,c]
    if side == 8:
        old = json.loads((HERE.parent/"paired/delete.json").read_text())
        assert all(q == b and s == t == 0 for p,q,a,b,s,t,m,k,c in old)
        assert expand(8, [[a,b,p,m,k,c] for p,q,a,b,s,t,m,k,c in old]) == labelled
    near = {}
    far = Counter()
    for (a,b,p), (k,c) in labelled.items():
        def offset(i):
            return tuple(x if x <= side//2 else x-side for x in divmod(i,side))
        if sum(map(abs,offset(b))) <= 4:
            near[offset(a), offset(b), offset(p)] = k,c
        else:
            far[a==p,103680+k+2880*c] += 1
    print(side, len(expected), len(near), far, flush=True)
    return near


if __name__ == "__main__":
    near = {side: check(side) for side in (6,8,10,12,14,16)}
    assert near[14] == near[16]
