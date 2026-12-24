"""EXP-013 closed pieces, induced weight, engine identity and decisions. Written before primary data."""
from itertools import combinations
from pathlib import Path
import re
import sys

import networkx as nx
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"experiments/EXP-013"))
import run_exp013 as r

LINES = [{0, 1, 2}, {0, 3, 4}, {0, 5, 6}, {1, 3, 5}, {1, 4, 6}, {2, 3, 6}, {2, 4, 5}]


def table_of(g):
    return r.c.table(nx.convert_node_labels_to_integers(g))


def test_closed_pieces_reach_the_square_bound():
    cube = table_of(nx.hypercube_graph(4))
    plane = nx.empty_graph(14)
    plane.add_edges_from((p, 7+b) for b, line in enumerate(LINES) for p in range(7) if p not in line)
    for nb, want in ((cube, 24), (table_of(plane), 21)):
        d = r.describe(nb)
        assert r.c.valid(nb) and d["squares"] == want == 1.5*len(nb) and d["closed"] == 1
    torus = r.describe(table_of(nx.grid_2d_graph(6, 6, periodic=True)))
    assert torus["squares"] == 36 and torus["closed"] == 0


def test_engines_differ_in_edge_energy_only():
    strip = lambda p: re.sub(r'(?s)@njit\(cache=True\)\ndef edge_energy.*?(?=@njit)', "", p.read_text(encoding="utf-8").split('"""', 2)[2])
    assert strip(ROOT/"experiments/EXP-011/curvature_gas.py") == strip(ROOT/"experiments/EXP-013/square_gas.py")
    nb = table_of(nx.grid_2d_graph(6, 8, periodic=True))
    assert r.q.total_energy(nb) == pytest.approx(r.c.total_energy(nb)) == 0


def test_ising_weight_matches_even_subgraph_expansion():
    nb, _ = r.c.start(16, 4, 9, True)
    g = r.c.graph(nb)
    squares = sum(r.edge_squares(nb))//4
    hexagons = sum(1 for q in nx.simple_cycles(g, length_bound=6) if len(q) == 6)
    t = .02
    assert np.expm1(r.log_z(nb, t)) == pytest.approx(squares*t**4+hexagons*t**6, rel=3e-3)
    small = nx.cycle_graph(4)
    z = sum(np.exp(np.arctanh(.3)*sum(s[u]*s[v] for u, v in small.edges)) for s in
            ([1-2*(k >> i & 1) for i in range(4)] for k in range(16)))
    assert z == pytest.approx(16*np.cosh(np.arctanh(.3))**4*(1+.3**4))


def test_decisions():
    rows = [dict(arm=a, n=n, seed=s, squares=48 if n == 32 else 1, closed=2 if n == 32 else 1, three=.45 if a == "S" else .35)
            for a, n in r.JOBS for s in r.SEEDS]
    rows += [dict(arm="Z", n=16, seed=s, squares=24, closed=1, three=1., cube=s < 3010) for s in range(3000, 3012)]
    df, limit = pd.DataFrame(rows), [dict(max_error=e) for e in (3, 2, 1, .25)]
    assert all(v["passed"] for v in r.decide(df, limit).values())
    df.loc[(df.arm == "S0") & (df.n == 64) & (df.seed < 3002), "closed"] = 0
    df.loc[(df.arm == "T") & (df.n == 112) & (df.seed < 3002), "three"] = .36
    df.loc[(df.arm == "Z") & (df.seed == 3000), "cube"] = False
    d = r.decide(df, [dict(max_error=e) for e in (3, 2, 2, .2)])
    assert not any(v["passed"] for v in d.values())
    with pytest.raises(ValueError):
        r.decide(df.iloc[1:], limit)
    df.loc[0, "squares"] = 1000
    with pytest.raises(ValueError):
        r.decide(df, limit)
