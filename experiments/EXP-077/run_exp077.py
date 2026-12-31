"""EXP-077. The shapes of first perfect sheets against a census without free numbers. See SPECIFICATION.md."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-075"), str(ROOT/"experiments/EXP-048"), str(ROOT/"reports/verification"), str(ROOT/"research/astra/A01"), str(ROOT/"src")]
OUT = ROOT/"results/EXP-077"
T, BLOCK = .43, 50_000
SIZES = {64: (240, 200_000_000), 100: (200, 400_000_000)}
BANDS = {64: .15, 100: .12}


def plan():
    return [(n, j, *q.spawn(2)) for (n, (count, _)), s in zip(SIZES.items(), np.random.SeedSequence([77077, 353]).spawn(2)) for j, q in enumerate(s.spawn(count))]


def grow(job):
    from check_071 import flat
    from emergence import fast_growth
    from emergence.compute import full_speed
    import run_exp075 as slow
    full_speed()
    n, j, start, later = job
    kept = OUT/"parts"/f"{n}_{j}.npz"
    if kept.exists():
        with np.load(kept) as z:
            return z["A"], int(z["closed"]), float(z["seconds"])
    begin, net, closed = time.perf_counter(), slow.Growth(n, start, later, True), -1
    state = [net.A2, net.adj, net.deg, net.k, net.k2, net.c]
    for b in range(1, SIZES[n][1]//BLOCK+1):
        state[4], state[5], _, _, net.rng = fast_growth.run(net.S, net.A, *state, -3., 10., 7.5, 2., T, BLOCK, .005, .96, np.uint64(net.rng))
        if net.bent() == 0 and flat(net.A.astype(int)):
            closed = b*BLOCK
            break
    seconds = time.perf_counter()-begin
    np.savez_compressed(kept.with_suffix(".tmp.npz"), A=net.A, closed=closed, seconds=seconds)
    kept.with_suffix(".tmp.npz").replace(kept)
    return net.A, closed, seconds


def census(n):
    """Every two-colorable closed flat surface with n dots: key, kind, loop and the three laws."""
    import census as a01
    decks = sorted((d for d in a01.candidates(n) if d.admissible and d.bipartite), key=lambda d: d.key)
    kinds = Counter(d.kind for d in decks)
    weights = dict(counting=[1/d.aut for d in decks], shapes=[1.]*len(decks), kinds=[1/kinds[d.kind] for d in decks])
    return [d.key for d in decks], [d.kind for d in decks], np.array([d.systole for d in decks]), {k: np.array(w)/sum(w) for k, w in weights.items()}


def compare(n, keys, rng):
    names, _, loops, law = census(n)
    count = Counter(keys)
    if set(count)-set(names):
        raise ValueError(f"Shapes outside the census: {set(count)-set(names)}")
    x, m, p = np.array([count[k] for k in names]), len(keys), law["counting"]
    by_loop = {int(v): [int(x[loops == v].sum()), float(m*p[loops == v].sum())] for v in sorted(set(loops))}
    distance = sum(abs(a-b) for a, b in by_loop.values())/2/m if m else 1.
    lead = {k: float((x*np.log(p/law[k])).sum()) for k in ("shapes", "kinds")}
    chi = lambda q: ((q-m*p)**2/(m*p)).sum(-1)
    value = float((np.concatenate([chi(rng.multinomial(m, p, 10_000)) for _ in range(10)]) >= chi(x)-1e-9).mean()) if m else 1.
    return dict(sheets=m, loops=by_loop, distance=float(distance), lead=lead, p=value, shapes={k: [int(a), float(m*b)] for k, a, b in zip(names, x, p)},
                passed=bool(m >= 100 and distance <= BANDS[n] and min(lead.values()) >= 5))


def main():
    begin = time.perf_counter()
    if (OUT/"summary.json").exists():
        raise FileExistsError("EXP-077 is finished")
    (OUT/"parts").mkdir(parents=True, exist_ok=True)
    from surface import classify
    jobs = plan()
    order = sorted(range(len(jobs)), key=lambda i: -jobs[i][0])
    with ProcessPoolExecutor(15) as pool:
        done = dict(zip(order, pool.map(grow, [jobs[i] for i in order])))
    runs, rng, saved = {n: [] for n in SIZES}, np.random.default_rng(np.random.SeedSequence([77077, 354])), {}
    for i, (n, j, *_) in enumerate(jobs):
        A, closed, seconds = done[i]
        saved[f"A_{n}_{j}"] = A
        runs[n].append(dict(run=j, closed=closed if closed > 0 else None, shape=classify(nx.from_numpy_array(A)).key if closed > 0 else None, seconds=seconds))
    np.savez_compressed(OUT/"graphs.npz", **saved)
    result = {n: compare(n, [r["shape"] for r in runs[n] if r["closed"]], rng) for n in SIZES}
    report = dict(H118a=result[100]["passed"], H118b=result[64]["passed"], result=result, runs=runs, seconds=time.perf_counter()-begin)
    (OUT/"summary.json").write_text(json.dumps(report, indent=1)+"\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "runs"}))


if __name__ == "__main__":
    main()
