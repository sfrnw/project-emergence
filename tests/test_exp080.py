"""Controls for EXP-080 on supplied tori and random graphs."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"experiments/EXP-080"))
import run_exp080 as e

YES = np.ones(1, bool)


def torus(a, b):
    return nx.to_numpy_array(nx.convert_node_labels_to_integers(nx.grid_2d_graph(a, b, periodic=True)), dtype=np.int64)


def at(ports, v, w):
    """The port of v that leads to w."""
    return next(8*v+p for p in range(8) if ports[0][8*v+p]//8 == w)


def test_ports_need_no_coordinates():
    A = torus(7, 9)
    partner, sign, good = e.ports(A)
    assert good.all() and e.oriented(partner, sign) and (e.links(partner) == A).all()
    for v in range(63):
        x, y = partner[8*v]//8, partner[8*v+2]//8
        assert {abs(x-v) in (9, 54), abs(y-v) in (9, 54)} in ({True}, {False})
    shuffled = nx.to_numpy_array(nx.random_regular_graph(4, 60, seed=1), dtype=np.int64)
    partner, sign, good = e.ports(shuffled)
    assert good.sum() == 0 and e.ahead(partner[5], good) == partner[5]


def test_every_tick_can_be_undone():
    rng, moved = np.random.default_rng(5), 0
    holes = torus(8, 9)
    for u, v, x, y in ((0, 1, 10, 9), (40, 41, 50, 49)):
        holes[u, v] = holes[v, u] = holes[x, y] = holes[y, x] = 0
        holes[u, x] = holes[x, u] = holes[v, y] = holes[y, v] = 1
    for A in (torus(8, 9), holes):
        P, S, good = e.ports(A)
        far = e.distances(A)
        for k in range(1, 7):
            for tether in (0, 3):
                p, s, w = P.copy(), S.copy(), e.draw(rng, P, 1, k)[0]
                start, active = w.copy(), rng.random(k) < .8
                for _ in range(80):
                    e.tick(p, s, good, w, active, far, tether)
                moved += (p != P).any()
                assert (e.links(p).sum(1) == A.sum(1)).all() and (p[p[p >= 0]] == np.flatnonzero(p >= 0)).all()
                for _ in range(80):
                    e.untick(p, s, good, w, active, far, tether)
                assert (p == P).all() and (s == S).all() and (w == start).all()
    assert moved >= 15


def test_numbering_of_dots_and_ports_does_not_matter():
    rng, A = np.random.default_rng(6), torus(8, 9)
    partner, sign, good = e.ports(A)
    name = rng.permutation(72)
    B = np.zeros_like(A)
    B[np.ix_(name, name)] = A
    other, mark, fine = e.ports(B)
    assert fine.all()
    w = e.draw(rng, partner, 1, 3)[0]
    u = w.copy()
    for i, (a, h) in enumerate(w):
        v, p = a//8, a % 8
        nbr = lambda P, x, q: P[8*x+q]//8
        q = next(q for q in range(4) if nbr(other, name[v], q) == name[nbr(partner, v, p)])
        turn = next(t for t in (1, -1) if nbr(other, name[v], (q+t) % 4) == name[nbr(partner, v, (p+h) % 4)])
        u[i] = 8*name[v]+q, turn
    far = e.distances(A)
    for _ in range(60):
        e.tick(partner, sign, good, w, np.ones(3, bool), far, 0)
        e.tick(other, mark, fine, u, np.ones(3, bool), far, 0)
        assert (name[w[:, 0]//8] == u[:, 0]//8).all() and (e.links(other)[np.ix_(name, name)] == e.links(partner)).all()


def test_lone_walker_slips_the_sheet_by_one():
    A = torus(8, 10)
    partner, sign, good = P = e.ports(A)
    w, far = np.array([[at(P, 0, 1), 1]]), e.distances(A)
    assert e.loop(partner, good, w[0, 0]) == 10
    count = e.solo(partner, sign, good, far, w, 27)
    assert set(np.flatnonzero(count == 320)+1) == {9, 18, 27} and count.min() == 308
    side = partner[8*0+(w[0, 0]+1) % 4]//8
    up = (side//10-0) % 8
    e.forward(partner, sign, good, w, 9, far)
    B, C = e.links(partner), A.copy()
    for i in range(10):
        C[i, 10*up+i] = C[10*up+i, i] = 0
    for i in range(10):
        C[i, 10*up+(i+1) % 10] = C[10*up+(i+1) % 10, i] = 1
    assert (B == C).all() and w[0, 0]//8 == 9 and e.shape(B) != e.shape(A)


def test_two_walkers_change_each_other_without_contact():
    A = torus(10, 11)
    partner, sign, good = P = e.ports(A)
    starts = np.array([[[at(P, 0, 1), 1], [at(P, 54, 65), h]] for h in (1, -1)]+[[[at(P, 0, 1), 1], [at(P, 55, 56), 1]]])
    X = e.meet(partner, sign, good, e.distances(A), starts, 60, 0)
    assert e.mutual(X)[:2].all() and not e.mutual(X)[2]
    assert e.apart(X)[:2].any() and (X[:2, 5:] < 0).all()
    tied = e.meet(partner, sign, good, e.distances(A), starts, 60, 3)
    assert tied[:, 3].max() <= 3 < X[:2, 3].max()


def test_gates_can_fail():
    def net(closed, name):
        free = np.array([[5, 9, 4, 6, 380, -1, -1]]*60+[[-1, -1, 2, 1, 400, -1, -1]]*140)
        tied, none = free.copy(), np.array([[-1, -1, 2, 1, 400, -1, -1]]*200)
        tied[:, 3], tied[:60, 4] = 2, 330
        r = dict(name=name, closed=closed, dots=100, free=free if closed else np.concatenate([free[:10], none[:190]]), good=100, twin_good=0, twin_free=none)
        return dict(r, two_sided=True, tied=tied, alone=np.array([[10, 9, 1, 388, 1, 1]]*40), late=np.full((20, 3), 300), shape=np.arange(100.)) if closed else r
    rows = [net(True, str(i)) for i in range(39)]+[net(False, "o")]
    out = e.judge(rows)
    assert out["H120a"] and out["H120b"] and out["H120c"] and out["H120d"]

    def spoil(key, index, value, which=0, gate=""):
        bad = [dict(r) for r in rows]
        bad[which][key] = bad[which][key].copy()
        bad[which][key][index] = value
        return e.judge(bad)[gate]
    assert not spoil("alone", (0, 1), 8, gate="H120a") and not spoil("alone", (0, 3), 387, gate="H120a")
    assert not spoil("free", (slice(0, 40), 5), 7, gate="H120b") and not spoil("twin_free", (slice(0, 20), 0), 3, gate="H120d")
    assert not e.judge([dict(r, tied=r["free"]) if r["closed"] else r for r in rows])["H120c"]
    assert not e.judge([dict(r, free=r["twin_free"]) for r in rows])["H120b"]
