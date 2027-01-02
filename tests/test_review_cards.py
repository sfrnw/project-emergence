"""The picture cards must repeat archived numbers and never bring back claims that later work refuted."""
import importlib.util
import json
from pathlib import Path
import re

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def load(rel):
    spec = importlib.util.spec_from_file_location(Path(rel).stem, ROOT/rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_link_shares_come_from_the_archives():
    shares = load("reports/verification/link_shares.py").measure()
    assert shares == json.loads((ROOT/"reports/verification/link_shares.json").read_text(encoding="utf-8"))
    table = json.loads((ROOT/"reports/verification/ricci/EXP-008k/summary.json").read_text(encoding="utf-8"))
    assert table and all(v["clump"]+v["flat"]+v["bridge"] == v["links"] for v in shares.values())
    assert shares["sheets"]["networks"] == 23 and shares["sheets"]["exactly_zero"] == shares["sheets"]["links"]


def test_cards_draw_and_match_on_both_surfaces():
    cards = load("assets/review_cards.py").CARDS
    for name, draw in cards.items():
        assert "<svg" in draw()
        files = [ROOT/folder/f"{name}.png" for folder in ("assets/cards", "docs/cards")]
        assert files[0].read_bytes() == files[1].read_bytes()
        with Image.open(files[0]) as im:
            assert im.size == (1200, 675) and im.convert("RGB").getpixel((5, 5)) == (251, 249, 243)


def test_retired_claims_stay_out_of_public_pages():
    for rel in ("README.md", "START_HERE.md", "docs/index.html"):
        text = (ROOT/rel).read_text(encoding="utf-8")
        assert not re.search(r"hijack|every bridge snaps|snaps all bridges|won't build flat|K₁₈,₁₈ before data", text), rel
