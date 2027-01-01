"""Replica exchange at 64 dots from sheets (seed 64001) and from random networks (64002). See AMENDMENT.md."""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[3]/"src")]
from emergence.compute import full_speed
from foam import State, torus

T = np.array([.46, .475, .49, .505, .52, .535, .555, .58])
ROUNDS, STEPS = 1500, 50_000


def main(hot):
    rng, nets, hist = np.random.default_rng(64001+hot), [State(torus(8, 8)) for _ in T], np.zeros((2, len(T), 4000), np.int64)
    skip = np.zeros(4000, np.int64)
    nets[0].go(1., 1, 0., skip, int(rng.integers(2**31)))
    if hot:
        for r in nets:
            r.go(1e9, 4000*64, 0., skip)
    trips = np.zeros(len(T)-1)
    for q in range(ROUNDS):
        for k, r in enumerate(nets):
            r.go(T[k], STEPS, .1, hist[2*q//ROUNDS, k])
        for k in range(q % 2, len(T)-1, 2):
            if np.log(rng.random()) < (nets[k].e-nets[k+1].e)*(1/T[k]-1/T[k+1])/40:
                nets[k], nets[k+1] = nets[k+1], nets[k]
                trips[k] += 1
    share = hist[:, :, 0]/hist.sum(2)
    np.savez_compressed(HERE/f"exchange_{hot}.npz", T=T, hist=hist.astype(np.int32), swaps=trips/(ROUNDS/2))
    s = share[1]
    k = np.flatnonzero((s[:-1] >= .5) & (s[1:] < .5))
    print(hot, "share", np.round(share, 3).tolist(), "swaps", np.round(trips/(ROUNDS/2), 2).tolist(),
          "half at", [round(float(T[i]+(T[i+1]-T[i])*(s[i]-.5)/(s[i]-s[i+1])), 4) for i in k])


if __name__ == "__main__":
    full_speed()
    main(int(sys.argv[1]))
