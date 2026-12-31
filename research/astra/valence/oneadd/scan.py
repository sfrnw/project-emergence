"""Two cuts and one non-grid insertion. Fill lost degrees, price each symmetry class."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import json
import runpy

ROOT = Path(__file__).parent
PREV = runpy.run_path(str(ROOT.parent/"paired/scan.py"))
CORE, GROUP = PREV["CORE"], PREV["D4"]
O = (1, 7, 8, 56)
LIMIT = 107480


def candidates():
    # Keep one orientation per deleted edge (positive endpoint first).
    for (a,b), (c,d) in combinations(sorted(CORE), 2):
        missing = Counter((*O, a, c))
        for p,r in product(missing, repeat=2):
            if any(not 0 <= need-(x == p)-(x == r) <= 1 for x, need in missing.items()):
                continue
            for q,s in sorted({(b,d),(d,b)}):
                if (r,s) not in CORE:
                    yield p,q,a,b,c,d,r,s


def orbit(key):
    for g in GROUP:
        p,q,a,b,c,d,r,s = (g[i] for i in key)
        if (a,b) > (c,d):
            a,b,c,d = c,d,a,b
        yield p,q,a,b,c,d,r,s


def prices(key):
    p,q,a,b,c,d,r,s = key
    adj = PREV["adjacency"]((p,q,a,b,r,s))
    adj[c].remove(d)
    adj[d].remove(c)
    w, k, common = PREV["score"](adj)
    assert w == [72,72]
    return k, common


def describe(rows):
    hist = Counter()
    for *_, count, k, c in rows:
        hist[103680+k+2880*c] += count
    return dict(graphs=hist.total(), orbits=len(rows), minimum=min(hist), ties=hist[min(hist)],
                below=sum(v for t, v in hist.items() if t < LIMIT),
                equal=hist[LIMIT], low=sorted(hist.items())[:5])


def block(i, items):
    path = ROOT/f"part{i}.json"
    if path.exists():
        rows = json.loads(path.read_text())
        assert [tuple(row[:9]) for row in rows] == [(*k, n) for k,n in items]
        return rows
    rows = []
    for key,n in items:
        assert len(set(orbit(key))) == n
        k,c = prices(key)
        rows.append([*key, n, k, c])
    with path.open("x") as f:
        f.write("[\n"+",\n".join(json.dumps(row) for row in rows)+"\n]\n")
    return rows


if __name__ == "__main__":
    reps = Counter(min(orbit(t)) for t in candidates())
    print("Census", reps.total(), len(reps), flush=True)
    records = []
    for i in range(8):
        records.extend(block(i, sorted(reps.items())[i::8]))
        print("Through", i, describe(records), flush=True)
    print("One minimum", min(records, key=lambda row: row[9]+2880*row[10]))
