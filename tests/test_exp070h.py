"""Synthetic half-sweep, first-visit and gate controls written before any data."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments/EXP-070h"))
import run_exp070h as h


def play(arm, decide, k=7):
    """Build a consistent walker history from a swap decision for each offer."""
    d = dict(ids=np.zeros((75, k), int), swaps=np.zeros((75, k-1), bool),
             M=np.full((75, k), 2), F=np.zeros((75, k), int))
    ids = list(range(k))
    d["ids"][:66] = ids
    for r in range(65, 75):
        d["ids"][r] = ids
        for i in h.order(arm, r, k):
            if decide(r, i):
                d["swaps"][r, i] = True
                ids[i], ids[i+1] = ids[i+1], ids[i]
    return d


def test_orders_share_the_first_round_then_part():
    assert h.order("FIX", 65, 7) == h.order("ALT", 65, 7) == [1, 3, 5, 0, 2, 4]
    assert h.order("ALT", 65, 8) == list(h.engine.order("alt", 65, 8))
    assert h.order("ALT", 66, 7) == list(h.engine.order("alt", 66, 7)) == [0, 2, 4, 1, 3, 5]
    assert all(h.order("FIX", r, 8) == [1, 3, 5, 0, 2, 4, 6] for r in range(65, 75))


def test_universal_acceptance_matches_the_exact_control():
    # EXP-070g: at unit acceptance ALT traps slot 5 while FIX delivers every start.
    fix = h.observe(play("FIX", lambda r, i: True), "FIX")
    alt = h.observe(play("ALT", lambda r, i: True), "ALT")
    assert fix["visited"] == 1 and None not in fix["first"][1:]
    assert alt["visited"] == 0 and [s for s in range(7) if alt["first"][s]] == [2]
    assert alt["first"][2] == fix["first"][2] == 66
    assert fix["first"][1] == 71


def test_transit_and_departure_count():
    # Walk 5 to 1 on odd-even offers, arrive at zero, then leave in the next round.
    path = {(65, 4), (66, 3), (66, 2), (67, 1), (67, 0), (68, 0)}
    d = play("FIX", lambda r, i: (r, i) in path)
    s = h.observe(d, "FIX")
    assert s["visited"] == 1 and s["first"][5] == 68 and s["closest"] == 0
    assert d["ids"][69, 0] == 0
    still = h.observe(play("FIX", lambda r, i: False), "FIX")
    assert still["visited"] == 0 and still["closest"] == 5 and still["first"] == [None]*7


def test_quality_uses_the_occupant_after_exchange():
    d = play("FIX", lambda r, i: (r, i) == (70, 0))
    d["M"][70, 1] = 0
    assert h.observe(d, "FIX")["post"] == [0, 0, 0, 0, 0, 1, 0, 0, 0, 0]
    d["F"][70, 1] = 1
    assert h.observe(d, "FIX")["count"] == 0


def test_gate_and_empty_discordances():
    def report(a, b, loss=0):
        rows = []
        for n, wins in ((36, a), (48, b)):
            for j in range(16):
                fix, alt = int(j < wins), int(wins <= j < wins+loss)
                rows += [dict(n=n, seed=j, arm=x, visited=v, count=0) for x, v in (("FIX", fix), ("ALT", alt))]
        return h.summarize(rows)
    empty = report(0, 0)
    assert empty["H110a"] is False and empty["sizes"]["pooled"]["p"] == 1
    assert list(empty["sizes"]["36"]["win_ci"]) == [0, 1]
    assert report(3, 2)["H110a"] is True and report(3, 1)["H110a"] is False
    assert report(6, 0)["H110a"] is False and report(5, 5, 5)["H110a"] is False


def test_engine_order_is_restored():
    before = h.engine.order
    try:
        h.advance_late(None, "FIX")
    except TypeError:
        pass
    assert h.engine.order is before
