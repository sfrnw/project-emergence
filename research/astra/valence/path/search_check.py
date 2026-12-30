"""Independent minimax traversal of an incident-edge family. No prescribed order."""
from heapq import heappop, heappush
from itertools import combinations
import networkx as nx


def search(n):
    # Marked site 0. Other positives 1..n; negatives n+1..2n-1.
    core = nx.Graph()
    core.add_nodes_from(range(1, 2*n))
    for p in range(n):
        for j in range(1, n):
            if (j-p) % n < 4:
                core.add_edge(p+1, n+j)
    assert nx.is_connected(core)
    old = [p+1 for p in range(n) if (-p) % n < 4]
    new = [n+1, n+2, n+3]
    options = old+new
    assert len(options) == len(set(options)) == 7
    # Toggling edge (0,u) needs another neighbor w of 0 with a surviving
    # path from w to u of length one or two in the fixed core.
    support = {u: {w for w in options if w != u and nx.shortest_path_length(core, w, u) <= 2}
               for u in options}
    energies = {}
    for r in range(1, 8):
        for near in combinations(options, r):
            neighbors = frozenset(near)
            G = core.copy()
            G.add_edges_from((0, w) for w in neighbors)
            for spin in (-1, 1):
                signs = [spin]+[1]*n+[-1]*(n-1)
                wedges = sum(len(list(combinations(G[i], 2))) for i in G)
                energy = 16*n+wedges+7*sum(signs[i]*signs[j] for i, j in G.edges)
                energies[spin, neighbors] = energy

    # Both directions of a reversal are allowed on any nonempty neighbor set.
    # No energy ceiling is supplied to the label-setting algorithm.
    start, target = (1, frozenset(new)), (-1, frozenset(old))
    best = {start: energies[start]}
    queue = [(best[start], 0, start)]
    parent = {}
    seq = 0
    while queue:
        level, _, x = heappop(queue)
        if level != best[x]:
            continue
        if x == target:
            route = [x]
            while route[-1] != start:
                route.append(parent[route[-1]])
            return dict(N=2*n, peak=level, states=len(energies),
                        route=[[s, sorted(neighbors), energies[s, neighbors]]
                               for s, neighbors in reversed(route)])
        s, neighbors = x
        candidates = [(-s, neighbors)]
        for u in options:
            if support[u] & neighbors:
                candidates.append((s, neighbors ^ {u}))
        for y in candidates:
            cost = max(level, energies[y])
            if y not in best or cost < best[y]:
                seq += 1
                best[y], parent[y] = cost, x
                heappush(queue, (cost, seq, y))
    raise AssertionError("Target unreachable")
