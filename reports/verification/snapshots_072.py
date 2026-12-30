"""Record one Ising replay for the notebook picture. It is an illustration and enters no estimate."""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
K = np.log(1+2**.5)/2


def replay(A, rng):
    s, out = rng.choice([-1, 1], size=len(A)), []
    for t in np.round(np.arange(.68, 1.0801, .02), 2):
        for v in rng.integers(len(A), size=200*len(A)):
            s[v] = 1 if rng.random() < 1/(1+np.exp(-2*K*t*(A[v] @ s))) else -1
        out.append(dict(t=float(t), up=np.flatnonzero(s > 0).tolist()))
    return out


def main():
    census = json.loads((ROOT/"results/EXP-071/summary.json").read_text(encoding="utf-8"))["census"]
    j = next(c["seed"] for c in census if c["n"] == 64 and c["used"])
    rng, panels = np.random.default_rng(72), []
    for folder, name in (("EXP-071", "graphs.npz"), ("EXP-072", "twins.npz")):
        A = np.load(ROOT/"results"/folder/name)[f"A_64_{j}"].astype(int)
        panels.append(dict(source=f"results/{folder}/{name}", n=64, seed=j, edges=np.argwhere(np.triu(A)).tolist(), frames=replay(A, rng)))
    text = json.dumps(dict(rule="ising", sweeps_between_frames=200, seed=72, panels=panels), separators=(",", ":"))
    (ROOT/"reports/verification/snapshots_072.json").write_text(text+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
