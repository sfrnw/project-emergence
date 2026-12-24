"""EXP-015 classification, exact weights, sampler and decisions. Written before primary data."""
from fractions import Fraction
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments/EXP-015"))
import run_exp015 as r

e, s, t = r.e, r.s, r.s.t


def test_fully_squared_vertex_closes_on_fourteen_or_sixteen_vertices():
    stats, graphs = e.c.search(26, *e.c.full_vertex())
    assert stats[2] == 0 and stats[3] == 21
    kinds = []
    for nb in graphs:
        g = nx.Graph((u, int(v)) for u, row in enumerate(nb) for v in row)
        if not any(nx.is_isomorphic(g, h) for h in kinds):
            kinds.append(g)
        assert t.f.tables(nb)[0].max() == 2 and t.energy(nb) == 0
    assert any(nx.is_isomorphic(g, nx.hypercube_graph(4)) for g in kinds)


@pytest.mark.parametrize("a,b,shift,systole", [(6, 6, 0, 6), (16, 4, 6, 10), (10, 10, 4, 10), (50, 2, 14, 14)])
def test_torus_recognition(a, b, shift, systole):
    nb = e.build("torus", a, b, shift)
    assert t.surface(nb) == ("torus", systole)
    broken = nb.copy()
    t.f.anneal(broken, np.zeros(1), 3, 1, t.LEVEL, True)
    assert t.surface(broken) is None


@pytest.mark.parametrize("n", [24, 28])
def test_torus_weight_matches_sum_over_classes(n):
    found = [c for c in s.classes(n) if c[0] == "torus"]
    assert sum(Fraction(1, c[2]) for c in found) == e.weights(n, [])["torus"]


def test_klein_symmetry_orders():
    for n in (24, 36):
        for kind, a, b, systole, order in e.klein(n):
            nb = e.build(kind, a, b)
            assert t.surface(nb) == ("klein", systole) and e.symmetries(t.f.graph(nb)) == order


def test_enumerated_chains_are_thin_and_have_period_eight():
    chain, _ = e.chains(36)
    for n, items in chain.items():
        for nb, _ in items:
            assert t.energy(nb) == 0 and t.surface(nb) is None and t.f.tables(nb)[0].max() == 2
            if n > 24:
                dist = t.f.balls(nb)[1]
                assert all((dist <= k).sum(1).max() <= 16*k+12 for k in range(int(dist.max())+1))
    assert sum(Fraction(1, a) for _, a in chain[34]) == Fraction(1, 8) == sum(Fraction(1, a) for _, a in chain[26])
    assert sum(Fraction(1, a) for _, a in chain[36]) == Fraction(5, 32)+Fraction(1, 36)


def test_tempering_is_unbiased_on_a_small_system():
    # Ladder average at the middle temperature against a single long chain at that temperature.
    betas = np.array([.2, .5, 1.])
    _, trace, _, _ = t.temper(20, 1, betas, 6000, 2)
    nb = t.f.start(20, 4, 9)
    alone = np.array([t.f.anneal(nb, betas[1:2], 2, k, t.LEVEL, True)[0, 0] for k in range(6000)])
    x, y = trace[500:, 1][:5500].reshape(20, -1).mean(1), alone[500:].reshape(20, -1).mean(1)
    assert abs(x.mean()-y.mean()) < 4*np.sqrt(x.var(ddof=1)/20+y.var(ddof=1)/20)


def test_decisions():
    exact = pd.DataFrame([dict(n=28, index=i, family="chain", exact=1/6) for i in range(6)]
                         + [dict(n=36, index=i, family=f, exact=x) for i, (f, x) in enumerate((("chain", .53), ("klein", .24), ("torus", .23)))])
    rng = np.random.default_rng(0)
    rows = [dict(n=28, seed=k, index=i, visits=int(1000+rng.integers(-80, 80))) for k in range(6) for i in range(6)]
    rows += [dict(n=36, seed=k, index=i, visits=v) for k in range(6) for i, v in enumerate((530, 240, 230))]
    freq = pd.DataFrame(rows)
    assert all(v["passed"] for v in r.decide(freq, exact).values())
    freq.loc[(freq.n == 28) & (freq["index"] == 0), "visits"] = 3000
    freq.loc[(freq.n == 36) & (freq["index"] == 0), "visits"] = 100
    freq.loc[len(freq)] = dict(n=36, seed=0, index=-1, visits=1)
    assert not any(v["passed"] for v in r.decide(freq, exact).values())
