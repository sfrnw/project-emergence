"""Unsplit trajectory replays using the older driver and the same local update kernel."""
from pathlib import Path
import math
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"experiments/EXP-070c"))
import run_exp070c as c
from emergence.compute import full_speed

DATA = ROOT / "results/EXP-070j"
LADDERS = {
    (36, "OLD"): (1, .65, .42, .27, .175, .115, .072),
    (36, "NEW"): (1, .723628, .480498, .286755, .184915, .115, .072),
    (48, "OLD"): (1, .70, .48, .33, .22, .148, .098, .066),
    (48, "NEW"): (1, .709726, .512608, .328835, .222689, .148, .098, .066),
}


def replay(n, arm, j=1000):
    config = c.base.HREMD_CONFIGS[n]
    orig = config["lams"], c.exchange, c.order
    calls = 0

    def decide(temp, left, right, x, y, u):
        nonlocal calls
        calls += 1
        return calls > 65*(len(config["lams"])-1) and (u == 0 or math.log(u)*temp < (x-y)*(left-right))

    try:
        config["lams"] = LADDERS[n, arm]
        c.exchange = decide
        c.order = lambda _, r, k: [*range(1, k-1, 2), *range(0, k-1, 2)]
        rebuilt = c.trajectory(n, j, "fix")
    finally:
        config["lams"], c.exchange, c.order = orig
    if calls != 75*(len(LADDERS[n, arm])-1):
        raise ValueError("Unexpected number of offers")
    with np.load(DATA/f"{n}_{j}_{arm}.npz") as archive:
        if set(archive) != set(rebuilt):
            raise ValueError("Fields")
        for key, x in rebuilt.items():
            y = archive[key]
            if x.dtype != y.dtype or x.shape != y.shape or x.tobytes() != y.tobytes():
                raise ValueError((n, j, arm, key))
    print(n, j, arm, len(rebuilt), "arrays reproduced", flush=True)


if __name__ == "__main__":
    full_speed()
    for size, name in LADDERS:
        replay(size, name)
