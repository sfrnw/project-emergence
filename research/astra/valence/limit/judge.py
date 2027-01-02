"""Criteria L1 to L3 from the archived histograms and replica exchanges, and the numbers for the figures."""
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from weigh import crossing, curve, load

WORK = .43


def size(n, folder):
    """Switch temperature, ln of the weight ratio at T = 0.43 and the curves of all runs of one size."""
    switch, at, curves, energy = [], [], [], []
    for _, rows, beta in load(n, folder):
        v = curve(rows, beta, n)
        switch.append(crossing(beta, v))
        at.append(float(np.interp(1/WORK, beta, v)) if beta[-1] >= 1/WORK else None)
        curves.append(v)
        energy.append((rows*np.arange(rows.shape[1])).sum(1)/rows.sum(1)/8/n)
    full = None not in switch
    k = min(map(len, curves))
    return dict(runs=switch, switch=float(np.mean(switch)) if full else None, error=float(np.std(switch, ddof=1)/2) if full else None, ln_ratio=at,
                beta=beta[:k].tolist(), ratio=np.mean([v[:k] for v in curves], 0).tolist(), energy=np.mean([e[:k] for e in energy], 0).tolist())


def half(hot):
    with np.load(HERE/f"exchange_{hot}.npz") as z:
        T, share = z["T"], z["hist"][1, :, 0]/z["hist"][1].sum(1)
    k = int(np.flatnonzero((share[:-1] >= .5) & (share[1:] < .5))[0])
    return float(T[k]+(T[k+1]-T[k])*(share[k]-.5)/(share[k]-share[k+1])), T.tolist(), share.tolist()


if __name__ == "__main__":
    out = dict(registered={n: size(n, "histograms") for n in (64, 100, 144, 256)}, repaired={n: size(n, "flawed") for n in (64, 100, 144)})
    a, b = out["registered"], out["repaired"]
    used = {64: b[64], 100: b[100], 144: a[144], 256: a[256]}
    out["switch"] = {n: [q["switch"], q["error"]] for n, q in used.items()}
    gap = abs(a[144]["switch"]-b[144]["switch"])/np.hypot(a[144]["error"], b[144]["error"])
    cold, hot = half(0), half(1)
    steps = [(used[m]["switch"]-used[n]["switch"])/np.hypot(used[m]["error"], used[n]["error"]) for m, n in ((64, 100), (100, 144), (144, 256))]
    out["exchange"] = dict(from_sheets=cold[0], from_random=hot[0], T=cold[1], share_sheets=cold[2], share_random=hot[2])
    out["same_at_144"] = float(gap)
    out["steps"] = steps
    far = size(400, "histograms")
    out["forecast"] = dict(size=400, runs=far["runs"], switch=far["switch"], error=float(np.std(far["runs"], ddof=1)/3**.5), inside_band=bool(.344 <= far["switch"] <= .354), equilibrated=False)
    out["coefficient"] = {n: 1/t/np.log(n) for n, t in [*((n, q["switch"]) for n, q in used.items()), (400, far["switch"])]}
    out["L1"] = bool(abs(cold[0]-hot[0]) <= .02 and abs((cold[0]+hot[0])/2-used[64]["switch"]) <= .015)
    out["L2"] = bool(min(steps) > 3)
    out["L3"] = bool(np.mean(b[100]["ln_ratio"]) < 0 < np.mean(a[256]["ln_ratio"]))
    (HERE/"judged.json").write_text(json.dumps(out, separators=(",", ":"))+"\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("switch", "same_at_144", "steps", "L1", "L2", "L3", "forecast", "coefficient")}), "\nln ratio at .43", {n: np.round(q["ln_ratio"], 2).tolist() for n, q in used.items()},
          "\nhalf time", cold[0], hot[0])
