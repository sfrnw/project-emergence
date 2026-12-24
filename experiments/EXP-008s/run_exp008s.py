"""First observation after the pulse. Frozen design b7fd038."""
import json
import runpy
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
q = runpy.run_path(str(ROOT / "experiments/EXP-008q/run_exp008q.py"))
m = q["m"]
OUT = ROOT / "results/EXP-008s"
ARMS = ("pulse", "sham")
LENGTHS = ("short", "long")


def state(cell, case):
    w = np.zeros_like(cell.p, dtype=float)
    for (i,j), x in q["pulse"](cell, case).items():
        w[i,j] = w[j,i] = float(x)
    return w


def checked(w,p):
    a = m["select"](w,p,"L")
    if (not np.isfinite(w).all() or not np.array_equal(w,w.T) or w[p==0].any()
            or np.diag(w).any() or np.any(w[p>0]<=0) or w.sum(1).max()>.85+1e-12
            or a.sum(1).max()>6):
        raise ValueError("Invalid local update")
    return a


def summarize(df):
    out, scores = {}, []
    for length in LENGTHS:
        frame = df[df.length == length]
        paired = frame.pivot(index="seed",columns="arm",values="own")
        if (list(paired.index)!=list(range(32)) or set(paired.columns)!=set(ARMS)
                or paired.isna().any().any()):
            raise ValueError("Incomplete pairing")
        score = paired.all(axis=1).astype(int)
        scores.append(score)
        hits = int(score.sum())
        stats = dict(joint=hits,ci=list(binomtest(hits,32).proportion_ci()))
        for arm in ARMS:
            f = frame[frame.arm==arm]
            stats[arm] = dict(own=int(f.own.sum()), whole=int(f.whole.sum()),
                              both=int((f.old & f.new).sum()), neither=int((~(f.old | f.new)).sum()))
        out[length] = stats
    change = scores[1]-scores[0]
    out.update(change_mean=change.mean(),change_sd=change.std(),H054b_pass=out["long"]["joint"]>=24)
    return out


def main():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows = []
    try:
        with np.load(ROOT/"results/EXP-008p/4.npz") as z:
            p = z["priority"]
            cell = q["Cell"](z["W"],p,z["drive"])
        with np.load(q["OUT"]/"graphs.npz") as z:
            masks,k = z["selected"][::-1],z["K"][::-1]
        with np.load(ROOT/"results/EXP-008n/long_4.npz") as z:
            frozen = z["MI"][8]
        w = np.array([state(cell,case) for case in (0,4)])
        for i in range(2):
            np.testing.assert_array_equal(checked(w[i],p),masks[i])
            np.testing.assert_array_equal(checked(m["update"](w[i],p,frozen,k[i]),p),masks[i])
        streams = [int(np.random.SeedSequence([830,4,s]).generate_state(1)[0]) for s in range(32)]
        if len(set(streams))!=32:
            raise ValueError("Stream collision")
        histories = np.empty((32,2,3500,64),np.uint8)
        info = np.empty((32,2,2,64,64))
        w2 = np.empty_like(info)
        selected = np.empty_like(info,dtype=bool)
        for s,seed in enumerate(streams):
            for i,arm in enumerate(ARMS):
                hist = m["base"]["_weighted_glauber_numba"](w[i],50,3500,2,seed)
                histories[s,i] = hist
                for j,length in enumerate(LENGTHS):
                    ix = s,i,j
                    info[ix] = m["base"]["compute_pairwise_information_stats"](hist[:350 if j==0 else 3500])["MI"]
                    w2[ix] = m["update"](w[i],p,info[ix],k[i])
                    a = selected[ix] = checked(w2[ix],p)
                    old,new = bool(a[14,47]),bool(a[41,47])
                    rows.append(dict(seed=s,arm=arm,length=length,old=old,new=new,
                                     own=(old,new)==(i==1,i==0),whole=np.array_equal(a,masks[i])))
        df = pd.DataFrame(rows)
        summary = summarize(df)
        df.to_csv(OUT/"decisions.csv",index=False)
        np.savez_compressed(OUT/"data.npz",W1=w,priority=p,histories=histories,MI=info,W2=w2,selected=selected)
        print(summary)
        summary.update(provenance=m["base"]["collect_provenance"](),elapsed_seconds=time.perf_counter()-start)
        if summary["elapsed_seconds"]>180:
            raise TimeoutError("Primary budget exceeded")
        (OUT/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        pd.DataFrame(rows).to_csv(OUT/"partial.csv",index=False)
        raise


if __name__=="__main__":
    main()
