"""EXP-019 audit. Every listed surface is checked from scratch, pairings are recounted by brute force and
estimates recomputed from the stored counts. Completeness of the list rests on the match with OEIS A111361."""
import csv
import json
import math
from collections import defaultdict
from fractions import Fraction
from itertools import permutations
from pathlib import Path

import networkx as nx
import numpy as np

from check_011 import check
from emergence.compute import full_speed

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT/"results/EXP-019"


def plain(nb):
    return nx.Graph((u, int(v)) for u, r in enumerate(nb) for v in r if v >= 0)


def surface_facts(g):
    """Check a closed square surface with corners from scratch. Returns chi."""
    near = {v: set(g[v]) for v in g}
    check(set(dict(g.degree()).values()) <= {3, 4} and nx.is_connected(g) and nx.is_bipartite(g), "surface")
    faces = set()
    for a in g:
        for c in {w for b in near[a] for w in near[b]}-{a}:
            both = near[a] & near[c]
            check(len(both) <= 2, "common neighbors")
            if len(both) == 2:
                faces.add(frozenset(both | {a, c}))
    for u, v in g.edges:
        check(sum(1 for f in faces if u in f and v in f) == 2, "two squares")
    chi = len(g)-g.number_of_edges()+len(faces)
    check(sum(d == 3 for _, d in g.degree()) == 4*chi, "corners")
    return chi


def recount(g):
    """Allowed pairings by trying all bijections between black and white corners."""
    color = nx.bipartite.color(g)
    black, white = ([v for v in g if g.degree(v) == 3 and color[v] == k] for k in (0, 1))
    if len(black) != len(white):
        return 0
    total = 0
    for p in permutations(white):
        if any(w in g[u] for u, w in zip(black, p)):
            continue
        near = {v: set(g[v]) for v in g}
        for u, w in zip(black, p):
            near[u].add(w)
            near[w].add(u)
        total += all(not (near[x] & near[w])-{u} for u, w in zip(black, p) for x in near[u]-{w})
    return total


def run():
    summary = json.loads((DATA/"summary.json").read_text())
    exact = {int(r["n"]): r for r in csv.DictReader((DATA/"exact.csv").open())}
    looked = 0
    with np.load(ROOT/"experiments/EXP-019/surfaces.npz") as z:
        for n in (24, 28, 32, 34, 36):
            total = {1: Fraction(0), 2: Fraction(0)}
            graphs = []
            for t, (o, c) in zip(z[f"t{n}"], z[f"m{n}"]):
                g = plain(t)
                check(surface_facts(g) == c, (n, "chi"))
                total[int(c)] += Fraction(recount(g), int(o))
                graphs.append((g, int(o)))
                looked += 1
            for g, o in graphs[:: max(1, len(graphs)//12)]:
                check(sum(1 for _ in nx.isomorphism.GraphMatcher(g, g).isomorphisms_iter()) == o, (n, "symmetry"))
            tones = defaultdict(list)
            for g, _ in graphs:
                tones[tuple(np.round(np.sort(np.linalg.eigvalsh(nx.to_numpy_array(g))), 4))].append(g)
            check(all(not nx.is_isomorphic(a, b) for v in tones.values() for i, a in enumerate(v) for b in v[:i]), (n, "distinct"))
            flat = Fraction(exact[n]["flat"])
            check(math.isclose(float(total[2]/flat), float(exact[n]["sphere"]), rel_tol=1e-12), (n, "sphere"))
            check(math.isclose(float(total[1]/flat), float(exact[n]["projective"]), rel_tol=1e-12, abs_tol=1e-12), (n, "plane"))
    beta = [.8*(5**(k/9)) for k in range(10)]
    seen = defaultdict(int)
    for r in csv.DictReader((DATA/"visits.csv").open()):
        seen[int(r["n"]), int(r["seed"]), int(r["replica"]), r["state"]] += int(r["visits"])
    result, ok = {}, {}
    for state, e, key in (("sphere", 4, "H066a"), ("projective", 2, "H066b")):
        for n in (32, 34, 36):
            logs = [math.log(sum(seen[n, s, k, state] for k in range(6, 10))/sum(seen[n, s, k, "flat"]*math.exp(-e*beta[k]) for k in range(6, 10)))
                    for s in range(8000, 8006)]
            result[f"{state} {n}"] = [math.exp(sum(logs[i::2])/3)/float(exact[n][state]) for i in (0, 1)]+[math.exp(sum(logs)/6)/float(exact[n][state])]
            check(math.isclose(result[f"{state} {n}"][2], summary[key]["ratio_to_exact"][str(n)], rel_tol=1e-9), (state, n))
        ok[key] = all(1/1.35 <= result[f"{state} {n}"][2] <= 1.35 for n in (32, 34, 36))
    warm = sum(seen[36, s, 5, "sphere"] > seen[36, s, 5, "flat"] for s in range(8000, 8006))
    cold = sum(seen[36, s, 9, "flat"] > seen[36, s, 9, "sphere"] for s in range(8000, 8006))
    ok["H066c"] = warm >= 5 and cold == 6
    for h, v in ok.items():
        check(v == summary[h]["passed"], h)
    return dict(surfaces_checked=looked, ratio_random_flat_all=result, sphere_wins_warm=warm, flat_wins_cold=cold, **ok)


if __name__ == "__main__":
    full_speed()
    print(json.dumps(run(), indent=2, default=float))
