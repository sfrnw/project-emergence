"""EXP-018 parity factor, topological identity, chained moves and decisions. Written before primary data."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments/EXP-018"))
import run_exp018 as r
import pair_moves as m

b, top, f = r.b, r.top, r.f


def test_edge_bits_cancel_on_odd_edges():
    # A square, a domino and a full cube, as lists of squares over edges.
    cube = nx.hypercube_graph(3)
    edge = {frozenset(e): i for i, e in enumerate(cube.edges)}
    faces = [[edge[frozenset(e)] for e in zip(q, q[1:]+q[:1])] for q in nx.simple_cycles(cube, length_bound=4)]
    for squares, h in (([[0, 1, 2, 3]], .4), ([[0, 1, 2, 3], [3, 4, 5, 6]], .4), (faces, .4), (faces, 0.)):
        n = max(max(q) for q in squares)+1
        tau = 1-2*((np.arange(2**n)[:, None] >> np.arange(n)) & 1)
        weight = np.exp(h*tau.sum(1))
        for q in squares:
            weight = weight*tau[:, q].prod(1)
        odd = (np.bincount(np.concatenate(squares), minlength=n) % 2).sum()
        assert weight.sum() == pytest.approx((2*np.cosh(h))**n*np.tanh(h)**odd)


def test_ising_sum_by_elimination():
    nb = f.start(16, 4, 2)
    state = 1-2*((np.arange(2**16)[:, None] >> np.arange(16)) & 1)
    brute = np.ones(2**16)
    for u, v in b.edge_list(nb):
        brute *= 1+.4*state[:, u]*state[:, v]
    assert b.log_ising(nb, .4) == pytest.approx(np.log(brute.mean()))


def test_identity_on_known_surfaces():
    flat = b.e.build("torus", 8, 8, 0)
    assert top.pieces(flat) == ([(64, 0, 0)], 0, 0)
    # Swapping one pair of links in a torus leaves odd edges, so nothing may count as closed.
    broken = flat.copy()
    f.anneal(broken, np.zeros(1), 1, 3, r.RULES["bits"], True)
    assert sum(x[0] for x in top.pieces(broken)[0]) < 64


def test_cubes_are_recognized_as_spheres():
    nb = f.start(100, 4, 0)
    f.anneal(nb, r.BETAS, 600, 3, r.RULES["bits"], True)
    pieces, _, _ = top.pieces(nb)
    cubes = [x for x in pieces if x[0] == 8]
    assert cubes and all(x == (8, 2, 8) for x in cubes)
    g, sq = f.graph(nb), f.tables(nb)[1]
    g.remove_edges_from([(u, v) for u, v in list(g.edges) if sq[u, v] == 0])
    real = [g.subgraph(c) for c in nx.connected_components(g) if len(c) == 8]
    assert sum(nx.is_isomorphic(h, nx.hypercube_graph(3)) for h in real) == len(cubes)


def test_identity_on_annealed_even_states():
    seen = 0
    for seed in range(6):
        nb = f.start(48, 4, seed)
        f.anneal(nb, r.BETAS, 300, seed, r.RULES["bits"], True)
        pieces, other, links = top.pieces(nb)
        s = b.squares(nb)[2]
        assert all(4*x[1] == x[2] for x in pieces)
        if (s % 2 == 0).all():
            seen += 1
            assert links == 2*(sum(x[1] for x in pieces)+other) and s.sum()//4 == 48-links//2
    assert seen >= 3


def test_chained_moves_keep_energy_and_constraints():
    nb = f.start(48, 4, 3)
    for double in (0., .5, 1.):
        energy, _ = m.run(nb, 1.5, 20, 7, r.RULES["bits"], double, False)
        sq = f.tables(nb)
        assert sq[0].max() <= 2 and nx.is_connected(f.graph(nb))
        assert energy == pytest.approx(sum(r.RULES["bits"][sq[1][u, v]] for u in range(24) for v in nb[u]))


def test_decisions():
    w = pd.DataFrame([dict(n=n, t=x, ratio=q, margin=-1. if q == 0 else 1.) for n in (26, 28, 30, 36) for x in (.2, .4, .6) for q in (0., .3, 1.)])
    runs = pd.DataFrame([dict(rule=a, n=n, seed=s, even=True, long_links=20, chi=10, largest=int(.15*n) if a == "bits" else 58)
                         for a, n in r.RUNS for s in r.SEEDS])
    assert all(v["passed"] for v in r.decide(w, runs).values())
    w.loc[1, "margin"] = -1.
    runs.loc[0, "chi"] = 11
    runs.loc[(runs.n == 196) & (runs.rule == "bits") & (runs.seed < 7002), "largest"] = 100
    runs.loc[(runs.n == 196) & (runs.rule == "two-square"), "largest"] = 30
    assert not any(v["passed"] for v in r.decide(w, runs).values())
    with pytest.raises(ValueError):
        r.decide(w, runs.iloc[1:])
