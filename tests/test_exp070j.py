"""Pre-data checks of the spacing change and paired decision."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"experiments/EXP-070j"))
import run_exp070j as e
import design


def test_cost_interpolation(monkeypatch):
    monkeypatch.chdir(e.ROOT)
    for n in (36, 48):
        assert tuple(design.design(n)[1]) == e.NEW[n]
        old = e.h.engine.base.HREMD_CONFIGS[n]["lams"]
        with e.spacing(n, "NEW"):
            new = e.h.engine.base.HREMD_CONFIGS[n]["lams"]
            assert old[0] == new[0] and old[5:] == new[5:]
            assert all(a > b for a,b in zip(new, new[1:]))
            assert all(old[i] != new[i] for i in range(1,5))
        assert old == e.h.engine.base.HREMD_CONFIGS[n]["lams"]


def test_power_and_null():
    assert design.sensitivity(96, .25, .70) == pytest.approx(.840759, abs=5e-7)
    assert design.sensitivity(96, .20, .50) < .05
    assert design.sensitivity(96, 0., .9) == pytest.approx(0.)


def test_fixed_path_extremes():
    for k in (7, 8):
        for take in (False, True):
            ids = np.tile(np.arange(k), (75, 1))
            for r in range(65, 74):
                ids[r+1] = ids[r]
                if take:
                    for i in e.h.order("FIX", r, k):
                        ids[r+1, [i,i+1]] = ids[r+1, [i+1,i]]
            data = dict(ids=ids, M=ids*0, F=ids*0, swaps=np.full((75, k-1), take))
            result = e.h.observe(data, "FIX")
            assert result["visited"] == int(take)
            assert result["count"] == 10


def test_gate_rejects_ties_and_a_reversed_size():
    def pair(n, a, b):
        return [dict(n=n, visited=value, count=0, links=[0]*5) for value in (a,b)]
    wins = [pair(36, 0, 1)]*15
    assert e.summary(wins+[pair(48, 0, 1)])["H110j"]
    assert not e.summary(wins+[pair(48, 1, 0)])["H110j"]
    ties = e.summary([pair(n, 0, 0) for n in (36,48)])
    assert not ties["H110j"] and ties["sizes"]["pooled"]["p"] == 1
