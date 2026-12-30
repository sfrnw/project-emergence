"""EXP-070c pre-data controls on tiny artificial paths."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments/EXP-070c"))
import run_exp070c as c


def all_swaps(arm, k, rounds):
    ids = list(range(k))
    path = []
    for r in range(rounds):
        path.append(ids.copy())
        for i in c.order(arm, r, k):
            ids[i], ids[i+1] = ids[i+1], ids[i]
    return dict(ids=np.array(path), swaps=np.ones((rounds, k-1), bool),
                M=np.zeros((rounds, k), int), F=np.zeros((rounds, k), int)), ids


def test_universal_acceptance():
    for k in (7, 8):
        alt, last = all_swaps("alt", k, 2*k)
        assert last == list(range(k))
        assert np.all(alt["ids"][::2] == np.arange(k))
        assert c.observations(alt, "alt")["trips"] == 0
        fix, last = all_swaps("fix", k, k)
        assert set(fix["ids"][:, 0]) == set(range(k))
        assert last == list(range(k))
        assert c.observations(fix, "fix")["trips"] == 1


def test_rejected_link():
    data, _ = all_swaps("fix", 7, 1)
    data["M"][0, 0] = -2
    data["swaps"][0, 0] = c.exchange(1., 1., .5, -12, 0, .6)
    assert c.observations(data, "fix") == dict(final_M=-2, final_F=0, arrivals=0, repairs=0, trips=0)


def test_repairs_and_qualified_repeats():
    data, _ = all_swaps("alt", 8, 4)
    data["F"][0, 0] = 1
    data["M"][1, 0] = 2
    data["M"][3, 2] = -2  # odd round, slot 2 enters cold via slot 1
    row = c.observations(data, "alt")
    assert row == dict(arrivals=3, repairs=2, trips=0, final_M=-2, final_F=0)


def test_joint_endpoint_and_threshold():
    assert [c.clean(m, f) for m in (0, 2) for f in (0, 1)] == [True, False, False, False]
    assert c.comparison([0]*16)["p"] == 1
    for wins in (5, 6):
        assert c.comparison([1]*wins+[0]*(16-wins))["p"] == 2**-wins
        rows = [dict(n=n, seed=j, arm=a, trips=int(a=="fix" and 2*j+n//12-3 < wins),
                     final_M=0, final_F=int(a=="off" and n==36))
                for n in (36, 48) for j in range(8) for a in c.ARMS]
        s = c.summarize(rows)
        assert s["H105a"] == (wins >= 6)
        assert s["sizes"]["pooled"]["H105b"]["p"] < .025 and not s["H105b"]
