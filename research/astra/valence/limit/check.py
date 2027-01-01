"""Separate check of the equilibrium study.

1. Counts. Matrices again with Python integers, by columns in place of rows. Sheets again class by class from the census A01.
2. Energies of 300 sampled networks against the exact transport code of the growth law.
3. The sampler at 16 dots against random matrices drawn by rejection and reweighted.
4. The switch temperatures from a plain integral of the mean energy in place of Bennett's estimate.
5. The mean energy at 100 dots from the project's own growth law in place of the sampler.
6. The verdict on the 40 direct runs, written again."""
from functools import lru_cache
import json
from math import comb, lgamma, log
from pathlib import Path
import sys

import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"A01"), str(ROOT/"experiments/EXP-075"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
import census
import count
import weigh
from foam import State, torus


def matrices(n):
    """Exact number, adding one column at a time. The state says how many rows still need 1, 2, 3 or 4 ones."""
    @lru_cache(None)
    def ways(a, b, c, d, left):
        if left == 0:
            return int(a == b == c == d == 0)
        total = 0
        for w in range(min(4, d)+1):
            for z in range(min(4-w, c)+1):
                for y in range(min(4-w-z, b)+1):
                    x = 4-w-z-y
                    if x <= a:
                        total += comb(d, w)*comb(c, z)*comb(b, y)*comb(a, x)*ways(a-x+y, b-y+z, c-z+w, d-w, left-1)
        return total
    return ways(0, 0, 0, n, n)


def counts():
    sys.setrecursionlimit(10_000)
    for n in (4, 5, 6, 8, 12, 24, 32):
        assert abs(log(matrices(n))-count.lnM(n)) < 1e-9*max(1, count.lnM(n)), n
    for n in (48, 64, 100, 144):
        mass = sum(d.mass for d in census.candidates(n) if d.admissible and d.bipartite)
        assert mass == count.mass(n)
        brute = count.lnM(n//2)+lgamma(n+1)-2*lgamma(n//2+1)-log(2)-lgamma(n+1)-log(mass)
        assert abs(brute-count.lead(n)) < 1e-9
    for n, most in ((50, .11), (72, .07), (128, .04)):
        # O'Neil's formula, with an error of order one over n
        assert 0 < lgamma(4*n+1)-2*n*log(24)-4.5-count.lnM(n) < most
    print("counts agree")


def energies():
    import run_exp048 as law
    skip = np.zeros(6000, np.int64)
    for seed, (shape, T) in enumerate((((6, 6), 4.), ((8, 8), 1.), ((10, 10), .5))):
        net = State(torus(*shape))
        net.go(50., 20_000, 0., skip, seed)
        for _ in range(100):
            net.go(T, 2000, .2, skip)
            full = law._compute_full_state(net.A.astype(np.int8))
            assert abs(10*full[4]+2*full[5]-net.e/40) < 1e-9
            assert nx.is_connected(nx.from_numpy_array(net.A.astype(int))) and (net.A.sum(1) == 4).all()
    print("energies agree")


def small():
    """Uniform 8 by 8 matrices by rejection, weighted by exp(-E/T)."""
    rng, drawn = np.random.default_rng(5), []
    while len(drawn) < 40_000:
        M = np.zeros((8, 8), np.int64)
        for _ in range(4):
            M[np.arange(8), rng.permutation(8)] += 1
        if M.max() == 1:
            drawn.append(M)
    # Four permutations meet a matrix as often as it splits into four of them. Divide by that number.
    def splits(M):
        @lru_cache(None)
        def go(rows, left):
            if left == 0:
                return 1
            total = 0
            def pick(i, used, now):
                nonlocal total
                if i == 8:
                    total += go(tuple(now), left-1)
                    return
                for j in range(8):
                    if rows[i] >> j & 1 and not used >> j & 1:
                        pick(i+1, used | 1 << j, now+[rows[i] & ~(1 << j)])
            pick(0, 0, [])
            return total
        return go(tuple(int(sum(1 << j for j in range(8) if r[j])) for r in M), 4)
    e, w = [], []
    for M in drawn[:3000]:
        A = np.zeros((16, 16), np.uint8)
        A[:8, 8:], A[8:, :8] = M, M.T
        e.append(State(A).e/40)
        w.append(1/splits(M))
    e, w = np.array(e), np.array(w)
    start = next(M for M in drawn)
    A = np.zeros((16, 16), np.uint8)
    A[:8, 8:], A[8:, :8] = start, start.T
    for T in (20., 5.):
        v = w*np.exp(-e/T)
        want = (v*e).sum()/v.sum()
        spread = np.sqrt((v**2*(e-want)**2).sum())/v.sum()
        net, h = State(A), np.zeros(4000, np.int64)
        net.go(T, 50_000, .3, h, 9)
        h[:] = 0
        net.go(T, 2_000_000, .3, h)
        got = (h*np.arange(4000)).sum()/h.sum()/8
        print(f"16 dots, T = {T:g}: sampler {got:.2f}, reweighted {want:.2f} +- {spread:.2f}")
        assert abs(got-want) < 4*spread+.05


def integral():
    for n, folder in ((64, "flawed"), (100, "flawed"), (144, "histograms"), (256, "histograms")):
        out = []
        for _, rows, beta in weigh.load(n, folder):
            e = (rows*np.arange(rows.shape[1])).sum(1)/rows.sum(1)/8
            v = count.lead(n)-np.concatenate([[0], np.cumsum((e[1:]+e[:-1])/2*np.diff(beta))])
            # Trapezoids on a convex curve are a little too large. Correct with the variances at both ends.
            var = ((rows*(np.arange(rows.shape[1])/8)**2).sum(1)/rows.sum(1)-e**2)
            v += np.concatenate([[0], np.cumsum(np.diff(beta)**2/12*(var[:-1]-var[1:]))])
            out.append(weigh.crossing(beta, v))
        kept = json.loads((HERE/"judged.json").read_text(encoding="utf-8"))["switch"][str(n)]
        print(n, "switch from the integral", round(float(np.mean(out)), 4), "kept", round(kept[0], 4))
        assert abs(np.mean(out)-kept[0]) < .003


def own_law():
    from emergence import fast_growth
    import run_exp075 as study
    _, rows, beta = next(iter(weigh.load(100, "flawed")))
    e = (rows*np.arange(rows.shape[1])).sum(1)/rows.sum(1)/8
    net = study.Growth(100, 11, 12, True)
    for T in (.8, .625, .5):
        got = []
        for k in range(140):
            net.k2, net.c, _, _, net.rng = fast_growth.run(net.S, net.A, net.A2, net.adj, net.deg, net.k, net.k2, net.c, -3., 10., 7.5, 2., T, 100_000, .005, .96, np.uint64(net.rng))
            if k >= 20 and (net.deg == 4).all():
                got.append(10*net.k2+2*net.c)
        blocks = np.array([np.mean(b) for b in np.array_split(got, 12)])
        want = float(np.interp(1/T, beta, e))
        print(f"100 dots, T = {T:g}: growth law {blocks.mean():.2f} +- {blocks.std(ddof=1)/12**.5:.2f}, sampler {want:.2f}")
        assert abs(blocks.mean()-want) < 4*blocks.std(ddof=1)/12**.5+.5


def fates():
    small, closed, gone = {"sheet": [], "hot": []}, 0, 0
    for p in sorted((HERE/"fates").glob("*.npz")):
        n, start, _ = p.stem.split("_")
        with np.load(p) as z:
            b = z["bent"].tolist()
        if n == "48":
            assert len(b) == 1000
            small[start].append(sum(x == 0 for x in b[500:])/500)
            continue
        assert len(b) == 4000
        run = at = 0
        for i, x in enumerate(b):
            run = run+1 if x > .05 else 0
            if run == 10:
                at = i
                break
        if start == "sheet":
            gone += bool(at) and all(x > 0 for x in b[at:])
        else:
            closed += min(b[-10:]) <= .05
    print("48 dots in sheets", {k: round(float(np.mean(v)), 3) for k, v in small.items()}, "| 144 dots: sheets lost for good", gone, "of 12, hot starts that closed", closed)
    assert gone == 12 and closed == 0 and min(map(np.mean, small.values())) >= .7


if __name__ == "__main__":
    from emergence.compute import full_speed
    full_speed()
    for step in (counts, energies, small, integral, own_law, fates):
        step()
