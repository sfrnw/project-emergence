"""Check each displayed frame against a separate batched state evolution."""
import json

import numpy as np

from balanced import HERE, cases, draw, ports, quotient
from replay import render
from test_balanced import direct


def test_replay():
    page = (HERE/"replay.html").read_text("ascii")
    assert render() == page
    payload = json.loads(page.split("const data=", 1)[1].split(";")[0])
    deck, idx = next((d, i) for d, i in cases() if d.n == 48)
    p = ports(quotient(deck))
    assert len(payload) == 4
    for rep in range(48):
        maps, starts, flips, meta = draw(p, idx, rep)
        for j, x in enumerate(starts):
            counts = [direct(x, p.rev, pair, 14, flips[:1])[:, 0] for pair in maps]
            for k in range(2):
                r = payload[j+2*k]["reps"][rep]
                assert (r["flip"], r["mass"], r["short"]) == (flips[0], meta["mass"], meta["short"])
                assert np.array_equal(r["arms"], counts[k:k+2])
