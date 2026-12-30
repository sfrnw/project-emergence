"""EXP-072. Three spin rules on every network of EXP-071 and on shuffled twins. See SPECIFICATION.md."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import time

import networkx as nx
import numba as nb
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/"results/EXP-072"
RULES = ("ising", "majority", "three_state")
K = (float(np.log(1+2**.5)/2), float(np.log(.925/.075)), 1/1.69378)
T = np.array((.68, .76, .84, .92, 1., 1.08))
SWEEPS, BURN, BLOCKS = 200_000, 20_000, 8
FINE = np.linspace(T[0], T[-1], 4001)


def pack(A):
    deg = A.sum(1).astype(np.int64)
    adj = np.zeros((len(A), deg.max()), np.int64)
    for i, row in enumerate(A):
        near = np.flatnonzero(row)
        adj[i, :len(near)] = near
    return adj, deg


@nb.njit(cache=True)
def chances(kind, k, top):
    """Chance of +1, and of +1 or 0, for each neighbor sum from -top to top."""
    up, mid = np.zeros(2*top+1), np.zeros(2*top+1)
    for h in range(-top, top+1):
        if kind == 0:
            up[h+top] = 1/(1+np.exp(-2*k*h))
        elif kind == 1:
            up[h+top] = 1/(1+np.exp(-k*np.sign(h)))
        else:
            w = np.exp(k*h)
            up[h+top] = w/(w+1+1/w)
            mid[h+top] = (w+1)/(w+1+1/w)
        if kind < 2:
            mid[h+top] = up[h+top]
    return up, mid


@nb.njit(cache=True)
def chain(adj, deg, kind, k, burn, sweeps, blocks, seed):
    """Block means of |m|, m^2 and m^4 under random single-site updates."""
    n, top = len(deg), deg.max()
    up, mid = chances(kind, k, top)
    x, s, total = np.uint64(seed), np.ones(n, np.int64), n
    out, size = np.zeros((blocks, 3)), sweeps//blocks
    for t in range(-burn, size*blocks):
        for _ in range(n):
            x ^= x >> np.uint64(12)
            x ^= x << np.uint64(25)
            x ^= x >> np.uint64(27)
            z = x*np.uint64(2685821657736338717)
            i = int(((z >> np.uint64(44))*np.uint64(n)) >> np.uint64(20))
            r = float(z & np.uint64(0xFFFFFFFFF))*2.0**-36
            h = top
            for j in range(deg[i]):
                h += s[adj[i, j]]
            v = 1 if r < up[h] else (0 if r < mid[h] else -1)
            total += v-s[i]
            s[i] = v
        if t >= 0:
            q = (total/n)**2
            b = t//size
            out[b, 0] += q**.5
            out[b, 1] += q
            out[b, 2] += q*q
    return out/size


def shuffled(A, rng):
    """Same degrees, random partners, connected."""
    G = nx.from_numpy_array(A)
    while True:
        H = G.copy()
        nx.double_edge_swap(H, nswap=20*G.number_of_edges(), max_tries=10**6, seed=int(rng.integers(2**31)))
        if nx.is_connected(H):
            return nx.to_numpy_array(H, nodelist=range(len(A)), dtype=np.int8)


def study(job):
    """Moments with axes rule, t, block, power."""
    A, seeds = job
    net, out = pack(A), np.zeros((3, len(T), BLOCKS, 3))
    for r in range(3):
        for i, t in enumerate(T):
            out[r, i] = chain(*net, r, K[r]*t, BURN, SWEEPS, BLOCKS, seeds[r, i])
    return out


def curves(moments, n):
    """U and ln X for each network, rule and t."""
    m = moments.mean(-2)
    return 1-m[..., 2]/(3*m[..., 1]**2), np.log(n*m[..., 1])


SOLVE = np.linalg.pinv(np.vander((T-.88)/.2, 5))
DRAW = np.vander((FINE-.88)/.2, 5)


def crossing(small, large, n0, n1):
    """Upward zero of the difference in U and the growth exponent there. Inputs are size means."""
    gap = DRAW @ (SOLVE @ (large[0]-small[0]))
    at = np.flatnonzero((gap[:-1] < 0) & (gap[1:] >= 0))
    if len(at) != 1:
        return np.nan, np.nan
    i = at[0]
    t = FINE[i]-gap[i]*(FINE[i+1]-FINE[i])/(gap[i+1]-gap[i])
    slope = np.vander([(t-.88)/.2], 5) @ (SOLVE @ (large[1]-small[1]))
    return float(t), float(slope[0]/np.log(n1/n0))


def estimate(sets, n0, n1):
    """Crossings and exponents, axes kind of network by rule by (t*, y). sets maps n to (U, lnX)."""
    a, b = ([q.mean(0) for q in sets[n]] for n in (n0, n1))
    return np.array([[crossing((a[0][g, r], a[1][g, r]), (b[0][g, r], b[1][g, r]), n0, n1)
                      for r in range(3)] for g in range(a[0].shape[0])])


def judge(est, low, high):
    t, y = est[..., 0], est[..., 1]
    if np.isnan(est[0]).any():
        return dict(H113a=False, H113b=False, H113c=False)
    return dict(
        H113a=bool((abs(t[0]-1) <= .06).all()),
        H113b=bool((abs(y[0]-.875) <= .08).all() and np.ptp(y[0]) <= .08),
        H113c=bool((t[1] < .94).all() and (t[0]-t[1] >= .06).all() and (y[0]-y[1] >= .05).all()
                   and (high[1, :, 0] < low[0, :, 0]).all()))


def main():
    begin = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    census = json.loads((ROOT/"results/EXP-071/summary.json").read_text(encoding="utf-8"))["census"]
    links = np.load(ROOT/"results/EXP-071/graphs.npz")
    names = [(c["n"], c["seed"]) for c in census]
    flat = np.array([c["used"] for c in census])
    twin_seed, chain_seed, boot_seed = np.random.SeedSequence([72072, 317]).spawn(3)
    grown = [links[f"A_{n}_{j}"].astype(np.int8) for n, j in names]
    twins = [shuffled(A, np.random.default_rng(s)) for A, s in zip(grown, twin_seed.spawn(len(grown)))]
    tori = [nx.to_numpy_array(nx.convert_node_labels_to_integers(nx.grid_2d_graph(L, L, periodic=True)), dtype=np.int8) for L in (6, 8)]
    nets = grown+twins+tori
    seeds = chain_seed.generate_state(len(nets)*3*len(T), np.uint64).reshape(len(nets), 3, len(T))
    if len(np.unique(seeds)) != seeds.size or (seeds == 0).any():
        raise ValueError("chain seeds")
    chain(*pack(tori[0]), 0, .4, 1, 8, 8, 1)
    with ProcessPoolExecutor(12) as pool:
        moments = np.array(list(pool.map(study, zip(nets, seeds))))
    pairs = np.stack([moments[:84], moments[84:168]], 1)
    size = np.array([n for n, _ in names])
    sets = {n: curves(pairs[size == n], n) for n in (36, 48, 64)}
    est = estimate(sets, 36, 64)
    rng, boot = np.random.default_rng(boot_seed), []
    for _ in range(20_000):
        draw = {}
        for n in (36, 64):
            pick = rng.integers(len(sets[n][0]), size=len(sets[n][0]))
            draw[n] = [q[pick] for q in sets[n]]
        boot.append(estimate(draw, 36, 64))
    boot = np.array(boot)
    low, high = np.nanpercentile(boot, 2.5, axis=0), np.nanpercentile(boot, 97.5, axis=0)
    split = {}
    for name, keep in (("flat", flat), ("not_flat", ~flat)):
        split[name] = estimate({n: curves(pairs[(size == n) & keep], n) for n in (36, 64)}, 36, 64).tolist() if all(
            ((size == n) & keep).any() for n in (36, 64)) else None
    torus = estimate({n: [q[None, None] for q in curves(m, n)] for n, m in zip((36, 64), moments[168:])}, 36, 64)[0]
    report = dict(rules=RULES, couplings=K, t=T.tolist(), order="grown, twin by rule by (crossing, exponent)",
                  networks={str(n): int((size == n).sum()) for n in (36, 48, 64)}, estimate=est.tolist(), low=low.tolist(), high=high.tolist(),
                  undefined=float(np.isnan(boot).any((1, 2, 3)).mean()), **judge(est, low, high),
                  sizes_36_48=estimate(sets, 36, 48).tolist(), sizes_48_64=estimate(sets, 48, 64).tolist(),
                  split=split, torus=torus.tolist(), seconds=time.perf_counter()-begin)
    np.savez_compressed(OUT/"moments.npz", moments=moments, seeds=seeds)
    np.savez_compressed(OUT/"twins.npz", **{f"A_{n}_{j}": A for (n, j), A in zip(names, twins)})
    text = json.dumps(report, indent=1)
    (OUT/"summary.json").write_text(text.replace("NaN", "null")+"\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
