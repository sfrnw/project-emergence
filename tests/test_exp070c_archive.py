"""Verify the stored states, negative controls and public frame sequence."""
import json
from pathlib import Path
import sys
import numpy as np
import pytest

from emergence.transport_panel import transport_panel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reports/verification"))
import check_070c


def test_independent_070c_audit():
    check_070c.controls()
    check_070c.main()


def test_070c_reject_modified_history():
    with np.load(check_070c.DATA / "36_0_alt.npz") as z:
        a = dict(z)
    bad = a["swaps"].copy()
    bad[-1, -1] ^= True
    with pytest.raises(ValueError):
        check_070c.audit({**a, "swaps": bad}, 36, 0, "alt")
    with np.load(check_070c.DATA / "36_0_fix.npz") as z:
        b = dict(z)
    b["spins"][0, 0, 0] *= -1
    with pytest.raises(ValueError):
        check_070c.check_common_paths(a, b)


def test_070c_animation_matches_raw_series():
    pairs = transport_panel(ROOT, "070c")
    summary = json.loads((check_070c.DATA / "summary.json").read_text(encoding="utf-8"))
    for v in summary["runs"]:
        n, seed, arm = v["n"], v["seed"], v["arm"]
        with np.load(check_070c.DATA / f"{n}_{seed}_{arm}.npz") as z:
            ids, M, F = z["ids"], z["M"], z["F"]
        visits = [[] for _ in ids[0]]
        visits[0].append(0)
        for t, (post, m, arrival, f, repair, trips) in enumerate(pairs[f"{n}_{seed}"][arm]):
            if t < 74:
                assert list(ids[t+1]) == post
            source = list(ids[t]).index(post[0])
            assert (m, f) == (M[t, source], F[t, source])
            assert arrival == int(source != 0 and m == f == 0)
            assert repair == int(arrival and (M[t, 0] != 0 or F[t, 0] != 0))
            for i in (0, len(post)-1):
                history = visits[post[i]]
                if not history or history[-1] != i:
                    history.append(i)
            assert trips == sum(max(0, h.count(0)-1) for h in visits)
