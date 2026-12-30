"""Audit final-stage transitions and every displayed status."""
from pathlib import Path
import sys
import numpy as np
import pytest
from emergence.occupancy_panel import occupancy_panel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reports/verification"))
import check_070d as check


def test_independent_070d_audit():
    check.controls()
    check.main()


def test_070d_negative_control():
    with np.load(check.DATA / "36_8_alt.npz") as archive:
        data = dict(archive)
    data["M"][65, 0] += 2
    with pytest.raises(ValueError):
        check.audit(data, 36, 8, "alt")


def test_070d_frames():
    panel = occupancy_panel(ROOT)
    for n, rows in panel.items():
        for j, pair in enumerate(rows, start=8):
            for (before, after), arm in zip(pair, ("alt", "off")):
                with np.load(check.DATA / f"{n}_{j}_{arm}.npz") as z:
                    flags = (z["M"] == 0) & (z["F"] == 0)
                    src = z["swaps"][:, 0].astype(int)
                    src += src * z["swaps"][:, 1] * (np.arange(75) % 2)
                    assert before == flags[65:, 0].tolist()
                    assert after == flags[np.arange(65,75), src[65:]].tolist()
