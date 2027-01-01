"""Reproduce the EXP-071c design scenarios from development data only."""
import json
from pathlib import Path

import numpy as np
from scipy.stats import binom, norm

from check_071 import check, distances

DATA = Path(__file__).resolve().parents[2]/"results"


def development():
    graphs = np.load(DATA/"EXP-071/graphs.npz")
    rows = []
    for path in sorted((DATA/"EXP-071b").glob("A_48_*.json")):
        j = int(path.stem.split("_")[-1])
        rng = np.random.default_rng([7102027, 48, j])
        rng.integers(1, 4, size=48)  # EXP-071b local pairings
        centers = rng.integers(48, size=64)
        radius = distances(graphs[path.stem])[centers]
        near = np.zeros_like(radius, dtype=bool)
        near[np.arange(64)[:, None], np.lexsort((rng.random(radius.shape), radius))[:, :24]] = True
        x = (rng.random((64, 192)) < np.repeat(np.where(near, .95, .05), 4, axis=1))
        count = x.reshape(64, 48, 4).sum(2)
        m = ((2*near-1)*count).sum(1)
        old = np.asarray(json.loads(path.read_text())["intrinsic"])
        check(np.array_equal(m, old[:, 0]), "start", j)
        sign = 1-2*(radius % 2)
        # Initial counts proxy only. Two toggles change the actual turn counts.
        proxy = (near*sign).sum(1)*(count*sign).sum(1)/(24*m)
        residual = old[:, 4]/m-proxy
        rows.append((proxy.mean(), residual.std(ddof=1)))
    check(len(rows) == 22, "coverage")
    return np.asarray(rows)


if __name__ == "__main__":
    d = development()
    print("Proxy mean range", d[:, 0].min(), d[:, 0].max())
    print("Largest sample SD", d[:, 1].max())
    for p in (.60, .90):
        print("Batch probability and tail", p, binom.sf(17, 22, p))
    for size in (384, 512, 640, 768):
        for bias in (0, .002, .005):
            q = max(0, 1-3*sum(norm.sf((.01+s*bias)*np.sqrt(size)/.09) for s in (-1, 1)))
            print("Starts, bias, batch and study bounds", size, bias, q, binom.sf(17, 22, q))
