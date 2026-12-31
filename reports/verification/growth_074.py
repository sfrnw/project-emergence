"""Replay one start of EXP-074 with short and with long cooling, with snapshots for the notebook film.

The pair is the first start whose short run stays open and whose long run closes. Final links must equal the archive.
"""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"src"), str(ROOT/"experiments/EXP-074"), str(ROOT/"experiments/EXP-048")]
import run_exp074 as study


def replay(job):
    import run_exp048 as law
    arm, n, patience, name, j, start, seed = job
    stages = law.build_burgers_8w_schedule()
    law.build_burgers_8w_schedule = lambda: [(s, t, k*patience*n//64, p, q) for s, t, k, p, q in stages]
    rng = np.random.default_rng(start)
    A0 = law.make_initial_connected_er(n, rng)
    S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(law.Q_SPINS, n))
    rule = next(a for a in law.ARMS if a[0] == name)
    _, A, _, film = law._run_single_job((*rule, n, j, A0, S0, seed, True))
    if (A != np.load(ROOT/"results/EXP-074/graphs.npz")[f"A_{arm}_{j}"]).any():
        raise ValueError("The replay differs from the archive")
    frames = film if isinstance(film, list) else film["frames"]
    return dict(arm=arm, start=j, n=n, frames=[{k: f[k] for k in ("stage", "step", "T", "edges", "edge_flat", "spin0")} for f in frames])


def main():
    runs = json.loads((ROOT/"results/EXP-074/summary.json").read_text(encoding="utf-8"))["runs"]
    j = next(i for i in range(24) if runs["long"][i]["closed"] and not runs["short"][i]["closed"])
    jobs = [q for q in study.plan() if q[4] == j and q[0] in ("short", "long")]
    with ProcessPoolExecutor(2) as pool:
        panels = list(pool.map(replay, jobs))
    (ROOT/"reports/verification/growth_074.json").write_text(json.dumps(panels, separators=(",", ":"))+"\n", encoding="utf-8")
    for p in panels:
        print(p["arm"], j, [f["stage"] for f in p["frames"]], [round(float(np.mean(f["edge_flat"])), 2) for f in p["frames"]])


if __name__ == "__main__":
    main()
