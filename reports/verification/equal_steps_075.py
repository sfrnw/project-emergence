"""Repeat the 36 long runs of EXP-074 with 100 dots and test for a closed sheet every 2,000 steps.

EXP-074 looked at final networks only. This asks whether its waves had closed a sheet on the way, so that EXP-075 can
be compared at 50.4 million steps. Written after the outcome of both. It takes about 40 minutes with ten workers.
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"reports/verification"), str(ROOT/"experiments/EXP-048"), str(ROOT/"src")]


def waves(j):
    from check_071 import flat
    from emergence.compute import full_speed
    import run_exp048 as law
    full_speed()
    start = np.random.SeedSequence([74074, 337], spawn_key=(0, 1, j))
    seed = int(np.random.SeedSequence([74074, 337], spawn_key=(1, 4, j)).generate_state(1, np.uint64)[0] >> np.uint64(1))
    rng = np.random.default_rng(start)
    A = law.make_initial_connected_er(100, rng)
    S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, 100))
    state = np.uint64(int(np.random.default_rng(seed).integers(1, 2**63-1)))
    A2, adj, deg, k, k2, c = law._compute_full_state(A)
    done, first = 0, None
    for label, t, steps, p, q in law.build_burgers_8w_schedule():
        for _ in range(steps*25//2000):
            k2, c, _, _, state = law._run_stage_numba(S, A, A2, adj, deg, k, k2, c, -3., 0., 10., 7.5, 2., t, 2000, 4, 80, p, q, np.uint64(state))
            done += 2000
            if first is None and abs(k).max() < 1e-9 and flat(A.astype(int)):
                first = dict(step=done, stage=label, temperature=t)
    with np.load(ROOT/"results/EXP-074/graphs.npz") as z:
        if (A != z[f"A_large_long_{j}"]).any():
            raise ValueError(f"Run {j} differs from the archive")
    return j, first


if __name__ == "__main__":
    chosen = [int(q) for q in sys.argv[1:]] or range(36)
    with ProcessPoolExecutor(10) as pool:
        for row in pool.map(waves, chosen):
            print(*row, flush=True)
