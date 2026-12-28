"""Replay the zero-index block for every archived surface with verified counts."""
import csv
import json
import sys
import numpy as np

from archive import HERE, panel, write
from timed import DURATIONS, T, draw, evolve, intervene, tick

sys.path.insert(0, str(HERE.parents[2]/"src"/"emergence"))
from layout3d import packed, positions


def build():
    with np.load(HERE/"curves.npz") as f:
        curves = f["curves"]
    with (HERE/"series.csv").open() as f:
        series = list(csv.DictReader(f))
    graphs = []
    for z, (r, g, p) in enumerate(panel()):
        n, seed = r["n"], r["seed"]
        j, maps, starts, source = draw(p, seed, 0)
        runs = {}
        for s, x in enumerate(starts):
            for k, h in enumerate(DURATIONS):
                mask = ((p.dist[j//4] <= h) & (p.dist[j//4] % 2 == 0))[p.owner]
                for a, pair in enumerate(maps):
                    bg = evolve(x, p.rev, pair, h, False)
                    arms = []
                    for b, route in enumerate(maps):
                        u, v = intervene(bg, pair, j, True)
                        frames = []
                        for t in range(T+1):
                            damage = (u ^ v).reshape(n, 4).sum(axis=1)
                            overlap = x*(u+v)
                            values = [damage.sum(), overlap[mask].sum(), overlap[~mask].sum()]
                            if not np.array_equal(curves[z,0,s,k,a,b,t], values):
                                raise ValueError("Frame mismatch")
                            frames.append("".join(map(str, damage)))
                            if t < T:
                                u, v = [tick(w, p.rev, route, True, True) for w in (u, v)]
                        arms.append(frames)
                    runs["DS"[s]+str(h)+"IR"[a]] = arms
        graphs.append(dict(n=n, seed=seed, deck=r["deck"], edges=list(g.edges()),
                           xyz=packed(positions(g)), runs=runs))
    means = {}
    for r in series:
        key = r["n"]+r["start"]+r["h"]
        means.setdefault(key, []).append([float(r["M"]), float(r["G"])])
    return dict(graphs=graphs, means=means)


def render():
    return (HERE/"viewer.template").read_text("ascii").replace(
        "__DATA__", json.dumps(build(), separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    page = render()
    write("replay.html", page)
    target = HERE.parents[2]/"docs"/"time"/"recovery.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(page, encoding="ascii", newline="\n")
