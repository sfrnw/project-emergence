"""EXP-016 width of random flat surfaces and what annealing reaches. Frozen design in SPECIFICATION.md."""
import collections
import json
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/"src")]
import patch as p
import exact_shapes as e
from emergence.compute import full_speed
from emergence.provenance import collect_provenance

t, f = p.t, p.t.f
OUT = ROOT/"results/EXP-016"
LEVEL = np.array([1., .5, 0., 1., 2.])
SIZES, SEEDS, LADDERS = (100, 196, 400), range(5000, 5006), range(200, 206)
RANGES = {"4000-4198": range(4000, 4200, 2), "16000-16038": range(16000, 16040, 2)}
CUTS = (.5, .75, 1.)


def law(c):
    return 1-6*c*c/np.pi**2


def torus_shares(n):
    count = e.tori(n)
    total = sum(count.values())
    return [sum(v for s, v in count.items() if s*s >= c*c*n)/total for c in CUTS]


def ladder(seed, rounds=40000):
    t.LEVEL = LEVEL
    seen = collections.Counter()

    def record(r, i, nb, energy):
        if energy < 1e-9 and r % 2 == 0 and r >= rounds//10:
            seen[t.surface(nb) or ("other", 0)] += 1
    _, _, rate, trips = t.temper(36, seed, np.exp(np.linspace(np.log(.8), np.log(3.2), 8)), rounds, 10, True, 843, record)
    return [dict(seed=seed, kind=k, width=w, visits=v, exchange=float(rate.min()), trips=int(trips.sum())) for (k, w), v in seen.items()]


def describe(nb):
    n = len(nb)
    sq = f.tables(nb)[1]
    s = np.bincount([sq[u, v] for u in range(n) for v in nb[u] if u < v], minlength=5)
    b, dist = f.balls(nb)
    size, flat = p.score(nb)
    return dict(energy=float(LEVEL @ s), block=size, flat=flat, two=float(s[2]/s.sum()), three=float(s[3:].sum()/s.sum()),
                distance=float(dist.sum()/(n*(n-1))), within8=float(b[min(8, len(b)-1)]))


def annealed(job):
    n, seed = job
    nb = f.start(n, 4, seed)
    stream = int(np.random.SeedSequence([844, n, seed]).generate_state(1)[0])
    f.anneal(nb, np.exp(np.linspace(-.5, 3.2, 30)), 8000, stream, LEVEL, True)
    return dict(n=n, seed=seed, **describe(nb)), nb


def by_sides(nb):
    """Reorder an archived table so that the two colors occupy the two halves."""
    dist = f.balls(np.asarray(nb))[1][0]
    order = np.argsort(dist % 2, kind="stable")
    place = np.empty(len(nb), int)
    place[order] = np.arange(len(nb))
    return np.sort(place[np.asarray(nb)[order]], axis=1)


def archived():
    rows = []
    for name in ("EXP-012", "EXP-014"):
        with np.load(ROOT/f"results/{name}/graphs.npz") as z:
            for key in z.files:
                if key.startswith("trace") or key[0] in "RX":
                    continue
                nb = by_sides(z[key].astype(np.int64))
                size, flat = p.score(nb)
                part = key.split("_")
                rows.append(dict(source=name, n=int(part[1] if name == "EXP-012" else part[0]),
                                 sweeps=150 if name == "EXP-012" else int(part[1]), seed=int(part[-1]), block=size, flat=flat))
    return rows


def decide(shares, visits, runs, old):
    a = {k: dict(mean=v, passed=all(abs(x-law(c)) <= .015 for x, c in zip(v, CUTS))) for k, v in shares.items()}
    if visits.seed.nunique() != 6 or runs.groupby("n").seed.nunique().to_dict() != {n: 6 for n in SIZES} or len(runs) != 18:
        raise ValueError("Incomplete runs")
    kinds = visits.groupby("kind").visits.sum()
    torus = float(kinds.get("torus", 0)/kinds.sum())
    small = {n: int((runs[runs.n == n].block <= n**.5/2).sum()) for n in SIZES}
    zero = int((runs.energy < 1e-9).sum())
    ref = old[(old.source == "EXP-014") & (old.sweeps == 8000)].groupby("n").flat.median()
    flat = runs.groupby("n").flat.median()
    return dict(H063a=dict(ranges=a, law=[float(law(c)) for c in CUTS], passed=all(v["passed"] for v in a.values())),
                H063b=dict(other=int(kinds.get("other", 0)), torus_share=torus,
                           passed=int(kinds.get("other", 0)) == 0 and abs(torus-23/47) <= .08),
                H063c=dict(small_blocks=small, zero_energy=zero, passed=min(small.values()) >= 5 and zero <= 2),
                H063d=dict(new={int(n): float(flat[n]) for n in SIZES}, old={int(n): float(ref[n]) for n in SIZES},
                           passed=bool(flat[196] > ref[196] and flat[400] > ref[400])))


def controls():
    for (a, b), want in {(20, 20): 20, (14, 14): 14, (10, 40): 10, (8, 50): 8, (6, 60): 6}.items():
        if p.score(e.build("torus", a, b, 0)) != (want, 1.):
            raise ValueError((a, b))
    w = e.weights(36, [])
    if w["torus"]/(w["torus"]+w["klein"]) != Fraction(23, 47):
        raise ValueError("Exact share")


def main(workers=6):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows, visits, tables = [], [], {}
    try:
        controls()
        old = pd.DataFrame(archived())
        with ProcessPoolExecutor(workers, initializer=full_speed) as pool:
            runs = [pool.submit(annealed, (n, s)) for n in SIZES[::-1] for s in SEEDS]
            ladders = [pool.submit(ladder, s) for s in LADDERS]
            shares = {k: np.mean(list(pool.map(torus_shares, v)), axis=0).tolist() for k, v in RANGES.items()}
            for q in runs:
                row, nb = q.result()
                rows.append(row)
                tables[f"{row['n']}_{row['seed']}"] = nb.astype(np.uint16)
                if time.perf_counter()-start > 2400:
                    raise TimeoutError("Budget exceeded")
            for q in ladders:
                visits += q.result()
        runs, visits = pd.DataFrame(rows), pd.DataFrame(visits)
        summary = decide(shares, visits, runs, old)
        runs.to_csv(OUT/"decisions.csv", index=False)
        visits.to_csv(OUT/"visits.csv", index=False)
        old.to_csv(OUT/"archived_blocks.csv", index=False)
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
