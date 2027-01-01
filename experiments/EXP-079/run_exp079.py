"""EXP-079. Run only after the final forecast and budget are locked."""
from emergence.compute import full_speed
full_speed()

from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from pathlib import Path
import sys
import time

import numpy as np

from doors import follow, ROOT
from forecast import evaluate, OUT, write_once

HERE = Path(__file__).resolve().parent
PARTS = ROOT/"tmp/closures"
sys.path.insert(0, str(ROOT/"experiments/EXP-075"))


def grow(job):
    n, j, limit = job
    final = PARTS/f"{n}_{j}.npz"
    midway = final.with_suffix(".state.npz")
    if final.exists():
        return final
    start = time.perf_counter()
    if midway.exists():
        with np.load(midway) as z:
            assert int(z["limit"]) == limit
            A, S, seed = z["A"], z["S"], z["seed"].item()
            state = [z[k] for k in ("A2", "adj", "deg", "k")] + [float(z["k2"]), int(z["c"])]
            offset, previous = int(z["steps"]), float(z["seconds"])
    else:
        from run_exp075 import Growth
        seeds = np.random.SeedSequence([79079, 6, n, j]).spawn(2)
        net = Growth(n, *seeds, True)
        A, S, seed = net.A, net.S, net.rng
        state = [net.A2, net.adj, net.deg, net.k, net.k2, net.c]
        offset, previous = 0, 0.

    def checkpoint(steps, rng):
        if steps % 5_000_000 < 1_000_000:
            temp = midway.with_suffix(".tmp.npz")
            np.savez_compressed(temp, A=A, S=S, seed=np.uint64(rng), A2=state[0], adj=state[1],
                                deg=state[2], k=state[3], k2=state[4], c=state[5], steps=steps+offset,
                                limit=limit, seconds=previous+time.perf_counter()-start)
            temp.replace(midway)

    hit, cold = follow(A, S, state, seed, .43, limit-offset, 0, sparse=True, save=checkpoint)
    temp = final.with_suffix(".tmp.npz")
    np.savez_compressed(temp, A=A, S=S, closed=cold+offset if hit else -1, shape=hit or "",
                        limit=limit, seconds=previous+time.perf_counter()-start)
    temp.replace(final)
    return final


def main(workers):
    if (OUT/"graphs.npz").exists() or (OUT/"summary.json").exists():
        raise FileExistsError("Growth archive already present")
    forecast = json.loads((OUT/"forecast.json").read_text())
    budget = json.loads((HERE/"budget.json").read_text())
    jobs = [(n, j, budget[str(n)][1]) for n in (100, 64) for j in range(budget[str(n)][0])]
    PARTS.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers) as pool:
        futures = [pool.submit(grow, job) for job in jobs]
        for i, done in enumerate(as_completed(futures)):
            done.result()
            print(i+1, "finished", flush=True)
    runs, graphs, result = {64: [], 100: []}, {}, {}
    for n, j, limit in jobs:
        with np.load(PARTS/f"{n}_{j}.npz") as z:
            assert int(z["limit"]) == limit
            for key in ("A", "S"):
                graphs[f"{key}_{n}_{j}"] = z[key]
            steps = int(z["closed"])
            runs[n].append(dict(n=n, j=j, closed=None if steps < 0 else steps,
                                shape=str(z["shape"]) or None, seconds=float(z["seconds"])))
    for n in runs:
        f = forecast[str(n)]
        keys = [r["key"] for r in f["records"]]
        counts = np.zeros(len(keys), int)
        for r in runs[n]:
            if r["closed"] is not None:
                counts[keys.index(r["shape"])] += 1
        result[n] = evaluate(n, counts, f)
    with (OUT/"graphs.npz").open("xb") as target:
        np.savez_compressed(target, **graphs)
    write_once(OUT/"summary.json", dict(runs=runs, result=result))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv)>1 else 5)
