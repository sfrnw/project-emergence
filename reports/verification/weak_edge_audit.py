"""Post hoc audit of Sessions 24 to 31. How strong are the couplings behind each selected edge?

Reads archived weights only. The weight cap is 0.2125 = 0.85/4. Thresholds are fractions of that cap.
No hypothesis was registered for this audit. EXP-008u tests its reading on unused supports.
"""
import json
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]/"results"
CAP = .85/4
STRONG, WEAK = CAP/2, .01
ARCHIVES = {"EXP-008m local": "EXP-008m/L", "EXP-008m global": "EXP-008m/G", "EXP-008m matched": "EXP-008m/M",
            "EXP-008n short": "EXP-008n/short", "EXP-008n long": "EXP-008n/long",
            "EXP-008o curvature refreshed": "EXP-008o/D", "EXP-008o curvature fixed": "EXP-008o/F"}


def components(a):
    label = list(range(len(a)))

    def find(u):
        while label[u] != u:
            u = label[u]
        return u
    for i, j in zip(*np.nonzero(np.triu(a, 1))):
        label[find(int(i))] = find(int(j))
    return sorted(Counter(find(u) for u in range(len(a))).values(), reverse=True)


def audit(path):
    rows = []
    for seed in range(6):
        with np.load(ROOT/f"{path}_{seed}.npz") as z:
            w, a = z["W"], z["selected"]
        if len(w) == 101:
            w, a = w[60::10], a[60::10]
        if w.shape != (5, 64, 64) or a.shape != w.shape:
            raise ValueError(path)
        chosen = w[-1][np.triu(a[-1], 1)]
        s = w >= STRONG
        rows.append(dict(seed=seed, selected=len(chosen), below_weak=int((chosen < WEAK).sum()),
                         strong=int(np.triu(s[-1], 1).sum()),
                         strong_selected=int((chosen >= STRONG).sum()),
                         strong_retained=float(s.all(0).sum()/s[-1].sum()),
                         selected_retained=float(a.all(0).sum()/a[-1].sum()),
                         largest_strong_component=components(s[-1])[0],
                         largest_selected_component=components(a[-1])[0]))
    return rows


def focal():
    with np.load(ROOT/"EXP-008p/4.npz") as z:
        w0 = z["W"]
    with np.load(ROOT/"EXP-008s/data.npz") as z:
        w1, w2 = z["W1"], z["W2"]
    out = {}
    for name, (i, j) in {"14-47": (14, 47), "41-47": (41, 47), "14-27": (14, 27)}.items():
        out[name] = dict(start=w0[i, j], after_pulse=w1[0, i, j], after_sham=w1[1, i, j],
                         max_after_fresh_update=w2[:, :, :, i, j].max(), start_over_cap=w0[i, j]/CAP)
    return out


def run():
    return dict(cap=CAP, strong_threshold=STRONG, weak_threshold=WEAK, focal_edges=focal(),
                archives={k: audit(v) for k, v in ARCHIVES.items()})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
