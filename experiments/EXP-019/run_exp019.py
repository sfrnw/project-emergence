"""EXP-019 exact and sampled numbers of low-energy states. Frozen design in SPECIFICATION.md."""
import collections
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
import pilot
import spectrum as sp
from emergence.compute import full_speed
from emergence.provenance import collect_provenance

ROOT = HERE.parents[1]
OUT = ROOT/"results/EXP-019"
SIZES, SEEDS, ROUNDS = (32, 34, 36), range(8000, 8006), 60000
BETAS = np.exp(np.linspace(np.log(.8), np.log(4.), 10))
COLD = (6, 7, 8, 9)
ENERGY = {"projective": 2, "sphere": 4, "two_projective": 4}
# A111361, number of 4-regular plane graphs with faces of size 3 and 4 on n = 6, 7, ... vertices.
OEIS = [1, 0, 1, 1, 2, 1, 5, 2, 8, 5, 12, 8, 25, 13, 30, 23, 51, 33, 76, 51, 109, 78, 144, 106, 218, 150, 274, 212, 382]


def surfaces():
    with np.load(HERE/"surfaces.npz") as z:
        return {int(k[1:]): [(t.astype(np.int64), int(o), int(c)) for t, (o, c) in zip(z[k], z["m"+k[1:]])] for k in z.files if k[0] == "t"}


def exact(n):
    o = sp.omega(n, surfaces())
    return dict(n=n, flat=str(o["flat"]), **{k: float(o[k]/o["flat"]) for k in ENERGY}, modular=float(sp.modular(n)))


def flat_start(n):
    for a in range(6, n+1, 2):
        for s in range(a if n % a == 0 else 0):
            if (s+n//a) % 2 == 0:
                nb = sp.shapes.build("torus", a, n//a, s)
                if len(nb[0]) == 4 and all(len(set(r)) == 4 for r in nb) and pilot.t.f.tables(nb)[0].max() <= 2 and pilot.t.surface(nb):
                    return nb
    raise ValueError(n)


def ladder(job):
    n, seed = job
    t = pilot.t
    t.LEVEL = pilot.RULE
    kind = "flat" if seed % 2 else "random"
    seen = collections.Counter()

    def record(r, k, nb, e):
        if r >= ROUNDS//10 and e < 4.1:
            seen[k, pilot.sort_state(nb)] += 1
    starts = [flat_start(n)]*len(BETAS) if kind == "flat" else None
    _, _, rate, trips = t.temper(n, seed, BETAS, ROUNDS, 10, True, 851, record, starts)
    return [dict(n=n, seed=seed, start=kind, replica=k, state=s, visits=v, exchange=float(rate.min()), trips=int(trips.sum()))
            for (k, s), v in seen.items()]


def estimates(visits):
    rows = []
    for (n, seed, kind), d in visits.groupby(["n", "seed", "start"]):
        w = d.pivot_table(index="replica", columns="state", values="visits", fill_value=0, aggfunc="sum").reindex(index=range(10), fill_value=0)
        for name, e in ENERGY.items():
            top = sum(w[name].get(k, 0) for k in COLD) if name in w else 0
            rows.append(dict(n=n, seed=seed, start=kind, state=name, estimate=float(top/sum(w["flat"][k]*np.exp(-BETAS[k]*e) for k in COLD))))
    return pd.DataFrame(rows)


def decide(visits, table):
    est = estimates(visits)
    if est.groupby("n").seed.nunique().to_dict() != {n: 6 for n in SIZES}:
        raise ValueError("Incomplete ladders")
    exact_of = table.set_index("n")
    mean, ok = {}, {}
    for state in ("sphere", "projective"):
        mean[state] = {}
        for n in SIZES:
            x = est[(est.n == n) & (est.state == state)].estimate.to_numpy()
            mean[state][n] = float(np.exp(np.log(np.maximum(x, 1e-12)).mean())/exact_of.loc[n, state])
        ok[state] = all(1/1.35 <= v <= 1.35 for v in mean[state].values())
    d = visits[visits.n == 36].pivot_table(index="seed", columns=["replica", "state"], values="visits", fill_value=0, aggfunc="sum")
    count = lambda k, s: d[k, s] if (k, s) in d else 0*d.iloc[:, 0]
    warm = int((count(5, "sphere") > count(5, "flat")).sum())
    cold = int((count(9, "flat") > count(9, "sphere")).sum())
    return dict(H066a=dict(ratio_to_exact=mean["sphere"], passed=ok["sphere"]), H066b=dict(ratio_to_exact=mean["projective"], passed=ok["projective"]),
                H066c=dict(sphere_wins_warm=warm, flat_wins_cold=cold, passed=warm >= 5 and cold == 6))


def controls():
    found = surfaces()
    count = {n-2: sum(c == 2 for _, _, c in v) for n, v in found.items()}
    for n, want in enumerate(OEIS, 6):
        if n >= 8 and count.get(n, 0) != want-(n % 4 == 2):
            raise ValueError((n, count.get(n, 0), want))
    if abs(BETAS[5]-1.96) > .01:
        raise ValueError("Temperature grid")


def main(workers=10):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows = []
    try:
        controls()
        with ProcessPoolExecutor(workers, initializer=full_speed) as pool:
            table = pool.map(exact, range(22, 37, 2))
            for part in pool.map(ladder, [(n, s) for n in SIZES[::-1] for s in SEEDS]):
                rows += part
                if time.perf_counter()-start > 4800:
                    raise TimeoutError("Budget exceeded")
            table = pd.DataFrame(list(table))
        visits = pd.DataFrame(rows)
        summary = decide(visits, table)
        visits.to_csv(OUT/"visits.csv", index=False)
        table.to_csv(OUT/"exact.csv", index=False)
        estimates(visits).to_csv(OUT/"estimates.csv", index=False)
        print(json.dumps(summary))
        summary.update(elapsed_seconds=time.perf_counter()-start, provenance=collect_provenance())
        (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT/"partial.csv", index=False)
        raise


if __name__ == "__main__":
    main()
