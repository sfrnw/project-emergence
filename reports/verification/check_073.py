"""Independent check of EXP-073. No import from the experiment.

Recomputes estimates, intervals, gates and geometry from the stored files with other numerical
methods. Repeats the growth of one network per size. Simulates all grown networks and the
three-dimensional rival of equal size again with the simulator of the EXP-072 reviewer.
"""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

import networkx as nx
import numpy as np
from numpy.polynomial import Polynomial

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"reports/verification"), str(ROOT/"src"), str(ROOT/"experiments/EXP-048")]
import rivals_072 as other

DATA = ROOT/"results/EXP-073"
T = np.array([.70, .76, .82, .88, .94, 1., 1.06])
WINDOW = slice(2, 7)


def check(ok, *what):
    if not ok:
        raise ValueError(" ".join(map(str, what)))


def reduce(m, n):
    m2, m4 = m[..., 1].mean(-1), m[..., 2].mean(-1)
    return 1-m4/m2**2/3, np.log(n*m2)


def table(a, b, n0, n1, t=T):
    """Rows (t*, y, U*) from per-network U and ln X, each a pair with axes (network, rule, t)."""
    out = []
    for r in range(3):
        U0, X0, U1, X1 = (q[:, r].mean(0) for q in (*a, *b))
        f = Polynomial.fit(t, U1-U0, 4)
        z = [v.real for v in f.roots() if abs(v.imag) < 1e-9 and t[0] <= v.real <= t[-1] and f.deriv()(v.real) > 0]
        out.append([z[0], Polynomial.fit(t, (X1-X0)/np.log(n1/n0), 4)(z[0]), Polynomial.fit(t, (U0+U1)/2, 4)(z[0])] if len(z) == 1 else [np.nan]*3)
    return np.array(out)


def same(a, b, tol=3e-5):
    return np.allclose(np.array(a, float), np.array(b, float), atol=tol, rtol=0, equal_nan=True)


def regrow(job):
    import run_exp048 as law
    n, j, a, b = job
    stages = law.build_burgers_8w_schedule()
    law.build_burgers_8w_schedule = lambda: [(s[0], s[1], int(np.floor(s[2]*n/64)), s[3], s[4]) for s in stages]
    rng = np.random.default_rng(a)
    A0 = law.make_initial_connected_er(n, rng)
    S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(law.Q_SPINS, n))
    arm = [q for q in law.ARMS if q[0] == "local_zsw_b8w_eta20"][0]
    return law._run_single_job((*arm, n, j, A0, S0, b, False))[1]


def rerun(job):
    from emergence.compute import full_speed
    full_speed()
    A, seed = job
    order = other.order(A)
    A = A[np.ix_(order, order)]
    degree = A.sum(1)
    near = np.zeros((len(A), degree.max()), int)
    for i, row in enumerate(A):
        near[i, :degree[i]] = np.flatnonzero(row)
    return np.array([[other.run(near, degree, r, other.K[r]*t, 8000, 1500, seed+50*r+i, r == 1) for i, t in enumerate(T[WINDOW])] for r in range(3)])


