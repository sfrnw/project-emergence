"""EXP-015 sampled against exact shapes at zero action. Frozen design in SPECIFICATION.md."""
import json
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/"src")]
import exact_shapes as e
import sampling as s
from emergence.compute import full_speed
from emergence.provenance import collect_provenance

OUT = ROOT/"results/EXP-015"
RUNS = [(36, k, 40000) for k in range(100, 106)]+[(28, k, 40000) for k in range(100, 106)]
RUNS += [(n, k, 16000) for n in (40, 32) for k in (100, 101)]


def exact_table(n):
    rows = [dict(n=n, index=i, family=c[0], systole=c[1], symmetries=c[2]) for i, c in enumerate(sorted(s.classes(n)[:], key=lambda c: (c[0], c[2], c[3])))]
    total = sum(1/r["symmetries"] for r in rows)
    keys = [c[3] for c in sorted(s.classes(n), key=lambda c: (c[0], c[2], c[3]))]
    for r in rows:
        r["exact"] = 1/r["symmetries"]/total
    return rows, keys


def sample(job):
    n, seed, rounds = job
    found, info = s.visits(n, seed, rounds)
    return n, seed, found, info


def decide(freq, exact):
    """freq: rows n, seed, index (-1 for unknown), visits. exact: rows with n, index, family, exact."""
    unknown = int(freq[freq["index"] < 0].visits.sum())
    wide = freq[freq["index"] >= 0].pivot_table(index=["n", "seed"], columns="index", values="visits", fill_value=0, aggfunc="sum")

    def table(n):
        x = exact[exact.n == n].set_index("index")
        w = wide.loc[n].reindex(columns=x.index, fill_value=0)
        if len(w) != 6:
            raise ValueError("Incomplete ladders")
        return x, w
    x, w = table(28)
    share = w.div(w.sum(axis=1), axis=0)
    score = (share.mean()-x.exact)/(share.std(ddof=1)/np.sqrt(6))
    pooled = w.sum()/w.to_numpy().sum()
    tv = float(abs(pooled-x.exact).sum()/2)
    y, v = table(36)
    family = (v.sum()/v.to_numpy().sum()).groupby(y.family).sum()
    return dict(H062a=dict(unknown=unknown, passed=unknown == 0),
                H062b=dict(scores=score.round(3).tolist(), pooled=pooled.round(5).tolist(), total_variation=tv,
                           passed=bool((score.abs() <= 4).all() and tv <= .08)),
                H062c=dict(shares={k: float(q) for k, q in family.items()},
                           passed=bool(.43 <= family["chain"] <= .63 and family["chain"] > family["torus"])))


def exact_checks():
    """Search closure, torus weights by class, Klein symmetry orders and the ball bound."""
    edges, n = e.c.full_vertex()
    stats, graphs = e.c.search(30, edges, n)
    if stats[2] or {len(g) for g in graphs} != {14, 16}:
        raise ValueError("Closure search")
    chain, info = e.chains(52)
    worst = 0
    for size, items in chain.items():
        for nb, _ in items:
            if size > 24:
                dist = s.t.f.balls(nb)[1]
                worst = max(worst, max(float((dist <= r).sum(1).max()-16*r-12) for r in range(int(dist.max())+1)))
    if worst > 0:
        raise ValueError("Ball bound")
    rows = []
    for size in range(26, 53, 2):
        w = e.weights(size, chain.get(size, []))
        want = {0: e.Fraction(5, 32)+e.Fraction(1, size), 4: e.Fraction(5, 32)+e.Fraction(1, size), 2: e.Fraction(1, 8), 6: e.Fraction(1, 16)}[size % 8]
        if w["chain"] != want:
            raise ValueError(("Chain weight", size))
        rows.append(dict(n=size, **{k: str(v) for k, v in w.items()}))
    return dict(search_nodes=int(stats[0]), largest_partial=int(stats[3]), chain_nodes=int(info[0]), weights=rows)


def main(workers=6):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows = []
    try:
        with ProcessPoolExecutor(workers, initializer=full_speed) as pool:
            check = pool.submit(exact_checks)
            exact = {n: pool.submit(exact_table, n) for n in (28, 32, 36, 40)}
            jobs = [pool.submit(sample, j) for j in RUNS]
            lookup, tables = {}, []
            for n, f in exact.items():
                r, keys = f.result()
                tables += r
                lookup[n] = {k: i for i, k in enumerate(keys)}
            for f in jobs:
                n, seed, found, info = f.result()
                for key, blocks in found.items():
                    rows.append(dict(n=n, seed=seed, index=lookup[n].get(key, -1), visits=int(blocks.sum()),
                                     blocks=json.dumps(blocks.astype(int).tolist()), **info))
                if time.perf_counter()-start > 3600:
                    raise TimeoutError("Budget exceeded")
            check = check.result()
        freq, exact = pd.DataFrame(rows), pd.DataFrame(tables)
        summary = decide(freq, exact)
        freq.to_csv(OUT/"visits.csv", index=False)
        exact.to_csv(OUT/"exact.csv", index=False)
        print(json.dumps(summary))
        summary.update(exact_checks=check, elapsed_seconds=time.perf_counter()-start, provenance=collect_provenance())
        (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT/"partial.csv", index=False)
        raise


if __name__ == "__main__":
    main()
