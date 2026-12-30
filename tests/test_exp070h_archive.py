"""Independent archive check and agreement of the displayed paths with the recorded arrivals."""
import json
from pathlib import Path
import sys

from emergence.walker_panel import walker_panel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "reports/verification"))
import check_070h


def test_independent_reconstruction(capsys):
    check_070h.controls()
    check_070h.main()
    result = json.loads(capsys.readouterr().out)
    assert result["H110a"] is False and result["distinct_starts"] == 128
    assert result["sizes"]["pooled"]["fix_visits"] == result["sizes"]["pooled"]["alt_visits"] == 4


def test_displayed_paths():
    panel = walker_panel(ROOT)
    for n, slots in (("36", 7), ("48", 8)):
        for arm in ("FIX", "ALT"):
            assert len(panel[n][arm]) == 16
            for run in panel[n][arm]:
                assert len(run["path"]) == 11 and run["path"][0] == 5
                assert all(0 <= s < slots for s in run["path"])
                # At most two links can be crossed in one round.
                assert all(abs(a-b) <= 2 for a, b in zip(run["path"], run["path"][1:]))
                assert run["arrival"] is not None or 0 not in run["path"]
