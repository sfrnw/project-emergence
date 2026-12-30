"""Synthetic checks frozen before collecting any EXP-070b trajectories."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments/EXP-070b"))
import run_exp070b as r


def test_energy():
    # Complete bipartite K4,4 has degree four and no same-sign link.
    signs = np.array([[1]*4 + [-1]*4], np.int8)
    A = (signs.T != signs).astype(np.int8)
    assert r.metrics(A, signs, A.sum(1)) == (0, 0, 0, -256)
    A[0, 4] = A[4, 0] = 0
    assert r.metrics(A, signs, A.sum(1)) == (0, 4, 0, -252)
    signs[0, 0] = -1
    assert r.metrics(A, signs, A.sum(1)) == (-2, 4, 3, -84)


def test_swaps():
    assert list(r.edges(1, 4)) == [1, 0, 2]
    assert list(r.edges(0, 4)) == [0, 2, 1]
    assert r.exchange(1., 1., .5, 0., 0., .999)
    assert r.exchange(1., 1., .5, 0., 2., .36)
    assert not r.exchange(1., 1., .5, 0., 2., .37)
    assert r.exchange(1., 1., .5, 2., 0., .99)


def test_delivery_and_trip():
    # Walker zero goes 0 -> 1 -> 2 -> 1 -> 0. First arrival is unbalanced.
    d = dict(ids=np.array([[0, 1, 2], [1, 2, 0]]), swaps=np.ones((2, 2), bool),
             M=np.array([[2, -2, 0], [2, 2, 0]]), W=np.full((2, 3), 8), F=np.zeros((2, 3)))
    assert r.observations(d) == dict(final_M=0, trips=1, supply=True, delivery=True)
    for k, v in (("M", -2), ("W", 12), ("F", 1)):
        lost = {key: a.copy() for key, a in d.items()}
        lost[k][1, 2] = v
        assert r.observations(lost)["supply"] and not r.observations(lost)["delivery"]
    d["swaps"][:] = False
    d["ids"][1] = d["ids"][0]
    assert r.observations(d) == dict(final_M=2, trips=0, supply=True, delivery=False)


def test_paired_gates():
    rows = [dict(n=n, seed=j, arm=a, final_M=0, trips=0, supply=j < 6, delivery=j < 4 and a=="on")
            for n in (36, 48) for j in range(8) for a in ("on", "off")]
    t = r.summarize(rows)
    assert t["sizes"]["pooled"]["p"] == 1 and not t["H104a"] and t["H104b"]
    for row in rows:
        if row["arm"] == "off" and row["seed"] < 3:
            row["final_M"] = -2
    rows[0]["delivery"] = False
    t = r.summarize(rows)
    assert t["H104a"] and not t["H104b"] and t["sizes"]["pooled"]["p"] == 1/64
