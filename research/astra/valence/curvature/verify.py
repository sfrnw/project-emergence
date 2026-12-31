"""Two exhaustive generators and two optimal-transport solvers. No sampling."""
from fractions import Fraction as Q
from itertools import combinations, product
import json
from math import lcm
from pathlib import Path

import networkx as nx
import numpy as np
from scipy.optimize import linear_sum_assignment


def rows(n):
    # v=0, p=1, q=n+1. List all allowed positive neighborhoods.
    neg = range(n+1, 2*n)
    choices = [[s for k in (3, 4) for s in combinations(neg, k-(i == 1))]
               for i in range(1, n+1)]
    for block in product(*choices):
        if all(4 <= sum(j in s for s in block) + (j == n+1) <= 5 for j in neg):
            adj = tuple((i, j) for i, s in enumerate(block, 1) for j in s)
            g = nx.Graph([(0, 1), (0, n+1), *adj])
            if nx.is_connected(g):
                yield adj


def columns(n):
    # Start with the complete core and independently enumerate missing links.
    cuts = [[set(s) for k in (n-5+(j == 0), n-4+(j == 0)) if k >= 0
             for s in combinations(range(n), k)] for j in range(n-1)]
    for block in product(*cuts):
        edges = tuple((i+1, j+n+1) for i in range(n)
                      for j, omitted in enumerate(block) if i not in omitted)
        g = nx.Graph()
        g.add_nodes_from(range(2*n))
        g.add_edges_from(((0, 1), (0, n+1)))
        g.add_edges_from(edges)
        if nx.is_connected(g) and sum((d-4)**2 for _, d in g.degree) == 8:
            yield edges


def flow(g, u, v, distances):
    # Use net surplus after cancellation. Ship on the complete transport graph.
    scale = 2*lcm(g.degree[u], g.degree[v])
    net = {i: 0 for i in set(g[u]) | set(g[v]) | {u, v}}
    for root, sign in ((u, -1), (v, 1)):
        net[root] += sign * (scale//2)
        for i in g[root]:
            net[i] += sign * (scale//(2*g.degree[root]))
    f = nx.DiGraph()
    for i, b in net.items():
        f.add_node(i, demand=b)
    for i, a in net.items():
        for j, b in net.items():
            if a < 0 < b:
                f.add_edge(i, j, weight=distances[i][j], capacity=scale)
    return 1 - Q(nx.min_cost_flow_cost(f), scale)


def assignment(g, u, v, matrix):
    # Full measures without cancellation, product denominator and dense distances.
    def clones(x, y):
        return [x]*(len(g[x])*len(g[y])) + list(g[x])*len(g[y])
    left, right = clones(u, v), clones(v, u)
    costs = matrix[np.ix_(left, right)]
    r, c = linear_sum_assignment(costs)
    return Q(len(left)-int(costs[r, c].sum()), len(left))


def inspect(g, plus):
    assert set(g) == set(range(len(g))) and len(plus)*2 == len(g)+2 and 0 in plus
    def wedge(s):
        return 2*sum((d-4)**2 for _, d in g.degree) + 56*sum(
            (i in s) == (j in s) for i, j in g.edges)
    assert wedge(plus) == wedge(plus-{0}) == 72
    order = list(range(len(g)))
    a = nx.to_numpy_array(g, nodelist=order, dtype=np.int64)
    c = sum(max(0, len(set(g[i]) & set(g[j]))-2)**2 for i, j in combinations(order, 2))
    assert c == int(np.triu(np.maximum(a @ a - 2, 0)**2, 1).sum())
    dist = dict(nx.all_pairs_shortest_path_length(g))
    matrix = nx.floyd_warshall_numpy(g, nodelist=order).astype(np.int64)
    curves = {}
    for u, v in g.edges:
        k = flow(g, u, v, dist)
        assert k == assignment(g, u, v, matrix), (u, v, k)
        curves[min(u, v), max(u, v)] = k
    K = sum(x*x for x in curves.values())
    H = 72+10*K+2*c
    assert H >= 72+Q(1, 40)
    return H, K, c, [curves[0, i] for i in sorted(g[0])], curves


def census(n):
    first, second = list(rows(n)), list(columns(n))
    assert len(set(first)) == len(first) == len(second) and set(first) == set(second)
    best, flat, edges, free = None, 0, 0, 0
    for block in first:
        h, _, c, pair, curves = inspect(nx.Graph([(0, 1), (0, n+1), *block]), set(range(n+1)))
        best = h if best is None else min(best, h)
        flat += not any(pair)
        free += c == 0
        edges += len(curves)
    return dict(graphs=len(first), edges=edges, flat_pairs=flat, zero_C=free, min_H=str(best))


def witness():
    grid = nx.grid_2d_graph(8, 8, periodic=True)
    g = nx.relabel_nodes(grid, {(i, j): 8*i+j for i, j in grid})
    g.remove_edges_from([(0, 7), (0, 8), (0, 56), (18, 26)])
    g.add_edge(0, 18)
    plus = {0} | {i for i in g if sum(divmod(i, 8)) % 2}
    h, k, c, pair, curves = inspect(g, plus)
    assert not any(pair)
    return dict(H=str(h), K=str(k), C=c, incident=list(map(str, pair)), edges=len(curves),
                nonzero={f"{i}-{j}": str(x) for (i, j), x in sorted(curves.items()) if x})


if __name__ == "__main__":
    result = {"N8": census(4), "N10": census(5), "N64": witness()}
    print(json.dumps(result, indent=2))
    target = Path(__file__).with_name("checked.json")
    if target.exists():
        assert json.loads(target.read_text()) == result
    else:
        with target.open("x") as f:
            json.dump(result, f, indent=2)
            f.write("\n")
