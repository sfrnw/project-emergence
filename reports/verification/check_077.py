"""Independent check of EXP-077.

Shapes are matched by graph isomorphism against surfaces built from scratch as quotients of the square grid, and weights are
counted as automorphisms of those graphs. Neither the classifier nor the formulas of A01 are used. Some runs are repeated
with the original, slower program.
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from math import log
from pathlib import Path
import sys

import igraph as ig
import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"reports/verification"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
from check_071 import flat
from check_075 import loop

DATA = ROOT/"results/EXP-077"
SIZES = {64: (240, 200_000_000, .15), 100: (200, 400_000_000, .12)}


def check(ok, *what):
    if not ok:
        raise ValueError(" ".join(map(str, what)))


def canon(A):
    G = ig.Graph(n=len(A), edges=np.argwhere(np.triu(A)).tolist())
    return tuple(sorted(G.permute_vertices(G.canonical_permutation()).get_edgelist())), G.count_automorphisms()


def surfaces(n):
    """All two-colorable flat square surfaces with n dots, by gluing the grid with translations and glides."""
    found = {}

    def add(kind, moves):
        # Orbits of a finite patch large enough to hold every dot, joined by the generators.
        size = 2*n
        near = {}

        def name(x, y):
            return moves(x, y)
        dots, todo = {name(0, 0)}, [(0, 0)]
        edges, seen = set(), {(0, 0)}
        while todo:
            x, y = todo.pop()
            for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                p, q = name(x, y), name(x+dx, y+dy)
                if p == q:
                    return
                edges.add(frozenset((p, q)))
                if q not in dots:
                    dots.add(q)
                    todo.append((x+dx, y+dy))
                    if len(dots) > size:
                        return
        order = {p: i for i, p in enumerate(sorted(dots))}
        if len(order) != n or len(edges) != 2*n:
            return
        A = np.zeros((n, n), int)
        for e in edges:
            i, j = (order[p] for p in e)
            A[i, j] = A[j, i] = 1
        if flat(A) and nx.is_bipartite(nx.from_numpy_array(A)):
            key, aut = canon(A)
            found.setdefault(key, (kind, aut, A))
    for a in range(1, n+1):
        if n % a:
            continue
        c = n//a
        for b in range(a):
            def ring(x, y, a=a, b=b, c=c):
                k = y//c
                return (x-k*b) % a, y-k*c
            add("torus", ring)
        # Glide along x with a mirror in y, period c along y, shift k. Then the diagonal version.
        for k in (0, 1):
            def tidy(x, y, p=a, q=c, k=k):
                m, x = x//p, x % p
                for _ in range(abs(m)):
                    y = k-y
                return x, y % q
            add("Klein", tidy)
        def diagonal(x, y, p=a, q=c):
            # Generators (x, y) -> (y+p, x) and (x, y) -> (x+q, y-q).
            u, v = x+y, x-y
            m, u = u//p, u % p
            # One glide adds p to x+y and sends x-y to p-(x-y).
            v = v if m % 2 == 0 else p-v
            return u, v % (2*q)
        add("Klein", diagonal)
    return found


def repeat(job):
    from emergence.compute import full_speed
    import run_exp048 as law
    full_speed()
    n, j, closed = job
    base = np.random.SeedSequence([77077, 353], spawn_key=(list(SIZES).index(n), j))
    start, later = base.spawn(2)
    A, rng = law.make_initial_connected_er(n, np.random.default_rng(start)), np.random.default_rng(later)
    S = rng.permutation(np.repeat([-1, 1], n//2)).astype(np.int8)[None]
    state = np.uint64(int(rng.integers(1, 2**63-1)))
    A2, adj, deg, k, k2, c = law._compute_full_state(A)
    for t, steps, p, q in [(t, 14000*n//64, .5, .35) for t in (4.5, 2., 1.25, 1., .84, .7, .56)]+[(.43, 50_000, .005, .96)]*(closed//50_000):
        k2, c, _, _, state = law._run_stage_numba(S, A, A2, adj, deg, k, k2, c, -3., 0., 10., 7.5, 2., t, steps, 0, 0, p, q, np.uint64(state))
    return A


def main():
    report, z = json.loads((DATA/"summary.json").read_text(encoding="utf-8")), np.load(DATA/"graphs.npz")
    out, jobs = {}, []
    for n, (count, limit, band) in SIZES.items():
        table = surfaces(n)
        check(len(table) == {64: 17, 100: 25}[n], "census", n, len(table))
        total = sum(1/aut for _, aut, _ in table.values())
        runs, seen = report["runs"][str(n)], Counter()
        check(len(runs) == count, "runs", n)
        names = {}
        for r in runs:
            A = z[f"A_{n}_{r['run']}"].astype(int)
            check(flat(A) == (r["closed"] is not None) and (r["closed"] or 50_000) % 50_000 == 0 and (r["closed"] or 0) <= limit, "closure", n, r["run"])
            if r["closed"]:
                key, _ = canon(A)
                check(key in table and names.setdefault(key, r["shape"]) == r["shape"], "shape", n, r["run"])
                seen[key] += 1
        check(len(set(names.values())) == len(names), "one name per shape")
        m, loops = sum(seen.values()), {k: loop(A) for k, (_, _, A) in table.items()}
        law = {k: 1/aut/total for k, (_, aut, _) in table.items()}
        shares = {v: (sum(seen[k] for k in table if loops[k] == v)/m, sum(law[k] for k in table if loops[k] == v)) for v in set(loops.values())}
        distance = sum(abs(a-b) for a, b in shares.values())/2
        equal = sum(c*log(law[k]*len(table)) for k, c in seen.items())
        given = report["result"][str(n)]
        check(given["sheets"] == m and abs(given["distance"]-distance) < 1e-12 and abs(given["lead"]["shapes"]-equal) < 1e-9, "statistics", n, distance, equal)
        check(given["passed"] == (m >= 100 and distance <= band and min(given["lead"].values()) >= 5), "gate", n)
        out[n] = dict(sheets=m, distance=round(distance, 4), lead_over_equal_shapes=round(equal, 2), shares={k: [round(a, 3), round(b, 3)] for k, (a, b) in sorted(shares.items())})
        jobs += [(n, r["run"], r["closed"]) for r in sorted((r for r in runs if r["closed"]), key=lambda r: r["closed"])[:4]]
    check([report["result"]["100"]["passed"], report["result"]["64"]["passed"]] == [report["H118a"], report["H118b"]], "gates")
    with ProcessPoolExecutor(8) as pool:
        for (n, j, _), A in zip(jobs, pool.map(repeat, jobs)):
            check((A == z[f"A_{n}_{j}"]).all(), "replay", n, j)
    print(json.dumps(dict(gates=[report["H118a"], report["H118b"]], replayed=len(jobs), **{str(k): v for k, v in out.items()})))


if __name__ == "__main__":
    main()
