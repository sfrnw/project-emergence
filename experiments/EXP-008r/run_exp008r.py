"""EXP-008r. Exact three-group intervention, frozen at 3c4d4f8."""
import json
import runpy
import time
import traceback
from pathlib import Path

import numpy as np
from emergence.provenance import collect_provenance

ROOT = Path(__file__).resolve().parents[2]
q = runpy.run_path(str(ROOT/"experiments/EXP-008q/run_exp008q.py"))
OUT = ROOT/"results/EXP-008r"
ARMS = [format(i, "03b") for i in range(8)]


def edges(mask):
    return {tuple(map(int, e)) for e in np.argwhere(np.triu(mask, 1))}


def follow(c, first, graphs, target):
    w = first.copy()
    path = []
    changes = []
    gaps = None
    outcome = "unresolved"
    prior = graphs[0]
    for tick in range(1, 61):
        top = [c.choose(i,w) for i in c.nodes]
        g = c.graph(top)
        if g != prior:
            changes.append(dict(tick=tick, added=sorted(g-prior), removed=sorted(prior-g)))
        prior = g
        if g not in graphs:
            path.append(2)
            outcome = "outside"
            gaps = None
            break
        idx = graphs.index(g)
        path.append(idx)
        b = target if idx else c.nominal
        sw, sb = q["gap"](c,top,w), q["gap"](c,top,b)
        gaps = [str(sw), str(sb)]
        if min(sw,sb) > 0:
            outcome = str(idx)
            break
        if tick < 60:
            w = q["advance"](w,b)
    return dict(path=[0]+path, tick=tick, graph=path[-1], outcome=outcome,
                changes=changes, exact_gaps=gaps)


def decision(results, arm, wanted):
    states = [r["outcome"] for r in results[arm][:4]]
    if str(1-wanted) in states:
        return "refuted"
    return "observed" if states == [str(wanted)]*4 else "unresolved"


def run(start):
    with np.load(ROOT/"results/EXP-008p/4.npz") as z:
        w,p,initial = z["W"],z["priority"],z["drive"]
    with np.load(q["OUT"]/"graphs.npz") as z:
        old,new = z["drive"]
        graphs = [edges(a) for a in z["selected"]]
    np.testing.assert_array_equal(old,initial)
    for x in (old,new):
        np.testing.assert_array_equal(x,x.T)
        np.testing.assert_array_equal(x>0,p>0)
        if not np.isfinite(x).all() or x[p==0].any():
            raise ValueError("Invalid drive")
    changed = edges(old!=new)
    r,a = graphs[0]-graphs[1],graphs[1]-graphs[0]
    if (r != {(14,47)} or a != {(41,47)} or len(changed)!=33
            or not r|a <= changed or not ((p>0).sum(1)==10).all()):
        raise ValueError("Unexpected support")
    groups = [r,a,changed-r-a]
    c = q["Cell"](w,p,old)
    first = [q["pulse"](c,i) for i in range(6)]
    paths = json.loads((q["OUT"]/"paths.json").read_text())
    margins = json.loads((q["OUT"]/"summary.json").read_text())["exact_gaps"]
    results = {}
    checks = []
    for arm in ARMS:
        hybrid = old.copy()
        for bit,group in zip(arm, groups, strict=True):
            if bit == "1":
                for i,j in group:
                    hybrid[i,j] = hybrid[j,i] = new[i,j]
        target = q["Cell"](w,p,hybrid).nominal
        results[arm] = []
        for i,state in enumerate(first):
            row = follow(c,state,graphs,target)
            results[arm].append(row)
            if arm in ("000","111"):
                name = ("F" if arm=="000" else "D")+str(i)
                checks.append(row["path"] == paths[name] and row["exact_gaps"] == margins[name]
                              and row["outcome"] == str(paths[name][-1]))
            if i>=4:
                checks.append(row["outcome"]=="0")
            if time.perf_counter()-start>180:
                raise TimeoutError("Primary budget exceeded")
        (OUT/f"arm_{arm}.json").write_text(json.dumps(results[arm],indent=2))
    ok = len(checks)==28 and all(checks)
    sufficient = decision(results,"110",1)
    necessary = decision(results,"001",0)
    verdicts = (sufficient,necessary)
    joint = ("blocked" if not ok else "refuted" if "refuted" in verdicts else
             "unresolved" if "unresolved" in verdicts else "observed")
    success = {arm:decision(results,arm,1) for arm in ARMS}
    minimal = {}
    for arm,value in success.items():
        if value!="observed":
            continue
        subsets = [v for k,v in success.items() if k!=arm and int(k,2)&int(arm,2)==int(k,2)]
        if "observed" not in subsets:
            minimal[arm] = "unresolved" if "unresolved" in subsets else "minimal"
    return dict(groups=list(map(sorted,groups)), H053a_pass=ok,H053b=joint,
                sufficient=sufficient, necessary=necessary, switched=success, minimal=minimal,
                elapsed_seconds=time.perf_counter()-start,provenance=collect_provenance())


if __name__=="__main__":
    OUT.mkdir(exist_ok=False)
    try:
        summary = run(time.perf_counter())
        (OUT/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False))
        print(summary["H053a_pass"],summary["H053b"],summary["minimal"])
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        raise
