import json

from forced import HERE, REPS, cases, draw, intervene, ports, prepare, quotient
from test_forced import trajectory
from viewer import MODES, render


def test_all_frames():
    page = (HERE/"replay.html").read_text("ascii")
    assert render() == page
    payload = json.loads(page.split("const data=", 1)[1].split(";")[0])
    d, idx = next((d, idx) for d, idx in cases() if d.n == 48)
    p = ports(quotient(d))
    for rep in range(REPS):
        maps, x, s, js, meta = draw(p, idx, rep)
        bg = dict(zip("IBS", prepare(x, s, p.rev, maps, 14)))
        for key, case in zip(MODES, payload, strict=True):
            r = case["reps"][rep]
            a, b = intervene(bg[key[1]], p.pair, js[0], key[0] == "F")
            assert (r["flip"], r["mass"], r["other"]) == (js[0], a.sum(), b.sum())
            for pair, frames in zip(maps, r["arms"], strict=True):
                assert trajectory(a, b, p, pair, 14) == frames
