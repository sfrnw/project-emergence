"""EXP-016 block score, shape law and decisions. Written before primary data."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments/EXP-016"))
import run_exp016 as r

e, p, t = r.e, r.p, r.t


def test_block_score_reads_circumference_and_not_length():
    r.controls()
    for a, b, want in ((8, 30, 8), (8, 60, 8), (12, 12, 12)):
        assert p.score(e.build("torus", a, b, 0))[0] == want


def test_one_defect_shrinks_the_block():
    nb = e.build("torus", 14, 14, 0)
    u, x = 0, 1
    v = int(next(a for a in nb[u] if a not in nb[x]))
    y = int(next(a for a in nb[x] if a not in nb[u]))
    nb[u][list(nb[u]).index(v)], nb[x][list(nb[x]).index(y)] = y, v
    nb[v][list(nb[v]).index(u)], nb[y][list(nb[y]).index(x)] = x, u
    size, flat = p.score(nb)
    assert 6 <= size < 14 and .8 < flat < 1
    assert r.describe(nb)["energy"] > 0


def test_blocks_contain_distinct_vertices():
    # A tube whose length allows a 6 by 6 block only when columns wrap must be capped by its width.
    nb = e.build("torus", 16, 4, 6)
    assert t.surface(nb) == ("torus", 10) and p.score(nb)[0] ** 2 <= 64


def test_archived_tables_survive_reordering():
    nb = e.build("torus", 10, 10, 0)
    rng = np.random.default_rng(1)
    perm = rng.permutation(100)
    mixed = np.empty_like(nb)
    mixed[perm] = perm[nb]
    again = r.by_sides(mixed)
    assert (again[:50] >= 50).all() and (again[50:] < 50).all() and p.score(again) == (10, 1.)


def test_shape_law_on_moderate_sizes():
    shares = np.mean([r.torus_shares(n) for n in range(1000, 1100, 2)], axis=0)
    np.testing.assert_allclose(shares, [r.law(c) for c in r.CUTS], atol=.05)


def test_decisions():
    good = [r.law(c)+.01 for c in r.CUTS]
    visits = pd.DataFrame([dict(seed=s, kind=k, visits=v) for s in r.LADDERS for k, v in (("torus", 50), ("klein", 50))])
    runs = pd.DataFrame([dict(n=n, seed=s, block=int(n**.5/2), energy=5., flat=.8) for n in r.SIZES for s in r.SEEDS])
    old = pd.DataFrame([dict(source="EXP-014", sweeps=8000, n=n, flat=.5) for n in r.SIZES])
    assert all(v["passed"] for v in r.decide({"a": good, "b": good}, visits, runs, old).values())
    runs.loc[(runs.n == 400) & (runs.seed < 5002), "block"] = 11
    runs.loc[runs.n == 196, "flat"] = .4
    visits.loc[len(visits)] = dict(seed=200, kind="other", visits=1)
    bad = [x+.01 for x in good]
    assert not any(v["passed"] for v in r.decide({"a": good, "b": bad}, visits, runs, old).values())
    with pytest.raises(ValueError):
        r.decide({"a": good}, visits, runs.iloc[1:], old)
