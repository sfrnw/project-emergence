"""EXP-017 crystallization of random graphs into closed surfaces. Frozen design in SPECIFICATION.md."""
import json
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"src"), str(ROOT/"experiments/EXP-016")]
import patch as p
from emergence.compute import full_speed
from emergence.provenance import collect_provenance

t, f = p.t, p.t.f
OUT = ROOT/"results/EXP-017"
RULES = {"two-square": np.array([1., .5, 0., 1., 2.]), "curvature": np.array([1., .5, 0., 0., 0.])}
ARMS = [("two-square", 80, 12, 3_000_000), ("two-square", 64, 24, 3_000_000), ("two-square", 48, 24, 3_000_000),
        ("curvature", 48, 24, 3_000_000), ("two-square", 36, 24, 1_000_000)]
BETA, CHECK = np.array([3.2]), 500


def name(nb):
    """Family and width of a zero-energy graph. Chains are recognized by an edge in three squares."""
    surface = t.surface(nb)
    return surface if surface else ("chain", 0)


def crystallize(job):
    rule, n, seed, limit = job
    level = RULES[rule]
    rng = np.random.default_rng([845, n, seed, list(RULES).index(rule)])
    nb = f.start(n, 4, seed)
    f.anneal(nb, np.ones(1), 200, int(rng.integers(2**32)), level, True)
    done, low, path = 0, np.inf, []
    while done < limit:
        e = float(f.anneal(nb, BETA, CHECK, int(rng.integers(2**32)), level, True)[0, 0])
        done += CHECK
        if e < low:
            low = e
            path.append((done, e, nb.astype(np.uint8).copy()))
        if e < 1e-9:
            break
    family, width = name(nb) if e < 1e-9 else ("none", 0)
    row = dict(rule=rule, n=n, seed=seed, reached=e < 1e-9, sweeps=done, lowest=low, last=e, family=family, width=int(width),
               block=p.score(nb)[0])
    return row, path


def decide(df):
    sizes = {(r, n): k for r, n, k, _ in ARMS}
    if df.groupby(["rule", "n"]).seed.nunique().to_dict() != sizes or len(df) != sum(sizes.values()):
        raise ValueError("Incomplete runs")
    get = lambda n, rule="two-square": df[(df.rule == rule) & (df.n == n)]
    hit = {n: int(get(n).reached.sum()) for n in (36, 48, 64, 80)}
    good = df[(df.rule == "two-square") & df.reached].family.isin(["torus", "klein"]).all()
    median = {n: float(np.sort(np.where(get(n).reached, get(n).sweeps, np.inf))[len(get(n))//2-1:len(get(n))//2+1].mean()) for n in (36, 48, 64)}
    ratio = median[64]/median[48]
    big = get(64)[get(64).reached]
    wide = int((big.width >= 8).sum())
    plain = get(48, "curvature")
    plain = plain[plain.reached]
    chains = int((plain.family == "chain").sum())
    ci = lambda k, n: list(binomtest(int(k), int(n)).proportion_ci()) if n else None
    show = lambda x: x if np.isfinite(x) else None
    return dict(H064a=dict(reached=hit, all_surfaces=bool(good), ci={n: ci(hit[n], len(get(n))) for n in hit},
                           passed=hit[36] >= 22 and hit[48] >= 18 and bool(good)),
                H064b=dict(reached=hit[64], passed=hit[64] >= 10),
                H064c=dict(median={n: show(m) for n, m in median.items()}, ratio=show(ratio), passed=bool(np.isfinite(median[48]) and ratio >= 3)),
                H064d=dict(wide=wide, total=len(big), ci=ci(wide, len(big)), passed=len(big) > 0 and wide >= .7*len(big)),
                H064e=dict(chains=chains, total=len(plain), ci=ci(chains, len(plain)), passed=len(plain) > 0 and chains >= .25*len(plain)))


def main(workers=10):
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows, store = [], {}
    try:
        jobs = [(r, n, 6000+k, limit) for r, n, count, limit in ARMS for k in range(count)]
        with ProcessPoolExecutor(workers, initializer=full_speed) as pool:
            for row, path in pool.map(crystallize, jobs):
                rows.append(row)
                key = f"{row['rule']}_{row['n']}_{row['seed']}"
                store[key] = np.array([x[2] for x in path])
                store["when_"+key] = np.array([[x[0], x[1]] for x in path])
                if time.perf_counter()-start > 3600:
                    raise TimeoutError("Budget exceeded")
        df = pd.DataFrame(rows)
        summary = decide(df)
        df.to_csv(OUT/"decisions.csv", index=False)
        np.savez_compressed(OUT/"paths.npz", **store)
        print(json.dumps(summary))
        summary.update(elapsed_seconds=time.perf_counter()-start, provenance=collect_provenance())
        (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT/"partial.csv", index=False)
        raise


if __name__ == "__main__":
    main()
