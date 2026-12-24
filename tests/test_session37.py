"""EXP-014 fast engine against the audited one, controls and decisions. Written before primary data."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"experiments/EXP-014"), str(ROOT/"experiments/EXP-011"), str(ROOT/"experiments/EXP-013")]
import run_exp014 as r
import curvature_gas as slow
import square_gas

f = r.f


@pytest.mark.parametrize("d,n", [(3, 40), (4, 64), (6, 216)])
def test_fast_engine_agrees_with_audited_engine(d, n):
    nb = f.start(n, d, 3)
    levels = [(f.curvature_level(d), slow)]+([(f.square_level(d), square_gas)] if d == 4 else [])
    for level, engine in levels:
        for connected in (True, False):
            w = nb.copy()
            trace = f.anneal(w, np.array([.3, 2.]), 20, 7, level, connected)
            com, sq = f.tables(w)
            g = f.graph(w)
            assert trace[-1, 0] == pytest.approx(engine.total_energy(w)) and slow.valid(w)
            assert com.max() <= 2 and (com == com.T).all() and (sq == sq.T).all()
            assert set(dict(g.degree()).values()) == {d} and nx.is_bipartite(g)
            assert not connected or nx.is_connected(g)


def test_zero_temperature_never_raises_energy_and_infinite_temperature_is_uniform_in_moves():
    nb = f.start(64, 4, 5)
    trace = f.anneal(nb, np.full(6, 1e9), 5, 1, r.LEVEL, True)
    assert (np.diff(trace[:, 0]) <= 1e-9).all()


def test_equilibrium_matches_reweighting_within_block_errors():
    # Samples at beta = 0 reweighted to 0.15 must agree with samples at 0.15. Errors come from 20 blocks.
    beta, scores = .15, []
    for start in (1, 2, 3):
        def sample(b, seed):
            nb = f.start(16, 4, start, False)
            out = [f.anneal(nb, np.array([b]), 2, seed+k, f.square_level(4), False)[0, 0] for k in range(3000)]
            return np.array(out[200:]).reshape(20, -1)
        a, b = sample(0., 10**6*start), sample(beta, 10**7*start)
        mean = lambda x: (np.exp(-beta*x)*x).sum()/np.exp(-beta*x).sum()
        jack = [mean(np.delete(a, k, 0)) for k in range(20)]
        error = np.hypot(np.sqrt(19*np.var(jack)), b.mean(1).std(ddof=1)/np.sqrt(20))
        assert error < .2 and abs(mean(a)-a.mean()) > .3
        scores.append((b.mean()-mean(a))/error)
    assert np.abs(scores).max() < 4 and abs(np.sum(scores))/np.sqrt(3) < 3.5


def test_controls_and_regions():
    rows = {c["name"]: c for c in r.controls()}
    assert rows["20x20"]["flat_region"] == 400 and rows["4x100"]["flat_region"] == 0
    assert rows["20x20"]["distance"] == pytest.approx(r.torus_distance(400))


def test_decisions():
    rows = [dict(n=n, sweeps=s, seed=k, within8={100: 200., 1000: 150., 8000: 125.}[s], distance=1.1*r.torus_distance(n)+1e-9,
                 exactly_two=.7, action=10. if s == 100 else 5.) for n, s in r.RUNS for k in r.SEEDS]
    df = pd.DataFrame(rows)
    assert all(v["passed"] for v in r.decide(df).values())
    slow_rows = (df.n == 400) & (df.sweeps == 8000)
    df.loc[slow_rows & (df.seed < 4002), ["within8", "distance"]] = [126., 10.]
    df.loc[slow_rows & (df.seed == 4000), "action"] = 11.
    assert not any(v["passed"] for v in r.decide(df).values())
    with pytest.raises(ValueError):
        r.decide(df.iloc[1:])
