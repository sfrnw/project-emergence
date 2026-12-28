"""Descriptive transfer only. Read committed archives through Git, never a live run."""
import argparse
import hashlib
from collections import defaultdict
from io import BytesIO
from math import isqrt
import subprocess

import networkx as nx
import numpy as np

from run import HERE, ports, route_stats, save
from surface import classify, NotSurface

REPO = HERE.parents[2]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPO)


def scan(exp, ref):
    sha = git("rev-parse", "--verify", ref+"^{commit}").decode().strip()
    blob = git("show", f"{sha}:results/EXP-{exp:03}/final_graphs.npz")
    digest = hashlib.sha256(blob).hexdigest()
    rows = []
    with np.load(BytesIO(blob), allow_pickle=False) as archive:
        keys = sorted(k for k in archive.files if k.startswith("A_"))
        if len(set(keys)) != {36: 64, 38: 48, 40: 48}[exp] or len(keys) != len(set(keys)):
            raise ValueError("Unexpected number of arrays")
        for key in keys:
            arm, n, seed = key[2:].rsplit("_", 2)
            n, seed = int(n[1:]), int(seed[1:])
            a = archive[key]
            if not (a.shape == (n, n) and (a == a.T).all() and not a.diagonal().any()
                    and np.isin(a, [0, 1]).all()):
                raise ValueError(key)
            g = nx.from_numpy_array(a)
            if not g.number_of_edges():
                raise ValueError("Unresolved singleton metric on edgeless graph")
            p = ports(g)
            degree4 = sum(d == 4 for _, d in g.degree())/n
            paired = p.active.mean()
            E = route_stats(p, p.pair, isqrt(n)//2)
            try:
                deck = classify(g)
            except NotSurface as error:
                deck = None
                reason = str(error)
            else:
                reason = ""
                if paired != 1:
                    raise RuntimeError("Unpaired surface")
            rows.append(dict(experiment=exp, commit=sha, sha256=digest, arm=arm,
                             n=n, seed=seed, connected=int(nx.is_connected(g)),
                             degree4=degree4, paired=paired, E=E,
                             surface=int(deck is not None), bipartite=int(nx.is_bipartite(g)),
                             deck=deck.key if deck else "", L=deck.systole if deck else "",
                             rejection=reason))
    cells = defaultdict(list)
    for row in rows:
        cells[row["arm"], row["n"]].append(row)
    if len(cells)*8 != len(rows):
        raise ValueError("Unexpected number of cells")
    summary = []
    for (arm, n), group in sorted(cells.items()):
        if sorted(r["seed"] for r in group) != list(range(8)) or n not in (36, 48):
            raise ValueError("Unexpected cell")
        summary.append(dict(experiment=exp, arm=arm, n=n, runs=len(group),
                            hits=sum(r["surface"] for r in group),
                            **{k: np.mean([r[k] for r in group])
                               for k in ("degree4", "paired", "E")}))
    return rows, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp040", help="Immutable first complete archive commit SHA")
    args = parser.parse_args()
    for exp, ref in [(36, "658b5f2"), (38, "658b5f2"), (40, args.exp040)]:
        if not ref:
            continue
        if not all(c in "0123456789abcdef" for c in ref) or len(ref) < 7:
            raise ValueError("Pass a commit SHA")
        data, groups = scan(exp, ref)
        save(f"transfer_{exp:03}.csv", data)
        save(f"transfer_{exp:03}_arms.csv", groups)
        print(exp, len(data), sum(r["surface"] for r in data), data[0]["commit"])


if __name__ == "__main__":
    main()
