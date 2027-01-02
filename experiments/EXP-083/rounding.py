"""Post hoc switch rounding sensitivity. Use a fresh scratch directory."""
from emergence.compute import full_speed
full_speed()
import csv
from pathlib import Path
import sys
import json
import numpy as np
from analyze import contrast, decline_coeff

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"research/geometry/spectrum"))
from measure import switched, torus, measure


def main():
    rng = np.random.default_rng(790735)
    resample = np.random.default_rng(790736)
    with (ROOT/"results/EXP-083/features.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out = {}
    sizes = [64,144,256]
    for g in ["swap2","parity2"]:
        levels = [np.array([float(r["low8"]) for r in rows if r["group"]==g and int(r["n"])==n])
                  for n in sizes]
        assert all(len(x)==96 for x in levels)
        base = torus(12,12)
        five = [float(measure(switched(base,5,g=="parity2",rng))["low8"]) for _ in range(96)]
        levels[1] = np.r_[levels[1],five]
        means = [x.mean() for x in levels]
        slopes = -np.diff(np.log(means))/np.diff(np.log(sizes))
        result = contrast([(x,) for x in levels],decline_coeff(sizes),resample,decline=True)
        print(g,means,slopes,result)
        out[g] = dict(five=five,means=means,slopes=slopes.tolist(),**result)
    with open("rounding.json","x",encoding="utf-8") as f:
        json.dump(out,f,indent=2,allow_nan=False)
        f.write("\n")


if __name__=="__main__":
    main()
