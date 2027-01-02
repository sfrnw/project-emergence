"""Check both the plotted recovery rates and the scope of the connectivity claim."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "research/geometry/matched/data"


def rows(table):
    with (DATA / table).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def test_recovery_figure_uses_the_one_swap_parity_controls():
    page = (ROOT / "docs/notebook/108.html").read_text(encoding="utf-8")
    panel = [r for r in rows("recovery.csv") if (r["kind"], r["k"]) == ("parity", "1")]
    assert [int(r["n"]) for r in panel] == [64, 100, 144]
    for r in panel:
        for field, label in (("chosen", "chosen"), ("included", "among nearest")):
            bar = page.split(f'{r["n"]} dots, {label}</span>', 1)[1].split("</div>", 1)[0]
            assert f'<b>{r[field]}/{r["count"]}</b>' in bar
            assert f'width:{100 * int(r[field]) / int(r["count"]):.4f}%' in bar


def test_cut_connectivity_depends_on_the_panel():
    starts = [r for r in rows("matches.csv") if r["time"] == "A"]
    for study, arm in (("073", "64"), ("074", "large_short"), ("073", "144")):
        panel = [r for r in starts if (r["study"], r["arm"]) == (study, arm)]
        assert len(panel) == len({r["index"] for r in panel}) == 36
        assert all(float(r["lost"]) == 0 for r in panel)
    unsigned = [r for r in starts if (r["study"], r["arm"]) == ("074", "control")]
    assert len(unsigned) == 24
    assert sum(float(r["lost"]) > 0 for r in unsigned) == 17
