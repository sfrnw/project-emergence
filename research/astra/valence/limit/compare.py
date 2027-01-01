"""Does the sampler agree with the project's own law at low temperature? Mean energy of flawed networks of 100 dots at T = 0.50.

compare.py own j      growth law from a hot start, 500 million steps, one value per 100,000 steps, never a perfect sheet by choice of looks
compare.py near j     sampler with nearby swaps only
compare.py far j      sampler with a tenth of far swaps, as in the study
compare.py            summary. The first tenth of every run is dropped, and looks at a sheet or its small ripples (E at most 5) are left out everywhere."""
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE), str(ROOT/"experiments/EXP-075"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]
LOOKS, STEP, T = 5000, 100_000, .5


def own(j):
    from emergence import fast_growth
    import run_exp075 as study
    first, later = np.random.SeedSequence([98004, j]).spawn(2)
    net = study.Growth(100, first, later, True)
    for _ in range(LOOKS):
        net.k2, net.c, _, _, net.rng = fast_growth.run(net.S, net.A, net.A2, net.adj, net.deg, net.k, net.k2, net.c, -3., 10., 7.5, 2., T, STEP, .005, .96, np.uint64(net.rng))
        yield 10*net.k2+2*net.c if (net.deg == 4).all() else np.nan


def sampled(j, far):
    from foam import State, torus
    net, skip = State(torus(10, 10)), np.zeros(6000, np.int64)
    net.go(1e9, 400_000, 0., skip, 98_100+j+int(100*far))
    for t in (1., .7, .6):
        net.go(t, 400_000, far, skip)
    for _ in range(LOOKS):
        net.go(T, STEP, far, skip)
        yield net.e/40


if __name__ == "__main__":
    if len(sys.argv) > 1:
        from emergence.compute import full_speed
        full_speed()
        kind, j = sys.argv[1], int(sys.argv[2])
        rows = []
        for i, e in enumerate(own(j) if kind == "own" else sampled(j, .1 if kind == "far" else 0.), 1):
            rows.append(e)
            if i % 500 == 0:
                (HERE/"compare").mkdir(exist_ok=True)
                np.save(HERE/"compare"/f"{kind}_{j}.npy", np.array(rows, np.float32))
    else:
        out = {}
        for kind in ("own", "near", "far"):
            means, odd = [], 0
            for p in sorted((HERE/"compare").glob(f"{kind}_*.npy")):
                e = np.load(p)
                e = e[len(e)//10:]
                odd += int(np.isnan(e).sum())
                means.append(float(e[e > 5.01].mean()))
            out[kind] = dict(runs=[round(m, 2) for m in means], mean=float(np.mean(means)), error=float(np.std(means, ddof=1)/len(means)**.5), other_degrees=odd)
        print(json.dumps(out, indent=1))
        (HERE/"compare.json").write_text(json.dumps(out, indent=1)+"\n", encoding="utf-8")
