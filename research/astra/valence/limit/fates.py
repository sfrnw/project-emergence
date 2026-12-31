"""One temperature, two sizes, two starts, with the project's own growth law and fixed signs. See SPECIFICATION.md, L4.

Usage: fates.py workers. Every finished run is kept in fates/. Sheets start as the square torus (12 by 12 dots) or, at
48 dots, as the 6 by 8 torus. Hot starts follow the seven opening stages of EXP-075."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE), str(ROOT/"experiments/EXP-075"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
T, LOOK = .5, 100_000
PLAN = [(n, start, j) for n, count in ((144, 12), (48, 8)) for start in ("sheet", "hot") for j in range(count)]
LIMIT = {48: 100_000_000, 144: 400_000_000}


def job(key):
    n, start, j = key
    path = HERE/"fates"/f"{n}_{start}_{j}.npz"
    if path.exists():
        return key
    from emergence.compute import full_speed
    full_speed()
    import run_exp075 as study
    from emergence import fast_growth
    from foam import State, torus
    first, later = np.random.SeedSequence([98002, n, start == "hot", j]).spawn(2)
    net = study.Growth(n, first, later, True)
    if start == "sheet":
        net.A = torus(*((6, 8) if n == 48 else (12, 12))).astype(net.A.dtype)
        net.S = (1-2*State(net.A).side).astype(np.int8)[None]
        net.A2, net.adj, net.deg, net.k, net.k2, net.c = net.law._compute_full_state(net.A)
    bent = []
    for _ in range(LIMIT[n]//LOOK):
        net.k2, net.c, _, _, net.rng = fast_growth.run(net.S, net.A, net.A2, net.adj, net.deg, net.k, net.k2, net.c, -3., 10., 7.5, 2., T, LOOK, .005, .96, np.uint64(net.rng))
        bent.append(net.bent())
    path.parent.mkdir(exist_ok=True)
    np.savez_compressed(path, bent=np.array(bent, np.float32), A=np.packbits(net.A[np.triu_indices(n, 1)] > 0))
    return key


def judge():
    out = {}
    for n, start in ((48, "sheet"), (48, "hot"), (144, "sheet"), (144, "hot")):
        runs = []
        for _, _, j in (k for k in PLAN if k[:2] == (n, start)):
            with np.load(HERE/"fates"/f"{n}_{start}_{j}.npz") as z:
                b = z["bent"]
            lost = b > .05
            row = np.convolve(lost, np.ones(10), "valid") == 10
            gone = int(np.argmax(row)) if row.any() else None
            runs.append(dict(time_in_sheet=float((b[len(b)//2:] == 0).mean()), ends_as_sheet=bool((b[-10:] <= .05).any()),
                             dissolved=None if gone is None or start == "hot" else (gone+1)*LOOK, last=float(b[-10:].mean()),
                             closed_again=None if gone is None or start == "hot" else bool((b[gone:] == 0).any())))
        out[f"{n} {start}"] = runs
    small = [np.mean([r["time_in_sheet"] for r in out[f"48 {s}"]]) for s in ("sheet", "hot")]
    lost = [r for r in out["144 sheet"] if r["dissolved"]]
    out["L4"] = dict(small=small, hot_ending_as_sheets=sum(r["ends_as_sheet"] for r in out["144 hot"]), dissolved=len(lost), closed_again=sum(r["closed_again"] for r in lost))
    q = out["L4"]
    q["passed"] = bool(min(small) >= .7 and q["hot_ending_as_sheets"] <= 1 and q["dissolved"] >= 6 and q["closed_again"] == 0)
    (HERE/"fates.json").write_text(json.dumps(out, indent=1)+"\n", encoding="utf-8")
    print(json.dumps(q, indent=1))


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as pool:
        for k in pool.map(job, PLAN):
            print(k, flush=True)
    judge()
