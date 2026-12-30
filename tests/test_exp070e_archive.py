"""Cross-check every plotted sequence against slot identities and signed links."""
from pathlib import Path
import sys
import numpy as np
import pytest
from emergence.occupancy_panel import crossed_panel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reports/verification"))
import check_070e as check


def test_independent_070e_audit():
    check.controls()
    check.main()


def test_070e_first_late_block_corruption():
    with np.load(check.DATA / "36_20_AA.npz") as a, np.load(check.DATA / "36_20_AO.npz") as b:
        x, y = dict(a), dict(b)
    check.prefix(x, y)
    y["graphs"][65, 1, 0] ^= 1
    with pytest.raises(ValueError):
        check.prefix(x, y)


def test_070e_frames():
    chart = crossed_panel(ROOT)
    for n, rows in chart.items():
        for j, schedules in enumerate(rows, start=20):
            for arm, scores in schedules.items():
                with np.load(check.DATA / f"{n}_{j}_{arm}.npz") as z:
                    graph = np.unpackbits(z["graphs"], axis=-1).reshape(75,-1,int(n),int(n))
                    ids, spins = z["ids"], z["spins"]
                    for r in range(65,75):
                        k = (list(ids[r]).index(ids[r+1, 0]) if r < 74 else int(z["swaps"][r,0]))
                        u, v = graph[r, k].nonzero()
                        signs = spins[r, k]
                        assert scores[r-65] == int(signs.sum()==0 and np.all(signs[u] != signs[v]))
