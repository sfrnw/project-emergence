"""Repeat fixed-sign run 22 of EXP-075 from its seeds and keep one network per million steps for the figure.

The run closed after 26.6 million steps. Links on the rim of a face with more than four sides are listed as rim."""
import json

import numpy as np

from along import EVERY, HERE, networks
from read import pair, read

RUN = 22


def frames():
    import run_exp075 as study
    last, b = None, 0
    for b, A in enumerate(networks(RUN), 1):
        last = A.copy()
        if b % EVERY == 0:
            yield b*study.BLOCK, last
    if b % EVERY:
        yield b*study.BLOCK, last


def main():
    from emergence.compute import full_speed
    full_speed()
    import run_exp075 as study
    _, _, start, later = next(q for q in study.plan() if q[:2] == ("fixed", RUN))
    signs = study.Growth(100, start, later, True).S[0]
    out = []
    for step, A in frames():
        r = read(A)
        rim = sorted({pair(w[i-1], w[i]) for w in r["walks"] for i in range(len(w))})
        out.append(dict(step=step, h=-r["chi"], faces=r["faces"], rim=rim, edges=np.argwhere(np.triu(A)).tolist()))
    (HERE/"film.json").write_text(json.dumps(dict(run=RUN, n=100, signs=signs.tolist(), frames=out), separators=(",", ":"))+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
