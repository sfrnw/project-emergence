"""A03 viewer using the A02 renderer. Verify both starts and all three arms."""
import csv
import json
import sys

import numpy as np

from balanced import A02, HERE, cases, draw, ports, quotient, tick

sys.path.insert(0, str(HERE.parents[2]/"src"/"emergence"))
from layout3d import packed, positions


def series(p, pair, x, flip, row, key):
    clean = x.copy()
    for _ in range(14):
        clean = tick(clean, p.rev, pair, False, True)
    damaged = clean.copy()
    damaged[flip] ^= 1
    frames = []
    for t in range(15):
        frames.append((clean ^ damaged).reshape(48, 4).sum(axis=1).tolist())
        if t < 14:
            clean = tick(clean, p.rev, pair, True, True)
            damaged = tick(damaged, p.rev, pair, True, True)
    first = next((t for t, f in enumerate(frames) if sum(f) > 1), 0)
    if (sum(frames[-1]) != int(row[key+"_sample"].split()[0])
            or first != int(row[key+"_times"].split()[0]) or not np.array_equal(clean, x)):
        raise ValueError("Display verification failed")
    return frames


def build():
    deck, idx = next((d, i) for d, i in cases() if d.n == 48)
    g = quotient(deck)
    p = ports(g)
    xyz = packed(positions(g))
    modes = ["DIB", "SIB", "DBU", "SBU"]
    data = [dict(deck=deck.key, xyz=xyz, edges=list(g.edges()), reps=[]) for _ in modes]
    with (HERE/"replicates.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["deck"] == deck.key]
    if len(rows) != 48:
        raise ValueError("Incomplete panel")
    for rep, r in enumerate(rows):
        maps, starts, flips, meta = draw(p, idx, rep)
        flip = int(flips[0])
        frames = {t+a: series(p, pair, x, flip, r, t+a)
                  for t, x in zip("DS", starts) for a, pair in zip("IBU", maps)}
        for case, (t, l, h) in zip(data, modes):
            case["reps"].append(dict(flip=flip, mass=meta["mass"], short=meta["short"],
                                     arms=[frames[t+l], frames[t+h]]))
    return data


def render():
    page = (A02/"viewer.template").read_text("ascii")
    edits = [
        ("A02", "A03"), ("One flipped bit", "Where does one error spread?"),
        ("<option>Primary / disk</option><option>Equal currents / disk</option>"
         "<option>Equal currents / shuffled</option>",
         "<option>Intrinsic vs balanced / disk</option><option>Intrinsic vs balanced / shuffled</option>"
         "<option>Balanced vs unrestricted / disk</option><option>Balanced vs unrestricted / shuffled</option>"),
        ("<h2>Intrinsic routes", '<h2 id="base">Intrinsic routes'),
        ('get("control").textContent=mode.selectedIndex?"Two-circuit control":"Random routes";',
         'get("base").textContent=mode.selectedIndex<2?"Intrinsic 48 + 48":"Balanced 48 + 48";\n'
         ' get("control").textContent=mode.selectedIndex<2?"Balanced 48 + 48":"Cut "+r.short+" + "+(96-r.short);'),
        ("The first N = 48 class in each sample is shown with every replicate. "
         "Switch between equal-current starts to keep routes, mass and toggle fixed.",
         "Each panel uses the first of eight flips for every replicate of the first 48-vertex class. "
         "Switch from disk to shuffled to preserve mass, routes and flip while changing the initial state."),
        ("__DATA__", json.dumps(build(), separators=(",", ":"), allow_nan=False))]
    for old, new in edits:
        if old not in page:
            raise ValueError(old)
        page = page.replace(old, new)
    return page


if __name__ == "__main__":
    page = render()
    path = HERE/"replay.html"
    if path.exists() and path.read_text("ascii") != page:
        raise ValueError("Refusing to overwrite")
    if not path.exists():
        path.write_text(page, encoding="ascii", newline="\n")
