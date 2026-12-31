"""What happens to the particles of EXP-076 that leave their straight path on open networks? Written after the outcome.

A particle is thrown back if, within 20 ticks after leaving its path, it runs along that path in reverse:
its last two states before the departure appear in opposite order. Prints counts of every fate.
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-076"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
import run_exp076 as study


def fates(job):
    from emergence.compute import full_speed
    full_speed()
    A, life = job
    A = A.astype(int)
    M, D, n, out = study.close(A), study.dominoes(A), len(A), Counter()
    before, now = np.zeros((len(D), n), bool), np.zeros((len(D), n), bool)
    for i, (u, x, v, y) in enumerate(D):
        before[i, [u, x]] = now[i, [v, y]] = True
    states = [before, now]
    for _ in range(100):
        before, now = study.tick(before, now, M)
        states.append(now)
    H = np.array(states)
    for i, t in enumerate(life):
        if t >= study.SHORT:
            continue
        # States t and t+1 are the last two on the predicted path.
        a, b = H[t, i], H[t+1, i]
        delay = next((k for k in range(1, 21) if (H[t+1+k, i] == b).all() and (H[t+2+k, i] == a).all()), None)
        live = H[-2:, i].any(0).sum()
        out["thrown back" if delay else "grows" if live > 8 else "small, other"] += 1
        if delay:
            out[f"back after {delay}"] += 1
            out["thrown back, small at the end"] += int(live <= 8)
    return out


if __name__ == "__main__":
    rows = [r for r in json.loads((ROOT/"results/EXP-076/summary.json").read_text(encoding="utf-8"))["networks"] if not r["closed"]]
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        jobs = [(z["A_"+r["name"]], r["life"]) for r in rows]
    total = Counter()
    with ProcessPoolExecutor(6) as pool:
        for part in pool.map(fates, jobs):
            total += part
    total["lost"] = total["thrown back"]+total["grows"]+total["small, other"]
    (ROOT/"reports/verification/lost_076.json").write_text(json.dumps(total)+"\n", encoding="utf-8")
    print(dict(total.most_common()))
