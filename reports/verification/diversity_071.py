"""Descriptive audit of eligible surfaces. No experiment imports or new outcomes."""
from collections import Counter
import csv
import json
from pathlib import Path
import igraph as ig
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "results"


def shape(A):
    graph = ig.Graph.Adjacency(A.tolist(), mode="undirected")
    canon = graph.permute_vertices(graph.canonical_permutation())
    return tuple(sorted(canon.get_edgelist()))


def audit():
    prior = set()
    for code in ("046", "048"):
        path = ROOT / ("EXP-" + code)
        with (path / "runs.csv").open() as f, np.load(path / "final_graphs.npz") as old:
            for r in csv.DictReader(f):
                if r["arm"].startswith("local_zsw") and r["spin_blind_flat_surface"] == "True":
                    prior.add(shape(old[f"A_{r['arm']}_N{r['n']}_s{r['seed']}"]))
    path = ROOT / "EXP-071"
    report = json.loads((path / "summary.json").read_text())
    rng = np.random.default_rng(71083)
    result = {}
    with np.load(path / "graphs.npz") as graphs:
        for n in (36, 48, 64):
            rows = [r for r in report["runs"] if r["n"] == n]
            freq = Counter(shape(graphs[f"A_{n}_{r['seed']}"]) for r in rows)
            # Sample entire growth draws, keeping dependent starts and rules together.
            ids = rng.integers(len(rows), size=(20000, len(rows)))
            fields = {}
            for key in ("peak", "one", "two"):
                v = np.array([r["main"][key] for r in rows])
                fields[key] = np.quantile(v[ids].mean(1), [.025, .975]).tolist()
            result[str(n)] = dict(multiplicities=sorted(freq.values(), reverse=True),
                                  familiar_draws=sum(m for s, m in freq.items() if s in prior),
                                  conditional_intervals=fields)
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