def main():
    report = json.loads((DATA/"summary.json").read_text(encoding="utf-8"))
    graphs, twins, stored = (np.load(DATA/f"{q}.npz") for q in ("graphs", "twins", "moments"))
    m = stored["moments"]
    check(m.shape == (184, 3, 7, 8, 3) and np.isfinite(m).all() and (m > 0).all() and (m <= 1).all(), "moments")
    check(len(np.unique(stored["seeds"])) == 184*21, "seeds")
    nets = {n: [graphs[f"A_{n}_{j}"].astype(int) for j in range(36)] for n in (64, 144)}
    for n, group in nets.items():
        for j, A in enumerate(group):
            B, G = twins[f"A_{n}_{j}"].astype(int), nx.from_numpy_array(A)
            H = nx.from_numpy_array(B)
            check((A == A.T).all() and (B == B.T).all() and not A.diagonal().any() and not B.diagonal().any(), "links", n, j)
            check(nx.is_connected(G) and nx.is_connected(H) and (A.sum(0) == B.sum(0)).all(), "twin", n, j)
            note = report["networks"][(n == 144)*36+j]
            check((note["n"], note["seed"], note["links"]) == (n, j, G.number_of_edges()), "record", n, j)
            check(abs(nx.average_shortest_path_length(G)-note["distance"]) < 1e-12, "distance", n, j)
            near = [np.mean([len(nx.single_source_shortest_path_length(G, v, r)) for v in G]) for r in (1, 2, 3)]
            check(np.allclose(near, note["within"]), "ball", n, j)
    each = [reduce(m[k*36:(k+1)*36], n) for k, n in enumerate((64, 144, 64, 144))]
    est, twin = table(each[0], each[1], 64, 144), table(each[2], each[3], 64, 144)
    check(same(est, report["estimate"]) and same(twin, report["twin"]), "estimate", est, twin)
    sizes = [54, 64, 72, 128, 144, 150, 160, 64, 144, 144]
    solid = [reduce(m[144+4*i:148+4*i], n) for i, n in enumerate(sizes)]
    rivals = np.array([[table(solid[i], solid[j], sizes[i], sizes[j]) for j in range(3, 7)] for i in range(3)])
    check(same(rivals, report["rivals"]) and same([table(solid[7], solid[k], 64, 144) for k in (8, 9)], report["flat"]), "lattices")
    rng = np.random.default_rng(9)

    def low(a, b, rounds=3000):
        q = [table([v[i] for v in a], [v[j] for v in b], 64, 144) for i, j in
             zip(rng.integers(len(a[0]), size=(rounds, len(a[0]))), rng.integers(len(b[0]), size=(rounds, len(b[0]))))]
        return np.nanpercentile(q, 2.5, axis=0)
    base = low(each[0], each[1])
    check(abs(base-report["low"]).max() < .006, "interval", base, report["low"])

    def gate_a(p, lo):
        return bool(not np.isnan(p).any() and (abs(p[:, 1]-.875) <= .06).all() and (lo[:, 1] > np.nanmax(rivals[..., 1], axis=(0, 1))).all()
                    and all(np.isnan(b) or a > b for a, b in zip(lo[:, 1], twin[:, 1])))
    a = gate_a(est, np.array(report["low"]))
    b = bool((abs(est[:, 2]-.611) <= .05).all() and all(np.isnan(v) or lo > v for bar in (rivals[1, 1], twin) for lo, v in zip(np.array(report["low"])[:, 2], bar[:, 2])))
    old = [z[k].astype(int) for f in ("EXP-046/final_graphs.npz", "EXP-048/final_graphs.npz", "EXP-071/graphs.npz") for z in [np.load(ROOT/"results"/f)] for k in z.files if k.startswith("A_")]
    kept = []
    for n, group in nets.items():
        seen, first = {}, []
        for i, A in enumerate([q for q in old if len(q) == n]+group):
            G = nx.from_numpy_array(A)
            tag = (tuple(np.round(np.linalg.eigvalsh(A), 6)+0.), tuple(sorted(nx.triangles(G).values())))
            if not any(nx.is_isomorphic(G, H) for H in seen.get(tag, [])):
                seen.setdefault(tag, []).append(G)
                first.append(i-sum(len(q) == n for q in old))
        kept.append([i for i in first if i >= 0])
    c = False
    if min(map(len, kept)) >= 3:
        check(report["fresh"]["kept"] == kept, "distinct shapes")
        f = [[v[k] for v in q] for q, k in zip(each[:2], kept)]
        p = table(*f, 64, 144)
        check(same(p, report["fresh"]["estimate"]), "distinct estimate")
        lo = low(*f)
        check(abs(lo-report["fresh"]["low"]).max() < .008, "distinct interval")
        c = gate_a(p, np.array(report["fresh"]["low"])) and bool((abs(p[:, 2]-.611) <= .05).all())
    check([a, b, c] == [report[k] for k in ("H114a", "H114b", "H114c")], "gates", a, b, c)

    root = np.random.SeedSequence([73073, 331]).spawn(4)[0]
    starts, seeds = root.spawn(72), root.spawn(72)
    jobs = [(n, 0, starts[i], int(seeds[i].generate_state(1, np.uint64)[0] >> np.uint64(1))) for n, i in ((64, 0), (144, 36))]
    lattice = [[other.dia(*q).astype(int)]*6 for q in ((2, 4, 4), (3, 4, 6))]
    work = [(A, 1000*i+3) for i, A in enumerate(nets[64]+nets[144]+lattice[0]+lattice[1])]
    with ProcessPoolExecutor(12) as pool:
        again = pool.map(regrow, jobs)
        fresh = np.array(list(pool.map(rerun, work)))
        for (n, *_), A in zip(jobs, again):
            check((A == nets[n][0]).all(), "growth", n)
    worst, news = 0, []
    parts = (slice(0, 36), slice(36, 72), slice(72, 78), slice(78, 84))
    for part, old_m, n in zip(parts, (m[:36], m[36:72], m[148:152], m[160:164]), (64, 144, 64, 144)):
        q, p = reduce(fresh[part], n), reduce(old_m[:, :, WINDOW], n)
        news.append(q)
        for x, y in zip(q, p):
            if len(x) == 36:
                d = x-y
                z = abs(d.mean(0))/(d.std(0, ddof=1)/6)
            else:
                z = abs(x.mean(0)-y.mean(0))/np.sqrt(x.var(0, ddof=1)/len(x)+y.var(0, ddof=1)/len(y))
                z = z/2
            worst = max(worst, z.max())
    check(worst < 5, "simulations disagree", worst)
    second = [table(news[k], news[k+1], 64, 144, T[WINDOW]).round(3).tolist() for k in (0, 2)]
    print(json.dumps(dict(gates=[a, b, c], estimate=est.round(4).tolist(), hardest=np.nanmax(rivals, axis=(0, 1)).round(4).tolist(), distinct=list(map(len, kept)),
                          new_simulation=second[0], new_diamond=second[1], worst_z=round(float(worst), 2))))


if __name__ == "__main__":
    main()
