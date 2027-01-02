"""Build the EXP-084 development panel in an empty scratch directory."""
from emergence.compute import full_speed
full_speed()

import csv
from itertools import product
import json
from pathlib import Path
import sys
import networkx as nx
import numpy as np
from scipy.linalg import eigvalsh
from scipy.sparse.csgraph import shortest_path
from emergence.provenance import collect_provenance, save_json

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"research/astra/A01"))
import census
from surface import classify

SIZES = (64,100,144)


def distance(a):
    return shortest_path(a,method="D",unweighted=True)


def signature(a, d):
    assert np.isfinite(d).all() and np.array_equal(a,a.T)
    assert not np.trace(a) and np.isin(a,[0,1]).all()
    levels = eigvalsh(np.diag(a.sum(axis=1))-a,subset_by_index=[1,8])
    assert min(levels)>1e-10
    return np.bincount(d.astype(int).ravel(),minlength=len(a)).cumsum(),levels


def saving(a, d):
    # Three-edge walks other than immediate reversals close simple squares.
    deg = a.sum(1)
    core = a*((a@a@a-deg[:,None]-deg[None,:]+1)>0)
    n = len(a)
    cut = distance(core)
    i,j = np.triu_indices(n,1)
    return float((1-d[i,j]/cut[i,j]).mean()),float(np.isinf(cut[i,j]).mean()),int((a-core).sum()/2)


