"""EXP-073. Growth of order on fresh networks of 64 and 144 dots against 3D rivals. See SPECIFICATION.md."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-072"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
import run_exp072 as spins

OUT = ROOT/"results/EXP-073"
T = np.array((.70, .76, .82, .88, .94, 1., 1.06))
SWEEPS, BURN, BLOCKS, EACH, REPEAT = 100_000, 10_000, 8, 36, 4
SMALL, LARGE = [(3, 3, 3), (2, 4, 4), (3, 3, 4)], [(4, 4, 4), (3, 4, 6), (3, 5, 5), (4, 4, 5)]
FLAT = [(8, 8), (12, 12), (9, 16)]
FINE = np.linspace(T[0], T[-1], 1801)
SOLVE = np.linalg.pinv(np.vander((T-.88)/.18, 5))
DRAW = np.vander((FINE-.88)/.18, 5) @ SOLVE


def diamond(a, b, c):
    G = nx.Graph()
    for i in range(a):
        for j in range(b):
            for k in range(c):
                G.add_edges_from(((i, j, k, 0), q) for q in ((i, j, k, 1), ((i-1) % a, j, k, 1), (i, (j-1) % b, k, 1), (i, j, (k-1) % c, 1)))
    return nx.to_numpy_array(G, dtype=np.int8)


def torus(a, b):
    return nx.to_numpy_array(nx.grid_2d_graph(a, b, periodic=True), dtype=np.int8)


def grow(job):
    """The unchanged law of EXP-048 with stage lengths in proportion to the number of dots."""
    import run_exp048 as rule
    n, j, start, seed = job
    base = rule.build_burgers_8w_schedule()
    rule.build_burgers_8w_schedule = lambda: [(label, t, steps*n//64, p, q) for label, t, steps, p, q in base]
    try:
        rng = np.random.default_rng(start)
        A0 = rule.make_initial_connected_er(n, rng)
        S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(rule.Q_SPINS, n))
        arm = next(a for a in rule.ARMS if a[0] == "local_zsw_b8w_eta20")
        _, A, S, _ = rule._run_single_job((*arm, n, j, A0, S0, seed, False))
    finally:
        rule.build_burgers_8w_schedule = lambda: base
    curvature = rule._compute_full_state(A)[3]
    u, v = np.nonzero(np.triu(A))
    return A.astype(np.int8), np.asarray(S, np.int8), float((abs(curvature[u, v]) < 1e-9).mean()), bool(rule.classify_flat_surface_strict(A)[0])


def measure(job):
    from emergence.compute import full_speed
    full_speed()
    A, seeds = job
    net = spins.pack(A)
    return np.array([[spins.chain(*net, r, spins.K[r]*t, BURN, SWEEPS, BLOCKS, seeds[r, i]) for i, t in enumerate(T)] for r in range(3)])


def shape(A):
    G = nx.from_numpy_array(A)
    d = np.array([[row[v] for v in range(len(A))] for _, row in sorted(nx.all_pairs_shortest_path_length(G))])
    n = len(A)
    return [float(d.sum()/(n*(n-1)))]+[float((d <= r).sum()/n) for r in (1, 2, 3)]


def points(U0, X0, U1, X1, ratio):
    """Rows (t*, y, U*) for each rule from size means with axes (..., rule, t)."""
    gap, slope, middle = ((q @ DRAW.T) for q in (U1-U0, (X1-X0)/np.log(ratio), (U0+U1)/2))
    up = (gap[..., :-1] < 0) & (gap[..., 1:] >= 0)
    i = up.argmax(-1)[..., None]
    a, b = np.take_along_axis(gap, i, -1), np.take_along_axis(gap, i+1, -1)
    with np.errstate(divide="ignore", invalid="ignore"):
        w = -a/(b-a)
    def at(q):
        return (np.take_along_axis(q, i, -1)*(1-w)+np.take_along_axis(q, i+1, -1)*w)[..., 0]
    out = np.stack([at(np.broadcast_to(FINE, gap.shape)), at(slope), at(middle)], -1)
    out[up.sum(-1) != 1] = np.nan
    return out


def pair(a, b, n0, n1, weights=None):
    """Point estimate from moments of two groups of networks, with optional weights per network."""
    means = []
    for k, (m, n) in enumerate(((a, n0), (b, n1))):
        U, X = spins.curves(m, n)
        w = np.full(len(U), 1/len(U)) if weights is None else weights[k]
        means += [np.tensordot(w, U, 1), np.tensordot(w, X, 1)]
    return points(*means, n1/n0)


def resample(a, b, n0, n1, rng, rounds=20_000):
    w = [rng.multinomial(len(m), np.full(len(m), 1/len(m)), rounds)/len(m) for m in (a, b)]
    return np.concatenate([pair(a, b, n0, n1, (w[0][k:k+1000], w[1][k:k+1000])) for k in range(0, rounds, 1000)])


def above(low, bars):
    """True where the lower limit exceeds every defined bar."""
    return bool((np.isnan(bars) | (low > bars)).all())


def judge(est, low, solid, equal, twin):
    ok = not np.isnan(est).any()
    return dict(
        H114a=bool(ok and (abs(est[:, 1]-.875) <= .06).all()) and above(low[:, 1], solid[..., 1]) and above(low[:, 1], twin[:, 1]),
        H114b=bool(ok and (abs(est[:, 2]-.611) <= .05).all()) and above(low[:, 2], equal[:, 2]) and above(low[:, 2], twin[:, 2]))


def kinds(graphs, known):
    """Index of the first copy of each graph absent from the known list."""
    def key(A):
        d = [tuple(np.bincount(row)) for row in np.rint(distance(A)).astype(int)]
        return tuple(sorted(d))
    def distance(A):
        n, d = len(A), np.full(A.shape, -1)
        reach, r = np.eye(n, dtype=bool), 0
        while (d < 0).any():
            d[(d < 0) & reach] = r
            reach, r = reach @ A.astype(bool) | reach, r+1
        return d
    seen, first = {}, []
    for A in known:
        seen.setdefault(key(A), []).append(nx.from_numpy_array(A))
    for i, A in enumerate(graphs):
        G, box = nx.from_numpy_array(A), seen.setdefault(key(A), [])
        if not any(nx.vf2pp_is_isomorphic(G, H) for H in box):
            box.append(G)
            first.append(i)
    return first


def older(n):
    out = [z[k] for name in ("EXP-046/final_graphs.npz", "EXP-048/final_graphs.npz", "EXP-071/graphs.npz")
           for z in [np.load(ROOT/"results"/name)] for k in z.files if k.startswith("A_")]
    return [A.astype(np.int8) for A in out if len(A) == n]


def main():
    begin = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    grown_seed, twin_seed, chain_seed, boot_seed = np.random.SeedSequence([73073, 331]).spawn(4)
    names = [(n, j) for n in (64, 144) for j in range(EACH)]
    plan = [(n, j, a, int(b.generate_state(1, np.uint64)[0] >> np.uint64(1))) for (n, j), a, b in
            zip(names, grown_seed.spawn(len(names)), grown_seed.spawn(len(names)))]
    with ProcessPoolExecutor(12) as pool:
        # Large networks first keeps the workers busy to the end.
        order = sorted(range(len(plan)), key=lambda i: -plan[i][0])
        done = dict(zip(order, pool.map(grow, [plan[i] for i in order])))
    made = [done[i] for i in range(len(plan))]
    grown = [q[0] for q in made]
    np.savez_compressed(OUT/"graphs.npz", **{f"{k}_{n}_{j}": q[i] for (n, j), q in zip(names, made) for i, k in enumerate("AS")})
    twins = [spins.shuffled(A, np.random.default_rng(s)) for A, s in zip(grown, twin_seed.spawn(len(grown)))]
    np.savez_compressed(OUT/"twins.npz", **{f"A_{n}_{j}": A for (n, j), A in zip(names, twins)})
    lattices = [diamond(*q) for q in SMALL+LARGE]+[torus(*q) for q in FLAT]
    nets = grown+twins+[A for A in lattices for _ in range(REPEAT)]
    seeds = chain_seed.generate_state(len(nets)*3*len(T), np.uint64).reshape(len(nets), 3, len(T))
    if len(np.unique(seeds)) != seeds.size or (seeds == 0).any():
        raise ValueError("chain seeds")
    spins.chain(*spins.pack(lattices[0]), 0, .4, 1, 8, 8, 1)
    with ProcessPoolExecutor(12) as pool:
        moments = np.array(list(pool.map(measure, zip(nets, seeds))))
    np.savez_compressed(OUT/"moments.npz", moments=moments, seeds=seeds)
    g64, g144, t64, t144 = (moments[k*EACH:(k+1)*EACH] for k in range(4))
    solid = moments[4*EACH:].reshape(len(lattices), REPEAT, 3, len(T), BLOCKS, 3)
    size = [len(A) for A in lattices]
    est, twin = pair(g64, g144, 64, 144), pair(t64, t144, 64, 144)
    rng = np.random.default_rng(boot_seed)
    boot = resample(g64, g144, 64, 144, rng)
    low, high = np.nanpercentile(boot, 2.5, axis=0), np.nanpercentile(boot, 97.5, axis=0)
    rivals = np.array([[pair(solid[i], solid[3+j], size[i], size[3+j]) for j in range(4)] for i in range(3)])
    gates = judge(est, low, rivals, rivals[1, 1], twin)
    keep = [kinds(grown[k*EACH:(k+1)*EACH], older(n)) for k, n in enumerate((64, 144))]
    fresh = None
    gates["H114c"] = False
    if min(map(len, keep)) >= 3:
        f64, f144 = g64[keep[0]], g144[keep[1]]
        fresh_est, fresh_boot = pair(f64, f144, 64, 144), resample(f64, f144, 64, 144, rng)
        fresh_low = np.nanpercentile(fresh_boot, 2.5, axis=0)
        fresh = dict(kept=keep, estimate=fresh_est.tolist(), low=fresh_low.tolist(), high=np.nanpercentile(fresh_boot, 97.5, axis=0).tolist())
        gates["H114c"] = judge(fresh_est, fresh_low, rivals, rivals[1, 1], twin)["H114a"] and bool((abs(fresh_est[:, 2]-.611) <= .05).all())
    shapes = np.array([shape(A) for A in grown])
    distance = [float(shapes[k*EACH:(k+1)*EACH, 0].mean()) for k in range(2)]
    report = dict(order="rule by (crossing, exponent, U at crossing)", rules=spins.RULES, t=T.tolist(), estimate=est.tolist(), low=low.tolist(), high=high.tolist(),
                  lost=float(np.isnan(boot).any((1, 2)).mean()), twin=twin.tolist(), rivals=rivals.tolist(), rival_sizes=[size[:3], size[3:7]],
                  flat=[pair(solid[7], solid[k], 64, 144).tolist() for k in (8, 9)], fresh=fresh, **gates,
                  networks=[dict(n=n, seed=j, links=int(A.sum()//2), flat_links=q[2], closed_flat=q[3], bipartite=nx.is_bipartite(nx.from_numpy_array(A)),
                                 distance=s[0], within=s[1:].tolist()) for (n, j), A, q, s in zip(names, grown, made, shapes)],
                  distance=distance, distance_slope=float(np.log(distance[1]/distance[0])/np.log(144/64)),
                  within=[shapes[k*EACH:(k+1)*EACH, 1:].mean(0).tolist() for k in range(2)], seconds=time.perf_counter()-begin)
    text = json.dumps(report, indent=1).replace("NaN", "null")
    (OUT/"summary.json").write_text(text+"\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "networks"}))


if __name__ == "__main__":
    main()
