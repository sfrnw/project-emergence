"""Controls for EXP-078 on supplied tori and random graphs."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"experiments/EXP-078"))
import run_exp078 as e


def torus(a, b):
    return nx.to_numpy_array(nx.convert_node_labels_to_integers(nx.grid_2d_graph(a, b, periodic=True)), dtype=np.int64)


def slow(A, before, now):
    """The rule once more, straight from the words of the protocol."""
    n = len(A)
    count = A @ now.astype(int)
    new = np.array([(count[v] == (0 if now[v] else 3)) != before[v] for v in range(n)])
    word = {(0, 0): "dark", (0, 1): "born", (1, 0): "gone", (1, 1): "stayed"}
    k = [word[int(now[v]), int(new[v])] for v in range(n)]
    pair = lambda u, v: {k[u], k[v]} in ({"dark", "born"}, {"dark", "gone"}, {"born"})
    B = A.copy()
    for u in range(n):
        for v in range(u):
            if pair(u, v) and any(A[u, x] and A[v, x] and not pair(u, x) and not pair(v, x) for x in range(n)):
                B[u, v] = B[v, u] = 1-A[u, v]
    return B, now, new


def test_rule_matches_the_words_and_runs_backward():
    rng, changed = np.random.default_rng(3), 0
    for seed in range(6):
        A = nx.to_numpy_array(nx.random_regular_graph(4, 30, seed=seed), dtype=np.int64) if seed % 2 else torus(5, 6)
        before, now = rng.random(30) < .15, rng.random(30) < .15
        S, B, last = e.run(A, before, now, 12)
        C, x, y = A, before, now
        for t in range(last):
            C, x, y = slow(C, x, y)
            assert (S[t+2] == y).all()
        assert (B == C).all()
        changed += (B != A).any()
        D, x, y = e.rewind(B, S[last], S[last+1], last)
        assert (D == A).all() and (x == before).all() and (y == now).all()
    assert changed >= 4


def test_labels_do_not_matter():
    rng, A = np.random.default_rng(4), torus(7, 8)
    s, p = e.begin(56, e.places(A)[10]), rng.permutation(56)
    S, B, _ = e.run(A, *s, 100)
    T, C, _ = e.run(A[np.ix_(p, p)], s[0][p], s[1][p], 100)
    assert (S[:, p] == T).all() and (B[np.ix_(p, p)] == C).all()


def test_walker_moves_only_with_its_links():
    A = torus(16, 16)
    P = e.places(A)
    assert len(P) == 1024
    C = A @ A
    for q in P[::97]:
        S, B, last = e.run(A, *e.begin(256, q), 80)
        assert e.steps(A, C, q, S, last) == 10 and (B != A).sum() == 20
        assert e.run(A, *e.begin(256, q), 80, False)[0].any(0).sum() == 3
        assert e.ahead(A, C, e.behind(A, C, q)) == q


def test_every_way_to_cross_a_trail_ends_in_return():
    A, n, seen = torus(30, 30), 900, {0: 0, 1: 0}
    C, at = A @ A, lambda i, j: i*30+j
    H = e.run(A, *e.begin(n, (at(8, 8), at(8, 9), at(9, 8))), 64)[1]
    marks = {frozenset(map(int, x)) for x in np.argwhere(H != A)}
    assert marks == {frozenset((at(8+i, 9+i), at(9+i, 8+i))) for i in range(8)}
    for x, y, dx, dy in [(6+i, 18, 1, -1) for i in range(-3, 6)]+[(18, 6+i, -1, 1) for i in range(-3, 6)]+[(4, 4+i, 1, 1) for i in range(1, 5)]:
        q = (at(x, y), *sorted((at(x+dx, y), at(x, y+dy))))
        kind, k = e.predict(e.chain(e.ahead, A, C, q, 12), marks, 12)
        plain = e.run(A, *e.begin(n, q), 8*12+48)[0]
        tau, end = e.read(A, C, H, q, 12, plain)
        seen[kind] += 1
        assert (end == 1 and tau in (8*k-2, 8*k+6)) if kind == 1 else (tau < 0 and end == 0)
    assert seen[0] >= 4 and seen[1] >= 8


def test_two_present_walkers_can_turn_through_links_alone():
    A, n, at = torus(40, 40), 1600, lambda i, j: i*40+j
    one, two = (at(8, 8), at(8, 9), at(9, 8)), (at(0, 36), at(1, 36), at(0, 35))
    D, s = e.distances(A), [e.begin(n, q) for q in (one, two)]
    S = e.run(A, s[0][0] | s[1][0], s[0][1] | s[1][1], 240)[0]
    a, b = (e.run(A, *x, 240)[0] for x in s)
    tau = int(np.flatnonzero((S != a | b).any(1))[0])
    assert min(D[np.ix_(x, y)].min() for x, y in zip(a[:tau+1], b[:tau+1])) >= 5
    assert S[-1].sum() <= 7


def test_gates_can_fail():
    base = lambda closed: dict(closed=closed, alone=np.array([[5, 0, 5, 3]]*20), twin_alone=np.array([[0, 0, 1, 3]]*20), returns=5, scattered=0,
                               readers=np.array([[0, 0, 0, 1, 2, 9, 14, 1]]*120+[[0, 0, 0, 0, -1, 9, -1, 0]]*120+[[0, 0, 1, 1, 2, 9, 14, 1]]*3), together=np.array([[1, 5, 1]]))
    rows = [base(True) for _ in range(30)]+[base(False)]
    out = e.judge(rows)
    assert out["H119a"] and out["H119b"] and out["H119c"]
    def spoil(key, value, closed=True):
        bad = [dict(r) for r in rows]
        bad[0 if closed else -1][key] = value
        return e.judge(bad)
    assert not spoil("alone", np.array([[2, 0, 5, 3]]))["H119a"] and not spoil("alone", np.array([[5, 0, 5, 4]]))["H119a"]
    late = rows[0]["readers"].copy()
    late[:120, 6] = 15
    assert not spoil("readers", late)["H119b"] and not spoil("alone", np.array([[2, 0, 5, 3]]*20), False)["H119c"]
    assert not spoil("alone", np.array([[5, 1, 5, 3]]*20), False)["H119c"]
