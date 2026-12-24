"""Independent integer W1, raw-word histories, KL MI and direct ranks."""
import csv
import json
import numpy as np
from scipy.stats import beta
from check_008n import reconstruct, mutual_information, step, by_rank, validate_weights
from check_008q import ROOT, advance, lattice, target, top_set, check, compare

DATA = ROOT / "EXP-008s"


def run():
    with np.load(ROOT/"EXP-008p/4.npz") as f:
        p, w, d = f["priority"], f["W"], f["drive"]
    with np.load(ROOT/"EXP-008q/graphs.npz") as f:
        k, masks = f["K"], f["selected"]
    with np.load(ROOT/"EXP-008n/long_4.npz") as f:
        frozen = f["MI"][8]
    with np.load(DATA/"data.npz") as f:
        first, h, infos, second, selected = [f[s] for s in ("W1","histories","MI","W2","selected")]
        np.testing.assert_array_equal(f["priority"], p)
    check(h.shape==(32,2,3500,64) and first.shape==(2,64,64)
          and infos.shape==second.shape==selected.shape==(32,2,2,64,64),"shape")
    seeds = [int(np.random.SeedSequence([830,4,s]).generate_state(1)[0]) for s in range(32)]
    check(len(set(seeds))==32,"streams")
    ix = np.nonzero(np.triu(p,1))
    ends = list(zip(ix[0].tolist(), ix[1].tolist()))
    initial = [float(x).as_integer_ratio() for x in w[ix]]
    baseline = lattice(d[ix])[0]
    inc = [{e for e,edge in enumerate(ends) if u in edge} for u in range(64)]
    rows = list(csv.DictReader((DATA/"decisions.csv").open()))
    table = {(int(r["seed"]),r["arm"],r["length"]):r for r in rows}
    check(len(table)==len(rows)==128,"coverage")
    summary = json.loads((DATA/"summary.json").read_text())
    own = np.zeros((2,2,32),bool)
    lengths = ["short","long"]
    arms = ["pulse","sham"]
    mi_err = weight_err = 0.
    for a,arm in enumerate(arms):
        g = 1-a
        pulse = [100*x for x in baseline]
        j = ends.index((14,27))
        pulse[j] += g*baseline[j]
        exact = advance(initial,target(pulse,ends))
        top = [top_set(es,exact,p[ix].tolist()) for es in inc]
        np.testing.assert_array_equal([e in top[i] and e in top[j] for e,(i,j) in enumerate(ends)], masks[g][ix])
        w1 = first[a]
        validate_weights(w1,p)
        np.testing.assert_array_equal(w1[ix],[x/y for x,y in exact])
        np.testing.assert_array_equal(by_rank(w1,p),masks[g])
        np.testing.assert_array_equal(by_rank(step(w1,frozen,k[g]),p),masks[g])
        for s,seed in enumerate(seeds):
            np.testing.assert_array_equal(reconstruct(w1,seed),h[s,a])
            for l,length in enumerate(lengths):
                label = s,arm,length
                mi = mutual_information(h[s,a,:(350,3500)[l]])
                w2 = step(w1,mi,k[g])
                idx = s,a,l
                validate_weights(second[idx],p)
                compare(mi,infos[idx],label,1e-10)
                compare(w2,second[idx],label,1e-10)
                mi_err = max(mi_err,abs(mi-infos[idx]).max())
                weight_err = max(weight_err,abs(w2-second[idx]).max())
                mask = by_rank(w2,p)
                np.testing.assert_array_equal(mask,selected[idx])
                old,new = mask[14,47],mask[41,47]
                own[l,a,s] = (old and not new) if a else (new and not old)
                for key,val in dict(old=old,new=new,own=own[l,a,s],whole=np.array_equal(mask,masks[g])).items():
                    check(table[label][key].lower() in (str(int(val)),str(bool(val)).lower()),(label,key))
    joint = own.all(axis=1).astype(int)
    delta = joint[1]-joint[0]
    compare([delta.mean(),delta.std(ddof=1)],[summary["change_mean"],summary["change_sd"]],"paired")
    out = dict(histories=64,updates=128,max_mi_error=mi_err,max_w2_error=weight_err,
               H054a=True,H054b=bool(joint[1].sum()>=24))
    for l,name in enumerate(lengths):
        n = int(joint[l].sum())
        ci = [beta.ppf(.025,n,33-n) if n else 0,beta.ppf(.975,n+1,32-n) if n<32 else 1]
        compare(ci,summary[name]["ci"],name)
        check(n==summary[name]["joint"],name)
        out[name] = dict(joint=n,ci=ci,own=own[l].sum(axis=1).tolist())
    return out


if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
