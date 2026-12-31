"""EXP-075. A hot start, then one temperature until the sheet closes. See SPECIFICATION.md."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

import networkx as nx
import numpy as np
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-048"), str(ROOT/"reports/verification"), str(ROOT/"src")]
OUT = ROOT/"results/EXP-075"
T, BLOCK, AFTER = .43, 50_000, 5_000_000
ARMS = dict(moving=(100, 36, 120_000_000), fixed=(100, 36, 120_000_000), large=(144, 24, 200_000_000))


def plan():
    """Moving and fixed share the starting links of number j. Every run has its own later stream."""
    links, later = np.random.SeedSequence([75075, 347]).spawn(2)
    small, large = links.spawn(2)
    first = dict(moving=small.spawn(36), fixed=np.random.SeedSequence([75075, 347]).spawn(2)[0].spawn(2)[0].spawn(36), large=large.spawn(24))
    return [(arm, j, first[arm][j], q) for (arm, (_, count, _)), s in zip(ARMS.items(), later.spawn(3)) for j, q in enumerate(s.spawn(count))]


class Growth:
    """The compiled law of EXP-048 with its full state. Fixed signs switch both kinds of sign update off."""

    def __init__(self, n, start, later, fixed):
        import run_exp048 as law
        self.law, self.fixed = law, fixed
        rng = np.random.default_rng(later)
        self.A = law.make_initial_connected_er(n, np.random.default_rng(start))
        signs = rng.permutation(np.repeat([-1, 1], n//2)) if fixed else rng.choice([-1, 1], size=n)
        self.S = signs.astype(np.int8)[None]
        self.rng = np.uint64(int(rng.integers(1, 2**63-1)))
        self.A2, self.adj, self.deg, self.k, self.k2, self.c = law._compute_full_state(self.A)
        for label, t, steps, p, q in law.build_burgers_8w_schedule():
            if label.startswith("p0"):
                self.run(t, steps*n//64, p, q)

    def run(self, t, steps, p=.005, q=.96):
        picks, wolff = (0, 0) if self.fixed else (4, 80)
        self.k2, self.c, _, _, self.rng = self.law._run_stage_numba(self.S, self.A, self.A2, self.adj, self.deg, self.k, self.k2, self.c,
                                                                    -3., 0., 10., 7.5, 2., t, steps, picks, wolff, p, q, np.uint64(self.rng))

    def bent(self):
        u, v = np.nonzero(np.triu(self.A))
        return float((abs(self.k[u, v]) > 1e-9).mean())


def grow(job):
    from check_071 import flat
    from emergence.compute import full_speed
    full_speed()
    arm, j, start, later = job
    n, _, limit = ARMS[arm]
    kept = OUT/"parts"/f"{arm}_{j}.npz"
    if kept.exists():
        with np.load(kept) as z:
            return {k: z[k] for k in z.files}
    begin, net, trace, closed, after = time.perf_counter(), Growth(n, start, later, arm == "fixed"), [], -1, []
    for b in range(1, limit//BLOCK+1):
        net.run(T, BLOCK)
        bent = net.bent()
        if b % 20 == 0:
            trace.append(bent)
        if bent == 0 and flat(net.A.astype(int)):
            closed = b*BLOCK
            break
    A, S = net.A.copy(), net.S.copy()
    if closed > 0:
        for _ in range(AFTER//BLOCK):
            net.run(T, BLOCK)
            after.append(net.bent())
    out = dict(A=A, S=S, last=net.A, closed=closed, trace=np.array(trace, np.float32), after=np.array(after), seconds=time.perf_counter()-begin)
    np.savez_compressed(kept.with_suffix(".tmp.npz"), **out)
    kept.with_suffix(".tmp.npz").replace(kept)
    return out


def rate(times, limit):
    """Closures per million steps with an exact Poisson interval. Open runs count their full limit."""
    k, total = sum(t > 0 for t in times), sum(t if t > 0 else limit for t in times)/1e6
    return [k/total, chi2.ppf(.025, 2*k)/2/total if k else 0., chi2.ppf(.975, 2*k+2)/2/total]


def logrank(a, b, limit):
    """Two-sided log-rank p for two arms censored at one limit."""
    x = [t if t > 0 else np.inf for t in a]
    y = [t if t > 0 else np.inf for t in b]
    gap = var = 0.
    for t in sorted({q for q in x+y if q <= limit}):
        n1, n2 = sum(q >= t for q in x), sum(q >= t for q in y)
        d1, d = x.count(t), x.count(t)+y.count(t)
        n = n1+n2
        gap += d1-d*n1/n
        var += d*n1*n2*(n-d)/(n*n*(n-1)) if n > 1 else 0
    return float(chi2.sf(gap**2/var, 1)) if var else 1.


def judge(times, after):
    count = {a: sum(t > 0 for t in q) for a, q in times.items()}
    calm = [float(np.mean(q)) <= .02 for q in after]
    return dict(closed=count, stable=[sum(calm), len(calm)], H116a=count["moving"] >= 4, H116b=count["fixed"] >= 4, H116c=count["large"] >= 1,
                H116d=len(calm) >= 5 and sum(calm) >= .9*len(calm))


def main():
    begin = time.perf_counter()
    if (OUT/"summary.json").exists():
        raise FileExistsError("EXP-075 is finished")
    (OUT/"parts").mkdir(parents=True, exist_ok=True)
    jobs = plan()
    order = sorted(range(len(jobs)), key=lambda i: -ARMS[jobs[i][0]][2])
    with ProcessPoolExecutor(16) as pool:
        done = dict(zip(order, pool.map(grow, [jobs[i] for i in order])))
    times, after, runs, saved = {a: [] for a in ARMS}, [], {a: [] for a in ARMS}, {}
    for i, (arm, j, *_) in enumerate(jobs):
        r = done[i]
        closed, A = int(r["closed"]), r["A"]
        times[arm].append(closed)
        if closed > 0:
            after.append(r["after"])
        for key in ("A", "S", "trace", "after"):
            saved[f"{key}_{arm}_{j}"] = r[key]
        saved[f"last_{arm}_{j}"] = r["last"]
        runs[arm].append(dict(start=j, closed=closed if closed > 0 else None, lowest=float(min(r["trace"], default=0)), after=float(np.mean(r["after"])) if closed > 0 else None,
                              links=int(A.sum()//2), odd=int((A.sum(1) != 4).sum()), two_colorable=nx.is_bipartite(nx.from_numpy_array(A)), seconds=float(r["seconds"])))
    np.savez_compressed(OUT/"runs.npz", **saved)
    report = dict(temperature=T, limits={a: q[2] for a, q in ARMS.items()}, **judge(times, after), rates={a: rate(times[a], ARMS[a][2]) for a in ARMS},
                  logrank=logrank(times["moving"], times["fixed"], ARMS["moving"][2]), runs=runs, seconds=time.perf_counter()-begin)
    (OUT/"summary.json").write_text(json.dumps(report, indent=1)+"\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "runs"}))


if __name__ == "__main__":
    main()
