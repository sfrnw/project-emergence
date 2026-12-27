"""A01 regression controls. All graph probes start from bare adjacency."""
import csv
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import factorial
from random import Random

import networkx as nx
import numpy as np
import pytest

from census import (HERE, SIZES, aggregate, archive_scan, bliss, candidates,
                    census, checkerboard_masses, quotient, rebuild, record)
from surface import Deck, NotSurface, classify, hnf, minima_squared, orbit, shape


def product(a, b):
    return nx.cartesian_product(nx.cycle_graph(a), nx.cycle_graph(b))


def seam(b):
    g = product(6, b)
    for i in range(6):
        g.remove_edge((i, b-1), (i, 0))
        g.add_edge((i, b-1), ((i+1) % 6, 0))
    return g


def face_matrix(g):
    """Independent enumeration by opposite pairs, oriented edge incidence."""
    edges = {tuple(sorted(e)): j for j, e in enumerate(g.edges())}
    faces = set()
    for x, y in combinations(g, 2):
        for i, j in combinations(set(g[x]) & set(g[y]), 2):
            f = [x, i, y, j]
            faces.add(min(tuple(w[k:]+w[:k]) for w in (f, f[::-1]) for k in range(4)))
    matrix = np.zeros((len(faces), len(edges)), dtype=int)
    for i, f in enumerate(sorted(faces)):
        for u, v in zip(f, f[1:] + f[:1]):
            matrix[i, edges[tuple(sorted((u, v)))]] = 1 if u < v else -1
    return matrix, edges


def homology_length(g, matrix, edges):
    """Shortest mod-two nonboundary via fundamental cycles of all BFS trees."""
    basis = {}

    def reduce_mask(mask):
        while mask and mask.bit_length() in basis:
            mask ^= basis[mask.bit_length()]
        return mask

    for row in matrix:
        residual = reduce_mask(sum(1 << int(i) for i in np.flatnonzero(row)))
        if residual:
            basis[residual.bit_length()] = residual
    best = len(g)+1
    for root in g:
        path = {root: 0}
        for u, v in nx.bfs_edges(g, root):
            path[v] = path[u] ^ (1 << edges[tuple(sorted((u, v)))])
        for (u, v), i in edges.items():
            mask = path[u] ^ path[v] ^ (1 << i)
            if mask.bit_count() < best and reduce_mask(mask):
                best = mask.bit_count()
    return best


@pytest.mark.parametrize("b", [6, 8])
def test_shifted_seam_is_flat_without_coloring(b):
    g = seam(b)
    d = classify(g)
    assert d.kind == "torus" and not d.bipartite and d.systole == 6
    assert not nx.is_bipartite(g) and len(g) == 6*b
    assert d.translations in orbit((6, -1, b))


@pytest.mark.parametrize("b", [24, 80])
def test_thin_product(b):
    deck = classify(product(6, b))
    assert deck.n == 6*b and deck.systole == 6 and deck.bipartite
    assert deck.aspect == b/6 and deck.aut == 4*deck.n
    assert shape(deck.n, deck.systole) == "thin"


@pytest.mark.parametrize("m", [6, 8, 24, 80])
def test_branched_ricci_flat_blowups(m):
    g = nx.lexicographic_product(nx.cycle_graph(m), nx.empty_graph(2))
    assert nx.is_bipartite(g)
    with pytest.raises(NotSurface):
        classify(g)


@pytest.mark.parametrize("g", [
    nx.Graph(), nx.MultiGraph(product(6, 6)), nx.DiGraph(product(6, 6)),
    nx.disjoint_union(product(6, 6), product(6, 6)), nx.path_graph(9),
    nx.complete_graph(5), product(4, 6), nx.hypercube_graph(4),
    nx.complete_bipartite_graph(4, 4), nx.random_regular_graph(4, 36, seed=7)
])
def test_invalid(g):
    with pytest.raises(NotSurface):
        classify(g)


def test_loop():
    g = product(6, 6)
    g.add_edge((0, 0), (0, 0))
    with pytest.raises(NotSurface):
        classify(g)


