"""No experiment or analysis imports. Rebuild decisions from the two energy terms."""
import json
from collections import defaultdict
from math import log
from pathlib import Path

import numpy as np
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
LADDERS = {36: (1000, 650, 420, 270, 175, 115, 72),
           48: (1000, 700, 480, 330, 220, 148, 98, 66)}


def replay(data, n, fixed):
    ladder = LADDERS[n]
    k = len(ladder)
    graphs = np.unpackbits(data["graphs"][65:], axis=-1).reshape(10, k, n, n)
    spins = data["spins"][65:]
    ids = list(range(k))
    observed = data["ids"][65:]
    draws = data["uniforms"][65:]
    inferred = np.zeros((10, k-1), bool)
    for t, (g, s) in enumerate(zip(graphs, spins)):
        if not np.array_equal(ids, observed[t]):
            raise ValueError("Inconsistent walker permutation")
        # H + 32n from the degree penalty and the number of like-sign edges.
        degree = g.sum(axis=2, dtype=np.int64)
        same = np.triu(g * (s[:, :, None] == s[:, None, :]), 1).sum(axis=(1, 2), dtype=np.int64)
        energy = (2*((degree-4)**2).sum(axis=1) + 56*same).tolist()
        temperature = 650 if t < 5 else 550
        first = 1 if fixed else 1-t%2
        for parity in (first, 1-first):
            for i in range(parity, k-1, 2):
                j = i+1
                u = draws[t, i]
                change = (ladder[i]-ladder[j])*(energy[j]-energy[i])
                if u == 0 or temperature*log(u) < -change:
                    inferred[t, i] = True
                    ids[i], ids[j] = ids[j], ids[i]
                    energy[i], energy[j] = energy[j], energy[i]
    if not np.array_equal(inferred, data["swaps"][65:]):
        raise ValueError("Inconsistent exchange decisions")
    return inferred


def sensitivity(d, q):
    # Propagate one observation at a time, retaining only positive strata.
    dist = {(0, 0): 1.}
    for _ in range(12):
        nxt = defaultdict(float)
        for (w, l), p in dist.items():
            nxt[w+1, l] += d*q*p
            nxt[w, l+1] += d*(1-q)*p
            nxt[w, l] += (1-d)*p
        dist = nxt
    positive = [(w, l, p) for (w, l), p in dist.items() if w > l]
    return sum(x*y for a, b, x in positive for c, e, y in positive
               if binom.sf(a+c-1, a+b+c+e, .5) <= .05)


def verify(summary):
    totals = {"FIX": 0, "ALT": 0}
    offers = wins = losses = 0
    directions = []
    for n in LADDERS:
        report = summary["sizes"][str(n)]
        scores = []
        for seed in range(48, 64):
            counts = [0]*(len(LADDERS[n])-1)
            for arm in totals:
                path = HERE.parents[2] / "results/EXP-070h" / f"{n}_{seed}_{arm}.npz"
                with np.load(path) as data:
                    events = replay(data, n, arm == "FIX")
                totals[arm] += int(events.sum())
                offers += events.size
                for _, i in zip(*np.where(events)):
                    counts[i] += 1
            assert counts == report["starts"][str(seed)]
            scores.append(counts)
        ranks = [sum(col) for col in zip(*scores[:4])]
        low, high = ranks.index(min(ranks)), ranks.index(max(ranks))
        assert (low, high) == (report["low"], report["high"])
        diff = [r[high]-r[low] for r in scores[4:]]
        assert diff == report["differences"]
        wins += sum(v > 0 for v in diff)
        losses += sum(v < 0 for v in diff)
        directions.append(sum(int(v > 0)-int(v < 0) for v in diff) > 0)
    p = binom.sf(wins-1, wins+losses, .5)
    assert (wins, losses, p) == (summary["wins"], summary["losses"], summary["reference_tail"])
    assert (all(directions) and p <= .05) == summary["passed"]
    assert offers == 4160 and totals == {"FIX": 504, "ALT": 478}
    for row in summary["power"]:
        assert abs(sensitivity(row["d"], row["q"])-row["value"]) < 1e-12
    return offers, totals


if __name__ == "__main__":
    print(verify(json.loads((HERE / "summary.json").read_text())))
