"""Independent set-valued collision replay and exact linear checks for A02."""
import csv
import json
import math
from fractions import Fraction
from itertools import combinations

import networkx as nx
import numpy as np
import pytest

from gas import circuits, draw, ports, route_stats, tick
from run import HERE, NREP, SIZES, oracle, panel, parse, quotient
from transfer import scan


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def collide(bits, pair, scatter):
    moved = {int(pair[i]) for i in bits}
    if scatter:
        for i in range(0, len(pair), 4):
            block = set(range(i, i+4))
            incident = block & bits
            if (pair[i] != i and len(incident) == 2 and
                    all(pair[k] in incident for k in incident)):
                moved ^= block
    return moved


def step(bits, p, pair, backward=False, scatter=True):
    def stream(b):
        return {int(p.rev[i]) for i in b}
    if backward:
        return collide(stream(bits), pair, scatter)
    return stream(collide(bits, pair, scatter))


def coarse(bits, n):
    return sum(math.log2(math.comb(4, sum(i in bits for i in range(k, k+4))))
               for k in range(0, 4*n, 4))/(4*n)


def product(a, b):
    return nx.convert_node_labels_to_integers(
        nx.cartesian_product(nx.cycle_graph(a), nx.cycle_graph(b)))


@pytest.mark.parametrize("s", [1, 2, 3])
def test_local_truth_table(s):
    pair = np.arange(4) ^ s
    out = set()
    for mask in range(16):
        x = np.array([(mask >> i) & 1 for i in range(4)], dtype=np.int8)
        y = tick(x, np.arange(4), pair, False, True)
        assert set(np.flatnonzero(y)) == collide(set(np.flatnonzero(x)), pair, True)
        assert np.array_equal(tick(y, np.arange(4), pair, True, True), x)
        assert y.sum() == x.sum()
        out.add(tuple(y))
    assert len(out) == 16
    assert collide({0, s}, pair, True) == set(range(4)) - {0, s}


def rank(rows):
    # Sparse row elimination over the rationals, no tolerance decisions.
    basis = {}
    for r in rows:
        while r:
            j = min(r)
            c = r[j]
            if j not in basis:
                basis[j] = {i: x/c for i, x in r.items()}
                break
            for i, x in basis[j].items():
                r[i] = r.get(i, 0) - c*x
                if not r[i]:
                    del r[i]
    return len(basis)


@pytest.mark.parametrize("key", ["torus-6-0-6", "diagonal-6-6-0", "axial-6-6-0",
                                 "torus-36-5-1"])
def test_rank_and_local_routing(key):
    d = parse(key)
    g = quotient(d)
    p = ports(g)
    for i, (u, v) in enumerate(p.arc):
        w, z = p.arc[p.pair[i]]
        assert v == z and u != w and set(g[u]) & set(g[w]) == {v}
    assert oracle(d) == circuits(p.rev[p.pair])
    for pair in (p.pair, draw(p, 0, 1)[0]):
        count = circuits(p.rev[pair])
        for scatter in (False, True):
            rows = []
            for v in g:
                for mask in range(1, 16):
                    bits = {4*v+j for j in range(4) if (mask >> j) & 1}
                    y = step(bits, p, pair, scatter=scatter)
                    rows.append({j: Fraction(int(j in bits)-int(j in y)) for j in bits ^ y})
            assert len(p.arc)-rank(rows) == (count+1 if scatter else 2*count)


@pytest.mark.parametrize("g", [product(6, 24), product(6, 80),
    nx.convert_node_labels_to_integers(nx.lexicographic_product(
        nx.cycle_graph(24), nx.empty_graph(2))),
    nx.random_regular_graph(4, 48, seed=440), quotient(parse("torus-6-1-8")),
    quotient(parse("diagonal-6-6-0"))])
