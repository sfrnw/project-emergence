"""EXP-070d, frozen at b03a5a7. Reuse the exact preceding trajectory implementation."""
from concurrent.futures import ProcessPoolExecutor
from itertools import groupby
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/EXP-070c"))
import run_exp070c as dynamics
import numpy as np

OUT = ROOT / "results/EXP-070d"


def observe(pre, post, prior):
    if len(pre) != 10 or len(post) != 10:
        raise ValueError("Require ten consecutive deep rounds")
    state = prior
    last = "carried"
    events = dict(local_gains=0, local_losses=0, swap_gains=0, swap_losses=0)
    for before, after in zip(pre, post):
        for label, now in (("local", before), ("swap", after)):
            if now != state:
                events[label + ("_gains" if now else "_losses")] += 1
                if now:
                    last = label
                state = now
    longest = max((sum(g) for one, g in groupby(post) if one), default=0)
    suffix = 0
    for value in reversed(post):
        if not value:
            break
        suffix += 1
    return dict(pre=pre, post=post, count=sum(post), longest=longest,
                suffix=suffix, last=last if state else "none", **events)


def window(data, arm):
    good = (data["M"] == 0) & (data["F"] == 0)
    if len(good) != 75:
        raise ValueError("Expected 75 rounds")
    pre, post = [], []
    for r in range(64, 75):
        flags = good[r].copy()
        pre.append(int(flags[0]))
        for i in dynamics.order(arm, r, len(flags)):
            if data["swaps"][r, i]:
                flags[i], flags[i+1] = flags[i+1], flags[i]
        post.append(int(flags[0]))
    return observe(pre[1:], post[1:], post[0])


def summarize(rows):
    sizes = {}
    for size in (36, 48, "pooled"):
        groups = {}
        for v in rows:
            if size in (v["n"], "pooled"):
                groups.setdefault((v["n"], v["seed"]), {})[v["arm"]] = v["count"]
        deltas = [v["alt"] - v["off"] for v in groups.values()]
        row = dynamics.comparison(deltas)
        total = 10*len(groups)
        row["alt_mean"] = sum(v["alt"] for v in groups.values())/total
        row["off_mean"] = sum(v["off"] for v in groups.values())/total
        row["difference"] = sum(deltas)/total
        sizes[str(size)] = row
    passed = sizes["pooled"]["p"] <= .05 and all(
        sizes[key]["wins"] > sizes[key]["losses"] for key in ("36", "48"))
    return dict(runs=rows, sizes=sizes, H106a=passed)


def record(job):
    n, seed, arm = job
    data = dynamics.trajectory(n, seed, arm)
    stats = window(data, arm)
    with (OUT / f"{n}_{seed}_{arm}.npz").open("xb") as f:
        np.savez_compressed(f, **data)
    return dict(n=n, seed=seed, arm=arm, **stats)


if __name__ == "__main__":
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    jobs = [(n, j, arm) for n in (36, 48) for j in range(8, 20) for arm in ("alt", "off")]
    rows = []
    with ProcessPoolExecutor(max_workers=3) as pool:
        for row in pool.map(record, jobs):
            rows.append(row)
            print(len(rows), row["n"], row["seed"], row["arm"], flush=True)
    report = summarize(rows)
    report["seconds"] = time.perf_counter() - start
    with (OUT / "summary.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print(report["sizes"], report["H106a"], report["seconds"])
