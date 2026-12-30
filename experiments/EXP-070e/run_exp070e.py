"""Early and late interventions. Protocol 9879060."""
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/EXP-070c"))
from run_exp070c import start, base, order, metrics, exchange, comparison
from emergence.compute import full_speed
import numpy as np

OUT = ROOT / "results/EXP-070e"
ARMS = ("AA", "AO", "OA", "OO")


def initialize(n, seed):
    A, S = start(n, seed)
    rng = np.random.default_rng(np.random.SeedSequence([70072, 153, 2, n, seed]))
    cfg = base.HREMD_CONFIGS[n]
    lams = cfg["lams"]
    k = len(lams)
    R = cfg["rounds_main"] + cfg["rounds_deep"]
    data = dict(A0=A, S0=S,
                graphs=np.zeros((R, k, (n*n + 7)//8), np.uint8),
                spins=np.zeros((R, k, n), np.int8),
                seeds=np.zeros((R, k), np.uint64),
                uniforms=np.zeros((R, k - 1)),
                swaps=np.zeros((R, k - 1), bool))
    for key in ("M", "W", "F", "ids", "proposals", "accepted"):
        data[key] = np.zeros((R, k), np.int32)
    reps = []
    ids = list(range(k))
    for _ in range(k):
        a = A.copy()
        a2, adj, deg, km, sk2, sc, _ = base._compute_full_state(a)
        reps.append([S[None, :].copy(), a, a2, adj, deg, km, float(sk2), int(sc)])
    return data, reps, ids, rng


def advance(state, lo, hi, mode):
    data, reps, ids, rng = state
    n = len(data["S0"])
    cfg = base.HREMD_CONFIGS[n]
    lams = cfg["lams"]
    k = len(lams)
    R = cfg["rounds_main"] + cfg["rounds_deep"]
    for r in range(lo, hi):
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
        for i in order("alt", r, k):
            u = data["uniforms"][r, i]
            take = exchange(temp, lams[i], lams[i+1], hs[i], hs[i+1], u) and mode == "A"
            data["swaps"][r, i] = take
            if take:
                for seq in (reps, hs, ids):
                    seq[i], seq[i+1] = seq[i+1], seq[i]


def fork(state):
    """Preserve even the order in each adjacency list. No graph rebuild."""
    return deepcopy(state), deepcopy(state)


def split(n, seed, early):
    state = initialize(n, seed)
    advance(state, 0, 65, early)
    left, right = fork(state)
    advance(left, 65, 75, "A")
    advance(right, 65, 75, "O")
    for key in ("graphs", "spins", "ids", "proposals", "accepted", "M", "F", "W"):
        if not np.array_equal(left[0][key][:66], right[0][key][:66]):
            raise ValueError(f"Diverged before first late offer in {key}")
    return left[0], right[0]


def score(data):
    good = (data["M"] == 0) & (data["F"] == 0)
    post = []
    for r in range(65, 75):
        flags = good[r].copy()
        for i in order("alt", r, len(flags)):
            if data["swaps"][r, i]:
                flags[i], flags[i+1] = flags[i+1], flags[i]
        post.append(int(flags[0]))
    return post


def contrasts(groups):
    n = len(groups)
    means = {arm: sum(g[arm] for g in groups)/(10*n) for arm in ARMS}
    early = [g["AA"] + g["AO"] - g["OA"] - g["OO"] for g in groups]
    late = [g["AA"] + g["OA"] - g["AO"] - g["OO"] for g in groups]
    a = means["AA"] - means["AO"]
    o = means["OA"] - means["OO"]
    return dict(means=means, late_given_A=a, late_given_O=o, interaction=a-o,
                H107a=dict(**comparison(early), difference=sum(early)/(20*n)),
                H107b=dict(**comparison(late), difference=sum(late)/(20*n)))


def summarize(rows):
    groups = {}
    for row in rows:
        group = groups.setdefault((row["n"], row["seed"]), {})
        if row["arm"] in group:
            raise ValueError("Duplicate schedule")
        group[row["arm"]] = row["count"]
    sizes = {str(n): contrasts([v for (k, j), v in groups.items() if k == n or n == "pooled"])
             for n in (36, 48, "pooled")}
    def passed(h):
        return sizes["pooled"][h]["p"] <= .025 and all(
            sizes[s][h]["wins"] > sizes[s][h]["losses"] for s in ("36", "48"))
    return dict(runs=rows, sizes=sizes, H107a=passed("H107a"), H107b=passed("H107b"))


def record(job):
    n, j, early = job
    rows = []
    for late, data in zip("AO", split(*job)):
        arm = early + late
        post = score(data)
        with (OUT / f"{n}_{j}_{arm}.npz").open("xb") as f:
            np.savez_compressed(f, **data)
        rows.append(dict(n=n, seed=j, arm=arm, post=post, count=sum(post)))
    return rows


if __name__ == "__main__":
    start_time = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    jobs = [(n, j, early) for n in (36, 48) for j in range(20, 32) for early in "AO"]
    rows = []
    with ProcessPoolExecutor(max_workers=3, initializer=full_speed) as pool:
        for pair in pool.map(record, jobs):
            rows.extend(pair)
            print(len(rows), "paths", flush=True)
    report = summarize(rows)
    report["seconds"] = time.perf_counter() - start_time
    with (OUT / "summary.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write(chr(10))
    print(report["H107a"], report["H107b"], report["seconds"])
