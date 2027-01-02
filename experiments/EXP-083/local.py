"""Additional controls fixed at 96e6230. Run in the project environment."""
from emergence.compute import full_speed
full_speed()
import csv
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"research/geometry/spectrum"))
from measure import torus, measure


def turn(w, h, count, rng):
    """Turn parallel edges in disjoint rectangles, using both orientations."""
    a = torus(w,w)
    used = set()
    for _ in range(count):
        for _attempt in range(10000):
            r,c,t = rng.integers([w,w,2])
            def vertex(y, x):
                i,j = (r+y)%w, (c+x)%w
                return i*w+j if t else j*w+i
            u,v,x,y = vertex(0,0),vertex(0,1),vertex(h,0),vertex(h,1)
            sites = {vertex(k,j) for k in range(h+1) for j in (0,1)}
            if sites & used:
                continue
            assert a[u,v] and a[x,y] and not a[u,y] and not a[x,v]
            a[u,v] = a[v,u] = a[x,y] = a[y,x] = 0
            a[u,y] = a[y,u] = a[x,v] = a[v,x] = 1
            used.update(sites)
            break
        else:
            raise RuntimeError("could not place rectangles")
    return a


def controls():
    yield "tube",0,torus(4,64)
    for w in (8,12,16):
        for name,h in (("widen",w//2 if w<16 else w),("narrow",w if w<16 else 8)):
            yield name,0,torus(h,w*w//h)
    rng = np.random.default_rng(790733)
    for w in (8,12,16):
        for h in (1,2):
            for rate in (2,4):
                for i in range(96):
                    yield f"local{h+1}_{rate}",i,turn(w,h,round(rate*w*w/64),rng)


if __name__=="__main__":
    with Path("local.csv").open("x", encoding="utf-8",newline="") as out:
        for j,(group,i,a) in enumerate(controls()):
            row = dict(group=group,n=len(a),i=i,closed="",**measure(a))
            if not j:
                writer = csv.DictWriter(out,fieldnames=row,lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
            if j%32==0:
                out.flush()
        print(j+1,"controls")
