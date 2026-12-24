"""Recorded summary of the EXP-008u exploratory pilot (old seeds 0 to 5, 200 updates).

The pilot printed only top-six statistics. This script documents the saturation numbers quoted in
the EXP-008u specification. Pass the directory written by experiments/EXP-008u/pilot.py.
"""
import json
import sys
from pathlib import Path

import numpy as np

from weak_edge_audit import STRONG, WEAK, components


def run(folder):
    out = {}
    for arm in ("raw350", "raw3500", "exact3500", "exact35000"):
        rows = []
        for seed in range(6):
            with np.load(Path(folder)/f"{arm}_{seed}.npz") as z:
                w, masks = z["W"][8:13], z["masks"]
            s = w >= STRONG
            top = masks[80:121:10]
            rows.append(dict(seed=seed, strong=int(np.triu(s[-1]).sum()), strong_retained=float(s.all(0).sum()/s[-1].sum()),
                             largest_strong_component=components(s[-1])[0],
                             selected_retained=float(top.all(0).sum()/top[-1].sum()),
                             largest_selected_component=components(top[-1])[0],
                             selected_below_weak=int((w[-1][np.triu(top[-1], 1)] < WEAK).sum())))
        out[arm] = rows
    return out


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1]), indent=1))
