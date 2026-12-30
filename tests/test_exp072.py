"""Exact controls for EXP-072 on small networks. No evaluation data."""
from itertools import product
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"experiments/EXP-072"))
import run_exp072 as e


def small(n):
    return nx.to_numpy_array(nx.random_regular_graph(4 if n > 6 else 3, n, seed=2), dtype=np.int8)


def law(A, kind, k):
    """Stationary law from the full transition matrix of one random single-site step."""
    n = len(A)
    states = np.array(list(product((-1, 0, 1) if kind == 2 else (-1, 1), repeat=n)))
    at, P = {tuple(s): i for i, s in enumerate(states)}, np.zeros((len(states),)*2)
    for i, s in enumerate(states):
        for v in range(n):
            h = int(A[v] @ s)
            if kind == 2:
                w = np.exp(k*h*np.array([-1, 0, 1]))
                options = zip((-1, 0, 1), w/w.sum())
            else:
                p = 1/(1+np.exp(-2*k*h)) if kind == 0 else .5 if h == 0 else 1/(1+np.exp(-k)) if h > 0 else 1/(1+np.exp(k))
                options = ((1, p), (-1, 1-p))
            for value, p in options:
                q = s.copy()
                q[v] = value
                P[i, at[tuple(q)]] += p/n
    p = np.full(len(P), 1/len(P))
    for _ in range(400):
        p = p @ P
    M = np.linalg.matrix_power(P, 4096)
    p = p @ M
    return states, P, p


@pytest.mark.parametrize("kind,n", [(0, 8), (1, 8), (2, 6)])
def test_chain_reaches_exact_stationary_law(kind, n):
    A = small(n)
    k = .6*e.K[kind]
    states, P, p = law(A, kind, k)
    assert np.abs(p @ P-p).max() < 1e-12
    m = states.mean(1)
    exact = np.array([p @ abs(m), p @ m**2, p @ m**4])
    if kind != 1:
        energy = np.einsum("si,ij,sj->s", states, A, states)/2
        w = np.exp(k*energy)
        assert np.allclose(p, w/w.sum(), atol=1e-10)
    b = e.chain(*e.pack(A), kind, k, 1000, 800_000, 8, 12345+kind)
    assert (abs(b.mean(0)-exact) < 6*b.std(0, ddof=1)/8**.5+2e-4).all()


def test_majority_breaks_detailed_balance():
    _, P, p = law(small(8), 1, .6*e.K[1])
    flow = p[:, None]*P
    assert abs(flow-flow.T).max() > 1e-4


def test_twin_keeps_degrees_and_loses_squares():
    A = nx.to_numpy_array(nx.convert_node_labels_to_integers(nx.grid_2d_graph(8, 8, periodic=True)), dtype=np.int8)
    B = e.shuffled(A, np.random.default_rng(3))
    assert (A.sum(1) == B.sum(1)).all() and (B == B.T).all() and not B.diagonal().any()
    assert nx.is_connected(nx.from_numpy_array(B))
    squares = lambda M: (np.triu((M.astype(int) @ M), 1)*(np.triu((M.astype(int) @ M), 1)-1)//2).sum()//2
    assert squares(A) == 64 and squares(B) < 32


def test_labels_do_not_matter():
    A = small(12)
    order = np.random.default_rng(1).permutation(12)
    runs = [e.chain(*e.pack(M), 1, 2., 1000, 200_000, 8, 5) for M in (A, A[np.ix_(order, order)])]
    error = np.hypot(*(b.std(0, ddof=1)/8**.5 for b in runs))
    assert (abs(runs[0].mean(0)-runs[1].mean(0)) < 6*error).all()


def test_estimator_recovers_planted_crossing():
    def planted(n, t0, y):
        return .6+.3*(e.T-t0)*(n/36)**.5, y*np.log(n)+(e.T-t0)*n**.5/6
    t, y = e.crossing(planted(36, .97, .8), planted(64, .97, .8), 36, 64)
    assert abs(t-.97) < 1e-9 and abs(y-.8) < 1e-9
    assert np.isnan(e.crossing(planted(36, .5, .8), planted(64, .5, .8), 36, 64)).all()


def test_gates_can_fail():
    est = np.array([[[1., .87]]*3, [[.85, .72]]*3])
    low, high = est-.01, est+.01
    assert all(e.judge(est, low, high).values())
    for g, r, c, v, gate in ((0, 1, 0, 1.07, "H113a"), (0, 2, 1, .96, "H113b"), (1, 0, 0, .95, "H113c"), (1, 0, 1, .85, "H113c")):
        bad = est.copy()
        bad[g, r, c] = v
        assert not e.judge(bad, bad-.01, bad+.01)[gate]
    assert not e.judge(est, est-.2, est+.2)["H113c"]
