"""Independent graph matching, set-valued port dynamics and timing checks."""
import csv
import io

import networkx as nx
import numpy as np
import pytest

from archive import HERE, blob, panel, ports, scan
from census import bliss, quotient
from run import parse
from test_a02 import step
from test_transfer040 import pulse
from timed import DURATIONS, T, draw, evolve, intervene, trace


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def observed():
    return panel()


def test_transfer():
    catalogue = {bliss(quotient(parse(r["deck"])))[0]: r for r in read("../A01/classes.csv")
                 if r["n"] in ("36", "48")}
    runs = {(r["arm"], int(r["n"]), int(r["seed"])): r
            for r in csv.DictReader(io.StringIO(blob("runs.csv").decode("utf-8-sig")))}
    records = read("transfer_046.csv")
    assert len(records) == len(runs) == 48
    for (r, g, p), saved in zip(scan(), records, strict=True):
        assert {k: str(v) for k, v in r.items()} == saved
        run = runs[r["arm"], r["n"], r["seed"]]
        item = catalogue.get(bliss(g)[0])
        assert bool(item) == bool(r["surface"]) == (run["spin_blind_flat_surface"] == "True")
        if item:
            assert item["deck"] == r["deck"]
            assert item["systole"] == str(r["L"]) == run["systole_f2"]
        paired, e = pulse(g)
        assert paired == r["paired"] and e == pytest.approx(r["E"])
    assert sum(int(r["pulses"]) for r in records) == 8064


def direct(p, seed, rep, start, h, prep, grow, scatter=True):
    j, maps, starts, _ = draw(p, seed, rep)
    original = set(np.flatnonzero(starts[start]))
    clean = original.copy()
    for _ in range(h):
        clean = step(clean, p, maps[prep])
    triple = set(range(j//4*4, j//4*4+4)) - {j}
    a = (clean-triple) | {int(p.pair[j])}
    b = a ^ triple
    assert len(step(a, p, maps[grow]) ^ step(b, p, maps[grow])) == 1
    # Compute reachable owners by direct walk layers rather than parity.
    layers = [{j//4}]
    neighbors = [set() for _ in p.active]
    for v, w in p.arc:
        neighbors[v].add(w)
    for _ in range(T):
        layers.append(set().union(*(neighbors[v] for v in layers[-1])))
    window = {i for i in original if i//4 in layers[h]}
    counts, frames = [], []
    for t in range(T+1):
        assert {i//4 for i in a ^ b} <= layers[t]
        if scatter and prep == grow and t == h:
            assert {i//4 for i in (original ^ a) | (original ^ b)} <= layers[h]
        counts.append([len(a ^ b), len(a & window)+len(b & window),
                       len(a & (original-window))+len(b & (original-window))])
        frames.append(np.bincount([i//4 for i in a ^ b], minlength=len(p.active)).tolist())
        if t < T:
            a, b = [step(z, p, maps[grow], True, scatter) for z in (a, b)]
    return counts, frames


def test_replay(observed):
    curves = np.load(HERE/"curves.npz")["curves"]
    assert curves.shape == (15, 256, 2, 3, 2, 2, 25, 3)
    assert np.all(curves[...,0] % 2 == 1)
    for i, (row, _, p) in enumerate(observed):
        for s, rep in enumerate([0, 255]):
            for k, h in enumerate(DURATIONS):
                for a in range(2):
                    for b in range(2):
                        expected, _ = direct(p, row["seed"], rep, s, h, a, b)
                        assert np.array_equal(expected, curves[i,rep,s,k,a,b])


def test_rebuild_free_and_local(observed):
    r, g, p = observed[0]
    perm = np.random.default_rng(108).permutation(len(g))
    graph = nx.Graph()
    graph.add_nodes_from(range(len(g)))
    graph.add_edges_from(sorted(tuple(sorted((perm[i], perm[j]))) for i, j in g.edges()))
    q = ports(graph)
    loc = {a: i for i, a in enumerate(q.arc)}
    lift = np.array([loc[perm[u], perm[v]] for u, v in p.arc])
    assert np.array_equal(q.pair[lift], lift[p.pair])
    j, routes, starts, _ = draw(p, r["seed"], 0)
    x = starts[0]
    a, b = intervene(evolve(x, p.rev, p.pair, 12, False), p.pair, j, True)

    def push(z):
        target = np.empty_like(z)
        target[lift] = z
        return target

    for k, pair in enumerate(routes):
        args = (x, a, b, j, p.rev, pair, 12, p.dist[j//4].astype(int))
        expected = trace(*args, k == 0)
        actual = trace(push(x), push(a), push(b), lift[j], q.rev, push(lift[pair]),
                       12, q.dist[lift[j]//4].astype(int), k == 0)
        assert np.array_equal(expected, actual)
        free = trace(*args, False, False)
        assert np.all(free[:,0] == 3)
        assert np.array_equal(direct(p, r["seed"], 0, 0, 12, 0, k, False)[0], free)
