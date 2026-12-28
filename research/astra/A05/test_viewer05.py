"""Cross-check every published time series and every displayed damage frame."""
import json

from PIL import Image

from archive import HERE, panel
from test_timed import direct, read


def test_replay_assets():
    page = (HERE/"replay.html").read_text("ascii")
    assert page == (HERE.parents[2]/"docs/time/recovery.html").read_text("ascii")
    data = json.loads(page.split("const data=", 1)[1].split(";")[0])
    for r in read("series.csv"):
        key = r["n"]+r["start"]+r["h"]
        assert data["means"][key][int(r["t"])] == [float(r["M"]), float(r["G"])]
    for case, (row, graph, p) in zip(data["graphs"], panel(), strict=True):
        assert case["seed"] == row["seed"] and case["deck"] == row["deck"]
        assert [tuple(e) for e in case["edges"]] == list(graph.edges())
        assert len(case["runs"]) == 12
        for key, arms in case["runs"].items():
            for i, arm in enumerate(arms):
                counts, frames = direct(p, row["seed"], 0, "DS".index(key[0]), int(key[1:-1]),
                                        "IR".index(key[-1]), i)
                assert [list(map(int, f)) for f in arm] == frames
    with Image.open(HERE/"preview.gif") as gif:
        assert gif.n_frames == 50 and gif.info["loop"] == 0
