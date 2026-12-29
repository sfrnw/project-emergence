"""Independent direct-pair calculation. Run with Python, NumPy, SciPy and NetworkX.

Calculate from EXP-062b/c NPZ and CSV archives, then compare against results.json.
For each LP, integral primal and dual certificates are verified in integer units.
"""
import csv
import json
import math
import os
import warnings
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[name] = "1"

import networkx as nx
import numpy as np
from scipy.optimize import OptimizeWarning, linprog

ROOT = Path(__file__).resolve().parents[3]
MODELS = {"point": (Q(19, 4), 0), "neighbor": (Q(21, 5), 2)}


def curvature(g, distances, u, v):
    """Solve the original rectangular transport LP, with no row replication."""
    m = math.lcm(g.degree[u], g.degree[v])
    a = [u, *g[u]]
    b = [v, *g[v]]
    cost = np.array([[distances[x][y] for y in b] for x in a], dtype=np.int64)
    supply = [m] + [m // g.degree[u]] * g.degree[u]
    demand = [m] + [m // g.degree[v]] * g.degree[v]
    rhs = np.array(supply + demand)
    rows = np.repeat(np.eye(len(a)), len(b), axis=1)
    cols = np.tile(np.eye(len(b)), (1, len(a)))
    eq = np.vstack((rows, cols))
    with warnings.catch_warnings():
        # SciPy forwards the HiGHS-specific thread limit to the solver.
        warnings.filterwarnings("ignore", "Unrecognized options detected: .*threads", OptimizeWarning)
        sol = linprog(cost.ravel(), A_eq=eq, b_eq=rhs, method="highs-ds", options={"threads": 1})
    if not sol.success:
        raise RuntimeError(sol.message)
    flow = np.rint(sol.x).astype(np.int64).reshape(cost.shape)
    dual = np.rint(sol.eqlin.marginals).astype(np.int64)
    assert (flow >= 0).all() and (flow.sum(1) == supply).all()
    assert (flow.sum(0) == demand).all()
    assert (dual[:len(a), None] + dual[None, len(a):] <= cost).all()
    opt = int((cost * flow).sum())
    assert opt == int(rhs @ dual)
    return 1 - Q(opt, 2 * m)


def geometry(g):
    d = dict(nx.all_pairs_shortest_path_length(g))
    scalar = dict.fromkeys(g, Q(0))
    squares = Q(0)
    for u, v in g.edges:
        k = curvature(g, d, u, v)
        squares += k * k
        scalar[u] += k
        scalar[v] += k
    return d, scalar, squares


def enumerate_pairs(g, d, scalar, base, model):
    coupling, weight = MODELS[model]
    def field(u):
        return scalar[u] + weight * sum(scalar[x] for x in g[u]) / g.degree[u]

    return {(i, j): (base - coupling * (field(i) + field(j)), d[i][j])
            for i, j in combinations(sorted(g), 2)}


def optima(pairs):
    result = []
    for adjacent in (True, False):
        subset = [(e, d, p) for p, (e, d) in pairs.items() if (d == 1) == adjacent]
        assert subset
        best = min(e for e, _, _ in subset)
        result.append((best, sorted((p, d) for e, d, p in subset if e == best)))
    return result


def controls():
    g = nx.convert_node_labels_to_integers(nx.grid_2d_graph(6, 6, periodic=True))
    d, scalar, squares = geometry(g)
    assert squares == 0
    for model in MODELS:
        assert {e for e, _ in enumerate_pairs(g, d, scalar, 0, model).values()} == {0}
    cycle = nx.cycle_graph(6)
    d = dict(nx.all_pairs_shortest_path_length(cycle))
    raw = {v: Q(v in (0, 3)) for v in cycle}
    point = enumerate_pairs(cycle, d, raw, 0, "point")
    assert [p for p in point if point[p][0] == -Q(19, 2)] == [(0, 3)]
    near = enumerate_pairs(cycle, d, raw, 0, "neighbor")
    assert len(near) == 15 and {e for e, _ in near.values()} == {-Q(42, 5)}


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so all certificate checks are enabled")
    controls()
    pools = {}
    rows = {}
    examples = {}
    counts = {m: Counter() for m in MODELS}
    max_error = 0.0
    total = 0
    for archive in "bc":
        source = ROOT / "results" / f"EXP-062{archive}"
        with (source / "runs.csv").open(encoding="utf-8") as f:
            runs = [r for r in csv.DictReader(f) if r["arm"] == "coupled_2p"]
        keys = {(int(r["n"]), int(r["seed_idx"])) for r in runs}
        assert len(runs) == 18 and keys == {(n, i) for n, k in ((36, 10), (48, 8))
                                            for i in range(k)}
        with np.load(source / "final_graphs.npz") as arrays:
            for r in runs:
                n, i = int(r["n"]), int(r["seed_idx"])
                code = f"{archive}/{n}/{i}"
                prefix = f"coupled_2p_N{n}_s{i}__"
                a, s, phi, stored = (arrays[prefix + k] for k in ("A", "S", "phi", "R"))
                assert a.shape == (n, n) and (a == a.T).all() and not a.diagonal().any()
                assert np.isin(a, [0, 1]).all() and np.isin(s, [-1, 1]).all()
                assert s.shape == (1, n) and phi.shape == stored.shape == (n,)
                assert np.isin(phi, [0, 1]).all() and phi.sum() == 2
                occupied = tuple(map(int, np.flatnonzero(phi)))
                g = nx.from_numpy_array(a)
                assert nx.is_connected(g)
                d, scalar, squares = geometry(g)
                error = max(abs(float(value) - stored[u]) for u, value in scalar.items())
                assert np.isfinite(stored).all() and error <= 1e-10
                max_error = max(max_error, error)
                equal = sum(int(s[0, u] == s[0, v]) for u, v in g.edges)
                sector = equal == 0 and nx.is_bipartite(g) and all(g.degree[u] == 4 for u in g)
                spin = Q(13, 2) * (2 * equal - g.number_of_edges())
                defect = sum((g.degree[u] - 4)**2 for u in g)
                congestion = 2 * sum(max(0, len(set(g[u]) & set(g[v])) - 2)**2
                                     for u, v in nx.non_edges(g))
                base = spin + 11 * defect + 5 * squares + congestion
                # The b archive was generated under different penalty strengths.
                lam, gamma = (Q(15, 2), Q(21, 5)) if archive == "b" else (11, 5)
                original = spin + lam * defect + gamma * squares + congestion
                saved = original - Q(r["g_coup"]) * sum(scalar[u] for u in occupied)
                assert abs(float(saved) - float(r["H_final"])) < 1e-10
                assert d[occupied[0]][occupied[1]] == int(r["d12_final"])
                total += math.comb(n, 2)
                rows[code] = {"n": n, "bulk": str(base), "k2": str(squares),
                              "restricted": sector, "varying": len(set(scalar.values())) > 1,
                              "original": [*occupied, d[occupied[0]][occupied[1]]]}
                for model in MODELS:
                    pairs = enumerate_pairs(g, d, scalar, base, model)
                    adj, far = optima(pairs)
                    margin = far[0] - adj[0]
                    rows[code][model] = {
                        "original_energy": str(pairs[occupied][0]),
                        "original_field_sum": str((base - pairs[occupied][0]) / MODELS[model][0]),
                        "adjacent": str(adj[0]), "separated": str(far[0]), "margin": str(margin),
                        "winners": {name: [[*pair, dist] for pair, dist in optimum[1]]
                                    for name, optimum in (("adjacent", adj), ("separated", far))},
                    }
                    label = "flat field" if len(set(scalar.values())) == 1 else (
                        "adjacent" if margin > 0 else "tie" if margin == 0 else "separated")
                    counts[model][label] += 1
                    print(code, model, label, "margin", margin,
                          "optimal distances", sorted({dist for e, dist in pairs.values()
                                                       if e == min(adj[0], far[0])}))
                    for restriction in (["all", "sector"] if sector else ["all"]):
                        pool = pools.setdefault((model, n, restriction), {})
                        pool.update({(code, *pair): item for pair, item in pairs.items()})
                    if code in ("b/36/0", "c/36/3"):
                        examples[model, archive] = pairs[occupied]
    assert examples["point", "b"] == (-Q(1885, 4), 1)
    assert examples["point", "c"] == (-Q(945, 2), 4)
    print("benchmark energies and distances", examples)
    print("benchmark neighborhood advantage",
          examples["neighbor", "c"][0] - examples["neighbor", "b"][0])
    print("pairs per model", total, "scalar max error", max_error, "counts", counts)
    summary = {}
    for model, stats in counts.items():
        advantage = examples[model, "c"][0] - examples[model, "b"][0]
        summary[model] = {"example_margin": str(advantage), "wins": stats["adjacent"],
                          "ties": stats["tie"], "losses": stats["separated"]}
    for key in sorted(pools):
        adj, far = optima(pools[key])
        m, n, subset = key
        by_size = summary[m].setdefault(str(n), {})
        if subset == "sector":
            by_size["restricted_n"] = len(pools[key]) // math.comb(n, 2)
        comparison = {"margin": str(far[0] - adj[0])}
        for side, (energy, ties) in (("adjacent", adj), ("separated", far)):
            comparison[side] = {"energy": str(energy), "keys": sorted({p[0] for p, _ in ties})}
        by_size["restricted" if subset == "sector" else "all"] = comparison
        print(key, "geometries", len(pools[key]) // math.comb(key[1], 2),
              "margin", far[0] - adj[0])
        for best, ties in (adj, far):
            print(str(best), ties)
    target = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
    assert target["summary"] == summary
    assert rows.keys() == target["graphs"].keys()
    for code, row in rows.items():
        assert row == target["graphs"][code], code
    print("All 36 graph records and pooled results agree, including tied pairs and distances.")


if __name__ == "__main__":
    main()
