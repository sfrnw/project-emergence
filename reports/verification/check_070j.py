"""Audit all boundaries with the independent EXP-070h checker. No runner imports."""
from collections import Counter
import json
from math import fsum
from pathlib import Path
import numpy as np
from scipy.stats import binom

if __package__:
    from . import check_070h as audit
else:
    import check_070h as audit

DATA = Path(__file__).resolve().parents[2]/"results/EXP-070j"
# The comparator uses thousandths for temperature and coupling values.
RESIZED = {36: (1000,723.628,480.498,286.755,184.915,115,72),
           48: (1000,709.726,512.608,328.835,222.689,148,98,66)}
check = audit.check


def power(d, q):
    # Independent conditional calculation via hypergeometric splitting of pooled discordances.
    from scipy.stats import hypergeom
    gates = []
    for k in range(193):
        w = int(binom.isf(.05, k, .5))+1
        if w > k:
            continue
        def term(a):
            b = k-a
            # P(wa > a/2, wb > b/2, wa+wb >= w) for independent stratum counts.
            possible = np.arange(a//2+1, a+1)
            need = np.maximum(b//2+1, w-possible)
            return float(binom.pmf(possible, a, q) @ binom.sf(need-1, b, q))
        valid = np.arange(max(0,k-96), min(96,k)+1)
        splits = hypergeom.pmf(valid, 192, k, 96)
        gates.append(binom.pmf(k,192,d)*float(splits @ [term(int(i)) for i in valid]))
    return fsum(gates)


def main():
    report = json.loads((DATA/"summary.json").read_text())
    rows = {(r["n"], r["seed"], r["arm"]):r for r in report["runs"]}
    check(len(rows) == len(report["runs"]) == len(list(DATA.glob("*.npz"))) == 384, "archive size")
    values, totals = {}, Counter()
    for n in RESIZED:
        entries = []
        for j in range(1000,1096):
            starts, visits = {}, {}
            for arm in ("OLD", "NEW"):
                with np.load(DATA/f"{n}_{j}_{arm}.npz") as f:
                    data = dict(f)
                for key in ("A0","S0","seeds","uniforms"):
                    check(audit.same(starts.setdefault(key, data[key]), data[key]), n,j,arm,key)
                for key in ("graphs", "spins", "M", "W", "F", "accepted", "proposals"):
                    fixed = data[key][:66, [0, *range(5, len(RESIZED[n]))]]
                    check(audit.same(starts.setdefault(key, fixed), fixed), "untouched slots", n,j,key)
                original = audit.base.LADDERS[n]
                try:
                    if arm == "NEW":
                        audit.base.LADDERS[n] = RESIZED[n]
                    result, counts = audit.audit(data,n,j,"FIX")
                finally:
                    audit.base.LADDERS[n] = original
                result.update(arm=arm, links=[int(sum(data["swaps"][65:,i])) for i in range(5)])
                check(result == rows[n,j,arm], "path", n,j,arm)
                totals.update(counts)
                visits[arm] = result
            entries.append(visits)
        values[str(n)] = entries
    values["pooled"] = values["36"] + values["48"]
    passes = True
    for size, entries in values.items():
        stats = audit.stats([(r["NEW"]["visited"],r["OLD"]["visited"]) for r in entries])
        row = report["sizes"][size]
        for key in ("wins","losses","ties","win_ci","p"):
            check(np.allclose(stats[key], row[key], rtol=0, atol=1e-12), size,key)
        check(row["pairs"] == len(entries), size)
        for arm in ("OLD","NEW"):
            check(row[arm]["visits"] == sum(r[arm]["visited"] for r in entries), size,arm)
            check(row[arm]["quality"] == sum(sum(r[arm]["post"]) for r in entries), size,arm)
            check(row[arm]["links"] == [sum(v) for v in zip(*(r[arm]["links"] for r in entries))], size,arm)
        passes &= stats["p"] <= .05 if size == "pooled" else stats["wins"] > stats["losses"]
    check(report["H110j"] == passes, "gate")
    print(dict(totals), "H110j", passes)


if __name__ == "__main__":
    main()
    for d, q, target in ((.25,.70,.840759),(.20,.75,.912982),(.20,.625,.393670),(.10,.75,.638909),(.20,.50,.034902)):
        p = power(d,q)
        check(abs(p-target) < 5e-7, "power",p,target)
        print(d,q,p)
