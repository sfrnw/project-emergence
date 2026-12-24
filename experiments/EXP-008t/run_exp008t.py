"""EXP-008t partial MI renewal. Design d7abe42."""
import json
import runpy
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[2]
s = runpy.run_path(str(ROOT/"experiments/EXP-008s/run_exp008s.py"))
OUT = ROOT/"results/EXP-008t"
GRID = [0.,1e-6,3e-6,1e-5,3e-5,1e-4,3e-4,.001,.003,.01,.03,.1,.3,.5,.75,1.]


def events(series):
    loss = [x for x, ok in zip(GRID,series,strict=True) if not ok]
    return dict(first_loss=loss[0] if loss else None,
                returns=[GRID[i] for i in range(1,len(GRID)) if series[i] and not series[i-1]])


def summarize(focal, whole):
    if (focal.shape != (32,2,16) or whole.shape != focal.shape or (whole & ~focal).any()
            or not whole[:,:,0].all()):
        raise ValueError("Invalid paired outcomes")
    selected = focal[:,:,GRID.index(.01)].astype(int)
    diff = selected[:,0]-selected[:,1]
    hits = int(selected[:,1].sum())
    return dict(grid=GRID,lengths=list(s["LENGTHS"]),long_primary=hits,
                H055b_numerical=hits<=8,ci=list(binomtest(hits,32).proportion_ci()),
                difference_mean=float(diff.mean()),difference_sd=float(diff.std(ddof=1)),
                focal=focal.sum(0).tolist(),whole=whole.sum(0).tolist(),
                events=[dict(seed=i,length=length,focal=events(focal[i,j]),whole=events(whole[i,j]))
                        for i in range(32) for j,length in enumerate(s["LENGTHS"])])


def main():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    rows = []
    try:
        with np.load(s["OUT"]/"data.npz") as z:
            p,w,mi,end,expected = [z[key] for key in ("priority","W1","MI","W2","selected")]
        with np.load(ROOT/"results/EXP-008q/graphs.npz") as z:
            masks,k = z["selected"][::-1],z["K"][::-1]
        with np.load(ROOT/"results/EXP-008n/long_4.npz") as z:
            base = z["MI"][8]
        selected = np.empty((32,2,2,16,64,64),bool)
        own = np.empty(selected.shape[:4],bool)
        full = np.empty_like(own)
        for i,a,j,t in np.ndindex(own.shape):
            x = GRID[t]
            info = (1-x)*base+x*mi[i,a,j]
            v = s["m"]["update"](w[a],p,info,k[a])
            b = s["checked"](v,p)
            if x == 0:
                np.testing.assert_array_equal(b,masks[a])
            if x == 1:
                if v.tobytes()!=end[i,a,j].tobytes() or b.tobytes()!=expected[i,a,j].tobytes():
                    raise ValueError("Endpoint mismatch")
            selected[i,a,j,t] = b
            old,new = bool(b[14,47]),bool(b[41,47])
            own[i,a,j,t] = (old,new)==(a==1,a==0)
            changes = int((b ^ masks[a]).sum()//2)
            full[i,a,j,t] = not changes
            ranks = np.sort(np.where(p>0,v,-np.inf),axis=1)
            rows.append(dict(seed=i,arm=s["ARMS"][a],length=s["LENGTHS"][j],fraction=x,
                             old=old,new=new,both=old and new,neither=not(old or new),
                             whole=not changes,difference=changes,gap=(ranks[:,-6]-ranks[:,-7]).min()))
        focal,whole = own.all(1),full.all(1)
        summary = summarize(focal,whole)
        pd.DataFrame(rows).to_csv(OUT/"decisions.csv",index=False)
        np.savez_compressed(OUT/"data.npz",selected=selected,focal=focal,whole=whole,grid=GRID)
        summary.update(provenance=s["m"]["base"]["collect_provenance"](),elapsed_seconds=time.perf_counter()-start)
        if summary["elapsed_seconds"]>180:
            raise TimeoutError("Budget exceeded")
        (OUT/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False))
        print(summary["long_primary"],summary["focal"])
    except Exception:
        pd.DataFrame(rows).to_csv(OUT/"partial.csv",index=False)
        (OUT/"failure.txt").write_text(traceback.format_exc())
        raise


if __name__=="__main__":
    main()
