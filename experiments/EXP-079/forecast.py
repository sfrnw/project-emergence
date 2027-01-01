"""EXP-079 rate estimates, power and predeclared tests of first-closure counts."""
from emergence.compute import full_speed
full_speed()

from collections import Counter
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from scipy.special import xlogy
from scipy.stats import beta

from emergence.provenance import collect_provenance, save_json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"results/EXP-079"
DRAWS = 199999


def write_once(path, data):
    if path.exists():
        raise FileExistsError(path)
    save_json(path, data)


def normalize(x):
    return x/x.sum(axis=-1, keepdims=True)


def interval(k, trials):
    return [float(beta.ppf(.025, k, trials-k+1)) if k else 0.,
            float(beta.ppf(.975, k+1, trials-k)) if k < trials else 1.]


def read_exit_data():
    from doors import decks
    pilot, exits, forecast = [], [], {}
    for n in (64, 100):
        records, success = [], []
        for i, d in enumerate(decks(n)):
            for t in (50, 43):
                base = json.loads((ROOT/"tmp/pilot"/f"{n}_{i}_{t}.json").read_text())
                assert base["key"] == d.key and len(base["rows"]) == (32 if t == 43 else 8)
                pilot.append(base)
            a = sum(base["mass"].values())
            trials = (2048 if n == 64 else 4096)*(4 if a > 5e-6 else 1)
            rows = []
            for j in range(trials//512):
                record = json.loads((ROOT/"tmp/exits"/f"{n}_{i}_43_{j}.json").read_text())
                assert (record["key"], record["n"], record["index"], record["t"]) == (d.key, n, i, 43)
                assert record["offset"] == len(rows) and record["mass"] == base["mass"]
                assert all(r[2] is not None for r in record["rows"])
                rows.extend(record["rows"])
                exits.append(record)
            assert len(rows) == trials
            outcomes = Counter(r[2] for r in rows)
            k = outcomes["D"]
            success.append(np.array([r[2] == "D" for r in rows]))
            records.append(dict(key=d.key, aut=d.aut, mass=a, trials=trials, hits=k,
                                conversions=trials-k-outcomes[d.key], outcomes=dict(outcomes),
                                rate=a*k/trials, ci=(a*np.array(interval(k, trials))).tolist(),
                                estimate=a*(k+.5)/(trials+1)))
        trials, aut, mass, est = (np.array([r[k] for r in records]) for k in ("trials", "aut", "mass", "estimate"))
        p, w = normalize(est/aut), normalize(mass/aut)
        K = int(.85*min(trials/w))
        selected = np.random.default_rng([79079, 3, n]).multinomial(K, w)
        synthetic = None if (selected > trials).any() else [int(y[:m].sum()) for y, m in zip(success, selected)]
        forecast[n] = dict(records=records, p=p.tolist(), K=K, selected=selected.tolist(), synthetic=synthetic)
    return pilot, exits, forecast


def laws(n, f):
    dev = json.loads((ROOT/"results/EXP-077/summary.json").read_text())["result"][str(n)]["shapes"]
    counts = np.array([dev[r["key"]][0] for r in f["records"]])
    aut = np.array([r["aut"] for r in f["records"]])
    return dict(doors=np.array(f["p"]), counting=normalize(1./aut), equal=normalize(np.ones(len(aut))),
                empirical=normalize(counts)), normalize(counts+.5)


def stats(x, p, alt):
    expected = x.sum(axis=-1, keepdims=True)*p
    return (2*xlogy(x, x/expected).sum(-1), x @ np.log(alt/p))


def tails(x, p, alt, rng, draws=DRAWS):
    observed = stats(x, p, alt)
    hits = np.zeros(2, int)
    for start in range(0, draws, 10000):
        samples = rng.multinomial(int(x.sum()), p, min(draws-start, 10000))
        for i, v in enumerate(stats(samples, p, alt)):
            hits[i] += np.count_nonzero(v >= observed[i]-1e-9)
    return dict(values=list(map(float, observed)), exceed=hits.tolist(), p=((1+hits)/(1+draws)).tolist(),
                mc95=[interval(int(h), draws) for h in hits])


def power(n, f, m):
    law, alt = laws(n, f)
    p = law["doors"]
    rng = np.random.default_rng([79079, 4, n, m])
    nulls = [np.sort(a) for a in stats(rng.multinomial(m, p, 49999), p, alt)]
    report = {}
    for label, q in law.items():
        x = rng.multinomial(m, q, 10000)
        fail = np.array([np.searchsorted(a, s-1e-9) >= 49375 for a, s in zip(nulls, stats(x, p, alt))])
        leads = np.array([x @ np.log(p/law[r]) for r in ("counting", "equal")])
        report[label] = dict(deviance=float(fail[0].mean()), directional=float(fail[1].mean()),
                             reject=float(fail.any(0).mean()), lead_both=float((leads.min(0)>0).mean()),
                             survive_and_lead=float(((leads.min(0)>0) & ~fail.any(0)).mean()))
    return report


def evaluate(n, x, f):
    rng = np.random.default_rng([79079, 5, n])
    law, alt = laws(n, f)
    p = law["doors"]
    if not x.sum():
        return dict(counts=x.tolist(), status="no closures")
    tests = {k: tails(x, law[k], alt, rng) for k in ("doors", "counting", "equal")}
    for d in tests.values():
        d["reject"] = min(d["p"]) <= .0125
    check = None
    if f["synthetic"] is not None and sum(f["synthetic"]):
        scores = np.log(alt/law["counting"])
        pool = x+np.array(f["synthetic"])
        above = 0
        for start in range(0, DRAWS, 10000):
            sample = rng.multivariate_hypergeometric(pool, int(x.sum()), min(10000, DRAWS-start))
            above += int(np.count_nonzero(sample @ scores >= x @ scores-1e-9))
        check = dict(value=float(x @ scores), exceed=above, p=(above+1)/(DRAWS+1), mc95=interval(above, DRAWS))
    y, m, c = (np.array([r[k] for r in f["records"]]) for k in ("hits", "trials", "mass"))
    posterior = normalize(rng.beta(y+.5, m-y+.5, size=(20000, len(x))) * c * law["counting"])
    leads = {k: dict(point=float(x @ np.log(p/law[k])),
                     posterior=np.quantile(np.log(posterior/law[k]) @ x, [.025,.5,.975]).tolist())
             for k in ("counting", "equal")}
    return dict(counts=x.tolist(), tests=tests, permutation=check, leads=leads)


def main():
    pilot, exits, forecast = read_exit_data()
    power_grid = {n: {m: power(n, forecast[n], m) for m in grid}
                  for n, grid in [(64, [40, 60, 80, 100, 120, 160, 200]), (100, [8, 12, 16, 24, 32, 48, 64, 96, 128])]}
    write_once(OUT/"pilot.json", pilot)
    pauses = {path.stem: json.loads(path.read_text()) for path in sorted((ROOT/"tmp/exits").glob("*.paused"))}
    for k, partial in pauses.items():
        rows = json.loads((ROOT/"tmp/exits"/(k+".json")).read_text())["rows"]
        end = len(partial)-1
        assert partial[:end] == rows[:end] and partial[end][:2] == rows[end][:2]
        assert partial[end][2:] == [None, 2000000] and rows[end][3] > 2000000
    write_once(OUT/"pauses.json", pauses)
    with (OUT/"exits.json.gz").open("xb") as target:
        target.write(gzip.compress(json.dumps(exits, separators=(",", ":")).encode(), mtime=0))
    write_once(OUT/"forecast.json", forecast)
    write_once(OUT/"power.json", power_grid)
    write_once(OUT/"environment.json", collect_provenance())
    for n, block in power_grid.items():
        print(n, "hits", sum(r["hits"] for r in forecast[n]["records"]), "synthetic", sum(forecast[n]["synthetic"]))
        for m, r in block.items():
            print(m, *(round(a["reject"], 4) for a in r.values()), r["doors"]["survive_and_lead"])


if __name__ == "__main__":
    main()
