"""Audit all raw snapshots and detect a damaged trace."""
from pathlib import Path
import sys
import json

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reports/verification"))
import check_070b
from emergence.transport_panel import transport_panel


def test_independent_070b_audit():
    check_070b.main()


def test_070b_corruption():
    with np.load(check_070b.DATA / "36_0_on.npz") as archive:
        data = dict(archive)
    for field in ("M", "W", "F", "ids", "swaps", "uniforms", "seeds"):
        damaged = data[field].copy()
        damaged[-1, 0] = 1 - int(damaged[-1, 0]) if field == "swaps" else 0
        if damaged[-1, 0] == data[field][-1, 0]:
            damaged[-1, 0] = 1
        with pytest.raises(ValueError):
            check_070b.audit({**data, field: damaged}, 36, 0, "on")


def test_070b_panel():
    runs = transport_panel(ROOT)
    summary = json.loads((check_070b.DATA / "summary.json").read_text(encoding="utf-8"))
    for row in summary["runs"]:
        size, j, arm = row["n"], row["seed"], row["arm"]
        frames = runs[f"{size}_{j}"][arm]
        k = len(check_070b.LADDERS[size])
        assert len(frames) == 75
        with np.load(check_070b.DATA / f"{size}_{j}_{arm}.npz") as archive:
            ids, M = archive["ids"], archive["M"]
            for t, (post, m, arrived) in enumerate(frames):
                assert sorted(post) == list(range(k))
                assert m == M[t, list(ids[t]).index(post[0])]
                if t < 74:
                    assert post == list(ids[t+1])
                if arm == "off":
                    assert post == list(range(k)) and not arrived
