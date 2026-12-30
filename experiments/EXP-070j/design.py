"""Development only. Run at the repository root before looking at outcomes."""
from math import comb
from scipy.stats import binom
import numpy as np
from pathlib import Path
def design(n):
    old={36:[1,.65,.42,.27,.175,.115,.072],48:[1,.70,.48,.33,.22,.148,.098,.066]}[n]
    counts=np.zeros(5)
    for j in range(48,64):
        with np.load(Path("results/EXP-070h")/f"{n}_{j}_FIX.npz") as d:
            counts+=d["swaps"][65:,:5].sum(0)
    # divide the estimated log-acceptance cost evenly over the five links
    cost=-np.log((counts+.5)/161.)
    edges=np.r_[0,np.cumsum(cost)]
    new=np.exp(np.interp(np.linspace(0,edges[-1],6),edges,np.log(old[:6])))
    return counts.tolist(),np.round(new[:5],6).tolist()+old[5:]

def sensitivity(m,d,q):
    # positive direction required at both sizes
    v=np.zeros((m+1,m+1))
    for k in range(m+1):
        a=np.arange(k//2+1,k+1)
        v[k,a]=binom.pmf(k,m,d)*binom.pmf(a,k,q)
    from scipy.signal import convolve
    totals=convolve(v,v)
    k,w=np.indices(totals.shape)
    return float(totals[(w<=k)&(binom.sf(w-1,k,.5)<=.05)].sum())

if __name__ == "__main__":
    for size in (36, 48):
        print(size, design(size))
    for d, q in ((.25,.70), (.20,.75), (.20,.625), (.10,.75), (.20,.50)):
        print(d, q, sensitivity(96, d, q))
