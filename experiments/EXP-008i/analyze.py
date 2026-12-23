"""Extract a fixed edge budget, verify controls and score predeclared gates."""

import networkx as nx
import numpy as np
import pandas as pd

from emergence.provenance import save_json
from simulate import OUT, SIZES, MODES, stream


def extract(w):
    n = len(w)
    if not (np.isfinite(w).all() and (w >= 0).all() and np.allclose(w, w.T, atol=1e-10, rtol=0)
            and not w.diagonal().any()):
        raise ValueError("Invalid weight matrix")
    u, v = np.triu_indices(n, 1)
    weights = w[u, v]
    if not weights.sum():
        raise ValueError("Zero total weight")
    key = np.rint(weights * 1e12).astype(np.int64)
    keep = weights > 0
    if keep.sum() > 3 * n:
        # Exclude the entire tie group containing the first excess edge.
        first_excess = np.partition(key[keep], -3*n - 1)[-3*n - 1]
        keep &= key > first_excess
    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from(zip(u[keep].tolist(), v[keep].tolist()))
    return g, float(weights[keep].sum() / weights.sum())


def describe(g):
    return {"lcc": max(map(len, nx.connected_components(g))) / len(g),
            "clustering": float(nx.average_clustering(g))}


def rewired(g, seed):
    edges = g.number_of_edges()
    if not edges:
        return g.copy()
    h = nx.double_edge_swap(g.copy(), nswap=10 * edges, max_tries=200 * edges, seed=seed)
    assert dict(g.degree) == dict(h.degree)
    return h


def checks():
    rows = []
    for n in SIZES:
        side = int(n**.5)
        for label, graph in [
            ("torus", nx.grid_2d_graph(side, side, periodic=True)),
            ("regular", nx.random_regular_graph(4, n, seed=stream(n, 0, 500))),
            ("cliques", nx.disjoint_union_all([nx.complete_graph(4) for _ in range(n // 4)])),
            ("complete", nx.complete_graph(n)),
        ]:
            g, mass = extract(nx.to_numpy_array(graph))
            stats = describe(g)
            assert (stats["lcc"] >= .98) == (label in ("torus", "regular"))
            rows.append({"control": label, "N": n, "mass": mass, **stats})
    return rows


def score(pair, gain):
    a, b = pair
    coverage = all(r["lcc"] >= .98 and r["row_error"] <= .0085 for r in pair)
    strong = coverage and min(a["mass"], b["mass"]) >= .90 and b["jaccard"] >= .50 and gain >= .015
    return {"coverage": bool(coverage), "strong": bool(strong),
            "full": all(r["lcc"] == 1 for r in pair)}


def analyze():
    controls = checks()
    snapshots, comparisons, decisions = [], [], []
    original = pd.read_csv(OUT / "full_model.csv")
    assert len(original) == 36 and not original.duplicated(["mode", "N", "seed"]).any()
    for trial in original.itertuples(index=False):
        mode, n, seed = trial.mode, trial.N, trial.seed
        key = {"mode": mode, "N": n, "seed": seed}
        with np.load(OUT / "weights" / f"{mode}_{n}_{seed}.npz") as archive:
            late = []
            for epoch in (40, 80, 120):
                w = archive[f"ep{epoch}"]
                g, mass = extract(w)
                row = {**key, "epoch": epoch, **describe(g), "mass": mass,
                       "degree": 2 * g.number_of_edges() / n,
                       "row_error": float(np.max(abs(w.sum(axis=1) - .85)))}
                snapshots.append(row)
                if epoch == 40:
                    continue
                edges = set(g.edges)
                if epoch == 80:
                    prev = edges
                else:
                    row["jaccard"] = len(edges & prev) / max(1, len(edges | prev))
                late.append(row)
                draws = []
                for rep in range(5):
                    h = rewired(g, stream(n, seed, 2000 + epoch*10 + rep))
                    obs = describe(h)
                    comparisons.append({**key, "epoch": epoch, "rep": rep, **obs})
                    draws.append(obs)
                for stat in ("lcc", "clustering"):
                    row[stat + "_delta"] = row[stat] - np.mean([d[stat] for d in draws])
        gain = trial.oos_ce_gain_bits
        decisions.append({**key, **score(late, gain), "full_model_gain": gain,
                          "jaccard": late[1]["jaccard"], "min_mass": min(r["mass"] for r in late)})
    df = pd.DataFrame(decisions)
    df.to_csv(OUT / "decisions.csv", index=False)
    pd.DataFrame(snapshots).to_csv(OUT / "snapshots.csv", index=False)
    pd.DataFrame(comparisons).to_csv(OUT / "rewires.csv", index=False)
    summary = []
    for (mode, n), part in df.groupby(["mode", "N"]):
        assert len(part) == 6 and set(part.seed) == set(range(6))
        counts = {field: int(part[field].sum()) for field in ("coverage", "strong", "full")}
        stats = {field + "_" + fn: float(part[field].agg(fn))
                 for field in ("full_model_gain", "jaccard", "min_mass") for fn in ("min", "mean", "max")}
        summary.append({"mode": mode, "N": n, **counts, **stats})
    assert {(r["mode"], r["N"]) for r in summary} == {(m, n) for m in MODES for n in SIZES}
    verdict = {h: all(r[field] >= 5 for r in summary if r["mode"] == "const_fiedler_mi")
               for h, field in [("H034a", "coverage"), ("H034b", "strong")]}
    save_json(OUT / "summary.json", {"controls": controls, "passes": verdict, "summary": summary})
    print(pd.DataFrame(summary).round(4).to_string(index=False))


if __name__ == "__main__":
    analyze()
