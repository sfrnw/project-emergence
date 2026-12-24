"""EXP-018 bits that select closed surfaces. Frozen design in SPECIFICATION.md."""
import json
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exact_bits as b
import topology as top
from emergence.compute import full_speed
from emergence.provenance import collect_provenance

f, t = b.f, b.t
OUT = b.ROOT/"results/EXP-018"
RULES = {"bits": np.array([1., 1.5, 0., .5, 2.]), "two-square": np.array([1., .5, 0., 1., 2.])}
BETAS = np.exp(np.linspace(np.log(.3), np.log(12), 30))
RUNS = [("bits", 400), ("bits", 196), ("two-square", 196), ("bits", 100)]
SEEDS = range(7000, 7008)


def exact(job):
    """Best flat surface and best other graph of the catalog for each coupling."""
    n, tanh_j = job
    rows = []
    items = [(nb, b.squares(nb), b.log_ising(nb, tanh_j)/tanh_j**4) for _, nb in b.catalog(n)]
    for ratio in (0., .3, 1.):
        flat = max(w-ratio*q[1] for nb, q, w in items if (q[2] == 2).all())
        rest = max(w-ratio*q[1] for nb, q, w in items if not (q[2] == 2).all())
        rows.append(dict(n=n, t=tanh_j, ratio=ratio, best_flat=flat, best_other=rest, margin=flat-rest, graphs=len(items)))
    return rows


def annealed(job):
    rule, n, seed = job
    nb = f.start(n, 4, seed)
    stream = int(np.random.SeedSequence([849, n, seed, list(RULES).index(rule)]).generate_state(1)[0])
    f.anneal(nb, BETAS, 4000, stream, RULES[rule], True)
    s = b.squares(nb)[2]
    pieces, other, links = top.pieces(nb)
    even = bool((s % 2 == 0).all())
    # In an even state every vertex outside the surfaces is a single point with chi 1.
    chi = sum(x[1] for x in pieces)+other if even else None
    return dict(rule=rule, n=n, seed=seed, even=even, long_links=links, chi=chi, surfaces=len(pieces), single=other if even else None,
                other=other, largest=pieces[0][0] if pieces else 0, spheres=sum(x[1] == 2 for x in pieces),
                projective=sum(x[1] == 1 for x in pieces), flat=sum(x[1] == 0 for x in pieces),
                sizes=json.dumps([x[0] for x in pieces])), nb


def decide(weights, runs):
    if runs.groupby(["rule", "n"]).seed.nunique().to_dict() != {k: 8 for k in RUNS} or len(runs) != 32 or len(weights) != 36:
        raise ValueError("Incomplete runs")
    on, off = weights[weights.ratio > 0], weights[weights.ratio == 0]
    bits = runs[runs.rule == "bits"]
    even = bits[bits.even]
    holds = bool((even.long_links == 2*even.chi.astype(float)).all())
    small = {n: int((bits[bits.n == n].largest <= .15*n).sum()) for n in (196, 400)}
    med = {r: float(runs[(runs.rule == r) & (runs.n == 196)].largest.median()) for r in RULES}
    return dict(H065a=dict(surface_wins=int((on.margin > 1e-9).sum()), without_edge_bits=int((off.margin < -1e-9).sum()),
                           passed=bool((on.margin > 1e-9).all() and (off.margin < -1e-9).all())),
                H065b=dict(even=len(even), identity=holds, passed=len(even) >= 20 and holds),
                H065c=dict(small=small, passed=min(small.values()) >= 7),
                H065d=dict(median_largest=med, passed=med["two-square"] >= 2*med["bits"]))


def main(workers=10):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows, tables = [], {}
    try:
        with ProcessPoolExecutor(workers, initializer=full_speed) as pool:
            jobs = [pool.submit(annealed, (r, n, s)) for r, n in RUNS for s in SEEDS]
            weights = [x for part in pool.map(exact, [(n, x) for n in (26, 28, 30, 36) for x in (.2, .4, .6)]) for x in part]
            for q in jobs:
                row, nb = q.result()
                rows.append(row)
                tables[f"{row['rule']}_{row['n']}_{row['seed']}"] = nb.astype(np.uint16)
                if time.perf_counter()-start > 3000:
                    raise TimeoutError("Budget exceeded")
        weights, runs = pd.DataFrame(weights), pd.DataFrame(rows)
        summary = decide(weights, runs)
        weights.to_csv(OUT/"weights.csv", index=False)
        runs.to_csv(OUT/"decisions.csv", index=False)
        np.savez_compressed(OUT/"graphs.npz", **tables)
        print(json.dumps(summary))
        summary.update(elapsed_seconds=time.perf_counter()-start, provenance=collect_provenance())
        (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT/"partial.csv", index=False)
        raise


if __name__ == "__main__":
    main()
