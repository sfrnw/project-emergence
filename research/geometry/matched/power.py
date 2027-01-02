"""One-sided planning power. Run with the archived tables as the first argument."""
from emergence.compute import full_speed
full_speed()
from collections import defaultdict
import csv
import gzip
from pathlib import Path
import sys
import numpy as np
from scipy.stats import binom

SIZES=(64,100,144)
METHODS=("score","oracle","saved","worst_score","worst_saved")
PANEL={(64,"073","64"),(100,"074","large_short"),(144,"073","144")}
EPS=1e-9
N=np.arange(1,10001)
CRITICAL=binom.isf(.025,N,.5).astype(int)+1


def power(p):
    return float(binom.sf(CRITICAL[23]-1,24,p))


def minimum(p):
    if p<=.5:
        return "none"
    # The tail changes only at discrete sample sizes. Search in growing blocks.
    start=0
    for end in (48,256,1024,10000):
        passed=binom.sf(CRITICAL[start:end]-1,N[start:end],p)>=.8
        if passed.any():
            return int(start+np.argmax(passed)+1)
        start=end
    return ">10000"


def read(base,name):
    f=base/(name+".csv")
    handle=f.open(encoding="utf-8") if f.exists() else gzip.open(str(f)+".gz","rt",encoding="utf-8")
    with handle:
        return list(csv.DictReader(handle))


def write(name,rows):
    with open(name+".csv","x",encoding="utf-8",newline="") as out:
        w=csv.DictWriter(out,fieldnames=rows[0],lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def win(a,b,method):
    # A perfect isomorphism resolves otherwise tied distance distributions.
    left=method.replace("worst_","")
    right="score" if method=="oracle" and not b["oracle"] else left
    if method=="worst_score":
        if not a["exact"]:
            left="low"
        if not b["exact"]:
            right="high"
    return int(float(a[left])>float(b[right])+EPS)


def main(base):
    report=[]
    accuracy=[]
    strata=[]
    detail=[]
    cohorts=defaultdict(list)
    matches=read(base,"matches")
    assert len(matches)==540
    for r in matches:
        cohorts[int(r["n"]),r["study"],r["arm"],r["time"]].append(r)
    for (n,study,arm,time),group in cohorts.items():
        strata.append(dict(n=n,study=study,arm=arm,time=time,count=len(group),
            nominal=sum(r["closed"]=="1" for r in group),
            exact=sum(bool(r["exact"]) for r in group),
            ties=sum("|" in r["ties"] and not r["exact"] for r in group),
            changes=sum(r["all_match"]!=r["match"] for r in group),
            disconnected=sum(float(r["lost"])>0 for r in group),
            mean_score=np.mean([float(r["score"]) for r in group]),
            mean_saved=np.mean([float(r["saved"]) for r in group])))
    write("cohorts",strata)

    for n in SIZES:
        parents=[r["key"] for r in read(base,"catalog") if int(r["n"])==n and int(r["bip"])]
        solid,=[r for r in read(base,"solids") if int(r["n"])==n]
        groups=defaultdict(list)
        for r in read(base,"controls"+str(n)):
            groups[r["parent"],r["kind"],int(r["k"])].append(r)
        assert len(groups)==len(parents)*8 and all(len(g)==24 for g in groups.values())
        for g in groups.values():
            assert [int(r["index"]) for r in g]==list(range(24))

        def record(kind,k,method,comparison,rates,main=False,unit="parent"):
            p=float(np.mean(rates))
            report.append(dict(n=n,kind=kind,k=k,method=method,comparison=comparison,
                               gate=int(main),unit=unit,units=len(rates),p=p,power24=power(p),
                               min_pairs=minimum(p) if main else "",worst=min(rates),
                               worst_power24=power(min(rates))))
        for method in METHODS:
            key="low" if method=="worst_score" else "saved" if "saved" in method else "score"
            record("solid",0,method,"clean",[float(solid[key])>EPS],True,"fixture")
        for kind,nearby in [("free","local2"),("parity","local3")]:
            for k in (1,2):
                for label in (kind,nearby):
                    panel=[r for p in parents for r in groups[p,label,k]]
                    accuracy.append(dict(n=n,kind=label,k=k,count=len(panel),
                        chosen=sum(r["match"]==r["parent"] for r in panel),
                        included=sum(r["parent"] in r["ties"].split("|") for r in panel),
                        tied=sum("|" in r["ties"] for r in panel),
                        changes=sum(r["match"]!=r["all_match"] for r in panel),
                        disconnected=sum(float(r["lost"])>0 for r in panel)))
                for method in METHODS:
                    stats=defaultdict(list)
                    for p in parents:
                        far=groups[p,kind,k]
                        near=groups[p,nearby,k]
                        assert not any(r["exact"] for r in far)
                        key="low" if method=="worst_score" else method.replace("worst_","")
                        stats["clean"].append(np.mean([float(a[key])>EPS for a in far]))
                        stats["local"].append(np.mean([win(a,b,method) for a,b in zip(far,near)]))
                        stats["solid_above_far"].append(np.mean([
                            float(solid["score"])>float(a["oracle"])+EPS if method=="oracle"
                            else win(solid,a,method) for a in far]))
                        detail.append(dict(n=n,kind=kind,k=k,method=method,parent=p,
                                           clean=stats["clean"][-1],local=stats["local"][-1]))
                    for label,rates in stats.items():
                        record(kind,k,method,label,rates,label!="solid_above_far")
                    for (size,study,arm,time),group in cohorts.items():
                        if size!=n:
                            continue
                        rates=[]
                        opened=[]
                        for r in group:
                            options=(r["ties"].split("|") if method.startswith("worst_")
                                     and not r["exact"] else [r["match"]])
                            assert all(p in parents for p in options)
                            value=min(np.mean([win(a,r,method) for a in groups[p,kind,k]]) for p in options)
                            rates.append(value)
                            if not r["exact"]:
                                opened.append(value)
                        label=f"{study}_{arm}_{time}"
                        main_arm=(n,study,arm) in PANEL and time=="A"
                        record(kind,k,method,label,rates,main_arm,"start")
                        if opened:
                            record(kind,k,method,label+"_open",opened,False,"start")
    write("recovery",accuracy)
    write("by_parent",detail)
    write("power",report)
    for m in METHODS:
        for n in SIZES:
            worst=min((r for r in report if r["gate"] and r["method"]==m and r["n"]==n),
                      key=lambda r:r["p"])
            print(m,n,worst["kind"],worst["k"],worst["comparison"],
                  round(worst["p"],5),round(worst["power24"],5),worst["min_pairs"])


if __name__=="__main__":
    main(Path(sys.argv[1]))
