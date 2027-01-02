"""Development comparisons only. Read CSV files in the current scratch directory."""
from emergence.compute import full_speed
full_speed()
from emergence.provenance import collect_provenance, save_json
import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import numpy as np

M = 36
B = 10000
SWAPS = ["swap2","parity2","swap4","parity4"]
PRIMARY = ["grown","twin","tube","aspect","solid","square",*SWAPS]
EXTRA = ["widen","narrow",*[f"local{h}_{r}" for h in (2,3) for r in (2,4)]]
FIELDS = ["low8","distance","ties","ratio","distinct","squares"]


def load():
    groups = defaultdict(list)
    for name in ("features","local"):
        with open(name+".csv",encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
            # 384 archived, 11 fixed fixtures and 16 panels of 96 switched grids.
            assert len(rows)=={"features":1931,"local":1159}[name],len(rows)
            for r in rows:
                g,n = r["group"],int(r["n"])
                groups[g,n].append(r)
                if r["regular"]=="1" and g in ("grown","twin"):
                    groups[g+"_regular",n].append(r)
                if r["closed"]:
                    groups[g+("_closed" if r["closed"]=="True" else "_open"),n].append(r)
    for rows in groups.values():
        assert len({r["i"] for r in rows})==len(rows)
    for n in (64,144):
        for suffix in ["","_regular"]:
            ids = lambda g: [r["i"] for r in groups[g+suffix,n]]
            assert ids("grown")==ids("twin")
        assert len(ids("grown")) in (20,32)
    return {key: {k:np.array([float(r[k]) for r in rows if r[k]!=""])
                  for k in FIELDS} for key,rows in groups.items()}


def auc(x,y):
    if not len(x) or not len(y):
        return None
    diff = x[:,None]-y
    return float(np.mean((diff>1e-9)+.5*(abs(diff)<=1e-9)))


def contrast(arrays, coeff, rng, paired=False, decline=False):
    """Plug-in planning power. Arrays by size contain one or two groups."""
    effect = variance = 0.
    simulations = np.zeros(B)
    for groups,c in zip(arrays,coeff,strict=True):
        influence = 0.
        for j,x in enumerate(groups):
            sign = 1 if j==0 else -1
            if j==0 or not paired:
                draw = rng.integers(len(x),size=(B,M))
            simulations += c*sign*np.log(x[draw].mean(axis=1))
            effect += c*sign*np.log(x.mean())
            v = c*sign*(x/x.mean()-1)
            if paired:
                influence += v
            else:
                variance += v.var()/M
        if paired:
            variance += influence.var()/M
    se = float(np.sqrt(variance))
    success = simulations>1.6448536269514722*se if decline else abs(simulations)>1.959963984540054*se
    return dict(effect=float(effect),se=se,rejections=int(success.sum()) if se>1e-14 else None)


def decline_coeff(sizes):
    a,b = 1/np.diff(np.log(sizes))
    return (a,-a-b,b)


def write(name,rows):
    with open(name+".csv","x",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    data = load()
    rng = np.random.default_rng(790732)
    stats=[]
    for (g,n),fields in sorted(data.items()):
        row=dict(group=g,n=n,count=len(fields["low8"]))
        for k,x in fields.items():
            row[k]=float(x.mean()) if len(x) else None
            if k in ["ratio","distinct"]:
                row[k+"_defined"]=len(x)
        stats.append(row)
    write("means",stats)

    ranks=[]
    for g,h in combinations(PRIMARY,2):
        for n in (64,144):
            row=dict(first=g,second=h,n=n)
            for k in FIELDS:
                row[k]=auc(data[g,n][k],data[h,n][k])
            ranks.append(row)
    write("auc",ranks)

    slopes=[]
    power=[]
    for k in ("low8","distance"):
        for g in PRIMARY+EXTRA+["grown_regular","twin_regular"]:
            for a,b in [(64,144),(64,100),(100,144),(144,256)]:
                if (g,a) not in data or (g,b) not in data:
                    continue
                x,y = data[g,a][k],data[g,b][k]
                c=(1 if k=="low8" else -1)/np.log(b/a)
                sd=abs(c)*np.sqrt(sum(v.var()/len(v)/v.mean()**2 for v in (x,y)))
                slopes.append(dict(metric=k,group=g,start=a,end=b,
                                   slope=c*np.log(x.mean()/y.mean()),se=sd))
            if g!="grown":
                base="grown_regular" if g.endswith("_regular") else "grown"
                c=(1 if k=="low8" else -1)/np.log(144/64)
                result=contrast([(data[base,n][k],data[g,n][k]) for n in (64,144)],
                                (c,-c),rng,paired=g.startswith("twin"))
                power.append(dict(metric=k,first=base,second=g,**result))
    write("slopes",slopes)
    write("power",power)
    trends=[]
    for sizes in [(64,144,256),(64,100,144)]:
        for g in ["square","tube",*SWAPS,*EXTRA]:
            if all((g,n) in data for n in sizes):
                result=contrast([(data[g,n]["low8"],) for n in sizes],
                                decline_coeff(sizes),rng,decline=True)
                trends.append(dict(group=g,middle=sizes[1],**result))
    write("trends",trends)
    save_json(Path("provenance.json"),collect_provenance(
        dict(primary="ddccbeb",additional="96e6230",seeds=[790731,790732,790733],
             repeats=B,draws=M,scope="Analysis environment and development controls")))


if __name__=="__main__":
    main()
