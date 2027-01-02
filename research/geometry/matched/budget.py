"""Report shared-tie sensitivity and budgets for the travel observable."""
from emergence.compute import full_speed
full_speed()

from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.stats import binom
from power import CRITICAL, EPS, N, PANEL, read, write


def bounds(rates):
    # Simultaneous success, allowing arbitrary dependence between contrasts.
    failures = binom.cdf(CRITICAL[:, None]-1, N[:, None], np.asarray(rates))
    return 1-failures.max(1), np.maximum(0, 1-failures.sum(1))


def tie_ranges(graphs, controls):
    bank = defaultdict(list)
    for r in controls:
        if r["kind"] == "parity" and r["k"] == "1":
            bank[r["parent"]].append(float(r["saved"]))
    blocks = defaultdict(list)
    for r in graphs:
        options = (r["exact"] or r["ties"]).split("|")
        blocks[tuple(options)].append(float(r["saved"]))
    total = np.zeros(5, dtype=int)
    for options, values in blocks.items():
        scores = np.asarray([bank[o] for o in options])
        assert scores.shape == (len(options), 24)
        wins = (scores[:, None, :] > np.array(values)[None, :, None]+EPS).sum(2)
        total += [wins[0].sum(), wins.min(0).sum(), wins.max(0).sum(),
                  wins.sum(1).min(), wins.sum(1).max()]
    # A common choice for identical sets. Overlapping sets could constrain
    # a global order further, so these are bounds, not a search over orders.
    return total


def main(base):
    graphs = read(base, "matches")
    for n, study, arm in sorted(PANEL):
        selected = [r for r in graphs if r["study"] == study and
                    r["arm"] == arm and r["time"] == "A"]
        assert len(selected) == 36
        print(n, "lexical, row min/max, shared min/max",
              tie_ranges(selected, read(base, f"controls{n}")))
    rows = []
    for method in ("saved", "worst_saved", "bootstrap_lower"):
        if method == "bootstrap_lower":
            # Sensitivity only, not a simultaneous confidence guarantee.
            rates = [float(r["lower"]) for r in read(base, "uncertainty")]
        else:
            rates = [float(r["p"]) for r in read(base, "power")
                     if r["gate"] == "1" and r["method"] == method and r["unit"] == "start"]
        assert len(rates) == 12
        for label, curve in zip(("minimum_marginal", "joint_lower"), bounds(rates)):
            ok = curve >= .8
            rows.append(dict(method=method, measure=label, min_rate=min(rates),
                             first=int(N[ok][0]), last_miss=int(N[~ok][-1]),
                             **{f"n{k}":curve[k-1] for k in (23,24,25,30,36,48,64,100,144)}))
    write("budget", rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
