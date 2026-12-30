"""Independent enumeration of the neighborhood of the best state, with a network-flow recheck of a sample."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import json
import random
import sys
import networkx as nx

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/"torus"), str(HERE.parent/"grids")]
import verify as flow

L = 8
SITES = [(x, y) for x in range(L) for y in range(L)]
PLUS = {p for p in SITES if sum(p) % 2} | {(0, 0)}


def build(q):
    G = nx.grid_2d_graph(L, L, periodic=True)
    G.remove_node((0, 0))
    G.add_edges_from([((0, 0), (0, 1)), ((0, 0), q)])
    return G


def fits(G):
    """Equality case stated in terms of W on both sides of the reversal."""
    degree = 2*sum((d-4)**2 for _, d in G.degree)
    same = sum((u in PLUS) == (v in PLUS) for u, v in G.edges)
    after = same+sum(1 if v not in PLUS else -1 for v in G[0, 0])
    return degree+56*max(same, after) == 72 and nx.is_connected(G)


def neighbors(G):
    """All graphs one slide or one exchange away, as sets of removed and added edges."""
    seen = set()
    E = [tuple(e) for e in G.edges]
    side = lambda v: v in PLUS
    for e in E:
        for a, b in (e, e[::-1]):
            for c in SITES:
                if c not in (a, b, (0, 0)) and b != (0, 0) and side(c) == side(b) and not G.has_edge(a, c):
                    seen.add((frozenset([frozenset(e)]), frozenset([frozenset((a, c))])))
    for e, f in combinations(E, 2):
        for a, b in (e, e[::-1]):
            c, d = f
            for x, y in ((c, d), (d, c)):
                if (len({a, b, x, y}) == 4 and side(b) == side(y) and (0, 0) not in (b, y)
                        and not G.has_edge(a, y) and not G.has_edge(x, b)):
                    seen.add((frozenset([frozenset(e), frozenset(f)]), frozenset([frozenset((a, y)), frozenset((x, b))])))
    return seen


def apply(G, move):
    H = G.copy()
    H.remove_edges_from(map(tuple, move[0]))
    H.add_edges_from(map(tuple, move[1]))
    return H


def height(G):
    dist = {v: nx.single_source_shortest_path_length(G, v, cutoff=3) for v in G}
    K = sum((flow.ricci(G, dist, u, v)**2 for u, v in G.edges), Q())
    common = Counter(frozenset(p) for v in G for p in combinations(G[v], 2))
    return 72+10*K+2*sum(max(0, c-2)**2 for c in common.values())


if __name__ == "__main__":
    G = build((2, 0))
    assert fits(G) and height(G) == Q(13559, 180)
    broken = G.copy()
    broken.remove_edge((4, 4), (4, 5))
    assert not fits(broken)
    good = [m for m in neighbors(G) if fits(apply(G, m))]
    # Near moves have the best chance to help, so check all of those close to site 0 and a random rest.
    close = nx.single_source_shortest_path_length(G, (0, 0), cutoff=3)
    near = [m for m in good if all(v in close for e in m[0] | m[1] for v in e)]
    rest = [m for m in good if m not in set(near)]
    archive = json.loads((HERE/"search.json").read_text(encoding="utf8"))
    assert archive["classes"][0]["checked"] == len(good)
    sample = near+random.Random(8).sample(sorted(rest, key=lambda m: sorted(map(sorted, m[0] | m[1]))), 150)
    best = apply(G, (frozenset([frozenset(((0, 0), (0, 1)))]), frozenset([frozenset(((0, 0), (0, 7)))])))
    assert fits(best) and height(best) == Q(archive["H"])
    values = Counter(height(apply(G, m)) for m in sample)
    low = min(values)
    out = dict(admissible=len(good), near=len(near), checked=len(sample), lowest=str(low), at_lowest=values[low],
               next=str(sorted(values)[1]))
    print(json.dumps(out))
    assert low >= Q(13559, 180)
