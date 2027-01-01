"""Independent check of EXP-081 with sets of dots and no import from the experiment. Also the sideways exit of two dominoes."""
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BORN = {2, 3, 5, 6, 7}


def reacts(now):
    count = Counter((i+a, j+b) for i, j in now for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)
    return {q for q, c in count.items() if c in BORN and q not in now}


def lines(a, b, l, free):
    return {(-1, j) for j in range(a)} | {(free+2, l+j) for j in range(b)}, {(0, j) for j in range(a)} | {(free+1, l+j) for j in range(b)}


def history(old, now, ticks):
    out = [frozenset(old), frozenset(now)]
    for _ in range(ticks):
        old, now = now, reacts(now) ^ old
        out.append(frozenset(now))
    return out


def good(a, b, l, free):
    r, allowed = l+b-a, {-2, -1, 1, 2} if free % 2 == 0 or a == b == 3 else {-1, 0, 1}
    return l in allowed and r in allowed


def main():
    rewound = failed = 0
    for free in (3, 4):
        for a in range(3, 25):
            for b in range(3, 25):
                for l in range(1-b, a):
                    if good(a, b, l, free):
                        h = history(*lines(a, b, l, free), 7)
                        t = next(k for k in range(1, len(h)) if not reacts(h[k]))
                        assert all(h[t+k] == h[t-k] for k in range(1, min(t, len(h)-1-t)+1))
                        assert t-1 in (2, 3)
                        rewound += 1
                    elif max(a, b) <= 12:
                        h = history(*lines(a, b, l, free), 14)
                        assert len(h[-1]) > a+b and all(reacts(x) for x in h[1:])
                        failed += 1
    report = json.loads((ROOT/"results/EXP-081/summary.json").read_text(encoding="utf-8"))
    assert rewound == sum(report["good"].values()) == 515 and failed == sum(report["bad"].values()) == 2585
    assert all(s["placements"] == s["rewound"] > 0 for s in report["sheets"]) and len(report["sheets"]) == 39
    # Two dominoes nose to nose with an even number of free rows leave sideways. The run is its own past after a quarter turn.
    h = history(*lines(2, 2, 0, 4), 12)
    turned = None
    for s in range(3, len(h)):
        for di in range(-8, 12):
            for dj in range(-12, 12):
                turn = lambda x: frozenset((j+di, -i+dj) for i, j in x)
                if turn(h[0]) == h[s] and turn(h[1]) == h[s-1]:
                    turned = s, di, dj
    assert turned is not None
    print("pairs that rewind", rewound, "pairs that do not", failed, "quarter turn", turned)


if __name__ == "__main__":
    main()
