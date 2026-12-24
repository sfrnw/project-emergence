"""Error of pair correlations at fixed archived weights. Plug-in versus conditional estimator.

Reference is an independent Swendsen-Wang run. States are the L arm of EXP-008u at epoch 119.
"""
import json

import numpy as np

from check_008u import DATA, cluster_pairs, conditional, dense
from check_008n import reconstruct


def run():
    rows = []
    for seed in (6, 9, 12, 15):
        with np.load(DATA/f"L_{seed}.npz") as f:
            (i, j), w = f["edges"], dense(f["W"][119], *f["edges"])
        ref = cluster_pairs(w, i, j, 400000, 500+seed)[i, j]
        h = reconstruct(w, 700000+seed)
        s = 2.*h-1
        rms = lambda c: float(np.sqrt(np.mean((c-ref)**2)))
        rows.append(dict(seed=seed, plug_in_350=rms((s[:350].T @ s[:350]/350)[i, j]),
                         plug_in_3500=rms((s.T @ s/3500)[i, j]), conditional_3500=rms(conditional(h, w, i, j)[0]),
                         reference_error=float(np.sqrt(np.mean(ref*(1-ref)/400000)))))
    return rows


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
