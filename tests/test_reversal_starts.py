"""Check the all-start certificates, the forced pair and each film frame."""
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/astra/valence"
LIFT = BASE / "lift"


def load(side):
    return json.loads((LIFT / f"side{side}.json").read_text())


def test_all_start_paths():
    main = runpy.run_path(str(LIFT / "routes.py"))
    for side in (6, 8, 10, 12):
        data = load(side)
        assert main["certify"](side) == data
        assert len(data["costs"]) == 154 and len(data["routes"]) == 56
        assert all(path and path[-1] == 11 for path in data["routes"].values())
        assert len(data["edges"]) == (392 if side == 6 else 352)
        if side >= 8:
            assert data == load(8)
            assert all(85 not in edge for edge in data["edges"])
        assert max(map(main["energy"], data["tail"])) == 107480


def test_cut_census():
    saved = json.loads((BASE / "forced/checked.json").read_text())
    for name, row in saved.items():
        side = int(name)
        half = side*side//2
        assert row["intact"]["histogram"]["72"] == 4*(half-1)
        assert row["intact"]["minimum"] == (108144 if side == 6 else 108472)
        assert row["cut"]["histogram"]["72"] == 1
        assert sum(row["cut"]["histogram"].values()) == half*(half-1)
        assert row["cut"]["minimizers"] == [[1, side+1]]
        assert row["cut"]["minimum"] == 107480
        assert len(row["shift"]) == 5


def test_longest_prefix_replay():
    def frames(name):
        src = (ROOT / f"docs/notebook/data/{name}.js").read_text(encoding="utf-8")
        return json.loads(src.split("]=", 1)[1].strip().rstrip(";"))["panels"][0]["f"]
    data = load(8)
    clip = frames("reversal-starts")
    assert len(clip) == 19
    for frame, mask in zip(clip[:9], data["routes"]["84"], strict=True):
        labels = (2, 9, 16, 15, 6, 63, 48, 57)
        want = {x for i, x in enumerate(labels) if mask & (1 << i)}
        assert {j for i, j in zip(frame["l"][::3], frame["l"][1::3]) if i == 0} == want
        w, k, c = data["costs"][str(mask)]
        assert f"{w+2*c+k/1440:.3f}" in frame["s"]
    for a, b in zip(clip[8:], frames("reversal-detour"), strict=True):
        assert all(a[k] == b[k] for k in ("g", "l", "s"))
