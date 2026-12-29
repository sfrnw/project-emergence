"""Finite archive screen, frozen at 6f437f2. Only writes a new results file."""
from fractions import Fraction as Q
from itertools import combinations
import json
from math import lcm
from pathlib import Path
from time import perf_counter

import networkx as nx
import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODELS = {"point": (Q(19, 4), 0), "neighbor": (Q(21, 5), 2)}


def curvature(graph, distances):
    """Expand both rational transport measures to the same number of atoms."""
    scalar = [Q(0) for _ in graph]
    k2 = Q(0)
    for u, v in graph.edges:
        half = lcm(graph.degree[u], graph.degree[v])
        def atoms(x):
            return [x] * half + list(graph[x]) * (half // graph.degree[x])
        costs = distances[np.ix_(atoms(u), atoms(v))]
        rows, cols = linear_sum_assignment(costs)
        k = 1 - Q(int(costs[rows, cols].sum()), 2 * half)
        k2 += k*k
        scalar[u] += k
        scalar[v] += k
    return scalar, k2


def pair_optima(field, distances, bulk, g):
    """Positive g favors the largest sum within each distance class."""
    chosen = {"adjacent": [], "separated": []}
    energy = {}
    for u, v in combinations(range(len(field)), 2):
        distance = int(distances[u, v])
        group = "adjacent" if distance == 1 else "separated"
        value = bulk - g * (field[u] + field[v])
        if group not in energy or value < energy[group]:
            energy[group] = value
            chosen[group] = []
        if value == energy[group]:
            chosen[group].append([u, v, distance])
    delta = energy["separated"] - energy["adjacent"]
    return dict(adjacent=str(energy["adjacent"]), separated=str(energy["separated"]),
                margin=str(delta), winners=chosen)


def control():
    torus = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=True))
    dist = nx.floyd_warshall_numpy(torus).astype(int)
    scalar, k2 = curvature(torus, dist)
    assert not any(scalar) and k2 == 0
    assert pair_optima(scalar, dist, 0, 1)["margin"] == "0"
    cycle = nx.floyd_warshall_numpy(nx.cycle_graph(6)).astype(int)
    assert pair_optima([1, 0, 0, 1, 0, 0], cycle, 0, 1)["margin"] == "-1"


def analyze(z, key):
    a = z[key + "__A"].astype(int)
    s = z[key + "__S"].reshape(-1).astype(int)
    phi = z[key + "__phi"]
    n = len(s)
    assert a.shape == (n, n) and (a.T == a).all() and not a.diagonal().any()
    assert np.isin(a, [0, 1]).all() and np.isin(s, [-1, 1]).all()
    assert np.isin(phi, [0, 1]).all() and phi.sum() == 2
    graph = nx.from_numpy_array(a)
    assert nx.is_connected(graph)
    distances = nx.floyd_warshall_numpy(graph).astype(int)
    scalar, k2 = curvature(graph, distances)
    stored = z[key + "__R"]
    assert np.allclose(list(map(float, scalar)), stored, atol=1e-10, rtol=0)
    degree_penalty = sum((d - 4)**2 for _, d in graph.degree)
    congestion = sum(max(0, len(set(graph[i]) & set(graph[j])) - 2)**2
                     for i, j in nx.non_edges(graph))
    spin = Q(13, 2) * sum(int(s[i])*int(s[j]) for i, j in graph.edges)
    bulk = spin + 11 * degree_penalty + 5*k2 + 2*congestion
    u, v = map(int, np.flatnonzero(phi))
    result = dict(n=n, bulk=str(bulk), k2=str(k2), varying=len(set(scalar)) > 1,
                  restricted=degree_penalty == 0 and nx.is_bipartite(graph)
                  and all(s[i] != s[j] for i, j in graph.edges),
                  original=[u, v, int(distances[u, v])])
    for name, (g, beta) in MODELS.items():
        field = [scalar[i] + beta * sum(scalar[j] for j in graph[i])/graph.degree[i]
                 for i in graph]
        best = pair_optima(field, distances, bulk, g)
        best["original_energy"] = str(bulk - g*(field[u] + field[v]))
        best["original_field_sum"] = str(field[u] + field[v])
        result[name] = best
    return result


def pooled(rows, model):
    if not rows:
        return None
    data = {}
    for group in ("adjacent", "separated"):
        minimum = min(Q(r[model][group]) for r in rows.values())
        data[group] = dict(energy=str(minimum),
                           keys=[k for k,r in rows.items() if Q(r[model][group]) == minimum])
    data["margin"] = str(Q(data["separated"]["energy"]) - Q(data["adjacent"]["energy"]))
    return data


def main():
    start = perf_counter()
    control()
    rows = {}
    for archive in "bc":
        with np.load(ROOT / f"results/EXP-062{archive}/final_graphs.npz") as z:
            for n, count in [(36, 10), (48, 8)]:
                for seed in range(count):
                    rows[f"{archive}/{n}/{seed}"] = analyze(z, f"coupled_2p_N{n}_s{seed}")
    summary = {}
    for model in MODELS:
        diff = Q(rows["c/36/3"][model]["original_energy"]) - Q(rows["b/36/0"][model]["original_energy"])
        margins = [Q(r[model]["margin"]) for r in rows.values() if r["varying"]]
        summary[model] = dict(example_margin=str(diff), wins=sum(x>0 for x in margins),
                              ties=margins.count(0), losses=sum(x<0 for x in margins))
        for n in (36, 48):
            full = {k:r for k,r in rows.items() if r["n"] == n}
            restricted = {k:r for k,r in full.items() if r["restricted"]}
            summary[model][str(n)] = dict(restricted_n=len(restricted), all=pooled(full, model),
                                          restricted=pooled(restricted, model))
    with (HERE / "results.json").open("x", encoding="utf-8") as file:
        json.dump({"summary": summary, "graphs": rows}, file, indent=2)
        file.write("\n")
    print(json.dumps(summary))
    print(f"{perf_counter() - start:.2f} seconds")


if __name__ == "__main__":
    main()
