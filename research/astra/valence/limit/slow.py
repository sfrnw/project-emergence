"""Cooling three times slower through the critical range. Added during the review to test the errors at 256 dots.

slow.py size seed     1/T from 1.8 to 2.8 in steps of 0.05, 300,000 steps per dot each, perfect sheets refused, saved after every temperature
slow.py               T* from these runs, tied at 1/T = 1.8 to the mean curve of the registered runs"""
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[3]/"src")]
from branch import SHAPE
from weigh import crossing, step

BETA = 1.8+np.arange(21)*.05


def main(n, seed):
    from emergence.compute import full_speed
    from foam import State, torus
    full_speed()
    (HERE/"slow").mkdir(exist_ok=True)
    net, skip, rows = State(torus(*SHAPE[n])), np.zeros(60*n, np.int64), []
    net.go(1e9, 4000*n, 0., skip, 985_000+10*n+seed)
    for T in (1.5, 1., .8, .7, .6):
        net.go(T, 20_000*n, .1, skip, flawed=True)
    for b in BETA:
        net.go(1/b, 60_000*n, .1, skip, flawed=True)
        row = np.zeros(60*n, np.int64)
        net.go(1/b, 300_000*n, .1, row, flawed=True)
        rows.append(row)
        np.savez_compressed(HERE/"slow"/f"{n}_{seed}.npz", rows=np.array(rows).astype(np.int32), beta=BETA[:len(rows)])


def summary():
    kept, out = json.loads((HERE/"judged.json").read_text(encoding="utf-8")), {}
    for n in (256,):
        old = kept["registered"][str(n)]
        anchor = float(np.interp(1.8, old["beta"], old["ratio"]))
        runs = []
        for p in sorted((HERE/"slow").glob(f"{n}_*.npz")):
            with np.load(p) as z:
                rows, beta = z["rows"].astype(float), z["beta"]
            v = anchor+np.concatenate([[0], np.cumsum([step(rows[k], rows[k+1], beta[k+1]-beta[k]) for k in range(len(rows)-1)])])
            e = (rows*np.arange(rows.shape[1])).sum(1)/rows.sum(1)/8
            runs.append(dict(switch=crossing(beta, v), at_43=float(np.interp(1/.43, beta, v)), energy=np.round(e, 1).tolist()))
        t = [r["switch"] for r in runs if r["switch"]]
        out[n] = dict(runs=runs, switch=float(np.mean(t)), error=float(np.std(t, ddof=1)/len(t)**.5))
        print(n, out[n]["switch"], out[n]["error"], [round(r["switch"], 4) for r in runs if r["switch"]], "ln ratio at .43", [round(r["at_43"], 1) for r in runs])
    (HERE/"slow.json").write_text(json.dumps(out)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 1 else summary()