def test_equivariance(g):
    n = len(g)
    p = ports(g)
    rng = np.random.default_rng(7701)
    if n in (144, 480):
        t = math.isqrt(n)//2
        assert route_stats(p, p.pair, t) == (t + min(t % 6, 6-t % 6))/(2*t)
    if n == 48 and not nx.is_bipartite(g) and p.active.all():
        assert route_stats(p, p.pair, 3) == 1
    for perm in (rng.permutation(n), np.arange(n)[::-1]):
        h = nx.Graph()
        h.add_nodes_from(range(n))
        h.add_edges_from(sorted((min(perm[i], perm[j]), max(perm[i], perm[j]))
                                for i, j in g.edges()))
        hp = ports(h)
        idx = {a: i for i, a in enumerate(hp.arc)}
        reindex = np.array([idx[perm[i], perm[j]] for i, j in p.arc])
        assert np.array_equal(hp.pair[reindex], reindex[p.pair])
        x = rng.integers(2, size=len(p.arc), dtype=np.int8)
        z = np.empty_like(x)
        z[reindex] = x
        for _ in range(10):
            x = tick(x, p.rev, p.pair, False, True)
            z = tick(z, hp.rev, hp.pair, False, True)
            assert np.array_equal(z[reindex], x)


def test_reflection_and_free_superposition():
    g = nx.convert_node_labels_to_integers(nx.lexicographic_product(
        nx.cycle_graph(24), nx.empty_graph(2)))
    p = ports(g)
    assert not p.active.any()
    assert route_stats(p, p.pair, 3) == pytest.approx(1/3)
    p = ports(product(6, 6))
    x, y = np.random.default_rng(91).integers(2, size=(2, 144), dtype=np.int8)
    free = lambda z: tick(z, p.rev, p.pair, False, False)
    assert np.array_equal(free(x ^ y), free(x) ^ free(y))
    assert np.array_equal(free(x), tick(x, p.rev, p.pair, False, False))


def test_independent_replay_and_display():
    trace = json.loads((HERE/"trace.json").read_text())
    for r in read("replicates.csv"):
        n, idx, rep = (int(r[k]) for k in ("n", "idx", "rep"))
        if idx != 0 or rep != 0:
            continue
        p = ports(quotient(parse(r["deck"])))
        null, source, x, flip = draw(p, idx, rep)
        initial = set(np.flatnonzero(x))
        T = math.ceil(2*math.sqrt(n))
        for name, pair in [("", p.pair), ("null_", null), ("free_", p.pair)]:
            scatter = name != "free_"
            for backward in (True, False):
                b = initial.copy()
                for _ in range(T):
                    b = step(b, p, pair, backward, scatter)
                col = "backward" if backward else "forward"
                assert float(r[name+col]) == pytest.approx(coarse(b, n)-coarse(initial, n))
            z = b ^ {flip}
            for k in range(T+1):
                if n == 48 and scatter:
                    key = "intrinsic" if not name else "quenched"
                    assert trace["deck"] == r["deck"]
                    hist = np.bincount([i//4 for i in b ^ z], minlength=n)
                    assert hist.tolist() == trace["frames"][key][k]
                if k < T:
                    z = step(z, p, pair, True, scatter)
                    b = step(b, p, pair, True, scatter)
            assert b == initial and len(z ^ b)/(4*n) == float(r[name+"damage"])


def test_primary_tables():
    rows = read("replicates.csv")
    assert len(rows) == len(panel())*NREP
    assert len({(r["deck"], r["rep"]) for r in rows}) == len(rows)
    for r in rows:
        d = parse(r["deck"])
        if 2*(math.isqrt(d.n)//2) <= d.systole:
            assert float(r["E"]) == 1
        for k in ("damage", "null_damage", "free_damage"):
            assert round(float(r[k])*4*d.n) % 2 == 1
        assert float(r["free_damage"]) == 1/(4*d.n)
    assert [int(r["n"]) for r in read("gates.csv")] == list(SIZES)


def test_transfer():
    for exp in (36, 38, 40):
        name = f"transfer_{exp:03}.csv"
        if exp == 40 and not (HERE/name).exists():
            continue
        rows = read(name)
        data, groups = scan(exp, rows[0]["commit"])
        assert [{k: str(v) for k, v in r.items()} for r in data] == rows
        assert [{k: str(v) for k, v in r.items()} for r in groups] == read(
            f"transfer_{exp:03}_arms.csv")
        if exp != 40:
            assert sum(r["surface"] for r in data) == 2
