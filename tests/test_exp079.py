"""First changes and boundary checks independent of EXP-079 evaluation outcomes."""
from pathlib import Path
import sys
import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"experiments/EXP-079"))
import doors as d


def test_preparations_and_label_independence():
    for n, count in [(64, 17), (100, 25)]:
        assert len(d.decks(n)) == count
        for i, deck in enumerate(d.decks(n)):
            A, S = d.prepare(n, i)
            assert S.sum() == 0 and not (A*(S.T == S)).any()
            assert d.classify(nx.from_numpy_array(A)).key == deck.key
        perm = np.random.default_rng(n).permutation(n)
        B = A[perm][:, perm].copy()
        assert d.classify(nx.from_numpy_array(B)).key == deck.key
        def weight(a, s):
            moves, w = d.first(a, s, np.argwhere(np.triu(a)), .43)
            assert (w >= 0).all() and (w.sum(0) > 0).all() and 0 < w.sum() < 1
            return w.sum(0)
        np.testing.assert_allclose(weight(A, S), weight(B, -S[:, perm].copy()), rtol=1e-10, atol=0)


def test_disorder_cutoff_and_surface():
    for n, threshold in ((64, 11), (100, 16)):
        A, S = d.prepare(n, 0)
        s = list(d.law._compute_full_state(A))
        assert d.boundary(A, S, s, threshold) == d.decks(n)[0].key
        assert d.boundary(A, np.ones_like(S), s, threshold) is None
        edges = np.argwhere(np.triu(A))
        for j, (u, v) in enumerate(edges[:threshold], 1):
            s[3][u, v] = s[3][v, u] = .25
            assert d.boundary(A, S, s, threshold) == ("D" if j == threshold else None)


def test_interrupt_matches_reference_step_by_step():
    A, S = d.prepare(64, 0)
    moves, w = d.first(A, S, np.argwhere(np.triu(A)), .43)
    B = d.change(A, moves[w.sum(1).argmax()])
    C = B.copy()
    initial = list(d.law._compute_full_state(C))
    # A hot run makes the first interrupt cheap. The threshold is chosen
    # to be crossed on the first accepted move with at least one bent link.
    threshold = 1
    seed = np.uint64(400)
    result = d.follow(B, S, list(d.law._compute_full_state(B)), seed, 4., 5000, threshold, False)
    for step in range(1, 5001):
        initial[4], initial[5], _, accepted, seed = d.law._run_stage_numba(
            S, C, *initial, -3., 0., 10., 7.5, 2., 4., 1, 0, 0, .005, .96, np.uint64(seed))
        if accepted and d.boundary(C, S, initial, threshold) is not None:
            break
    assert result == ("D", step) and np.array_equal(B, C)
