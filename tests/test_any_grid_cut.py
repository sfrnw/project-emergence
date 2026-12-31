"""Cross-check every representative count, the two distant costs and the published cut map."""
from collections import Counter
import json
from pathlib import Path
import re
import runpy

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/astra/valence/anycut"
MOD = runpy.run_path(str(BASE / "compare.py"))


def expanded(side):
    return MOD["expand"](side, MOD["read"](side))


def test_grid_cut_orbits():
    total = reps = 0
    for side in range(6, 18, 2):
        data = expanded(side)
        assert len(data) == 10*side**2-68
        total += len(data)
        reps += len(MOD["read"](side))
        counts = Counter(k+2880*c for k,c in data.values())
        assert min(counts) == 3800 and counts[3800] == 8
    assert (total, reps) == (7552, 1028)
    prior = json.loads((BASE.parent / "paired/delete.json").read_text())
    assert expanded(8) == MOD["expand"](8, [[a,b,p,m,k,c] for p,q,a,b,s,t,m,k,c in prior])


def test_far_cuts():
    for side in (14, 16):
        near = 0
        for (a,b,p), (k,c) in expanded(side).items():
            if sum(min(x,side-x) for x in divmod(b,side)) <= 4:
                near += 1
            else:
                assert not c and k == (4950 if a == p else 10800)
        assert near == 432


def test_cut_map():
    html = (ROOT / "docs/notebook/094.html").read_text(encoding="utf-8")
    marks = re.findall(r'data-cut="([0-9-]+)" data-units="([0-9]+)"', html)
    assert len(marks) == len(dict(marks)) == 80
    best = {}
    for (a,b,p), (k,c) in expanded(14).items():
        name = f"{a}-{b}"
        best[name] = min(best.get(name, 10**6), 103680+k+2880*c)
    assert len(best) == 388
    assert all(best[name] == int(price) for name,price in marks)
    assert all(best[name] == 108630 for name in set(best)-dict(marks).keys())
    for units,count in Counter(best.values()).items():
        assert f"{units/1440:.3f} ({count})" in html


def test_all_two_deletion_costs():
    directory = BASE.parent / "balance"
    saved = json.loads((directory / "checked.json").read_text())
    actual = runpy.run_path(str(directory / "check.py"))["check"]()
    assert json.loads(json.dumps(actual)) == saved
    assert min(map(int, saved["counts"])) == 76
    assert sum(saved["counts"].values()) == 697068
    assert saved["counts"]["76"] == 18536
