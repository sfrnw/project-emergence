"""Post hoc short-schedule stress only. Run in an empty scratch directory."""
from emergence.compute import full_speed
full_speed()
from pathlib import Path
import json
import sys
import numpy as np
from scipy.linalg import eigh

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"research/geometry/spectrum"))
from measure import measure


def verify(a):
    i,j = np.where(np.triu(a,1))
    incidence = np.zeros((len(a),len(i)))
    incidence[i,np.arange(len(i))] = 1
    incidence[j,np.arange(len(i))] = -1
    return eigh(incidence @ incidence.T,eigvals_only=True,subset_by_index=(1,8)).mean()


def main():
    sizes=(64,144,256)
    rng=np.random.default_rng(790734)
    inputs={}
    with np.load(ROOT/"reports/verification/networks_073.npz") as archive:
        for n in sizes:
            group={}
            for key in sorted(archive.files):
                if not key.startswith(f"A_{n}_0.25_"):
                    continue
                a=archive[key]
                r=measure(a)
                r["error"]=float(abs(verify(a)-r["low8"]))
                assert r["error"]<1e-12
                group[key]=r
            if not group:
                raise ValueError(f"No inputs at {n}")
            inputs[n]=group
    groups=[list(v.values()) for v in inputs.values()]
    samples=[rng.integers(len(v),size=(10000,len(v))) for v in groups]
    result={"counts":list(map(len,groups)),
            "squares":[np.mean([r["squares"] for r in v]) for v in groups]}
    for field,sign in [("low8",-1),("distance",1)]:
        def changes(x):
            slopes = sign*np.diff(np.log(x),axis=0)/np.diff(np.log(sizes))[:,None]
            return np.vstack((slopes,slopes[0]-slopes[1]))
        levels=[np.array([r[field] for r in v]) for v in groups]
        means=np.array([v.mean() for v in levels])
        draws=np.array([v[ix].mean(1) for v,ix in zip(levels,samples)])
        result[field]={"means":means.tolist(),"slopes_and_drop":changes(means[:,None])[:,0].tolist(),
                       "intervals":np.quantile(changes(draws),[.025,.975],axis=1).T.tolist()}
    print(result)
    with Path("quarter.json").open("x",encoding="utf-8") as f:
        json.dump({"descriptive":result,"inputs":inputs},f,indent=2,allow_nan=False)
        f.write("\n")


if __name__=="__main__":
    main()
