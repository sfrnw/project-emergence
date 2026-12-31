"""Cross-check the compressed census, support paths and the eleven notebook frames."""
import json
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/astra/valence/paired"
CHECK = runpy.run_path(str(BASE / "check.py"))
SCAN = runpy.run_path(str(BASE / "scan.py"))


def test_reversal_classes():
    expected = [(124, 19, 108472), (572, 81, 107480), (10080, 1278, 108834), (115864, 14663, 108738)]
    seen = set()
    for name, (graphs, orbits, least) in zip(SCAN["CLASSES"], expected, strict=True):
        rows = json.loads((BASE / (name+".json")).read_text())
        assert SCAN["describe"](rows) == dict(graphs=graphs, orbits=orbits, minimum=least,
                                              ties=8, below=8 if name == "delete" else 0)
        for *key, count, k, c in rows:
            orbit = CHECK["orbit"](key)
            assert len(orbit) == count and seen.isdisjoint(orbit)
            seen.update(orbit)
            if 72*1440+k+2880*c == least:
                assert SCAN["score"](SCAN["adjacency"](key)) == ([72, 72], k, c)
    assert len(seen) == 126640


def test_reversal_moves():
    CHECK["check_path"]()
    assert CHECK["price"](CHECK["graph"]([1, 9], (1, 9))) == ([72, 72], 3800, 0)
    assert CHECK["price"](CHECK["graph"]([1, 16], (3, 4)))[0] != [72, 72]


def test_reversal_film():
    src = (ROOT / "docs/notebook/data/reversal-detour.js").read_text(encoding="utf-8")
    film = json.loads(src.split("]=", 1)[1].strip().rstrip(";"))
    states = json.loads((BASE / "route.json").read_text())
    frames = film["panels"][0]["f"]
    assert len(states) == len(frames) == len(film["labels"]) == 11
    for frame, (near, cut, sign, units) in zip(frames, states, strict=True):
        graph = CHECK["graph"](near, (1, 9) if cut else ())
        edges = {tuple(sorted((63-i, 63-j))) for i, j in graph.edges}
        assert frame["l"] == [x for i, j in sorted(edges) for x in (i, j, 2 if (i, j) == (1, 9) else 1)]
        assert frame["g"] == [int(sign)] + [int(63-i in CHECK["ODD"]) for i in range(1, 64)]
        assert f"{units/1440:.3f}" in frame["s"]
        assert len(frame["x"]) == 192
