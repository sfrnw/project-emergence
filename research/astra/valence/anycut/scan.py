"""One deleted grid edge. Use coordinates, symmetry reduction and replicated transport."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import runpy

HERE = Path(__file__).parent
PREV = runpy.run_path(str(HERE.parent/"lift/routes.py"))


def compute(side):
    n = side**2
    first = {1, side-1, side, n-side}
    maps = [tuple(((s*x)%side)*side+(t*y)%side for i in range(n)
                  for x, y in [divmod(i,side)[::order]])
            for s,t,order in product((1,-1), repeat=3)]
    def fold(row):
        return min(tuple(g[i] for i in row) for g in maps)
    reps = Counter()
    for a in range(1,n):
        x, y = divmod(a,side)
        if (x+y)%2 == 0:
            continue
        for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
            b = ((x+dx)%side)*side+(y+dy)%side
            if b:
                for p in ({a} if a in first else first | {a}):
                    reps[fold((a,b,p))] += 1
    assert reps.total() == 10*n-68
    out = []
    for (a,b,p), mult in sorted(reps.items()):
        g = PREV["create"](side, [divmod(p,side), divmod(b,side)], False)
        g[a].remove(b)
        g[b].remove(a)
        w, k, c = PREV["price"](g, side, True)
        assert w == 72
        out.append([a,b,p,mult,k,c])
    return out


if __name__ == "__main__":
    for side in (6,8,10,12,14,16):
        rows = compute(side)
        vals = Counter()
        for a,b,p,mult,k,c in rows:
            vals[103680+k+2880*c] += mult
        print(side, vals.total(), len(rows), sorted(vals.items())[:4], flush=True)
        path = HERE/f"side{side}.json"
        if path.exists():
            assert json.loads(path.read_text()) == rows
        else:
            with path.open("x") as f:
                f.write("[\n"+",\n".join(json.dumps(r) for r in rows)+"\n]\n")
