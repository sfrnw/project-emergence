"""Read the pinned 046 archive and apply the A02 singleton transfer."""
import csv
import hashlib
import io
import subprocess
import sys
from pathlib import Path

import networkx as nx
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = "d6ac5398ec2d4f206504869221e93a4be707aa0f"
ARM = "local_zsw_8w_eta20"
NULL = "no_spin_8w_null"
sys.path.insert(0, str(HERE.parent/"A04"))
from forced import ports
from gas import route_stats
from surface import classify, NotSurface


def blob(name):
    return subprocess.check_output(["git", "show", f"{BASE}:results/EXP-046/{name}"],
                                   cwd=HERE.parents[2])


def write(name, text):
    path = HERE/name
    if path.exists():
        if path.read_text("ascii") != text:
            raise ValueError(f"Would replace {name}")
    else:
        path.write_text(text, encoding="ascii", newline="\n")


def save(name, rows):
    buf = io.StringIO()
    out = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    write(name, buf.getvalue())


def scan():
    data = blob("final_graphs.npz")
    digest = hashlib.sha256(data).hexdigest()
    keys = [(a, n, s) for a in (ARM, NULL) for n in (36, 48) for s in range(12)]
    names = [f"A_{a}_N{n}_s{s}" for a, n, s in keys]
    with np.load(io.BytesIO(data), allow_pickle=False) as archive:
        if sorted(names) != sorted(k for k in archive.files if k.startswith("A_")):
            raise ValueError("Incomplete panel")
        for (arm, n, seed), key in zip(keys, names):
            a = archive[key]
            if not (a.shape == (n, n) and (a == a.T).all() and not a.diagonal().any()
                    and np.isin(a, [0, 1]).all()):
                raise ValueError(key)
            g = nx.from_numpy_array(a)
            p = ports(g)
            try:
                deck = classify(g)
            except NotSurface as error:
                deck, reason = None, str(error)
            else:
                reason = ""
            row = dict(commit=BASE, sha256=digest, arm=arm, n=n, seed=seed,
                       connected=int(nx.is_connected(g)), bipartite=int(nx.is_bipartite(g)),
                       degree4=sum(d == 4 for _, d in g.degree())/n, paired=p.active.mean(),
                       pulses=len(p.arc), E=route_stats(p, p.pair, 3), surface=int(deck is not None),
                       deck=deck.key if deck else "", L=deck.systole if deck else "",
                       rejection=reason)
            yield row, g, p


def panel():
    hits = [(r, g, p) for r, g, p in scan() if r["arm"] == ARM and r["surface"]]
    if ([sum(r["n"] == n for r, g, p in hits) for n in (36, 48)] != [8, 7] or
            not all(r["bipartite"] and r["connected"] and p.active.all() for r, g, p in hits)):
        raise ValueError("Unexpected hits")
    return hits


if __name__ == "__main__":
    rows = [r for r, _, _ in scan()]
    groups = []
    for arm in (ARM, NULL):
        for n in (36, 48):
            cell = [r for r in rows if r["n"] == n and r["arm"] == arm]
            groups.append(dict(arm=arm, n=n, runs=len(cell), hits=sum(r["surface"] for r in cell),
                               pulses=sum(r["pulses"] for r in cell),
                               false_E=sum(r["E"] == 1 and not r["surface"] for r in cell),
                               **{k: np.mean([r[k] for r in cell]) for k in ("degree4", "paired", "E")}))
    save("transfer_046.csv", rows)
    save("transfer_046_arms.csv", groups)
