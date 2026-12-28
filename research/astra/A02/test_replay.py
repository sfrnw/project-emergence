"""Check the offline payload, including every rewind step, using sets of ports."""
import json

import numpy as np

from followup import draw_follow
from make_replay import render
from run import HERE, draw, parse, ports, quotient
from test_a02 import step


def test_replay_frames():
    page = (HERE/"replay.html").read_text("ascii")
    assert render() == page
    payload = json.loads(page.split("const data=", 1)[1].split(";")[0])
    assert [len(case["reps"]) for case in payload] == [24, 48, 48]
    for j, case in enumerate(payload):
        p = ports(quotient(parse(case["deck"])))
        for rep, r in enumerate(case["reps"]):
            if j:
                _, other, _, disk, shuffled, flip = draw_follow(p, 4, rep)
                x = disk if j == 1 else shuffled
            else:
                other, _, x, flip = draw(p, 0, rep)
            assert flip == r["flip"] and x.sum() == r["mass"]
            for pair, frames in zip((p.pair, other), r["arms"], strict=True):
                clean = set(np.flatnonzero(x))
                for _ in range(14):
                    clean = step(clean, p, pair)
                damaged = clean ^ {flip}
                assert len(frames) == 15
                for counts in frames:
                    assert np.bincount([i//4 for i in clean ^ damaged], minlength=48).tolist() == counts
                    clean = step(clean, p, pair, True)
                    damaged = step(damaged, p, pair, True)
