"""Swap order and joint endpoints at matched attempts (frozen at dadf6ef)."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import sys
import time

for var in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[var] = "1"

import networkx as nx
import numpy as np
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/EXP-070b"))
from run_exp070b import base, edges, exchange, interval, metrics

OUT = ROOT / "results/EXP-070c"


def start(n, seed):
    rng = np.random.default_rng(np.random.SeedSequence([70072, 153, 1, n, seed]))
    while True:
        g = nx.erdos_renyi_graph(n, 4.5 / (n - 1), seed=int(rng.integers(1, 2**31 - 1)))
        if nx.is_connected(g):
            return nx.to_numpy_array(g, dtype=np.int8), rng.choice(np.array([-1, 1], np.int8), n)


ARMS = ("alt", "fix", "off")


def order(arm, r, k):
    return edges(0 if arm == "fix" else r, k)


def trajectory(n, seed, arm):
    assert arm in ARMS
    A, S = start(n, seed)
    rng = np.random.default_rng(np.random.SeedSequence([70072, 153, 2, n, seed]))
    cfg = base.HREMD_CONFIGS[n]
    lams = cfg["lams"]
    k = len(lams)
    R = cfg["rounds_main"] + cfg["rounds_deep"]
    data = dict(A0=A, S0=S,
                graphs=np.empty((R, k, (n*n + 7)//8), np.uint8),
                spins=np.empty((R, k, n), np.int8),
                seeds=np.empty((R, k), np.uint64),
                uniforms=np.empty((R, k - 1)),
                swaps=np.empty((R, k - 1), bool))
    for key in ("M", "W", "F", "ids", "proposals", "accepted"):
        data[key] = np.empty((R, k), np.int32)
    reps = []
    ids = list(range(k))
    for _ in range(k):
        a = A.copy()
        a2, adj, deg, km, sk2, sc, _ = base._compute_full_state(a)
        reps.append([S[None, :].copy(), a, a2, adj, deg, km, float(sk2), int(sc)])
    for r in range(R):
        main = r < cfg["rounds_main"]
        steps = cfg["steps_main" if main else "steps_deep"]
        p2, p3 = (0.20, 0.35) if main else (0.14, 0.26)
        temp = base.HREMD_T0_MAIN if r < R - cfg["rounds_deep"]//2 else base.HREMD_T0_COOL
        data["ids"][r] = ids
        hs = []
        for i, lam in enumerate(lams):
            rs = rng.integers(1, 2**62, dtype=np.uint64)
            data["seeds"][r, i] = rs
            rep = reps[i]
            sk2, sc, pr, ac, _ = base._run_stage_unified_local_numba(
                *rep, -lam * base.J_ABS, 0., lam * base.ALPHA_W, 0., base.GAMMA, base.ETA,
                temp, steps, cfg["spin_picks"], p2, p3, rs)
            rep[6:8] = float(sk2), int(sc)
            data["graphs"][r, i] = np.packbits(rep[1])
            data["spins"][r, i] = rep[0][0]
            m, w, f, h = metrics(rep[1], rep[0], rep[4])
            hs.append(h)
            for key, value in zip(("M", "W", "F", "proposals", "accepted"), (m, w, f, pr, ac)):
                data[key][r, i] = value
        data["uniforms"][r] = rng.random(k - 1)
        for i in order(arm, r, k):
            u = data["uniforms"][r, i]
            take = exchange(temp, lams[i], lams[i+1], hs[i], hs[i+1], u) and arm != "off"
            data["swaps"][r, i] = take
            if take:
                for seq in (reps, hs, ids):
                    seq[i], seq[i+1] = seq[i+1], seq[i]
    return data


def clean(m, f):
    return bool(m == 0 and f == 0)


def observations(data, arm):
    rounds, k = data["ids"].shape
    phase = [1] + [0]*(k-1)
    trips = arrivals = repairs = 0
    ids = list(range(k))
    for r in range(rounds):
        if not np.array_equal(ids, data["ids"][r]):
            raise ValueError("Broken path")
        pos = list(range(k))
        good = (data["M"][r] == 0) & (data["F"][r] == 0)
        for i in order(arm, r, k):
            if not data["swaps"][r, i]:
                continue
            if i == 0 and good[pos[1]]:
                arrivals += 1
                repairs += int(not good[pos[0]])
            for seq in (pos, ids):
                seq[i], seq[i+1] = seq[i+1], seq[i]
            if i == 0:
                trips += int(phase[ids[0]] == 2)
                phase[ids[0]] = 1
            if i == k - 2 and phase[ids[-1]] == 1:
                phase[ids[-1]] = 2
    return dict(final_M=int(data["M"][-1, pos[0]]), final_F=int(data["F"][-1, pos[0]]),
                arrivals=arrivals, repairs=repairs, trips=trips)


def comparison(deltas):
    wins = sum(d > 0 for d in deltas)
    losses = sum(d < 0 for d in deltas)
    d = wins + losses
    p = float(binomtest(wins, d, alternative="greater").pvalue) if d else 1.
    return dict(wins=wins, losses=losses, ties=len(deltas)-d, p=p, win_ci=interval(wins, d))


def summarize(runs):
    def endpoint(row):
        return int(clean(row["final_M"], row["final_F"]))

    sizes = {}
    for size in (36, 48, "pooled"):
        groups = {}
        for v in runs:
            if size in (v["n"], "pooled"):
                groups.setdefault((v["n"], v["seed"]), {})[v["arm"]] = v
        sizes[str(size)] = dict(
            H105a=comparison([g["fix"]["trips"] - g["alt"]["trips"] for g in groups.values()]),
            H105b=comparison([endpoint(g["alt"]) - endpoint(g["off"]) for g in groups.values()]))

    def passed(h):
        return sizes["pooled"][h]["p"] <= .025 and all(
            sizes[s][h]["wins"] > sizes[s][h]["losses"] for s in ("36", "48"))

    return dict(runs=runs, sizes=sizes, H105a=passed("H105a"), H105b=passed("H105b"))


def record(job):
    n, seed, arm = job
    data = trajectory(*job)
    row = observations(data, arm)
    if arm == "off" and (row["arrivals"] or row["trips"]):
        raise ValueError("Movement in disabled arm")
    with (OUT / f"{n}_{seed}_{arm}.npz").open("xb") as f:
        np.savez_compressed(f, **data)
    return dict(n=n, seed=seed, arm=arm, **row)


if __name__ == "__main__":
    start_time = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    jobs = [(n, j, arm) for n in (36, 48) for j in range(8) for arm in ARMS]
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = []
        for run in pool.map(record, jobs):
            rows.append(run)
            print(len(rows), run, flush=True)
    report = summarize(rows)
    report["seconds"] = time.perf_counter() - start_time
    with (OUT / "summary.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print(report["sizes"], report["seconds"])
