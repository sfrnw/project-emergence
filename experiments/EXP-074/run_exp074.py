"""EXP-074. The unchanged growth law with longer cooling, paired by start. See SPECIFICATION.md."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

import networkx as nx
import numpy as np
from scipy.stats import beta, binom

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
OUT = ROOT/"results/EXP-074"
MAIN, CONTROL = "local_zsw_b8w_eta20", "edge_reward_j0_ctrl"
ARMS = dict(short=(64, 1, MAIN, 24), long=(64, 8, MAIN, 24), control=(64, 8, CONTROL, 24),
            large_short=(100, 1, MAIN, 36), large_long=(100, 16, MAIN, 36))


def plan():
    """One job per network. Arms of one size share start j. Every run has its own later seed."""
    starts, later = np.random.SeedSequence([74074, 337]).spawn(2)
    first = {n: s.spawn(k) for (n, k), s in zip(((64, 24), (100, 36)), starts.spawn(2))}
    jobs = []
    for (arm, (n, patience, rule, count)), s in zip(ARMS.items(), later.spawn(len(ARMS))):
        for j, q in enumerate(s.spawn(count)):
            jobs.append((arm, n, patience, rule, j, first[n][j], int(q.generate_state(1, np.uint64)[0] >> np.uint64(1))))
    return jobs


def grow(job):
    import run_exp048 as law
    arm, n, patience, name, j, start, seed = job
    kept = OUT/"parts"/f"{arm}_{j}.npz"
    if kept.exists():
        with np.load(kept) as z:
            return z["A"], z["S"], float(z["seconds"])
    begin, base = time.perf_counter(), law.build_burgers_8w_schedule
    stages = base()
    law.build_burgers_8w_schedule = lambda: [(label, t, steps*patience*n//64, p, q) for label, t, steps, p, q in stages]
    try:
        rng = np.random.default_rng(start)
        A0 = law.make_initial_connected_er(n, rng)
        S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(law.Q_SPINS, n))
        rule = next(a for a in law.ARMS if a[0] == name)
        _, A, S, _ = law._run_single_job((*rule, n, j, A0, S0, seed, False))
    finally:
        law.build_burgers_8w_schedule = base
    A, S, seconds = A.astype(np.int8), np.asarray(S, np.int8), time.perf_counter()-begin
    np.savez_compressed(kept.with_suffix(".tmp.npz"), A=A, S=S, seconds=seconds)
    kept.with_suffix(".tmp.npz").replace(kept)
    return A, S, seconds


def describe(A):
    import run_exp048 as law
    G, k = nx.from_numpy_array(A), law._compute_full_state(A)[3]
    closed, oriented = law.classify_flat_surface_strict(A)
    bent = [e for e in G.edges if abs(k[e]) > 1e-9]
    return dict(closed=bool(closed), kind=("torus" if oriented else "Klein bottle") if closed else "", links=G.number_of_edges(), bent=len(bent),
                groups=sorted((len(c) for c in nx.connected_components(nx.Graph(bent))), reverse=True), odd=int((A.sum(1) != 4).sum()),
                two_colorable=nx.is_bipartite(G), distance=nx.average_shortest_path_length(G))


def sign_test(wins, losses):
    """One-sided exact p for wins against losses. No decided pair gives 1."""
    return float(binom.sf(wins-1, wins+losses, .5)) if wins+losses else 1.


def interval(k, n):
    return [float(beta.ppf(.025, k, n-k+1)) if k else 0., float(beta.ppf(.975, k+1, n-k)) if k < n else 1.]


def judge(runs):
    closed = {a: np.array([r["closed"] for r in runs[a]]) for a in ARMS}
    bent = {a: np.array([r["bent"] for r in runs[a]]) for a in ARMS}

    def duel(a, b):
        return int((a & ~b).sum()), int((b & ~a).sum())
    patience, rule = duel(closed["long"], closed["short"]), duel(closed["long"], closed["control"])
    fewer = int((bent["large_long"] < bent["large_short"]).sum()), int((bent["large_long"] > bent["large_short"]).sum())
    p = dict(patience=sign_test(*patience), rule=sign_test(*rule), healing=sign_test(*fewer))
    return dict(closed={a: [int(q.sum()), len(q), *interval(int(q.sum()), len(q))] for a, q in closed.items()}, pairs=dict(patience=patience, rule=rule, healing=fewer), p=p,
                H115a=bool(closed["long"].sum() >= 12 and p["patience"] <= .01), H115b=bool(closed["control"].sum() <= 2 and p["rule"] <= .01),
                H115c=bool(closed["large_long"].sum() >= 1 and p["healing"] <= .01))


def main():
    begin = time.perf_counter()
    if (OUT/"summary.json").exists():
        raise FileExistsError("EXP-074 is finished")
    (OUT/"parts").mkdir(parents=True, exist_ok=True)
    jobs = plan()
    order = sorted(range(len(jobs)), key=lambda i: -jobs[i][1]*jobs[i][2])
    with ProcessPoolExecutor(10) as pool:
        done = dict(zip(order, pool.map(grow, [jobs[i] for i in order])))
    runs = {a: [] for a in ARMS}
    for i, job in enumerate(jobs):
        runs[job[0]].append(dict(start=job[4], seconds=done[i][2], **describe(done[i][0])))
    np.savez_compressed(OUT/"graphs.npz", **{f"{key}_{job[0]}_{job[4]}": done[i][q] for i, job in enumerate(jobs) for q, key in enumerate("AS")})
    report = dict(arms={a: dict(dots=q[0], patience=q[1], rule=q[2]) for a, q in ARMS.items()}, **judge(runs), runs=runs, seconds=time.perf_counter()-begin)
    (OUT/"summary.json").write_text(json.dumps(report, indent=1)+"\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in ("runs", "arms")}))


if __name__ == "__main__":
    main()
