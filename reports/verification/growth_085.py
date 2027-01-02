"""Replay the first long run of EXP-085 at 256 dots with snapshots for the notebook film.

The final links must equal the archive. The film enters no estimate. It takes about ten minutes.
"""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-085"), str(ROOT/"src")]
import run_exp085 as study
from emergence.compute import full_speed

N, SEED, PARTS = 256, 0, 5


def shot(A, k, S, step, T, label):
    u, v = np.nonzero(np.triu(A))
    return dict(step=step, T=T, stage=label, edges=[[int(a), int(b)] for a, b in zip(u, v)], edge_flat=[bool(abs(q) < 1e-9) for q in k[u, v]], spin0=[int(q) for q in S[0]])


def main():
    full_speed()
    law, stream = study.law, list(study.SEED_STREAM)
    rng = np.random.default_rng(np.random.SeedSequence([*stream, 100, N, SEED]))
    A = law.make_initial_connected_er(N, rng)
    S = rng.permutation(np.repeat([-1, 1], N//2)).astype(np.int8)[None]
    state = np.uint64(int(np.random.default_rng(np.random.SeedSequence([*stream, 202, N, SEED])).integers(1, 2**63-1)))
    A2, adj, deg, kmat, k2, c = law._compute_full_state(A)
    frames, total = [shot(A, kmat, S, 0, None, "start")], 0

    def run(T, steps, p, q):
        nonlocal k2, c, state
        k2, c, _, _, state = study.fg.run(S, A, A2, adj, deg, kmat, k2, c, -3., 10., 7.5, 2., T, steps, p, q, np.uint64(state), sparse=True)

    for label, T, steps, p, q in law.build_burgers_8w_schedule():
        if label.startswith("p0"):
            run(T, steps*N//64, p, q)
    frames.append(shot(A, kmat, S, 0, None, "hot"))
    for T, share in study.RAMP_FRACS:
        steps = int(round(study.BUDGET_PER_NODE["long"]*N*share))
        done = 0
        for i in range(1, PARTS+1):
            upto = round(steps*i/PARTS)
            run(T, upto-done, .005, .96)
            done = upto
            frames.append(shot(A, kmat, S, total+done, T, "cool"))
        total += steps
    with np.load(ROOT/"results/EXP-085/graphs.npz") as z:
        if (A != z[f"A_long_N{N}_s{SEED}"]).any():
            raise ValueError("The replay differs from the archive")
    (ROOT/"reports/verification/growth_085.json").write_text(json.dumps(dict(n=N, seed=SEED, frames=frames), separators=(",", ":"))+"\n", encoding="utf-8")
    print([(f["step"], f["T"], round(float(np.mean(f["edge_flat"])), 3)) for f in frames])


if __name__ == "__main__":
    main()
