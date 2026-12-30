"""Pre-offer eligibility and marked walker tracing. Frozen protocol e456677."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/EXP-070e"))
import run_exp070e as engine
import numpy as np

OUT = ROOT / "results/EXP-070f"


def observe(data):
    good = (data["M"] == 0) & (data["F"] == 0)
    ids = list(map(int, data["ids"][65]))
    marks = {ids[i]: i for i in np.flatnonzero(good[65])}
    eligible = bool(not good[65, 0] and marks)
    reached = delivered = identical = False
    post, occupants = [], []
    marked_count = 0
    first_id = first_round = None
    for r in range(65, 75):
        if not np.array_equal(data["ids"][r], ids):
            raise ValueError("Broken path")
        pos = list(range(len(ids)))
        for i in engine.order("alt", r, len(ids)):
            if not data["swaps"][r, i]:
                continue
            for seq in (pos, ids):
                seq[i], seq[i+1] = seq[i+1], seq[i]
            if i == 0 and ids[0] in marks:
                reached = True
                if good[r, pos[0]]:
                    delivered = True
                    original = marks[ids[0]]
                    identical |= all(data[k][65, original].tobytes() == data[k][r, pos[0]].tobytes()
                                     for k in ("graphs", "spins"))
        hit = int(good[r, pos[0]])
        post.append(hit)
        occupants.append(ids[0])
        if hit:
            marked_count += int(ids[0] in marks)
            if first_id is None:
                first_id, first_round = ids[0], r + 1
    return dict(eligible=eligible, marked=sorted(marks), post=post, occupants=occupants,
                count=sum(post), reached=reached, delivered=delivered, identical=identical,
                marked_count=marked_count, first_id=first_id, first_round=first_round)


def summarize(rows):
    groups = {}
    for row in rows:
        groups.setdefault((row["n"], row["seed"]), {})[row["arm"]] = row
    if len(rows) != 2 * len(groups):
        raise ValueError("Duplicate arm")
    for pair in groups.values():
        for key in ("eligible", "marked"):
            if pair["OA"][key] != pair["OO"][key]:
                raise ValueError("Inconsistent subgroup")
    sizes = {}
    for size in (36, 48, "pooled"):
        by_group = {}
        for label in ("eligible", "ineligible"):
            pairs = [p for (n, _), p in groups.items()
                     if size in (n, "pooled") and p["OA"]["eligible"] == (label == "eligible")]
            deltas = [p["OA"]["count"] - p["OO"]["count"] for p in pairs]
            row = engine.comparison(deltas)
            if label == "ineligible":
                row = {k: row[k] for k in ("wins", "losses", "ties")}
            row["n_pairs"] = len(pairs)
            for arm in ("OA", "OO"):
                row[arm.lower()+"_mean"] = (sum(p[arm]["count"] for p in pairs)/(10*len(pairs))
                                           if pairs else None)
            by_group[label] = row
        sizes[str(size)] = by_group
    core = [sizes[k]["eligible"] for k in ("36", "48")]
    passed = None
    if min(v["n_pairs"] for v in core) >= 4:
        passed = all(v["wins"] > v["losses"] for v in core) and sizes["pooled"]["eligible"]["p"] <= .05
    return dict(runs=rows, sizes=sizes, H108a=passed)


def record(job):
    n, j = job
    rows = []
    for arm, data in zip(("OA", "OO"), engine.split(n, j, "O")):
        stats = observe(data)
        if arm == "OO" and stats["reached"]:
            raise ValueError("Disabled exchanges moved a marked copy")
        with (OUT / f"{n}_{j}_{arm}.npz").open("xb") as f:
            np.savez_compressed(f, **data)
        rows.append(dict(n=n, seed=j, arm=arm, **stats))
    return rows


if __name__ == "__main__":
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    jobs = [(n, j) for n in (36, 48) for j in range(32, 48)]
    rows = []
    with ProcessPoolExecutor(max_workers=3, initializer=engine.full_speed) as pool:
        for pair in pool.map(record, jobs):
            rows.extend(pair)
            print(len(rows), "paths", flush=True)
    report = summarize(rows)
    report["seconds"] = time.perf_counter() - start
    with (OUT / "summary.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print(report["H108a"], report["seconds"])
