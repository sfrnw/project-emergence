"""Full-schedule paired spacing test, frozen at ed2e6bd."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import json
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"experiments/EXP-070h"))
import run_exp070h as h

OUT = ROOT / "results/EXP-070j"
NEW = {36: (1., .723628, .480498, .286755, .184915, .115, .072),
       48: (1., .709726, .512608, .328835, .222689, .148, .098, .066)}
ARMS = ("OLD", "NEW")
SEEDS = range(1000, 1096)


@contextmanager
def spacing(n, arm):
    """Only one arm executes at a time in each process."""
    config = h.engine.base.HREMD_CONFIGS[n]
    old = config["lams"]
    if arm not in ARMS:
        raise ValueError(arm)
    try:
        if arm == "NEW":
            config["lams"] = NEW[n]
        yield
    finally:
        config["lams"] = old


def trajectory(n, seed, arm):
    with spacing(n, arm):
        state = h.engine.initialize(n, seed)
        h.engine.advance(state, 0, 65, "O")
        h.advance_late(state, "FIX")
        return state[0]


def save(path, data):
    # Exclusive publication after compression. Unfinished files are never read.
    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False) as f:
        np.savez_compressed(f, **data)
    part = Path(f.name)
    path.hardlink_to(part)
    part.unlink()


def pair(job):
    n, seed = job
    rows = []
    shared = {}
    for arm in ARMS:
        path = OUT/f"{n}_{seed}_{arm}.npz"
        if path.exists():
            with np.load(path) as a:
                data = dict(a)
        else:
            data = trajectory(n, seed, arm)
            save(path, data)
        for key in ("A0", "S0", "seeds", "uniforms"):
            if not np.array_equal(shared.setdefault(key, data[key]), data[key]):
                raise ValueError((job, key))
        rows.append(dict(n=n, seed=seed, arm=arm, **h.observe(data, "FIX"),
                         links=data["swaps"][65:, :5].sum(0).tolist()))
    return rows


def summary(pairs):
    sizes = {}
    for n in (36, 48, "pooled"):
        chosen = [p for p in pairs if n in ("pooled", p[0]["n"])]
        row = h.engine.comparison([new["visited"]-old["visited"] for old, new in chosen])
        row["pairs"] = len(chosen)
        for i, arm in enumerate(ARMS):
            row[arm] = dict(visits=sum(p[i]["visited"] for p in chosen),
                            quality=sum(p[i]["count"] for p in chosen),
                            links=np.sum([p[i]["links"] for p in chosen], axis=0).tolist())
        sizes[str(n)] = row
    passed = sizes["pooled"]["p"] <= .05 and all(sizes[n]["wins"] > sizes[n]["losses"] for n in ("36","48"))
    return dict(sizes=sizes, H110j=passed, runs=[r for p in pairs for r in p])


if __name__ == "__main__":
    start = time.perf_counter()
    OUT.mkdir(exist_ok=True)
    target = OUT/"summary.json"
    if target.exists():
        raise FileExistsError(target)
    jobs = [(n, j) for j in SEEDS for n in NEW]
    pairs = []
    with ProcessPoolExecutor(max_workers=6, initializer=h.engine.full_speed) as pool:
        for i, result in enumerate(pool.map(pair, jobs), 1):
            pairs.append(result)
            if i % 16 == 0:
                print(i, "pairs saved", round(time.perf_counter()-start), "seconds", flush=True)
    report = summary(pairs)
    report["seconds_this_invocation"] = time.perf_counter()-start
    with target.open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=1, allow_nan=False)
        f.write("\n")
    print(report["sizes"], report["H110j"])
