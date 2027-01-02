"""Additional tests of geometry, training sample uncertainty and budget discreteness."""
from emergence.compute import full_speed
full_speed()
from collections import defaultdict
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binom
from panel import SIZES, Bank, change, distance, saving
from power import read, write, PANEL, N, CRITICAL, EPS


def nearby():
    rows=[]
    for n in SIZES:
        bank=Bank(n)
        for p in np.where(bank.bip)[0]:
            a,d=bank.samples[p]
            edges=np.argwhere(np.triu(a))
            i,j=np.triu_indices(len(edges),1)
            u,v=edges[i].T
            x,y=edges[j].T
            choices=np.vstack([np.column_stack([u,v,x,y]),np.column_stack([u,v,y,x])])
            u,v,x,y=choices.T
            lengths=d[u,y],d[x,v]
            valid=(u!=x)&(v!=y)&(lengths[0]>1)&(lengths[1]>1)
            for tag in [0,1,2,3]:
                ok=valid.copy()
                if tag==1:
                    ok &= (lengths[0]%2==1)
                if tag>=2:
                    ok &= (lengths[0]==tag)&(lengths[1]==tag)
                rng=np.random.default_rng([840102,n,int(p),tag])
                pool=choices[ok]
                for rep in range(24):
                    b,moves=change(a,pool,1,rng)
                    (u1,v1,x1,y1),=json.loads(moves)
                    score,lost,removed=saving(b,distance(b))
                    rows.append(dict(n=n,parent=bank.names[p],kind=("any","odd","two","three")[tag],
                                     rep=rep,moves=moves,d1=int(d[u1,y1]),d2=int(d[x1,v1]),
                                     saved=score,lost=lost,removed=removed))
        print(n,len(rows),flush=True)
    write("stress",rows)


def uncertainty(base):
    rng=np.random.default_rng(840103)
    items=read(base,"matches")
    summary=[]
    groups=defaultdict(list)
    for r in read(base,"stress"):
        groups[int(r["n"]),r["parent"],r["kind"]].append(float(r["saved"]))
    for n,study,arm in sorted(PANEL):
        selected=[r for r in items if r["study"]==study and r["arm"]==arm and r["time"]=="A"]
        for kind,other,ordinary in [("free","two","any"),("parity","three","odd")]:
            for k in (1,2):
                inputs=defaultdict(list)
                for r in read(base,f"controls{n}"):
                    if r["kind"]==kind and int(r["k"])==k:
                        inputs[r["parent"]].append(float(r["saved"]))
                m=len(selected)
                agree=np.empty((5000,m))
                for key in sorted({r["match"] for r in selected}):
                    draws=np.array(inputs[key])[rng.integers(24,size=(5000,24))]
                    for i,r in enumerate(selected):
                        if r["match"]==key:
                            agree[:,i]=(draws>float(r["saved"])+EPS).mean(1)
                draws=np.take_along_axis(agree,rng.integers(m,size=agree.shape),axis=1).mean(1)
                lo,hi=np.quantile(draws,[.025,.975])
                added={}
                if k==1:
                    far=np.array([v for key,v in inputs.items()])
                    near=np.array([groups[n,key,other] for key in inputs])
                    random=np.array([groups[n,key,ordinary] for key in inputs])
                    added=dict(count=near.size,local_positive=int((near>EPS).sum()),
                               beats_near=int((far>near+EPS).sum()),ordinary_positive=int((random>EPS).sum()))
                summary.append(dict(n=n,kind=kind,k=k,lower=lo,upper=hi,**added))
    write("uncertainty",summary)
    for metric in ("score","saved","worst_saved"):
        p=min(float(r["p"]) for r in read(base,"power") if r["method"]==metric and r["gate"]=="1")
        powers=binom.sf(CRITICAL-1,N,p)
        print(metric,p,"first common budgets",N[powers>=.8][:8])


if __name__=="__main__":
    if sys.argv[1]=="generate":
        nearby()
    else:
        uncertainty(Path(sys.argv[1]))
