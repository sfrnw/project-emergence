"""Synthetic controls for EXP-070e before sampling."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments/EXP-070e"))
import run_exp070e as e


def test_branch_isolation():
    state = ({"M": np.array([4])}, [[np.array([3, 0, 2, 1]), 6.0]], [2, 1, 0], np.random.default_rng(42))
    a, b = e.fork(state)
    a[0]["M"][0] = 8
    a[1][0][0][0] = 0
    a[1][0][1] = -1
    a[2][0] = 0
    assert b[0]["M"][0] == 4 and b[2][0] == 2 and b[1][0][1] == 6.
    assert list(b[1][0][0]) == [3, 0, 2, 1]
    draws = a[3].random(12)
    assert np.array_equal(draws, b[3].random(12))
    assert np.array_equal(draws, state[3].random(12))


def test_split_boundary(monkeypatch):
    state = ({k: np.zeros(75) for k in ("graphs", "spins", "ids", "proposals", "accepted", "M", "F", "W")},)
    calls = []
    def block(s, lo, hi, mode):
        calls.append((lo, hi, mode))
        s[0]["M"][lo+1:hi] = int(mode == "A")
    monkeypatch.setattr(e, "initialize", lambda n, seed: state)
    monkeypatch.setattr(e, "advance", block)
    a, b = e.split(36, 0, "O")
    assert calls == [(0, 65, "O"), (65, 75, "A"), (65, 75, "O")]
    assert a["M"][66] == 1 and b["M"][66] == 0


def test_deep_order_and_qualifying_slots():
    data = dict(M=np.full((75,7),2), F=np.zeros((75,7)), swaps=np.zeros((75,6),bool))
    data["M"][64,0] = 0
    data["M"][65:67,2] = 0
    data["swaps"][65:67,:2] = True
    data["M"][74,0] = 0
    data["F"][74,0] = 1
    assert e.score(data) == [1]+[0]*9


def test_factorial_signs():
    s = e.contrasts([dict(AA=10, AO=4, OA=2, OO=0)])
    assert s["H107a"]["difference"] == .6 and s["H107b"]["difference"] == .4
    assert abs(s["interaction"] - .4) < 1e-14
    for wins in (0,5,6):
        rows = [dict(n=n, seed=j, arm=a, count=10*int(2*j+n//12-3 < wins and a[1]=="A"))
                for n in (36,48) for j in range(12) for a in e.ARMS]
        r = e.summarize(rows)
        assert not r["H107a"] and r["H107b"] == (wins >= 6)
        assert r["sizes"]["pooled"]["H107b"]["p"] == 2**-wins
    rows = [dict(r, count=int(r["n"] == 36 and r["arm"][0]=="A")) for r in rows]
    assert not e.summarize(rows)["H107a"]
