"""EXP-019 enumeration, pairings, estimates and decisions. Written before primary data."""
from fractions import Fraction
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments/EXP-019"))
import run_exp019 as r

cs, sp = r.sp.cs, r.sp


def plain(nb):
    return nx.Graph((u, int(v)) for u, row in enumerate(nb) for v in row if v >= 0)


def test_counts_match_the_published_sequence():
    r.controls()


def test_small_search_agrees_with_archive_and_general_symmetry_count():
    table, _ = cs.classes(16)
    stored = r.surfaces()
    for n in range(8, 17):
        assert sorted((o, c) for _, o, c in table.get(n, [])) == sorted((o, c) for _, o, c in stored.get(n, []))
        for nb, order, chi in table.get(n, []):
            g = plain(nb)
            assert sum(1 for _ in nx.isomorphism.GraphMatcher(g, g).isomorphisms_iter()) == order
            assert sum(d == 3 for _, d in g.degree()) == 4*chi
    assert nx.is_isomorphic(plain(table[8][0][0]), nx.hypercube_graph(3))


def test_pairings_by_brute_force():
    from itertools import permutations
    tried = 0
    for n in (24, 26):
        for nb, order, chi in r.surfaces()[n][:12]:
            g = plain(nb)
            color = nx.bipartite.color(g)
            black = [v for v in g if g.degree(v) == 3 and color[v] == 0]
            white = [v for v in g if g.degree(v) == 3 and color[v] == 1]
            count = 0
            if len(black) == len(white):
                for p in permutations(white):
                    h = g.copy()
                    h.add_edges_from(zip(black, p))
                    if h.number_of_edges() != 2*n:
                        continue
                    near = {v: set(h[v]) for v in h}
                    shared = all(len(near[a] & near[b]) <= 2 for a in h for b in h if a < b)
                    free = all(not (near[x] & near[w])-{u} for u, w in zip(black, p) for x in near[u]-{w})
                    count += shared and free
            assert sp.pairings([nb]) == count
            tried += count > 0
    assert tried


def test_modular_count_of_the_cube():
    # Six squares. The formula counts all convex tilings, so it is at least the cube's 1/48.
    assert sp.modular(8) >= Fraction(1, 48)


def fake(sphere=1.):
    table = pd.DataFrame([dict(n=n, sphere=100., projective=10.) for n in r.SIZES])
    rows = []
    for n in r.SIZES:
        for s in r.SEEDS:
            for k in range(10):
                flat = 10**7
                for name, value in (("flat", flat), ("sphere", sphere*100*flat*np.exp(-4*r.BETAS[k])), ("projective", 10*flat*np.exp(-2*r.BETAS[k]))):
                    rows.append(dict(n=n, seed=s, start="random", replica=k, state=name, visits=value))
    v = pd.DataFrame(rows)
    v.loc[(v.replica == 5) & (v.state == "sphere"), "visits"] = 2*10**7
    return v, table


def test_estimates_and_decisions():
    v, table = fake()
    d = r.decide(v, table)
    assert all(x["passed"] for x in d.values()) and d["H066a"]["ratio_to_exact"][32] == pytest.approx(1)
    v, table = fake(1.4)
    v.loc[(v.replica == 9) & (v.state == "flat") & (v.seed == 8000), "visits"] = 0
    d = r.decide(v, table)
    assert not d["H066a"]["passed"] and d["H066b"]["passed"] and not d["H066c"]["passed"]
    with pytest.raises(ValueError):
        r.decide(v[v.seed > 8000], table)
