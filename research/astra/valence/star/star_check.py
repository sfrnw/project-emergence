"""Complete sign-change screen for all neighbors of the marked torus site."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from pathlib import Path
import json
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"torus"
sys.path.insert(0, str(OLD))
import torus_check as torus
import verify as other

BOUND = Q(13559, 180)
ORIGINAL = (1, 5, 6, 30)
EXTRA = tuple(i for i in range(1, 36) if (i//6+i%6)%2 and i not in ORIGINAL)
NEGATIVE = tuple(i for i in range(1, 36) if not (i//6+i%6)%2)
GROUPS = ORIGINAL, EXTRA, NEGATIVE


def wedge(a, b, c):
    d = a+b+c
    return 2*((d-4)**2 + (4-a)+b+c) + 56*max(a+b, c)


def screen():
    assert tuple(map(len, GROUPS)) == (4, 14, 17)
    assert sorted(sum(GROUPS, ())) == list(range(1, 36))
    counts, keep = Counter(), []
    for shape in product(*(range(1+len(g)) for g in GROUPS)):
        if not sum(shape):
            continue
        level = wedge(*shape)
        mult = 1
        for g, k in zip(GROUPS, shape):
            mult *= comb(len(g), k)
        counts[level] += mult
        if level <= BOUND:
            for blocks in product(*(combinations(g, k) for g, k in zip(GROUPS, shape))):
                keep.append(tuple(sorted(sum(blocks, ()))))
    assert sum(counts.values()) == 2**35-1
    assert len(keep) == len(set(keep)) == sum(v for w, v in counts.items() if w <= BOUND)
    return counts, sorted(keep)


def evaluate(nodes):
    A = torus.CORE.copy()
    A[0, list(nodes)] = A[list(nodes), 0] = 1
    w, k, sc, curv = torus.evaluate(A, torus.BASE, 0)
    # Independent periodic grid, reverse numbering, net min-cost transport.
    G, _ = other.rebuilt()
    G.add_edges_from((35, 35-i) for i in nodes)
    alt = other.independent_energy(G)
    assert alt == (w, k, sc, curv)
    B = other.nx.to_numpy_array(G, nodelist=list(range(36)), dtype=np.int32)
    assert np.array_equal(B, A[::-1, ::-1])
    assert torus.evaluate(B, torus.BASE[::-1], 35)[:3] == (w, k, sc)
    shape = tuple(len(set(g).intersection(nodes)) for g in GROUPS)
    assert max(w.values()) == wedge(*shape)
    assert w[-1]-w[1] == 56*(shape[2]-shape[1]-shape[0])
    H = max(w.values())+10*k+2*sc
    return dict(neighbors=nodes, Wplus=w[1], Wminus=w[-1], K=str(k),
                congestion=sc, max_distance=int(max(torus.GRID[0, list(nodes)])), H=str(H))


def upper_paths():
    # Recover and replay actual upper routes using the pinned smaller domain.
    archive = json.loads((OLD/"checks.json").read_text(encoding="utf8"))
    values, links, parts = torus.state_data()
    assert torus.report(values, links, parts) == archive
    core, bits = other.rebuilt()
    support = other.independent_links(core, bits, links)
    assert len(set(torus.STARTS)) == 56
    assert torus.TARGET == (torus.mask_of(ORIGINAL), -1)
    result = {}
    for key, bound in (("W", 72), ("H", BOUND)):
        _, nxt = torus.minimax(values[key], links)
        paths = []
        for start in torus.STARTS:
            p = [start]
            while p[-1] != torus.TARGET:
                y = nxt[p[-1]]
                assert y in support[p[-1]] and y not in p
                p.append(y)
            assert max(values[key][v] for v in p) == bound
            paths.append(p)
        result[key] = paths
    return result


def run():
    counts, keep = screen()
    candidates = [evaluate(nodes) for nodes in keep]
    peaks = [Q(row["H"]) for row in candidates]
    far = [Q(row["H"]) for row in candidates if row["max_distance"] > 2]
    summary = dict(subsets=sum(counts.values()), surviving=len(keep),
                   min_rejected_W=min(w for w in counts if w > BOUND),
                   min_H=str(min(peaks)), far_count=len(far), min_far_H=str(min(far)),
                   below=sum(h < BOUND for h in peaks), ties=peaks.count(BOUND))
    print(summary, flush=True)
    print(Counter((r["max_distance"], r["H"]) for r in candidates), flush=True)
    return dict(summary=summary, candidates=candidates, paths=upper_paths())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = run()
    path = HERE/"checks.json"
    if path.exists():
        assert json.loads(path.read_text(encoding="utf8")) == json.loads(json.dumps(result))
    else:
        with path.open("x", encoding="utf8") as file:
            json.dump(result, file, separators=(",", ":"))
            file.write("\n")
