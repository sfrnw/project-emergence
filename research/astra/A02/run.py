"""A02 preregistered gas census. One Python process, no optimizer or fitting."""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

from gas import circuits, draw, ports, route_stats, tick, trial

HERE = Path(__file__).resolve().parent
A01 = HERE.parent / "A01"
sys.path.insert(0, str(A01))
from census import SIZES, quotient
from surface import Deck

NREP = 24
FIELDS = ("E", "null_E", "C", "null_C", "forward", "backward", "damage",
          "null_forward", "null_backward", "null_damage",
          "free_forward", "free_backward", "free_damage")


def panel():
    with (A01 / "classes.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if int(r["bipartite"])]
    if len(rows) != 526 or len({r["deck"] for r in rows}) != 526:
        raise ValueError("Incomplete panel")
    return rows


def parse(key):
    kind, *params = key.split("-")
    return Deck(kind, tuple(map(int, params)))


def oracle(deck):
    a, b, c = deck.params
    if deck.kind == "torus":
        return c + math.gcd(a, b)
    if deck.kind == "diagonal":
        return math.gcd(a, b)
    f = math.gcd(2, b) if c == 0 else 0
    return a + (b+f)//2


def show_trace(p, key, index, T, expected):
    null, source, x, flip = draw(p, index, 0)
    frames = {}
    for name, pair in [("intrinsic", p.pair), ("quenched", null)]:
        f = x.copy()
        for _ in range(T):
            f = tick(f, p.rev, pair, False, True)
        z = f.copy()
        z[flip] ^= 1
        series = []
        for t in range(T+1):
            series.append(np.count_nonzero((f != z).reshape(-1, 4), axis=1).tolist())
            if t < T:
                f = tick(f, p.rev, pair, True, True)
                z = tick(z, p.rev, pair, True, True)
        col = "damage" if name == "intrinsic" else "null_damage"
        if sum(series[-1])/len(x) != expected[col]:
            raise RuntimeError("Display replay mismatch")
        frames[name] = series
    return dict(deck=key, index=index, rep=0, source=source, flip=flip,
                edges=[(u, v) for u, v in p.arc if u < v], frames=frames)


def measure(deck, idx):
    p = ports(quotient(deck))
    n = deck.n
    t, T = math.isqrt(n)//2, math.ceil(2*math.sqrt(n))
    E = route_stats(p, p.pair, t)
    C = circuits(p.rev[p.pair])
    if C != oracle(deck) or not p.active.all():
        raise RuntimeError("Deck circuit count or unique pairing failed")
    raw = []
    for rep in range(NREP):
        null, source, x, flip = draw(p, idx, rep)
        vals = [E, route_stats(p, null, t), C, circuits(p.rev[null])]
        for pair, scatter in [(p.pair, True), (null, True), (p.pair, False)]:
            vals.extend(trial(x, p.rev, pair, scatter, T, flip, p.dist[flip//4]))
        raw.append(dict(n=n, deck=deck.key, idx=idx, rep=rep, source=source,
                        particles=int(x.sum()), flip=flip, **dict(zip(FIELDS, vals))))
    return raw, p, T


def metrics(values, w):
    # values shape (..., classes, metrics), w holds normalized class weights
    avg = np.sum(values*w[:, None], axis=-2)
    E, null_E, _, _, f, b, damage, _, _, other, *_ = np.moveaxis(avg, -1, 0)
    # Nonzero gaps are >= 1/(24*4*480*10). Ignore floating noise on ties.
    rate = np.mean(values[..., 0] - values[..., 1] > 1e-12, axis=-1)
    if np.any(other <= 0):
        raise RuntimeError("Unresolved echo denominator")
    return np.stack([E-null_E, rate, f, b, np.abs(f-b), damage/other], axis=-1)


def summarize(n, meta, grid):
    weights = np.array([1/int(r["aut"]) for r in meta])
    w = weights / weights.sum()
    avg = grid.mean(axis=1)
    names = ("gain", "win_rate", "df", "db", "imbalance", "ratio")
    estimates = metrics(avg, w)
    rng = np.random.default_rng([102, 2026, n])
    samples = []
    for _ in range(40):
        ids = rng.integers(NREP, size=(50, len(meta), NREP))
        boot = grid[np.arange(len(meta))[None, :, None], ids].mean(axis=2)
        samples.append(metrics(boot, w))
    low, high = np.percentile(np.concatenate(samples), [2.5, 97.5], axis=0)
    row = dict(n=n, classes=len(meta))
    for j, name in enumerate(names):
        row[name] = estimates[j]
        row[name+"_lo"], row[name+"_hi"] = low[j], high[j]
    thresholds = [.08, .75, .05, .05, .015, .8]
    row["crossings"] = ",".join(name for name, l, u, v in zip(names, low, high, thresholds)
                                if l <= v <= u)
    row["H1"] = row["gain"] >= .08 and row["win_rate"] >= .75
    row["H2"] = row["df"] >= .05 and row["db"] >= .05 and row["imbalance"] <= .015
    row["H3"] = row["ratio"] <= .8

    groups = []
    labels = ["all"] + sorted({r["shape"] for r in meta})
    if n == 48:
        labels += ["L6", "L8"]
    for label in labels:
        select = np.array([label in ("all", r["shape"], "L"+r["systole"]) for r in meta])
        for method, weights in [("labelled", w), ("equal", np.ones(len(w)))]:
            ww = weights[select] / weights[select].sum()
            vv = avg[select]
            groups.append(dict(n=n, group=label, method=method, classes=len(vv),
                               **dict(zip(FIELDS, ww @ vv)),
                               **dict(zip(names, metrics(vv, ww)))))
    return row, groups


def write_once(name, content):
    path = HERE / name
    if path.exists():
        if path.read_text("ascii") != content:
            raise RuntimeError(f"Would change archived output {name}")
    else:
        path.write_text(content, encoding="ascii", newline="\n")


def save(name, rows):
    from io import StringIO
    out = StringIO()
    w = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    write_once(name, out.getvalue())


def main():
    rows = panel()
    trials, classes, sizes, groups = [], [], [], []
    for n in SIZES:
        meta = sorted((r for r in rows if int(r["n"]) == n), key=lambda r: r["deck"])
        vectors = []
        for idx, row in enumerate(meta):
            d = parse(row["deck"])
            runs, p, T = measure(d, idx)
            if n == 48 and idx == 0:
                trace = show_trace(p, d.key, idx, T, runs[0])
            trials.extend(runs)
            m = np.array([[r[k] for k in FIELDS] for r in runs])
            vectors.append(m)
            classes.append(dict(n=n, deck=d.key, shape=row["shape"], L=d.systole,
                                aut=d.aut, **dict(zip(FIELDS, m.mean(axis=0)))))
        status, detail = summarize(n, meta, np.array(vectors))
        sizes.append(status)
        groups.extend(detail)
        print(n, [bool(status[h]) for h in ("H1", "H2", "H3")], flush=True)
    save("replicates.csv", trials)
    save("by_class.csv", classes)
    save("by_group.csv", groups)
    save("gates.csv", sizes)
    write_once("trace.json", json.dumps(trace, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
