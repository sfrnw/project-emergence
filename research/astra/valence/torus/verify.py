"""Independent geometric and path checks on the frozen finite domain."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
import json
import networkx as nx
import numpy as np
import torus_check as primary

V = 35  # reversed row-major labels throughout this implementation


def rebuilt():
    graph = nx.grid_2d_graph(6, 6, periodic=True)
    dist = nx.single_source_shortest_path_length(graph, (0, 0), cutoff=2)
    bits = sorted(6*x+y for (x, y), d in dist.items() if d)
    assert bits == primary.NEAR
    assert {6*x+y for (x, y), d in dist.items() if d == 2} == set(primary.SECOND)
    core = nx.Graph()
    core.add_nodes_from(range(V))
    for (x, y), (i, j) in graph.edges:
        if (x or y) and (i or j):
            core.add_edge(V-6*x-y, V-6*i-j)
    assert nx.is_connected(core)
    return core, bits


def rotations(bits):
    maps = []
    for swap in (False, True):
        for a in (-1, 1):
            for b in (-1, 1):
                move = []
                for i in bits:
                    x, y = divmod(i, 6)
                    if swap:
                        x, y = y, x
                    move.append(bits.index(6*((a*x) % 6)+(b*y) % 6))
                maps.append(move)
    assert len(set(map(tuple, maps))) == 8
    return maps


@lru_cache(maxsize=60000)
def flow_cost(supply, demand, costs):
    # Cancel shared mass, ship remaining surplus to deficits. Integer flows.
    G = nx.DiGraph()
    for i, a in enumerate(supply):
        G.add_node(i, demand=-a)
    for j, b in enumerate(demand):
        G.add_node(-j-1, demand=b)
        for i in range(len(supply)):
            G.add_edge(i, -j-1, weight=costs[i][j], capacity=min(supply[i], b))
    value, flow = nx.network_simplex(G)
    assert [sum(flow[i].values()) for i in range(len(supply))] == list(supply)
    assert all(sum(flow[i][-j-1] for i in range(len(supply))) == b
               for j, b in enumerate(demand))
    assert nx.cost_of_flow(G, flow) == value
    return value


def ricci(G, dist, i, j):
    a, b = G.degree[i], G.degree[j]
    net = Counter({i: a*b, j: -a*b})
    for x in G[i]:
        net[x] += b
    for y in G[j]:
        net[y] -= a
    pos = sorted(v for v in net if net[v] > 0)
    neg = sorted(v for v in net if net[v] < 0)
    cost = flow_cost(tuple(net[v] for v in pos), tuple(-net[v] for v in neg),
                     tuple(tuple(dist[u][v] for v in neg) for u in pos))
    return 1-Q(cost, 2*a*b)


def independent_energy(G):
    dist = dict(nx.all_pairs_shortest_path_length(G))
    assert len(dist[V]) == 36
    ks = {tuple(sorted((V-u, V-v))): ricci(G, dist, u, v) for u, v in G.edges}
    common = Counter(tuple(sorted(pair)) for v in G for pair in combinations(G[v], 2))
    sc = sum(max(0, c-2)**2 for c in common.values())
    signs = {V-6*i-j: (-1)**(1+i+j) for i in range(6) for j in range(6)}
    degree = 2*sum((d-4)**2 for _, d in G.degree)
    w = {}
    for spin in (-1, 1):
        signs[V] = spin
        w[spin] = degree+56*sum(signs[i] == signs[j] for i, j in G.edges)
    return w, sum(k*k for k in ks.values()), sc, ks


def check_energy(core, bits, values, parts):
    maps = rotations(bits)
    visited = set()
    sizes = Counter()
    costs = {"W": {}, "H": {}}
    edge_count = 0
    for m in range(1, 4096):
        if m in visited:
            continue
        idx = [j for j in range(12) if (m >> j) & 1]
        images = {sum(1 << p[j] for j in idx) for p in maps}
        assert not visited.intersection(images)
        sizes[len(images)] += 1
        visited |= images
        G = core.copy()
        G.add_edges_from((V, V-bits[j]) for j in idx)
        w, k, sc, edge = independent_energy(G)
        for t in images:
            assert parts[t] == (k, sc)
            for s in (-1, 1):
                costs["W"][t, s] = w[s]
                costs["H"][t, s] = w[s]+10*k+2*sc
        assert edge == primary.evaluate(primary.adjacency(m), primary.BASE, 0)[3]
        edge_count += len(edge)
        # Rebuild the primary transport arrays with reversed vertex ordering.
        A = nx.to_numpy_array(G, nodelist=list(range(36)), dtype=np.int32)
        assert np.array_equal(A, primary.adjacency(m)[::-1, ::-1])
        assert primary.evaluate(A, primary.BASE[::-1], V)[:3] == (w, k, sc)
    assert visited == set(range(1, 4096))
    assert costs == values
    return costs, dict(orbits=sum(sizes.values()), edge_checks=edge_count,
                       orbit_sizes={str(i): sizes[i] for i in sorted(sizes)})


def independent_links(core, bits, links):
    # A toggle has a retained witness iff a different current neighbor
    # reaches its endpoint within two edges without using the marked site.
    reachable = [sum(1 << k for k, u in enumerate(bits) if u != v and
                     nx.shortest_path_length(core, V-u, V-v) <= 2) for v in bits]
    out = {}
    for m in range(1, 4096):
        for s in (-1, 1):
            x = m, s
            out[x] = {(m, -s)}
            out[x].update((m ^ (1 << j), s) for j, allowed in enumerate(reachable)
                          if allowed & m)
            assert out[x] == set(links[x]) and len(out[x]) == len(links[x])
    return out


def flood(links, cost, bound, strict):
    allowed = {x for x in cost if cost[x] < bound or (not strict and cost[x] == bound)}
    goal = primary.TARGET
    assert goal in allowed
    seen, todo = {goal}, [goal]
    while todo:
        x = todo.pop()
        for y in (links[x] & allowed)-seen:
            seen.add(y)
            todo.append(y)
    return seen


def validate(record, links, costs):
    assert record["primary"] == [7, 11, 31]
    assert primary.TARGET == (primary.mask_of([1, 5, 6, 30]), -1)
    assert len(record["starts"]) == 56
    assert {tuple(row["neighbors"]) for row in record["starts"]} == set(
        combinations([2, 4, 7, 11, 12, 24, 31, 35], 3))
    summary = {}
    for key, cost in costs.items():
        cuts = {}
        for row in record["starts"]:
            x = primary.mask_of(row["neighbors"]), 1
            L = Q(row[key]["peak"])
            assert Q(row[key]["start"]) == cost[x] and Q(row[key]["rise"]) == L-cost[x]
            if L not in cuts:
                cuts[L] = (flood(links, cost, L, True), flood(links, cost, L, False))
            before, after = cuts[L]
            assert x not in before and x in after
        route = record["routes"][key]
        vertices = [(primary.mask_of(r["neighbors"]), r["sign"]) for r in route]
        assert vertices[0] == primary.PRIMARY and vertices[-1] == primary.TARGET
        assert all(y in links[x] for x, y in zip(vertices, vertices[1:]))
        assert all(cost[x] == Q(r[key]) for x, r in zip(vertices, route))
        claimed = next(r[key] for r in record["starts"] if r["neighbors"] == record["primary"])
        assert max(cost[x] for x in vertices) == Q(claimed["peak"])
        summary[key] = {str(L): [len(a), len(b)] for L, (a, b) in cuts.items()}
    return summary


def run():
    data = json.loads((primary.HERE/"checks.json").read_text(encoding="utf8"))
    core, bits = rebuilt()
    values, links, parts = primary.state_data()
    assert primary.report(values, links, parts) == data
    costs, result = check_energy(core, bits, values, parts)
    alt = independent_links(core, bits, links)
    result["target_components_below_at"] = validate(data, alt, costs)
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = run()
    path = primary.HERE/"verification.json"
    if path.exists():
        assert json.loads(path.read_text(encoding="utf8")) == result
    else:
        with path.open("x", encoding="utf8") as file:
            json.dump(result, file, indent=2)
            file.write("\n")
    print(result, flow_cost.cache_info())
