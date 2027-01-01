"""Follow networks with flaws from infinite temperature down. python branch.py size seed [flawed]

Every temperature keeps a histogram of the energy. The run ends at the first temperature where a perfect sheet appears.
With the third argument moves into a perfect sheet are refused instead, as fixed in AMENDMENT.md."""
from pathlib import Path
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[3]/"src")]
from emergence.compute import full_speed
from foam import State, torus

BETA = np.concatenate([np.arange(20)*.05, 1+np.arange(41)*.05])
SHAPE = {48: (6, 8), 64: (8, 8), 80: (8, 10), 100: (10, 10), 144: (12, 12), 196: (14, 14), 256: (16, 16), 400: (20, 20)}


def follow(n, seed, hot=20_000, cold=100_000, say=False, flawed=False):
    net, bins, rows = State(torus(*SHAPE[n])), 60*n, []
    skip = np.zeros(bins, np.int64)
    net.go(1e9, 4000*n, 0., skip, seed)
    begin = time.time()
    for b in BETA[BETA < 2.61] if flawed else BETA:
        sweeps, far = (cold, .1) if b >= 1.4 else (hot, 0. if b < 1 else .1)
        skip[:] = 0
        net.go(1/b if b else 1e9, sweeps*n//4, far, skip, flawed=flawed)
        row = np.zeros(bins, np.int64)
        net.go(1/b if b else 1e9, sweeps*n, far, row, flawed=flawed)
        if skip[0]+row[0] and not (flawed and b == 0):
            break
        rows.append(row)
        if say:
            print(n, seed, round(float(b), 2), round(float((row*np.arange(bins)).sum()/row.sum()/8), 2), round(time.time()-begin), flush=True)
    return np.array(rows)


if __name__ == "__main__":
    full_speed()
    n, seed = int(sys.argv[1]), int(sys.argv[2])
    flawed = len(sys.argv) > 3
    out = HERE/("flawed" if flawed else "histograms")/f"{n}_{seed}.npz"
    out.parent.mkdir(exist_ok=True)
    if out.exists():
        raise SystemExit("kept")
    rows = follow(n, (995_000 if flawed else 990_000)+1000*n+seed, say=True, flawed=flawed)
    np.savez_compressed(out, rows=rows.astype(np.int32), beta=BETA[:len(rows)])
