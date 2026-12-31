"""Controls for EXP-076 on supplied tori."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"experiments/EXP-076"))
import run_exp076 as e


def torus(a, b):
    return nx.to_numpy_array(nx.convert_node_labels_to_integers(nx.grid_2d_graph(a, b, periodic=True)), dtype=np.int8)


def test_rule_undoes_itself():
    rng = np.random.default_rng(1)
    A = nx.to_numpy_array(nx.random_regular_graph(4, 40, seed=2), dtype=np.int8)
    M, before, now = e.close(A), rng.random((5, 40)) < .3, rng.random((5, 40)) < .3
    a, b = before, now
    for _ in range(50):
        a, b = e.tick(a, b, M)
    b, a = a, b
    for _ in range(50):
        a, b = e.tick(a, b, M)
    assert (a == now).all() and (b == before).all()


def test_dominoes_live_on_a_torus_and_die_at_a_defect():
    A = torus(8, 10)
    assert len(e.dominoes(A)) == 4*80 and (e.close(A).sum(1) == 8).all()
    assert (e.lives(A)[0] == e.TICKS).all()
    B = A.copy()
    for a, b, q in ((0, 1, 0), (44, 45, 0), (0, 45, 1), (1, 44, 1)):
        B[a, b] = B[b, a] = q
    bent = np.zeros(80, bool)
    bent[[0, 1, 44, 45]] = True
    life, near = e.lives(B, bent)
    assert (life < e.SHORT).any() and near[life < e.SHORT].all() and (life == e.TICKS).any()


def test_courses_match_a_large_torus():
    courses = [e.grid_run(c) for c in e.CLASSES]
    assert [len(s)-1 for s, _ in courses] == [4, 6, 4, 6, 4, 5, 7, 4, 7, 5, 9, 9, 10]
    wide = np.array(e.collide(torus(16, 18), courses))
    assert (wide[:, 0] == 8*288).all() and (wide == wide[:, :1]).all()
    tight = np.array(e.collide(torus(6, 10), courses))
    assert (tight[:, 1] == tight[:, 3]).all() and (tight[:, 1] < tight[:, 0]).all() and (tight[:, 2] < tight[:, 0]).any()


def test_some_pairs_leave_at_right_angles():
    states, _ = e.grid_run(("head-on", 4, 1, (1, 4), (0, -1)))
    before, now = states[-1]
    moves = {tuple(np.sign(np.array(q)-p)) for p in before for q in now if abs(np.array(q)-p).sum() == 1 and q not in before}
    assert (1, 0) in moves and (-1, 0) in moves


def test_gates_can_fail():
    good = [dict(closed=True, life=[200]*8, near=[False]*8, twin=[0]*8, collisions=[[8, 4, 8, 4]]*13) for _ in range(10)]
    bad = [dict(closed=False, life=[3]*9+[200], near=[True]*9+[False])]
    out = e.judge(good+bad)
    assert out["H117a"] and out["H117b"] and out["H117c"]
    assert not e.judge([dict(good[0], life=[200]*7+[199]), *good[1:], *bad])["H117a"]
    assert not e.judge([dict(good[0], collisions=[[8, 4, 8, 3]]*13), *good[1:], *bad])["H117b"] and not e.judge(good[1:]+bad)["H117b"]
    assert not e.judge(good+[dict(closed=False, life=[3]*5+[200]*5, near=[True]*10)])["H117c"] and not e.judge(good+[dict(bad[0], near=[False]*10)])["H117c"]
