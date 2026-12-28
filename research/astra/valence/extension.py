"""One representative per residue. Reconstruct the base without a switch log."""
from itertools import combinations
from pathlib import Path
import csv
import networkx as nx
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse.csgraph import shortest_path
from verify_sharp import cubes


def join(base, blocks, q):
    N = len(base)
    group = {v: i for i, block in enumerate(blocks) for v in block}
    u, v = min(tuple(sorted((u, v))) for u, v in base.edges if group[u] != group[v])
    spins = {v: (-1)**i.bit_count() for block in blocks for i, v in enumerate(sorted(block))}
    if spins[u] == -1:
        u, v = v, u
    g = base.copy()
    if q % 2:
        g.add_edges_from((N+i, N+(i+j) % q) for i in range(q) for j in (1, 2))
        x, y = N, N+1
        spins.update({N+i: 1 for i in range(q)})
    else:
        h = q//2
        g.add_edges_from((N+i, N+h+(i+j) % h) for i in range(h) for j in range(4))
        x, y = N, N+h
        spins.update({N+i: 1 if i < h else -1 for i in range(q)})
    block = nx.Graph(g.subgraph(range(N, N+q)))
    g.remove_edges_from([(u, v), (x, y)])
    g.add_edges_from([(u, y), (x, v)])
    return g, block, spins


def restore(g, N):
    cut = list(nx.edge_boundary(g, range(N)))
    assert len(cut) == 2
    restored = g.copy()
    restored.remove_edges_from(cut)
    restored.add_edges_from(zip(*cut))
    return restored


def network_cost(g, u, v):
    # Independent min-cost flow on directed edges with unit hop costs.
    flow = nx.DiGraph()
    flow.add_edges_from(g.edges, weight=1)
    flow.add_edges_from(((y, x) for x, y in g.edges), weight=1)
    for i in flow:
        flow.nodes[i]["demand"] = (4*(int(i == v)-int(i == u))
                                   + int(i in g[v])-int(i in g[u]))
    return nx.network_simplex(flow)[0]


def units(g, validate=False):
    a = nx.to_numpy_array(g, nodelist=range(len(g)))
    paths = shortest_path(a, directed=False, unweighted=True)
    costs = {}
    for u, v in sorted(tuple(sorted(e)) for e in g.edges):
        m = paths[np.ix_([u]*4+list(g[u]), [v]*4+list(g[v]))]
        value = int(m[linear_sum_assignment(m)].sum())
        if validate:
            assert network_cost(g, int(u), int(v)) == value
        costs[u, v] = value
    return costs


def row(base, blocks, initial, q):
    N = len(base)
    g, block, spins = join(base, blocks, q)
    n = N+q
    assert len(g) == n and nx.is_connected(g) and not nx.number_of_selfloops(g)
    assert not g.is_multigraph() and set(dict(g.degree()).values()) == {4}
    assert nx.is_bipartite(g) == (q % 2 == 0)
    restored = restore(g, N)
    assert nx.utils.graphs_equal(restored, nx.compose(base, block))
    spin = 3*sum(spins[u]*spins[v] for u, v in g.edges)
    assert spin+6*n <= 12*q+6
    if q % 2 == 0:
        assert spin == -6*n
    cn = 0
    for u, v in combinations(range(n), 2):
        c = len(set(g[u]) & set(g[v]))
        assert u >= N or c <= 2
        cn += max(0, c-2)**2
    assert cn <= 6*q
    costs = units(g, q in (8, 9, 78, 79))
    assert len(set(costs) & set(initial)) == 2*N-1
    assert all(value == initial[e] for e, value in costs.items() if e in initial)
    assert all(value == 12 for (x, y), value in costs.items() if x < N <= y)
    four_curvature = sum((8-w)**2 for w in costs.values())
    assert four_curvature <= 4*(2*N+32*q+16)
    four_excess = 4*(spin+6*n)+four_curvature+2*cn
    assert four_excess <= 4*(2*n+45*q+22)
    return dict(n=n, q=q, spin=int(spin), congestion=cn/2,
                curvature=four_curvature/4, excess=four_excess/4,
                flow_edges=2*n if q in (8, 9, 78, 79) else 0)


def run():
    base, blocks = cubes(1)
    initial = units(base)
    return [row(base, blocks, initial, q) for q in range(8, 80)]


if __name__ == "__main__":
    rows = run()
    path = Path(__file__).with_name("residues.csv")
    if path.exists():
        with path.open(newline="", encoding="utf-8") as file:
            if list(csv.DictReader(file)) != [{k: str(v) for k, v in r.items()} for r in rows]:
                raise RuntimeError("Archived checks differ")
    else:
        with path.open("x", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    print("Residues", len(rows), "independent flows", sum(r["flow_edges"] for r in rows))