def test_odd_short_period_and_axial_parity():
    assert classify(product(3, 12)) == Deck("torus", (3, 0, 12))
    assert classify(product(3, 3)).systole == 3
    assert not Deck("axial", (3, 5, 0)).admissible
    with pytest.raises(NotSurface):
        classify(quotient(Deck("axial", (3, 5, 0))))
    assert Deck("axial", (3, 6, 0)).admissible


@pytest.mark.parametrize("params", [(5, 8, 1), (6, 9, 0), (6, 8, 0), (6, 8, 1)])
def test_axial_from_seam(params):
    p, q, k = params
    g = product(p, q)
    for y in range(q):
        g.remove_edge((p-1, y), (0, y))
        g.add_edge((p-1, y), (0, (k-y) % q))
    d = classify(g)
    assert d == Deck("axial", params)
    assert d.bipartite == (q % 2 == 0 and (p+k) % 2 == 0)


def test_lattice_and_boundary_conventions():
    assert hnf([(0, -6), (-6, 0), (6, -6)]) == (6, 0, 6)
    assert hnf([(6, 6), (6, -6)]) == (12, 6, 6)
    assert minima_squared((36, 5, 1)) == (26, 50)
    assert minima_squared((12, 6, 6)) == (72, 72)
    assert [shape(n, 6) for n in (36, 48, 64)] == ["compact", "intermediate", "thin"]
    assert classify(product(6, 6)).labelled == factorial(36)//288


def test_cutoff_against_all_small_candidates():
    for n in range(1, 50):
        for d in candidates(n):
            g = quotient(d)
            try:
                obs = classify(g)
            except NotSurface as error:
                # The local link check must reject bad wraps before normalization.
                assert "Deck" not in str(error)
                assert not d.admissible
            else:
                assert d.admissible and obs == d


@pytest.mark.parametrize("n", [36, 48])
def test_homology_and_orientability(n):
    for d in candidates(n):
        if not d.admissible:
            continue
        g = quotient(d)
        matrix, edges = face_matrix(g)
        assert matrix.shape == (n, 2*n)
        assert np.all(np.abs(matrix).sum(axis=0) == 2)
        assert n - np.linalg.matrix_rank(matrix) == int(d.kind == "torus")
        assert homology_length(g, matrix, edges) == d.systole
        assert classify(rebuild(g, list(reversed(range(n))))) == d
        assert bliss(g)[1] == d.aut


def test_archives_and_canonical_representatives():
    rng = Random(10101)
    forms = {n: census(n, rng)[1] for n in (36, 48)}
    hits = archive_scan(forms, rng)
    expected = [Deck("torus", (36, 5, 1)), Deck("diagonal", (6, 6, 0)),
                Deck("diagonal", (6, 6, 0)), Deck("torus", (18, 4, 2))]
    assert list(hits.values()) == expected
    assert all(d.bipartite and d.systole == 6 for d in expected)
    with (HERE / "archive.csv").open() as f:
        assert [r["deck"] for r in csv.DictReader(f)] == [d.key for d in expected]


def test_exact_saved_census():
    with (HERE / "classes.csv").open() as f:
        data = list(csv.DictReader(f))
    with (HERE / "totals.csv").open() as f:
        totals = list(csv.DictReader(f))
    assert {int(r["n"]) for r in data} == set(SIZES)
    assert len(totals) == len(SIZES)*16
    for n in SIZES:
        selected = [r for r in data if int(r["n"]) == n]
        group = sorted(d for d in candidates(n) if d.admissible)
        assert selected == [{k: str(v) for k, v in record(d).items()} for d in group]
        reduced = Counter()
        for row in selected:
            weight = Fraction(row["reduced_mass"])
            assert weight * factorial(n) == int(row["labelled_graphs"])
            if int(row["bipartite"]):
                reduced[row["family"], int(row["systole"])] += weight
        assert checkerboard_masses(n) == reduced
        assert [r for r in totals if int(r["n"]) == n] == [
            {k: str(v) for k, v in r.items()} for r in aggregate(n, group)]
