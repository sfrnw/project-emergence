"""Independent full-pair census and exact dual prices in reverse numbering."""
from functools import cache
from itertools import product
import json
from pathlib import Path

import networkx as nx
import numpy as np

HERE = Path(__file__).parent
G = nx.grid_2d_graph(8, 8, periodic=True)
G = nx.relabel_nodes(G, {v: 63-8*v[0]-v[1] for v in G})
V = 63
G.remove_node(V)
ODD = {i for i in G if ((i//8) ^ i) & 1}
EVEN = set(G)-ODD


def enumerate_all():
    # W = 72 requires squared deviation four on the core after attaching v.
    # Enumerate edits in the opposite order and filter all by that single equation.
    cuts = [(V, V)]+[(i, j) for i in ODD for j in G[i]]
    adds = [(V, V)]+[(i, j) for i in ODD for j in EVEN if not G.has_edge(i, j)]
    assert len(cuts) == 125 and len(adds) == 869
    changes = np.zeros((len(cuts), len(adds), 64), np.int16)
    for i, j in G.degree:
        changes[:, :, i] = j-4
    for k, (i, j) in enumerate(cuts[1:], 1):
        changes[k, :, i] -= 1
        changes[k, :, j] -= 1
    for k, (i, j) in enumerate(adds[1:], 1):
        changes[:, k, i] += 1
        changes[:, k, j] += 1
    norm = np.sum(changes**2, axis=2, dtype=np.int16)
    for p, q in product(ODD, EVEN):
        ok = norm+2*(changes[:, :, p]+changes[:, :, q])+2 == 4
        for i, j in zip(*np.nonzero(ok)):
            yield tuple(63-x for x in (p, q, *cuts[i], *adds[j]))


def orbit(key):
    xy = [divmod(i, 8) for i in key]
    copies = set()
    for _ in range(4):
        for sign in (-1, 1):
            copies.add(tuple(8*x+(sign*y)%8 for x, y in xy))
        xy = [(y, (-x)%8) for x, y in xy]
    return copies


@cache
def dual(d, e, triangle, raw):
    # Set source-center potential to zero. Check all integral neighbors in [-1,1].
    # Extend minimally to each target by maximum of the lower cones.
    dist = np.frombuffer(raw, np.uint8).reshape(d+1, e+1).astype(int)
    vals = np.array(list(product((-1, 0, 1), repeat=d)), dtype=int)
    for i, j in triangle:
        vals = vals[abs(vals[:, i]-vals[:, j]) <= 1]
    src = np.column_stack((np.zeros(len(vals), dtype=int), vals))
    target = np.max(src[:, :, None]-dist, axis=1)
    diff = vals.sum(axis=1)*(60//d)-60*target[:, 0]-target[:, 1:].sum(axis=1)*(60//e)
    return (120-int(diff.max()))**2


def price(g):
    assert nx.is_connected(g)
    a = nx.to_numpy_array(g, nodelist=range(64), dtype=np.int16)
    common = a @ a
    c = int(np.triu(np.maximum(common-2, 0)**2, 1).sum())
    dist = np.where(a, 1, np.where(common, 2, 3)).astype(np.uint8)
    np.fill_diagonal(dist, 0)
    k = 0
    for u, v in g.edges:
        left = [u, *g[u]]
        right = [v, *g[v]]
        tri = tuple((i, j) for i, x in enumerate(left[1:]) for j, y in enumerate(left[1:i+1]) if a[x, y])
        k += dual(len(left)-1, len(right)-1, tri, dist[np.ix_(left, right)].tobytes())
    w = []
    for pos in (ODD | {V}, ODD):
        # Original degree and spin energy, shifted by 32 per site.
        spin = sum(1 if (i in pos) == (j in pos) else -1 for i, j in g.edges)
        w.append(28*spin+2*sum(z*(z-1) for _, z in g.degree)+32*len(g))
    return w, k, c


def graph(near, cut, add=()):
    g = G.copy()
    if cut:
        g.remove_edge(*(63-i for i in cut))
    if add:
        g.add_edge(*(63-i for i in add))
    g.add_edges_from((V, 63-i) for i in near)
    return g


def check_path():
    path = json.loads((HERE/"route.json").read_text())
    first, last = path[0], path[-1]
    assert first[1:3] == [False, True] and len(set(first[0])) == 3
    assert set(first[0]) <= {2, 6, 9, 15, 16, 48, 57, 63}
    assert last == [[1, 7, 8, 56], False, False, 0]
    prev = None
    supports = []
    for near, cut, sign, total in path:
        g = graph(near, (1, 9) if cut else ())
        w, k, c = price(g)
        assert 1440*(w[0 if sign else 1]+2*c)+k == total
        edges = {tuple(sorted(e)) for e in g.edges}
        if prev is not None:
            delta = edges ^ prev
            if sign != old:
                assert not delta
                supports.append("flip")
            else:
                assert len(delta) == 1
                u, v = next(iter(delta))
                common = nx.Graph(edges & prev)
                line = nx.shortest_path(common, u, v)
                assert len(line) in (3, 4)
                supports.append([63-i for i in line])
        prev, old = edges, sign
    assert max(r[3] for r in path) == 107480
    print("Both directions", supports, flush=True)


def check():
    check_path()
    pending = set(enumerate_all())
    print("Labelled", len(pending), flush=True)
    for name in ("original", "delete", "insert", "both"):
        rows = json.loads((HERE/(name+".json")).read_text())
        for p, q, i, j, s, t, n, k, c in rows:
            assert (bool(i), bool(s)) == (name in ("delete", "both"), name in ("insert", "both"))
            copies = orbit((p, q, i, j, s, t))
            assert len(copies) == n and copies <= pending
            pending.difference_update(copies)
            g = graph([p, q], (i, j) if i else (), (s, t) if s else ())
            assert price(g) == ([72, 72], k, c)
        print(name, len(rows), "prices checked", flush=True)
    assert not pending
    broken = graph([1, 16], (3, 4))
    assert price(broken)[0] != [72, 72]


if __name__ == "__main__":
    check()
