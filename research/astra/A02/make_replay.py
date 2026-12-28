"""Reconstruct the first N=48 key in each study. Check every displayed endpoint."""
import csv
import json
import sys

import numpy as np

from followup import draw_follow
from run import HERE, draw, parse, ports, quotient, tick, write_once

sys.path.insert(0, str(HERE.parents[2]/"src"/"emergence"))
from layout3d import packed, positions


def rewind(p, pair, x, flip, expected):
    clean = x.copy()
    for _ in range(14):
        clean = tick(clean, p.rev, pair, False, True)
    damaged = clean.copy()
    damaged[flip] ^= 1
    frames = []
    for t in range(15):
        frames.append(np.count_nonzero((clean != damaged).reshape(48, 4), axis=1).tolist())
        if t < 14:
            clean = tick(clean, p.rev, pair, True, True)
            damaged = tick(damaged, p.rev, pair, True, True)
    if sum(frames[-1]) != expected or not np.array_equal(clean, x):
        raise ValueError("Echo mismatch")
    return frames


def build():
    cases = []
    for follow in (False, True):
        file = ("followup_" if follow else "")+"replicates.csv"
        with (HERE/file).open() as f:
            rows = [r for r in csv.DictReader(f) if r["n"] == "48"]
        key = min(r["deck"] for r in rows)
        graph = quotient(parse(key))
        p = ports(graph)
        points = packed(positions(graph))
        edges = [[u, v] for u, v in p.arc if u < v]
        for tag in (("D", "S") if follow else ("primary",)):
            reps = []
            for r in (r for r in rows if r["deck"] == key):
                idx, rep = int(r["idx"]), int(r["rep"])
                if follow:
                    _, pair, source, disk, shuffled, flip = draw_follow(p, idx, rep)
                    x = disk if tag == "D" else shuffled
                    targets = [int(r[tag+"_"+a]) for a in ("intrinsic", "two")]
                else:
                    pair, source, x, flip = draw(p, idx, rep)
                    targets = [round(192*float(r[a])) for a in ("damage", "null_damage")]
                if (rep, source, flip, x.sum()) != (len(reps), int(r["source"]),
                                                   int(r["flip"]), int(r["particles"])):
                    raise ValueError("Input mismatch")
                arms = [rewind(p, a, x, flip, b) for a, b in zip((p.pair, pair), targets)]
                reps.append(dict(flip=flip, mass=int(x.sum()), arms=arms))
            if len(reps) != (48 if follow else 24):
                raise ValueError("Missing replay")
            cases.append(dict(deck=key, xyz=points, edges=edges, reps=reps))
    trace = json.loads((HERE/"trace.json").read_text())
    first = cases[0]
    if (trace["edges"] != first["edges"] or trace["deck"] != first["deck"] or
            first["reps"][0]["arms"] != [trace["frames"][a] for a in ("intrinsic", "quenched")]):
        raise ValueError("Primary trace mismatch")
    return cases


def render():
    data = json.dumps(build(), separators=(",", ":"), allow_nan=False)
    return (HERE/"viewer.template").read_text("ascii").replace("__DATA__", data)


if __name__ == "__main__":
    write_once("replay.html", render())
