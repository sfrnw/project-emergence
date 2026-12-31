"""Independent check of EXP-075. Surfaces, statistics and gates are computed anew from the stored files.

Five closed runs, the quickest of each arm first, are repeated from their seeds with a separate driver
until they close, and must give the same links, signs and step. The compiled law of EXP-048 is shared.
"""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import networkx as nx
import numpy as np
from scipy.stats import CensoredData, logrank, poisson

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"reports/verification"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
from check_071 import distances, flat
from check_074 import oriented

DATA = ROOT/"results/EXP-075"
ARMS = dict(moving=(100, 36, 120e6), fixed=(100, 36, 120e6), large=(144, 24, 200e6))


def check(ok, *what):
    if not ok:
        raise ValueError(" ".join(map(str, what)))


def loop(A):
    """Shortest closed walk that no sequence of squares can shrink, found on the unrolled sheet."""
    n, near = len(A), [np.flatnonzero(r) for r in A]
    best = 99
    for v in range(n):
        a = near[v][0]
        straight = next(w for w in near[v] if w != a and (A[a] & A[w]).sum() == 1)
        b = next(w for w in near[v] if w not in (a, straight))
        for side in (b, next(w for w in near[v] if w not in (a, straight, b))):
            place, todo = {(0, 0): v, (1, 0): a, (0, 1): side}, []
            reach = 19
            for i in range(reach):
                for j in range(reach-i):
                    if (i, j) in place:
                        continue
                    if i and j:
                        u, w, back = place[i-1, j], place[i, j-1], place[i-1, j-1]
                        place[i, j] = next(q for q in np.flatnonzero(A[u] & A[w]) if q != back)
                    else:
                        one, two = ((i-1, 0), (i-2, 0)) if j == 0 else ((0, j-1), (0, j-2))
                        u, back = place[one], place[two]
                        place[i, j] = next(q for q in near[u] if q != back and (A[q] & A[back]).sum() == 1)
            best = min([best]+[i+j for (i, j), q in place.items() if q == v and i+j])
    return best


def replay(job):
    import run_exp048 as law
    from emergence.compute import full_speed
    full_speed()
    arm, j, closed = job
    n = ARMS[arm][0]
    group = dict(moving=(0,), fixed=(0,), large=(1,))[arm]
    start = np.random.SeedSequence([75075, 347], spawn_key=(0, *group, j))
    later = np.random.default_rng(np.random.SeedSequence([75075, 347], spawn_key=(1, list(ARMS).index(arm), j)))
    A = law.make_initial_connected_er(n, np.random.default_rng(start))
    S = (later.permutation(np.repeat([-1, 1], n//2)) if arm == "fixed" else later.choice([-1, 1], size=n)).astype(np.int8).reshape(1, n)
    state = np.uint64(int(later.integers(1, 2**63-1)))
    A2, adj, deg, k, k2, c = law._compute_full_state(A)
    stages = [(t, 14000*n//64, .5, .35) for t in (4.5, 2., 1.25, 1., .84, .7, .56)]+[(.43, 50_000, .005, .96)]*(closed//50_000)
    for i, (t, steps, p, q) in enumerate(stages):
        k2, c, _, _, state = law._run_stage_numba(S, A, A2, adj, deg, k, k2, c, -3., 0., 10., 7.5, 2., t, steps, 0 if arm == "fixed" else 4, 0 if arm == "fixed" else 80, p, q, np.uint64(state))
        if 6 < i < len(stages)-1 and abs(k[A.astype(bool)]).max() < 1e-9 and flat(A.astype(int)):
            return A, S, i
    return A, S, len(stages)-1


def main():
    report, z = json.loads((DATA/"summary.json").read_text(encoding="utf-8")), np.load(DATA/"runs.npz")
    times, calm, shapes, bank = {}, [], {}, []
    for arm, (n, count, limit) in ARMS.items():
        check(len(report["runs"][arm]) == count, "count", arm)
        times[arm] = []
        shapes[arm] = []
        for j, note in enumerate(report["runs"][arm]):
            A, S, last = (z[f"{k}_{arm}_{j}"].astype(int) for k in ("A", "S", "last"))
            check(A.shape == (n, n) and (A == A.T).all() and not A.diagonal().any() and set(np.unique(S)) == {-1, 1} and (distances(A) >= 0).all(), "links", arm, j)
            fine, t = flat(A), note["closed"]
            check(fine == (t is not None) and note["start"] == j and note["links"] == A.sum()//2 and note["odd"] == (A.sum(1) != 4).sum()
                  and note["two_colorable"] == nx.is_bipartite(nx.from_numpy_array(A)), "record", arm, j)
            trace, after = z[f"trace_{arm}_{j}"], z[f"after_{arm}_{j}"]
            times[arm].append(t if t else np.inf)
            if t:
                check(t % 50_000 == 0 and t <= limit and len(after) == 100 and len(trace) == t//1_000_000, "times", arm, j)
                calm.append(after.mean())
                G = nx.from_numpy_array(A)
                if not any(nx.is_isomorphic(G, H) for H in shapes[arm]):
                    shapes[arm].append(G)
                bank.append((arm, j, t, "torus" if oriented(A) else "Klein bottle", loop(A), round(float(after.mean()), 4), bool(flat(last))))
            else:
                check(len(trace) == limit/1e6 and len(after) == 0 and (A == last).all(), "open", arm, j)
            if arm == "fixed":
                check(S.sum() == 0, "signs", j)
    closed = {a: int(np.isfinite(t).sum()) for a, t in times.items()}
    check(closed == report["closed"], "closed", closed)
    for arm, t in times.items():
        total, k = np.minimum(t, ARMS[arm][2]).sum()/1e6, closed[arm]
        mean, low, high = report["rates"][arm]
        check(abs(mean-k/total) < 1e-12 and abs(poisson.cdf(k, high*total)-.025) < 1e-9 and (k == 0 or abs(poisson.sf(k-1, low*total)-.025) < 1e-9), "rate", arm)
    data = [CensoredData.right_censored(np.minimum(times[a], 120e6+1), np.isinf(times[a])) for a in ("moving", "fixed")]
    check(abs(logrank(*data).pvalue-report["logrank"]) < 1e-9, "logrank")
    good = sum(q <= .02 for q in calm)
    gates = [closed["moving"] >= 4, closed["fixed"] >= 4, closed["large"] >= 1, len(calm) >= 5 and good/len(calm) >= .9]
    check(gates == [report[k] for k in ("H116a", "H116b", "H116c", "H116d")], "gates", gates)
    quick = sorted((q[:3] for q in bank), key=lambda q: q[2])
    chosen = [next(q for q in quick if q[0] == a) for a in ARMS if closed[a]]
    chosen += [q for q in quick if q not in chosen][:5-len(chosen)]
    with ProcessPoolExecutor(5) as pool:
        for (arm, j, t), (A, S, blocks) in zip(chosen, pool.map(replay, chosen)):
            check(blocks == 6+t//50_000 and (A == z[f"A_{arm}_{j}"]).all() and (S == z[f"S_{arm}_{j}"]).all(), "replay", arm, j, blocks)
    print(json.dumps(dict(closed=closed, distinct={a: len(v) for a, v in shapes.items()}, stable=[good, len(calm)], logrank=report["logrank"], gates=[bool(g) for g in gates], replayed=chosen, bank=bank), default=int))


if __name__ == "__main__":
    main()
