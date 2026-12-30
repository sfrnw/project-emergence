"""Audit pre-offer traces against raw packed data and the public replay."""
from pathlib import Path
import sys
import numpy as np
import pytest
from emergence.occupancy_panel import marked_panel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reports/verification"))
import check_070f as check


def test_independent_070f_audit():
    check.controls()
    check.main()


def test_070f_wrong_occupant():
    with np.load(check.DATA / "36_32_OA.npz") as a:
        data = dict(a)
    data["ids"][66, 0] = data["ids"][66, 1]
    with pytest.raises(ValueError):
        check.audit(data, 36, 32, "OA")


def test_marked_copies_and_status():
    for n, rows in marked_panel(ROOT).items():
        for j, pair in enumerate(rows, start=32):
            with np.load(check.DATA / f"{n}_{j}_OA.npz") as z:
                flags = (z["M"] == 0) & (z["F"] == 0)
                swaps = z["swaps"]
                ids = z["ids"]
                marked = set(ids[65][flags[65]])
                assert pair["eligible"] == bool(marked and not flags[65, 0])
                for r in range(65,75):
                    k = int(swaps[r,0]) * (1 + int(r%2 and swaps[r,1]))
                    assert pair["trace"][r-65] == int(ids[r,k] in marked)
                    assert pair["OA"][r-65] == int(flags[r,k])
            with np.load(check.DATA / f"{n}_{j}_OO.npz") as z:
                assert pair["OO"] == ((z["M"][65:,0]==0)&(z["F"][65:,0]==0)).tolist()
