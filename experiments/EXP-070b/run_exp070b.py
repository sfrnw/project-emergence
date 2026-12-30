"""Equal local attempts, paired initial states, one switch controlling exchange."""
from concurrent.futures import ProcessPoolExecutor
import json
import math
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
sys.path.insert(0, str(ROOT / "experiments/EXP-070"))
import run_exp070 as base

OUT = ROOT / "results/EXP-070b"


def start(n, seed):
    rng = np.random.default_rng(np.random.SeedSequence([70071, 151, 1, n, seed]))
    while True:
        g = nx.erdos_renyi_graph(n, 4.5 / (n - 1), seed=int(rng.integers(1, 2**31 - 1)))
        if nx.is_connected(g):
            return nx.to_numpy_array(g, dtype=np.int8), rng.choice(np.array([-1, 1], np.int8), n)


def metrics(A, S, deg):
    m = int(S.sum())
    w = 2 * int(np.sum((deg.astype(np.int64) - 4)**2))
    f = int(np.sum(A * (S.T == S))) // 2
    h = base.eval_H_ws(A, S, deg)
    if h + 32 * len(A) != w + 56 * f:
        raise ValueError("Energy inconsistent with integer decomposition")
    return m, w, f, h


def edges(r, k):
    for par in (r % 2, 1 - r % 2):
        yield from range(par, k - 1, 2)


def exchange(temp, a, b, x, y, u):
    log_ratio = base.lambda_hremd_swap_log_accept(temp, a, b, x, y)
    return log_ratio >= 0 or u < math.exp(log_ratio)


def trajectory(n, seed, arm):
    assert arm in ("on", "off")
    A, S = start(n, seed)
    rng = np.random.default_rng(np.random.SeedSequence([70071, 151, 2, n, seed]))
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
        for i in edges(r, k):
            u = rng.random()
            data["uniforms"][r, i] = u
            take = exchange(temp, lams[i], lams[i+1], hs[i], hs[i+1], u) and arm == "on"
            data["swaps"][r, i] = take
            if take:
                for seq in (reps, hs, ids):
                    seq[i], seq[i+1] = seq[i+1], seq[i]
    return data


def observations(data):
    """A qualifying tag is reset after any cold visit or failed local observation."""
    R, k = data["M"].shape
    phase = [1] + [0]*(k-1)
    trips = 0
    delivered = supplied = False
    ids = list(range(k))
    for r in range(R):
        assert np.array_equal(ids, data["ids"][r])
        pos = list(range(k))
        good = (data["M"][r] == 0) & (data["W"][r] <= 8) & (data["F"][r] == 0)
        supplied |= bool(good[1:].any())
        for i in edges(r, k):
            if not data["swaps"][r, i]:
                continue
            for seq in (pos, ids):
                seq[i], seq[i+1] = seq[i+1], seq[i]
            if i == 0:
                # The incoming state was outside zero after this local update.
                delivered |= bool(good[pos[0]])
                trips += int(phase[ids[0]] == 2)
                phase[ids[0]] = 1
            if i == k - 2 and phase[ids[-1]] == 1:
                phase[ids[-1]] = 2
    return dict(final_M=int(data["M"][-1, pos[0]]), supply=supplied, delivery=delivered, trips=trips)


def interval(x, n):
    return list(binomtest(x, n).proportion_ci()) if n else [0., 1.]


def summarize(runs):
    sizes = {}
    for size in (36, 48, "pooled"):
        pairs = {(v["n"], v["seed"]): {} for v in runs if size in (v["n"], "pooled")}
        for v in runs:
            if size in (v["n"], "pooled"):
                pairs[v["n"], v["seed"]][v["arm"]] = v
        diffs = [(p["on"]["final_M"] == 0) - (p["off"]["final_M"] == 0) for p in pairs.values()]
        wins, losses = diffs.count(1), diffs.count(-1)
        d = wins + losses
        row = dict(wins=wins, losses=losses, ties=diffs.count(0),
                   p=binomtest(wins, d, alternative="greater").pvalue if d else 1.,
                   win_ci=interval(wins, d))
        for key in ("supply", "delivery"):
            row[key] = sum(p["on"][key] for p in pairs.values())
            row[key+"_ci"] = interval(row[key], len(pairs))
        sizes[str(size)] = row
    core = [sizes["36"], sizes["48"]]
    return dict(runs=runs, sizes=sizes,
                H104a=all(s["wins"] > s["losses"] for s in core) and sizes["pooled"]["p"] <= .05,
                H104b=all(s["supply"] >= 6 and s["delivery"] >= 4 for s in core))


def record(job):
    n, seed, arm = job
    data = trajectory(*job)
    row = observations(data)
    if arm == "off" and (row["delivery"] or row["trips"]):
        raise ValueError("Movement in disabled arm")
    with (OUT / f"{n}_{seed}_{arm}.npz").open("xb") as f:
        np.savez_compressed(f, **data)
    return dict(n=n, seed=seed, arm=arm, **row)


if __name__ == "__main__":
    start_time = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    jobs = [(n, j, arm) for n in (36, 48) for j in range(8) for arm in ("on", "off")]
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
