"""EXP-008q. Exact post-pulse dynamics conditional on computed drives, 26b0063."""
import json
import runpy
import time
import traceback
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pandas as pd
from emergence.provenance import collect_provenance

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/EXP-008q"
m = runpy.run_path(str(ROOT / "experiments/EXP-008m/run_exp008m.py"))
Cell = runpy.run_path(str(ROOT / "experiments/EXP-008p/run_exp008p.py"))["Cell"]
CASES = [(14,27,1), (14,47,-1), (22,41,-1), (41,47,1), (14,27,0), (41,47,-1)]


def advance(w, target):
    return {e: (13*x + 7*target[e])/20 for e,x in w.items()}


def pulse(cell, case):
    i,j,sign = CASES[case]
    d = cell.d.copy()
    d[i,j] *= Q(100+sign,100)
    total = [sum(d[cell.key(u,v)] for v in neighbors) for u,neighbors in enumerate(cell.neighbors)]
    b = {(u,v): min(Q(17,80), Q(17,20)*x/max(total[u],total[v])) for (u,v),x in d.items()}
    return advance(cell.w,b)


def gap(cell, top, values):
    return min(min(values[cell.key(i,j)] for j in top[i]) -
               max(values[cell.key(i,j)] for j in js if j not in top[i])
               for i,js in enumerate(cell.neighbors))


def main():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    try:
        with np.load(ROOT/"results/EXP-008p/4.npz") as z:
            w0, p, initial = z["W"], z["priority"], z["drive"]
        with np.load(ROOT/"results/EXP-008n/long_4.npz") as z:
            info = z["MI"][8]
        c = Cell(w0,p,initial)
        cache, graphs, ks, drives, targets = {}, [], [], [], []

        def register(edges):
            key = frozenset(edges)
            if key not in cache:
                mask = np.zeros_like(p, dtype=bool)
                for u,v in key:
                    mask[u,v] = mask[v,u] = True
                k = m["curvature"](mask)
                d = (info+1e-6)**1.5*np.exp(-1.6*k)*(p > 0)
                cache[key] = len(graphs)
                graphs.append(mask)
                ks.append(k)
                drives.append(d)
                targets.append(Cell(w0,p,d).nominal)
            return cache[key]

        register(c.mutual)
        np.testing.assert_array_equal(drives[0], initial)
        rows, paths, gaps = [], {}, {}
        switches = {(14,47),(41,47)}
        for case in range(6):
            first = pulse(c, case)
            for arm in "FD":
                name = arm+str(case)
                paths[name] = [0]
                w = first.copy()
                for tick in range(1,61):
                    top = [c.choose(i,w) for i in c.nodes]
                    edges = c.graph(top)
                    index = register(edges)
                    paths[name].append(index)
                    if tick == 1:
                        if ((top != c.top) != (case != 4)
                            or (edges ^ c.mutual) != (switches if case < 4 else set())):
                            raise ValueError("First-step control failed")
                    b = targets[index if arm == "D" else 0]
                    state, target = gap(c, top, w), gap(c, top, b)
                    certified = min(state, target) > 0
                    if certified or tick == 60:
                        break
                    w = advance(w,b)
                    if time.perf_counter()-start > 180:
                        raise TimeoutError("Primary budget exceeded")
                gaps[name] = [str(state),str(target)]
                rows.append(dict(arm=arm,case=case,tick=tick,certified=certified,graph=index,
                                 state_gap=float(state),target_gap=float(target),
                                 difference=len(edges ^ c.mutual),switched=switches <= (edges ^ c.mutual)))
        controls = [r for r in rows if r["case"] >= 4 or r["arm"] == "F"]
        active = [r for r in rows if r not in controls]
        ok = len(controls)==8 and all(x["certified"] and not x["difference"] for x in controls)
        outcome = "blocked"
        if ok:
            outcome = ("refuted" if any(r["certified"] and not r["switched"] for r in active)
                       else "observed" if all(r["certified"] for r in active) else "unresolved")
        np.savez_compressed(OUT/"graphs.npz", selected=graphs, K=ks, drive=drives)
        pd.DataFrame(rows).to_csv(OUT/"decisions.csv",index=False)
        src = dict(H052a_pass=ok,H052b=outcome,exact_gaps=gaps,elapsed_seconds=time.perf_counter()-start,
                   provenance=collect_provenance())
        for name,obj in (("summary",src),("paths",paths)):
            (OUT/f"{name}.json").write_text(json.dumps(obj,indent=2,allow_nan=False))
        print(ok,outcome,len(graphs))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
