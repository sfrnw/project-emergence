"""Independent of A02 routing and A01 intrinsic classifier. Read committed blobs."""
import csv
import hashlib
import io
import subprocess
from collections import Counter

import networkx as nx
import numpy as np

from forced import HERE, quotient
from census import bliss
from run import parse

BASE = "f1680937103ccb883d5bbecddf84c3fddd71c159"


def blob(name):
    return subprocess.check_output(["git", "show", f"{BASE}:results/EXP-040/{name}"],
                                   cwd=HERE.parents[2])


def pulse(g):
    routes = {}
    active = 0
    for v in g:
        neighbors = set(g[v])
        best = []
        if len(neighbors) == 4:
            anchor = min(neighbors)
            for w in neighbors-{anchor}:
                a, b = neighbors-{anchor, w}
                score = sum(len(set(g[i]) & set(g[j])) for i, j in [(anchor, w), (a, b)])
                best.append((score, {anchor: w, w: anchor, a: b, b: a}))
            best.sort(key=lambda t: t[0])
        if best and best[0][0] < best[1][0]:
            routes[v] = best[0][1]
            active += 1
        else:
            routes[v] = {u: u for u in g[v]}
    total = 0
    for start in g:
        for prev in g[start]:
            at = start
            for _ in range(3):  # floor(sqrt(N)/2) on both sizes
                prev, at = at, routes[at][prev]
            total += nx.shortest_path_length(g, start, at)
    return active/len(g), total/(6*g.number_of_edges())


def test_all_040():
    with (HERE.parent/"A01"/"classes.csv").open() as f:
        catalogue = {bliss(quotient(parse(r["deck"])))[0]: r for r in csv.DictReader(f)
                     if r["n"] in ("36", "48")}
    with (HERE.parent/"A02"/"transfer_040.csv").open() as f:
        rows = list(csv.DictReader(f))
    runs = {(r["arm"], r["n"], r["seed"]): r
            for r in csv.DictReader(io.StringIO(blob("runs.csv").decode("utf-8-sig")))}
    data = blob("final_graphs.npz")
    outcomes = Counter()
    seen = set()
    with np.load(io.BytesIO(data), allow_pickle=False) as archive:
        for r in rows:
            key = (r["arm"], r["n"], r["seed"])
            assert r["commit"] == BASE and r["sha256"] == hashlib.sha256(data).hexdigest()
            name = "A_%s_N%s_s%s" % key
            g = nx.from_numpy_array(archive[name])
            seen.add(name)
            item = catalogue.get(bliss(g)[0])
            assert bool(item) == bool(int(r["surface"])) == (runs[key]["spin_blind_flat_surface"] == "True")
            if item:
                assert r["deck"] == item["deck"]
                assert r["L"] == item["systole"] == runs[key]["systole_f2"]
            paired, e = pulse(g)
            assert paired == float(r["paired"]) and abs(e-float(r["E"])) < 1e-14
            outcomes[bool(item), e == 1] += 1
        assert seen == {k for k in archive.files if k.startswith("A_")}
    assert len(seen) == len(rows) == len(runs) == 48
    assert outcomes == {(True, True): 10, (False, True): 3, (False, False): 35}
