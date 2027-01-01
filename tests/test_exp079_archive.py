"""The registered gate uses first shapes, including all rare and zero bins."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"results/EXP-079"
sys.path.insert(0, str(ROOT/"reports/verification"))


def test_shape_comparison_and_coverage():
    from shape_table_079 import table
    assert (ROOT/"reports/verification/shape_table_079.md").read_text(encoding="utf-8") == table()
    data = json.loads((OUT/"forecast.json").read_text())
    summary = json.loads((OUT/"summary.json").read_text())
    budget = json.loads((ROOT/"experiments/EXP-079/budget.json").read_text())
    for n, totals in [(64, (17, 100, True)), (100, (25, 19, False))]:
        size = str(n)
        d, q, rows = data[size], summary["result"][size], summary["runs"][size]
        assert len(rows) == budget[size][0]
        counts = Counter(r["shape"] for r in rows if r["closed"] is not None)
        assert [counts[r["key"]] for r in d["records"]] == q["counts"]
        a = np.array([r["mass"]*(r["hits"]+.5)/(r["trials"]+1)/r["aut"] for r in d["records"]])
        np.testing.assert_allclose(a/a.sum(), d["p"])
        assert (len(a), sum(counts.values()), q["tests"]["doors"]["reject"]) == totals
        for result in q["tests"].values():
            assert result["reject"] == (min(result["exceed"]) < 2500)


def test_delayed_paths_survive():
    with gzip.open(OUT/"exits.json.gz") as stream:
        blocks = json.load(stream)
    assert sum(len(b["rows"]) for b in blocks) == 167936
    assert sorted(t for b in blocks for _, _, _, t in b["rows"] if t > 2000000) == [
        2329967, 2540950, 3708250, 5158405]
    assert all(r[2] is not None for b in blocks for r in b["rows"])


def test_film_ends_at_the_archived_closure():
    import json
    from pathlib import Path
    import re
    root = Path(__file__).resolve().parents[1]
    film = json.loads((root/"reports/verification/growth_079.json").read_text(encoding="utf-8"))
    runs = json.loads((root/"results/EXP-079/summary.json").read_text(encoding="utf-8"))["runs"]["64"]
    assert film["run"] == min(runs, key=lambda r: r["closed"])["j"] and film["shape"] == "diagonal-8-8-0"
    with np.load(root/"results/EXP-079/graphs.npz") as z:
        assert np.argwhere(np.triu(z[f"A_64_{film['run']}"])).tolist() == film["frames"][-1]["edges"]
    assert film["frames"][-1]["step"] == runs[film["run"]]["closed"] == 558250 and all(film["frames"][-1]["edge_flat"])
    page = (root/"docs/notebook/101.html").read_text(encoding="utf-8")
    assert re.findall(r"</span><b>([0-9.]+)</b></div>", page) == ["24.5", "49", "8.7", "10", "7.8", "0", "11.4", "3"]
