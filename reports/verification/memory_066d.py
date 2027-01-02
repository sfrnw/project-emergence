"""Replay one start of EXP-066d without and with the small discount for links that started strong, for the notebook film.

The pair is the start of 64 dots in which both runs close and the links with the discount last best.
Final links must equal the archive. The film enters no count.
"""
import csv
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-066d"), str(ROOT/"src")]
import run_exp066d as study
from emergence.compute import full_speed

N, PARTS = 64, 16


def replay(prep, arm, closed):
    info = prep["arms"][arm]
    first = prep["p1"][info["family"]]
    A, S, early = first["A1"].copy(), first["S1"].copy(), first["A1"] > 0
    A2, adj, deg, kmat, k2, c, _ = study._compute_full_state_fast(A)
    iu, iv = np.triu_indices(N, k=1)
    W = (prep["W0"].astype(float)-.5)
    w = float(np.sum(W[iu, iv][A[iu, iv] > 0]))
    state = np.uint64(int(np.random.default_rng(info["p2_ss"]).integers(1, (1 << 63)-1, dtype=np.uint64)))
    T = study.HEAL_CONFIG[N][0]
    frames, done = [], 0

    def shot():
        u, v = np.nonzero(np.triu(A))
        frames.append(dict(step=done, edges=[[int(a), int(b)] for a, b in zip(u, v)], edge_flat=[bool(abs(q) < 1e-9) for q in kmat[u, v]],
                           edge_retained=[bool(early[a, b]) for a, b in zip(u, v)], spin0=[int(q) for q in S[0]]))

    shot()
    for i in range(1, PARTS+1):
        # Most early links change soon, so the pictures follow the logarithm of time.
        upto = round(2000*(closed/2000)**((i-1)/(PARTS-1)))
        while done < upto:
            k2, c, w, _, _, _, steps, _, state = study.run_strictly_local_mem(
                S, A, A2, adj, deg, kmat, W, float(k2), int(c), float(w), study.P2_J2, study.P2_ALPHA, study.P2_GAMMA, study.P2_ETA,
                info["mu_mem"], float(T), int(upto-done), study.HEAL_SPIN_PICKS, study.HEAL_P2HOP, study.HEAL_P3HOP, np.uint64(state), True)
            done += int(steps)
        shot()
    return A, int(early.sum()//2), frames


def main():
    full_speed()
    rows = [r for r in csv.DictReader((ROOT/"results/EXP-066d/runs.csv").open(encoding="utf-8")) if int(r["n"]) == N]
    pick = {(r["arm"], int(r["seed"])): r for r in rows if r["arm"] in ("mem0", "mem_int")}
    both = [s for s in range(12) if all(int(pick[a, s]["closed_step"]) > 0 for a in ("mem0", "mem_int"))]
    seed = max(both, key=lambda s: float(pick["mem_int", s]["edge_retention"]))
    prep = study.prepare_phase1_pair(next(p for p in study.build_pair_specs() if p["n"] == N and p["seed"] == seed))
    panels = []
    with np.load(ROOT/"results/EXP-066d/final_graphs.npz") as z:
        for arm in ("mem0", "mem_int"):
            A, early, frames = replay(prep, arm, int(pick[arm, seed]["closed_step"]))
            if (A != z[f"A_{arm}_N{N}_s{seed}"]).any():
                raise ValueError("The replay differs from the archive")
            panels.append(dict(arm=arm, early=early, frames=frames))
            print(arm, seed, early, [(f["step"], sum(f["edge_retained"])) for f in frames][::4])
    (ROOT/"reports/verification/memory_066d.json").write_text(json.dumps(dict(n=N, seed=seed, panels=panels), separators=(",", ":"))+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