def diamond(n):
    # Two equal sublattices, the second offset by (1/2,1/2,1/2).
    box = {64:np.diag([4,4,4]),100:np.array([[4,-2,1],[2,4,0],[0,0,5]]),
           144:np.diag([4,6,6])}[n]
    assert round(np.linalg.det(box))==n and not np.any(box.sum(0)%2)
    adj=np.rint(n*np.linalg.inv(box)).astype(int)
    key=lambda p:tuple((adj@p)%n)
    points={}
    for p in product(range(10),repeat=3):
        if sum(p)%2==0:
            points.setdefault(key(p),np.array(p))
    assert len(points)==n//2
    indices={k:j+n//2 for j,k in enumerate(points)}
    a=np.zeros((n,n))
    for i,p in enumerate(points.values()):
        for delta in [(0,0,0),(-1,-1,0),(-1,0,-1),(0,-1,-1)]:
            j=indices[key(p+delta)]
            a[i,j]=a[j,i]=1
    assert np.all(a.sum(1)==4)
    return a


def archive():
    for exp in ("073","074","075","079"):
        path=ROOT/"results"/("EXP-"+exp)
        info=json.loads((path/"summary.json").read_bytes())
        if exp=="073":
            flags={(str(r["n"]),r["seed"]):r["closed_flat"] for r in info["networks"]}
        else:
            flags={(arm,i):bool(r["closed"]) for arm,rows in info["runs"].items()
                   for i,r in enumerate(rows)}
        with np.load(path/("runs.npz" if exp=="075" else "graphs.npz")) as z:
            for k in z.files:
                if not k.startswith(("A_","last_")):
                    continue
                tag,rest=k.split("_",1)
                arm,i=rest.rsplit("_",1)
                yield dict(study=exp,arm=arm,index=int(i),time=tag,
                           closed=int(flags[arm,int(i)]) if tag=="A" else ""),z[k].astype(float)


def code(a):
    return census.bliss(nx.from_numpy_array(a))[0]


class Bank:
    def __init__(self,n):
        self.n=n
        self.decks=sorted([d for d in census.candidates(n) if d.admissible],key=lambda d:d.key)
        self.names=np.array([d.key for d in self.decks])
        self.bip=np.array([d.bipartite for d in self.decks],bool)
        self.samples=[]
        self.table={}
        spectra=[]
        cdfs=[]
        for i,deck in enumerate(self.decks):
            g=census.quotient(deck)
            assert classify(g).key==deck.key and len(g)==n
            a=nx.to_numpy_array(g,nodelist=list(range(n)))
            d=distance(a)
            cdf,levels=signature(a,d)
            cdfs.append(cdf)
            spectra.append(levels)
            key=code(a)
            assert key not in self.table
            self.table[key]=i
            self.samples.append((a,d))
            assert saving(a,d)==(0.,0.,0)
        self.cdfs=np.array(cdfs)
        self.modes=np.array(spectra)
        assert self.bip.sum()=={64:17,100:25,144:65}[n]

    def compare(self,a,parent=None):
        d=distance(a)
        cdf,modes=signature(a,d)
        mismatch=np.abs(self.cdfs-cdf).sum(1)
        error=np.abs(np.log(modes/self.modes)).mean(1)
        benefit,lost,removed=saving(a,d)
        exact=self.table.get(code(a)) if mismatch.min()==0 else None
        row=dict(n=self.n,exact="" if exact is None else self.names[exact],
                 saved=benefit,lost=lost,removed=removed,
                 distance=d.sum()/(self.n*(self.n-1)),low8=modes.mean(),
                 oracle="" if parent is None else error[parent])
        for prefix,mask in [("",self.bip),("all_",np.ones_like(self.bip))]:
            if exact is not None:
                mask=mask.copy()
                mask[exact]=True
            scores=mismatch[mask]
            best=scores.min()
            idx=np.where(mask & (mismatch==best))[0]
            larger=scores[scores>best]
            choice=idx[0] if exact is None else exact
            denom=self.n*(self.n-1)
            row.update({prefix+k:v for k,v in dict(
                match=self.names[choice], ties="|".join(self.names[idx]),cost=best/denom,
                margin=(larger.min()-best)/denom if len(larger) else "",
                score=error[choice],low=error[idx].min(),high=error[idx].max()).items()})
        return row


def pools(a,d):
    # A directed pair (u,v),(x,y) is exchanged for (u,y),(x,v).
    edges=np.argwhere(np.triu(a))
    nbr=[set(np.where(row)[0]) for row in a]
    local=[set(),set()]
    def parallel(u,v):
        for x in nbr[u]-{v}:
            for y in (nbr[x]&nbr[v])-{u}:
                yield x,y
    for u,v in edges:
        for x,y in parallel(u,v):
            if d[u,y]==d[x,v]==2:
                local[0].add((u,v,x,y))
            for z,w in parallel(x,y):
                if z!=u and w!=v and d[u,w]==d[z,v]==3:
                    local[1].add((u,v,z,w))
    i,j=np.triu_indices(len(edges),1)
    u,v=edges[i].T
    x,y=edges[j].T
    pairs=np.vstack([np.column_stack([u,v,x,y]),np.column_stack([u,v,y,x])])
    u,v,x,y=pairs.T
    valid=(d[u,y]>3)&(d[x,v]>3)&(u!=x)&(v!=y)
    far=pairs[valid]
    parity=far[d[far[:,0],far[:,3]]%2==1]
    return {"free":far,"parity":parity,"local2":np.array(sorted(local[0])),
            "local3":np.array(sorted(local[1]))}


def change(a,pool,count,rng):
    for _ in range(1000):
        moves=pool[rng.integers(len(pool),size=count)]
        if len(set(moves.ravel()))<4*count:
            continue
        b=a.copy()
        for u,v,x,y in moves:
            assert b[u,v]==b[x,y]==1 and b[u,y]==b[x,v]==0
            b[u,v]=b[v,u]=b[x,y]=b[y,x]=0
            b[u,y]=b[y,u]=b[x,v]=b[v,x]=1
        if np.all(b.sum(1)==4) and np.isfinite(distance(b)[0]).all():
            return b,json.dumps(moves.tolist(),separators=(",",":"))
    raise ValueError("No legal control")


def write(path,rows):
    with open(path,"x",encoding="utf-8",newline="") as out:
        for i,r in enumerate(rows):
            if i==0:
                w=csv.DictWriter(out,fieldnames=r,lineterminator="\n")
                w.writeheader()
            w.writerow(r)
            if i%48==0:
                out.flush()
    print(path,i+1,flush=True)


def controls(bank):
    for p in np.where(bank.bip)[0]:
        a,d=bank.samples[p]
        for kind,pool in pools(a,d).items():
            for k in (1,2):
                rng=np.random.default_rng([840101,bank.n,int(p),
                    ("free","parity","local2","local3").index(kind),k])
                for i in range(24):
                    b,moves=change(a,pool,k,rng)
                    yield dict(parent=bank.names[p],kind=kind,k=k,index=i,moves=moves,
                               **bank.compare(b,p))


if __name__=="__main__":
    banks={n:Bank(n) for n in SIZES}
    write("catalog.csv",(dict(n=n,key=d.key,bip=int(d.bipartite),systole=d.systole,
          shape=census.shape(n,d.systole),**{f"mode{k+1}":v for k,v in enumerate(b.modes[j])})
          for n,b in banks.items() for j,d in enumerate(b.decks)))
    write("matches.csv",(dict(**meta,**banks[len(a)].compare(a)) for meta,a in archive()))
    write("solids.csv",(b.compare(diamond(n)) for n,b in banks.items()))
    for n,b in banks.items():
        write(f"controls{n}.csv",controls(b))
    save_json(Path("environment.json"),collect_provenance(dict(seed=840101,plan="dfc7df3")))
