"""EXP-015 audit without its search, builders or recognizers.

The search here works on Python sets, completes the vertex with the fewest admissible completions
instead of the lowest index, and chooses whole neighborhoods at once. Classes are compared by
isomorphism. Surfaces are found by brute force over neighbor swaps from the archived list only
through their weights, computed from explicit permutation groups of small lattices.
"""
import csv
import json
import sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import networkx as nx
import numpy as np

from check_011 import check
from emergence.compute import full_speed

DATA = Path(__file__).resolve().parents[2]/"results/EXP-015"
sys.setrecursionlimit(10000)


def common(adj, a, b):
    return len(adj[a] & adj[b])


def admissible(adj, v, extra):
    """No two vertices may get three common neighbors."""
    new = adj[v] | extra
    for w in extra:
        for x in adj[w]:
            if x != v and len(new & adj[x]) > 2:
                return False
    for w, x in combinations(new, 2):
        if len((adj[w] | {v}) & (adj[x] | {v})) > 2:
            return False
    return True


def possible(adj, v):
    """At a complete vertex every edge needs two partners that share, or may still share, a second neighbor."""
    if len(adj[v]) < 4:
        return True
    for a in adj[v]:
        good = 0
        for b in adj[v]:
            if a != b:
                good += common(adj, a, b) == 2 or len(adj[a]) < 4 or len(adj[b]) < 4
        if good < 2:
            return False
    return True


def close(adj, side, limit, out, stats):
    stats["nodes"] += 1
    stats["largest"] = max(stats["largest"], len(adj))
    open_ = [v for v in range(len(adj)) if len(adj[v]) < 4]
    if not open_:
        out.append([set(a) for a in adj])
        return
    best = None
    for v in open_:
        need = 4-len(adj[v])
        old = [u for u in open_ if u != v and side[u] != side[v] and u not in adj[v] and admissible(adj, v, {u})]
        options = []
        for k in range(min(need, len(old))+1):
            for pick in combinations(old, k):
                if admissible(adj, v, set(pick)):
                    options.append((set(pick), need-k))
        if best is None or len(options) < len(best[1]):
            best = v, options
        if len(options) <= 1:
            break
    v, options = best
    for pick, fresh in options:
        if len(adj)+fresh > limit:
            stats["stopped"] += 1
            continue
        size = len(adj)
        for u in pick:
            adj[v].add(u)
            adj[u].add(v)
        for i in range(fresh):
            adj.append({v})
            side.append(1-side[v])
            adj[v].add(size+i)
        near = {v} | adj[v] | {x for u in adj[v] for x in adj[u]}
        if all(possible(adj, x) for x in near):
            close(adj, side, limit, out, stats)
        for i in range(fresh):
            adj.pop()
            side.pop()
        adj[v] = {u for u in adj[v] if u < size}
        for u in pick:
            adj[v].discard(u)
            adj[u].discard(v)


def search(pairs, limit):
    """Root 0 with neighbors 1 to 4 and one second-shell vertex for each listed pair."""
    adj, side = [set() for _ in range(5+len(pairs))], [0]+[1]*4+[0]*len(pairs)
    for a in range(1, 5):
        adj[0].add(a)
        adj[a].add(0)
    for i, p in enumerate(pairs):
        for a in p:
            adj[a].add(5+i)
            adj[5+i].add(a)
    out, stats = [], dict(nodes=0, largest=0, stopped=0)
    close(adj, side, limit, out, stats)
    classes = []
    for adj in out:
        g = nx.Graph((u, v) for u, a in enumerate(adj) for v in a)
        check(set(dict(g.degree()).values()) == {4} and nx.is_bipartite(g) and nx.is_connected(g), "class")
        check(all(sum(common(adj, u, w)-1 for w in adj[v] if w != u) >= 2 for u, v in g.edges), "two squares")
        if not any(len(g) == len(h) and nx.is_isomorphic(g, h) for h in classes):
            classes.append(g)
    return classes, stats


def order(g):
    return sum(1 for _ in nx.isomorphism.GraphMatcher(g, g).isomorphisms_iter())


def run():
    every = list(combinations(range(1, 5), 2))
    full, a = search(every, 40)
    check(a["stopped"] == 0 and {len(g) for g in full} == {14, 16}, "Lemma")
    chain, b = search([p for p in every if p != (3, 4)], 28)
    summary = json.loads((DATA/"summary.json").read_text())
    exact = list(csv.DictReader((DATA/"exact.csv").open()))
    mine = {n: sorted(order(g) for g in chain if len(g) == n) for n in range(14, 29, 2)}
    check(sum(Fraction(1, k) for k in mine[26]) == Fraction(1, 8), "Weights")
    check(sum(Fraction(1, k) for k in mine[28]) == Fraction(5, 32)+Fraction(1, 28), "Weight at 28")
    check(mine[28] == sorted(int(r["symmetries"]) for r in exact if r["n"] == "28" and r["family"] == "chain"), "Classes at 28")
    rows = list(csv.DictReader((DATA/"visits.csv").open()))
    unknown = sum(int(r["visits"]) for r in rows if int(r["index"]) < 0)

    def pooled(n):
        x = {int(r["index"]): (r["family"], Fraction(1, int(r["symmetries"]))) for r in exact if int(r["n"]) == n}
        total = sum(w for _, w in x.values())
        w = np.zeros((6, len(x)))
        for r in rows:
            if int(r["n"]) == n and int(r["index"]) >= 0:
                w[int(r["seed"])-100, int(r["index"])] += int(r["visits"])
        return x, np.array([float(x[i][1]/total) for i in range(len(x))]), w
    x, p, w = pooled(28)
    share = w/w.sum(1, keepdims=True)
    z = (share.mean(0)-p)/(share.std(0, ddof=1)/np.sqrt(6))
    tv = abs(w.sum(0)/w.sum()-p).sum()/2
    y, q, v = pooled(36)
    family = {f: float(sum(v.sum(0)[i] for i in y if y[i][0] == f)/v.sum()) for f in ("chain", "klein", "torus")}
    verdict = dict(H062a=unknown == 0, H062b=bool(abs(z).max() <= 4 and tv <= .08),
                   H062c=.43 <= family["chain"] <= .63 and family["chain"] > family["torus"])
    for h, ok in verdict.items():
        check(ok == summary[h]["passed"], h)
    return dict(lemma=a, lemma_classes=sorted(len(g) for g in full), chain_search=b, chain_symmetries=mine, zscores=z.round(3).tolist(),
                total_variation=float(tv), shares_36=family, exact_36={f: float(sum(q[i] for i in y if y[i][0] == f)) for f in family}, **verdict)


if __name__ == "__main__":
    full_speed()
    print(json.dumps(run(), indent=2, default=float))
