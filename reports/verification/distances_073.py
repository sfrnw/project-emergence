"""Slope of ln(mean distance) against ln N between 64 and 144 dots for the networks of EXP-073 and its references."""
import json
from pathlib import Path

import networkx as nx
import numpy as np

import rivals_072 as rival

ROOT = Path(__file__).resolve().parents[2]


def mean(A):
    return nx.average_shortest_path_length(nx.from_numpy_array(np.asarray(A)))


def slopes():
    out = {}
    for name, file in (("grown", "graphs"), ("shuffled", "twins")):
        with np.load(ROOT/f"results/EXP-073/{file}.npz") as z:
            out[name] = [np.mean([mean(z[f"A_{n}_{j}"]) for j in range(36)]) for n in (64, 144)]
    out["flat"] = [mean(rival.torus(8, 8)), mean(rival.torus(12, 12))]
    out["solid"] = [mean(rival.dia(2, 4, 4)), mean(rival.dia(3, 4, 6))]
    return {k: round(float(np.log(b/a)/np.log(144/64)), 4) for k, (a, b) in out.items()}


if __name__ == "__main__":
    result = slopes()
    (ROOT/"reports/verification/distances_073.json").write_text(json.dumps(result)+"\n", encoding="utf-8")
    print(result)
