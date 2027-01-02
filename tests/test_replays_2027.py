"""The replays behind the films of notebooks 109 and 110 end at the archived networks."""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def links(A):
    return np.argwhere(np.triu(A)).tolist()


def test_growth_of_256_dots():
    film = json.loads((ROOT/"reports/verification/growth_085.json").read_text(encoding="utf-8"))
    with np.load(ROOT/"results/EXP-085/graphs.npz") as z:
        assert film["frames"][-1]["edges"] == links(z[f"A_long_N256_s{film['seed']}"])
    assert film["frames"][-1]["step"] == 80_000*256


def test_memory_pair_starts_together_and_ends_at_the_archive():
    film = json.loads((ROOT/"reports/verification/memory_066d.json").read_text(encoding="utf-8"))
    first, second = film["panels"]
    assert first["frames"][0]["edges"] == second["frames"][0]["edges"]
    with np.load(ROOT/"results/EXP-066d/final_graphs.npz") as z:
        start = {tuple(e) for e in links(z[f"A1_af_plaq_N64_s{film['seed']}"])}
        for p in film["panels"]:
            last = p["frames"][-1]
            assert last["edges"] == links(z[f"A_{p['arm']}_N64_s{film['seed']}"]) and all(last["edge_flat"])
            assert last["edge_retained"] == [tuple(e) in start for e in last["edges"]] and p["early"] == len(start)
