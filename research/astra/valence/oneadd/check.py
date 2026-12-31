"""Reverse labelling, independent moment screen, direct orbit expansion and dual transport."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import runpy

import numpy as np

HERE = Path(__file__).parent
DUAL = runpy.run_path(str(HERE.parent/"paired/check.py"))
GRID = DUAL["G"]
POS, NEG = sorted(DUAL["ODD"]), sorted(DUAL["EVEN"])


def moment_sweep():
    # Build every singly augmented core. Subtract every pair of original edges.
    cuts = [(i,j) for i in POS for j in GRID[i]]
    adds = [(i,j) for i in POS for j in NEG if j not in GRID[i]]
    assert len(cuts) == 124 and len(adds) == 868
    matrix = np.tile(np.array([GRID.degree[i]-4 for i in range(63)], dtype=np.int16), (len(adds),1))
    for k,(i,j) in enumerate(adds):
        matrix[k,i] += 1
        matrix[k,j] += 1
    for (a,b), (c,d) in combinations(cuts, 2):
        residuals = matrix.copy()
        for v in (a,b,c,d):
            residuals[:,v] -= 1
        # The two additional unit changes must bring the squared norm to four.
        need = 4-np.sum(residuals**2, axis=1)-2
        viable = 2*(np.min(residuals[:,POS],axis=1)+np.min(residuals[:,NEG],axis=1)) <= need
        for k in np.flatnonzero(viable):
            delta = 2*(residuals[k,POS,None]+residuals[k,NEG])
            for i,j in zip(*np.nonzero(delta == need[k])):
                one,two = sorted(((63-a,63-b),(63-c,63-d)))
                yield (63-POS[i],63-NEG[j],*one,*two,63-adds[k][0],63-adds[k][1])


def images(record):
    # Generate the group using quarter-turn and diagonal reflection.
    result = set()
    pts = [divmod(i,8) for i in record]
    for _ in range(4):
        for swap in (True,False):
            p,q,a,b,c,d,r,s = [(8*y+x if swap else 8*x+y) for x,y in pts]
            u,v = sorted(((a,b),(c,d)))
            result.add((p,q,*u,*v,r,s))
        pts = [(y,(-x)%8) for x,y in pts]
    return result


def verify_cost(key):
    p,q,a,b,c,d,r,s = key
    g = DUAL["graph"]([p,q], (a,b), (r,s))
    g.remove_edge(63-c,63-d)
    return DUAL["price"](g)


def controls():
    assert DUAL["price"](DUAL["graph"]([1,9], (1,9))) == ([72,72], 3800, 0)
    assert DUAL["price"](DUAL["graph"]([1,16], (3,4)))[0] == [76,76]


def verify():
    controls()
    remaining = set(moment_sweep())
    print(len(remaining), "labelled graphs", flush=True)
    hist = Counter()
    for part in range(8):
        rows = json.loads((HERE/f"part{part}.json").read_text())
        for *key,n,k,c in rows:
            orbit = images(key)
            assert len(orbit) == n and orbit <= remaining
            remaining.difference_update(orbit)
            assert verify_cost(key) == ([72,72], k, c), key
            hist[103680+k+2880*c] += n
        print("checked", part, "pending", len(remaining), flush=True)
    assert not remaining
    print("minimum", min(hist), "ties", hist[min(hist)], "below or equal", sum(n for t,n in hist.items() if t<=107480))


if __name__ == "__main__":
    verify()
