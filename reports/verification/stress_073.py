"""Stress tests of EXP-073 from the independent review, after the outcome was known.

networks_073.npz holds extra networks grown by the reviewer. Names read A_dots_steps_number, where steps is
the stage length relative to the registered schedule for that size. Three parts, about a minute each.

Usage: stress_073.py sizes | shapes | shortcuts
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import networkx as nx
import numpy as np
from numpy.polynomial import Polynomial

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"reports/verification"), str(ROOT/"src")]
import rivals_072 as rival

T = np.array([.70, .76, .82, .88, .94, 1., 1.06])


def job(task):
    from emergence.compute import full_speed
    full_speed()
    A, sweeps, seed = task
    order = rival.order(np.asarray(A).astype(int))
    A = np.asarray(A).astype(int)[np.ix_(order, order)]
    degree = A.sum(1)
    near = np.zeros((len(A), degree.max()), int)
    for i, row in enumerate(A):
        near[i, :degree[i]] = np.flatnonzero(row)
    # Random sites for the majority rule. The order of a sweep would change its stationary law.
    return np.array([[rival.run(near, degree, r, rival.K[r]*t, sweeps, sweeps//8, seed+50*r+i, r == 1).mean(0) for i, t in enumerate(T)] for r in range(3)])


def simulate(nets, sweeps, seed):
    with ProcessPoolExecutor(10) as pool:
        return np.array(list(pool.map(job, [(A, sweeps, 1000*(seed+i)) for i, A in enumerate(nets)])))


def exponents(a, b, n0, n1):
    (U0, X0), (U1, X1) = ([q.mean(0) for q in rival.UX(m, n)] for m, n in ((a, n0), (b, n1)))
    out = []
    for r in range(3):
        f = Polynomial.fit(T, U1[r]-U0[r], 4)
        z = [v.real for v in f.roots() if abs(v.imag) < 1e-9 and T[0] <= v.real <= T[-1] and f.deriv()(v.real) > 0]
        out.append(round(float(Polynomial.fit(T, (X1[r]-X0[r])/np.log(n1/n0), 4)(z[0])), 3) if len(z) == 1 else None)
    return out


def distance(nets):
    return np.mean([nx.average_shortest_path_length(nx.from_numpy_array(np.asarray(A))) for A in nets])


def compare(name, small, large, sweeps, seed):
    n0, n1 = len(small[0]), len(large[0])
    slope = np.log(distance(large)/distance(small))/np.log(n1/n0)
    y = exponents(simulate(small, sweeps[0], seed), simulate(large, sweeps[1], seed+500), n0, n1)
    print(f"{name:42} {n0:3} to {n1:3}  distance slope {slope:.3f}  y {y}", flush=True)


def main(part):
    rng = np.random.default_rng(12)
    if part == "sizes":
        with np.load(ROOT/"reports/verification/networks_073.npz") as z:
            bank = {}
            for k in z.files:
                bank.setdefault(k.rsplit("_", 1)[0], []).append(z[k])
        for k, nets in bank.items():
            print(k, len(nets), "two-colorable", sum(nx.is_bipartite(nx.from_numpy_array(A)) for A in nets), "mean distance", round(distance(nets), 3))
        compare("quarter schedule", bank["A_64_0.25"], bank["A_144_0.25"], (12000, 9000), 1)
        compare("quarter schedule", bank["A_144_0.25"], bank["A_256_0.25"], (9000, 9000), 2)
    elif part == "shapes":
        base = [rival.dia(2, 4, 4)]*6
        compare("diamond slab, 2x4x4 to 2x6x6 cells", base, [rival.dia(2, 6, 6)]*6, (20000, 14000), 3)
        compare("diamond rod, 2x4x4 to 3x3x8 cells", base, [rival.dia(3, 3, 8)]*6, (20000, 14000), 4)
    elif part == "shortcuts":
        nets = {n: [rival.rew(rival.torus(s, s), (4+i % 2) if n == 144 else n//32, rng) for i in range(10)] for n, s in ((64, 8), (144, 12), (576, 24))}
        compare("square torus, 2 swaps per 64 dots", nets[64], nets[144], (12000, 9000), 5)
        compare("square torus, 2 swaps per 64 dots", nets[144], nets[576], (9000, 6000), 6)


if __name__ == "__main__":
    main(sys.argv[1])
