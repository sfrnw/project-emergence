"""Block-level estimates with the competing tick recomputed per resample."""
import csv
from collections import Counter

import numpy as np

from archive import HERE, save
from timed import DURATIONS, REPS, T


def contrasts(x):
    # All four branches share the same maps, probe, initial states and times.
    diff = x[...,0,0,:,:]+x[...,1,1,:,:]-x[...,0,1,:,:]-x[...,1,0,:,:]
    return np.stack((diff[...,1]/4, -diff[...,0]/2, diff[...,2]/4), axis=-1)


def bootstrap(x, n):
    rng = np.random.default_rng([105, 2026, n])
    total = np.zeros((2000, *x.shape[2:]))
    for graph in x:
        ids = rng.integers(REPS, size=(2000, REPS))
        bins = np.bincount((ids+REPS*np.arange(2000)[:,None]).ravel(),
                           minlength=2000*REPS).reshape(2000, REPS)
        total += (bins @ graph.reshape(REPS, -1)).reshape(total.shape)
    return total/(REPS*len(x))


def scores(arr, h):
    values = {}
    for j, k in enumerate(("M","G")):
        values[k] = arr[..., h, j]
        rivals = [t for t in range(0, T+1, 2) if t != h]
        values[k+"_margin"] = values[k] - arr[...,rivals,j].max(axis=-1)
    values["protected"] = arr[...,h,2]
    return values


def main():
    with (HERE/"transfer_046.csv").open() as f:
        hits = [r for r in csv.DictReader(f) if r["surface"] == "1" and r["arm"] == "local_zsw_8w_eta20"]
    with (HERE/"blocks.csv").open() as f:
        blocks = list(csv.DictReader(f))
    with np.load(HERE/"curves.npz", allow_pickle=False) as archive:
        curves = archive["curves"].astype(float)
    if curves.shape != (15, REPS, 2, 3, 2, 2, 25, 3):
        raise ValueError("Invalid archive")
    if [(r["n"], r["seed"], int(r["rep"])) for r in blocks] != [
            (r["n"], r["seed"], i) for r in hits for i in range(REPS)]:
        raise ValueError("Block mismatch")
    series, summary = [], []
    for n in (36, 48):
        ix = [i for i, r in enumerate(hits) if int(r["n"]) == n]
        keys = [hits[i]["deck"] for i in ix]
        cnt = Counter(keys)
        weights = np.array([1/(len(cnt)*cnt[key]) for key in keys])
        grid = contrasts(curves[ix])
        point = grid.mean(axis=(0, 1))
        equal = np.tensordot(weights, grid.mean(axis=1), axes=1)
        boot = bootstrap(grid, n)
        means = curves[ix].mean(axis=(0, 1))
        for s, tag in enumerate("DS"):
            for k, h in enumerate(DURATIONS):
                a, b = point[s,k], equal[s,k]
                for t in range(T+1):
                    line = dict(n=n, start=tag, h=h, t=t, M=a[t,0], G=a[t,1], protected=a[t,2],
                                M_class=b[t,0], G_class=b[t,1])
                    for j, name in enumerate(("II","IR","RI","RR")):
                        d, o, comp = means[s,k,j//2,j%2,t]
                        line[name+"_d"], line[name+"_O"], line[name+"_other"] = d, o/2, comp/2
                    series.append(line)
                values = scores(a, h)
                alt = scores(b, h)
                samples = scores(boot[:,s,k], h)
                row = dict(n=n, start=tag, h=h, hits=len(ix), classes=len(cnt))
                prefix = tag+str(h)
                subset = [r for r in blocks if int(r["n"]) == n]
                row["unedited"] = np.mean([int(r[prefix+arm]) for r in subset for arm in "IR"])
                row["exposed"] = np.mean([int(r[prefix+"_exposed"]) for r in subset])
                for name, val in values.items():
                    row[name] = val
                    row[name+"_class"] = alt[name]
                    row[name+"_lo"], row[name+"_hi"] = np.percentile(samples[name], [2.5, 97.5])
                for j, name in enumerate("MG"):
                    row[name+"_peak"] = " ".join(str(2*t) for t, val in enumerate(a[::2,j])
                                                 if val == a[::2,j].max())
                row["memory"] = values["M"] >= 1 and values["M_margin"] > 0
                row["protection"] = values["G"] > 0 if tag == "D" else "outside"
                row["timing"] = values["G_margin"] > 0 if tag == "D" else "outside"
                gates = {"M":1, "M_margin":0}
                if tag == "D":
                    gates.update(G=0, G_margin=0)
                row["crossings"] = " ".join(name for name, cut in gates.items()
                                            if row[name+"_lo"] <= cut <= row[name+"_hi"])
                summary.append(row)
    save("series.csv", series)
    save("summary.csv", summary)


if __name__ == "__main__":
    main()
