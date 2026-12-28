"""Replay both growth maps on a common pair for every background."""
import csv
import json
import sys


from forced import HERE, REPS, cases, draw, intervene, ports, prepare, quotient, tick

sys.path.insert(0, str(HERE.parents[2]/"src"/"emergence"))
from layout3d import packed, positions

MODES = ("FI", "FB", "FS", "XI", "XB", "XS")


def build():
    deck, idx = next((d, i) for d, i in cases() if d.n == 48)
    graph = quotient(deck)
    p = ports(graph)
    xyz = packed(positions(graph))
    data = [dict(deck=deck.key, xyz=xyz, edges=list(graph.edges()), reps=[]) for _ in MODES]
    with (HERE/"replicates.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["deck"] == deck.key]
    if len(rows) != REPS:
        raise ValueError("Missing display replicates")
    for rep, r in enumerate(rows):
        maps, x, s, js, meta = draw(p, idx, rep)
        bg = dict(zip("IBS", prepare(x, s, p.rev, maps, 14)))
        j = int(js[0])
        for case, key in zip(data, MODES):
            a, b = intervene(bg[key[1]], maps[0], j, key[0] == "F")
            arms = []
            for name, pair in zip("IB", maps):
                u, v = a.copy(), b.copy()
                frames = []
                for t in range(15):
                    frames.append((u ^ v).reshape(48, 4).sum(axis=1).tolist())
                    if t < 14:
                        u, v = [tick(z, p.rev, pair, True, True) for z in (u, v)]
                if (sum(frames[-1]) != int(r[key+name].split()[0]) or
                        (1 in map(sum, frames)) != (r[key+name+"_ever"][0] == "1")):
                    raise ValueError("Replay mismatch")
                arms.append(frames)
            case["reps"].append(dict(arms=arms, flip=j, mass=int(a.sum()), other=int(b.sum())))
    return data


def render():
    page = (HERE.parent/"A02"/"viewer.template").read_text("ascii")
    options = "".join("<option>"+challenge+" / "+bg+"</option>"
                      for challenge in ("Forced split", "XOR only")
                      for bg in ("Intrinsic background", "Balanced background", "Shuffled background"))
    edits = [
        ("A02", "A04"), ("One flipped bit", "After the split"),
        ("Run the gas for 14 ticks, flip one arrival, then rewind both copies.",
         "Start with the same three differences in both panels. Rewind 14 ticks with different routes."),
        ("<option>Primary / disk</option><option>Equal currents / disk</option>"
         "<option>Equal currents / shuffled</option>", options),
        ('mode.selectedIndex?"Two-circuit control":"Random routes"', '"Balanced routes"'),
        ('r.mass+" particles  /  toggle port "', 'r.mass+" vs "+r.other+" particles  /  unchanged port "'),
        ("The first N = 48 class in each sample is shown with every replicate. "
         "Switch between equal-current starts to keep routes, mass and toggle fixed.",
         "Each block shows its first probe on the first 48-vertex class. The forced split sets three "
         "ports to 100 and 011. XOR only flips the three original bits. Both panels use the same pair."),
        ("__DATA__", json.dumps(build(), separators=(",", ":"), allow_nan=False))]
    for old, new in edits:
        if old not in page:
            raise ValueError(old)
        page = page.replace(old, new)
    return page


if __name__ == "__main__":
    path = HERE/"replay.html"
    page = render()
    if path.exists() and path.read_text("ascii") != page:
        raise ValueError("Would overwrite viewer")
    if not path.exists():
        path.write_text(page, encoding="ascii", newline="\n")
