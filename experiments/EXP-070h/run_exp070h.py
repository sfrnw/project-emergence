"""Offer order under network-dependent exchange, following the walker from slot five."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/EXP-070e"))
import run_exp070e as engine
import numpy as np

OUT = ROOT / "results/EXP-070h"
ARMS = ("FIX", "ALT")
START = 5


def edges(first, k):
    return [i for parity in (first, 1 - first) for i in range(parity, k - 1, 2)]


def order(arm, r, k):
    """Zero-based round 65 is the first late exchange. Both orders start odd there."""
    return edges(1 if arm == "FIX" else r % 2, k)


def advance_late(state, arm):
    """Run the unchanged engine with ordinary acceptance and a chosen offer order."""
    usual = engine.order
    engine.order = lambda _, r, k: order(arm, r, k)
    try:
        engine.advance(state, 65, 75, "A")
    finally:
        engine.order = usual


def split(n, seed):
    state = engine.initialize(n, seed)
    engine.advance(state, 0, 65, "O")
    pair = engine.fork(state)
    for arm, branch in zip(ARMS, pair):
        advance_late(branch, arm)
    a, b = pair[0][0], pair[1][0]
    for key in a:
        # Exchanges agree through round 66 and local updates through round 67.
        stop = None if key in ("A0", "S0", "seeds", "uniforms") else 66 if key == "swaps" else 67
        if not np.array_equal(a[key][:stop], b[key][:stop]):
            raise ValueError(f"Schedules differ too early in {key}")
    return a, b


def observe(data, arm):
    """Follow every walker through each half sweep of the last ten exchange rounds."""
    good = (data["M"] == 0) & (data["F"] == 0)
    k = good.shape[1]
    ids = [int(v) for v in data["ids"][65]]
    origin = {w: slot for slot, w in enumerate(ids)}
    first = [None] * k
    first[0] = 65
    closest = START
    quality = []
    for r in range(65, 75):
        if not np.array_equal(data["ids"][r], ids):
            raise ValueError("Broken walker history")
        source = list(range(k))
        for i in order(arm, r, k):
            if not data["swaps"][r, i]:
                continue
            for seq in (ids, source):
                seq[i], seq[i+1] = seq[i+1], seq[i]
            for slot in (i, i+1):
                if origin[ids[slot]] == START:
                    closest = min(closest, slot)
            if i == 0 and first[origin[ids[0]]] is None:
                first[origin[ids[0]]] = r + 1
        quality.append(int(good[r, source[0]]))
    # The starting occupant is present from the beginning and has no arrival round.
    first[0] = None
    return dict(first=first, visited=int(first[START] is not None), closest=closest,
                post=quality, count=sum(quality))


def summarize(rows):
    pairs = {}
    for row in rows:
        group = pairs.setdefault((row["n"], row["seed"]), {})
        if row["arm"] in group:
            raise ValueError("Duplicate schedule")
        group[row["arm"]] = row
    sizes = {}
    for size in (36, 48, "pooled"):
        chosen = [p for (n, _), p in pairs.items() if size in (n, "pooled")]
        row = engine.comparison([p["FIX"]["visited"] - p["ALT"]["visited"] for p in chosen])
        for arm in ARMS:
            name = arm.lower()
            row[name + "_visits"] = sum(p[arm]["visited"] for p in chosen)
            row[name + "_quality"] = sum(p[arm]["count"] for p in chosen) / (10*len(chosen))
        row["n_pairs"] = len(chosen)
        sizes[str(size)] = row
    passed = sizes["pooled"]["p"] <= .05 and all(sizes[s]["wins"] > sizes[s]["losses"] for s in ("36", "48"))
    return dict(runs=rows, sizes=sizes, H110a=bool(passed))


def record(job):
    n, j = job
    rows = []
    for arm, data in zip(ARMS, split(n, j)):
        stats = observe(data, arm)
        with (OUT / f"{n}_{j}_{arm}.npz").open("xb") as f:
            np.savez_compressed(f, **data)
        rows.append(dict(n=n, seed=j, arm=arm, **stats))
    return rows


if __name__ == "__main__":
    begin = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows = []
    with ProcessPoolExecutor(max_workers=3, initializer=engine.full_speed) as pool:
        for pair in pool.map(record, [(n, j) for n in (36, 48) for j in range(48, 64)]):
            rows.extend(pair)
            print(len(rows), "paths", flush=True)
    report = summarize(rows)
    report["seconds"] = time.perf_counter() - begin
    with (OUT / "summary.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print(report["H110a"], report["sizes"], report["seconds"])
