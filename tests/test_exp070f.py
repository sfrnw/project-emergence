"""Synthetic eligibility, walker identity and direction controls before data."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments/EXP-070f"))
import run_exp070f as f


def fixture():
    d = dict(ids=np.tile(np.arange(4), (75, 1)), swaps=np.zeros((75, 3), bool),
             M=np.full((75,4), 2), F=np.zeros((75,4), int),
             graphs=np.zeros((75,4,2), np.uint8), spins=np.ones((75,4,4), np.int8))
    d["M"][65, 2] = 0
    return d


def test_preoffer_and_two_hop():
    d = fixture()
    d["M"][64, 0] = 0
    d["swaps"][65, :2] = True
    d["ids"][66:] = [2,0,1,3]
    s = f.observe(d)
    assert s["eligible"] and s["marked"] == [2] and s["identical"]
    assert s["first_id"] == 2 and s["first_round"] == 66 and s["marked_count"] == 1
    d["M"][65, 0] = 0
    assert not f.observe(d)["eligible"]
    d["M"][65, 0] = 2
    d["F"][65, 2] = 1
    assert f.observe(d)["marked"] == [] and not f.observe(d)["eligible"]


def test_changed_arrival():
    d = fixture()
    d["M"][65] = [2,0,2,2]
    d["swaps"][66, 0] = True
    d["ids"][67:] = [1,0,2,3]
    s = f.observe(d)
    assert s["reached"] and not s["delivered"] and s["first_id"] is None
    d["M"][66, 1] = 0
    assert f.observe(d)["identical"]
    for key in ("spins", "graphs"):
        modified = {k:a.copy() for k,a in d.items()}
        modified[key][66,1,0] ^= 1
        s = f.observe(modified)
        assert s["delivered"] and not s["identical"]


def test_repeated_and_unmarked():
    d = fixture()
    d["M"][66, 1] = 0
    d["M"][67, 2] = 0
    d["M"][69, 1] = 0
    d["swaps"][66:70, 0] = True
    d["swaps"][67, 1] = True
    d["ids"][67] = [1,0,2,3]
    d["ids"][68] = [2,1,0,3]
    d["ids"][69] = [1,2,0,3]
    d["ids"][70:] = [2,1,0,3]
    s = f.observe(d)
    assert s["first_id"] == 1 and s["first_round"] == 67
    assert s["count"] == 3 and s["marked_count"] == 2 and s["identical"]


def test_eligibility_floor_and_sign_tail():
    for eligible, wins, expected in [(0,0,None), (3,6,None), (4,4,False), (4,5,True)]:
        rows = [dict(n=n, seed=j, eligible=j<eligible, marked=[1] if j<eligible else [],
                     arm=a,count=int(a=="OA" and 2*j+n//12-3<wins))
                for n in (36,48) for j in range(16) for a in ("OA","OO")]
        report = f.summarize(rows)
        assert report["H108a"] is expected
        assert report["sizes"]["pooled"]["eligible"]["p"] == 2**-wins
