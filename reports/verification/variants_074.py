"""Variants of EXP-074 from the independent review, run after the outcome was known.

schedule NAME COUNT   64 dots from the starts of the long arm. NAME is sorted, hotonly, coldonly,
                      frozen_signs or nosign_noreward. Eight times the usual steps, or eight times in one half only.
hold DOTS T BLOCKS NUMBERS...   archived networks that stayed open, held at temperature T for blocks of 100,000 steps.
The surface test is the one of check_071.py. Recorded outcomes are in variants_074.json.
"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"experiments/EXP-048"), str(ROOT/"src"), str(ROOT/"reports/verification")]
KINDS = ["main", "sorted", "hotonly", "coldonly", "nosign_noreward", "frozen_signs"]


def bent(k, A):
    u, v = np.nonzero(np.triu(A))
    return int((abs(k[u, v]) > 1e-9).sum())


def schedule(task):
    from emergence.compute import full_speed
    full_speed()
    import run_exp048 as law
    from check_071 import flat
    kind, j = task
    rng = np.random.default_rng(np.random.SeedSequence([74074, 337], spawn_key=(0, 0, j)))
    A = law.make_initial_connected_er(64, rng)
    S = rng.choice(np.array([-1, 1], dtype=np.int8), size=(1, 64))
    later = np.random.default_rng([740099, KINDS.index(kind), j])
    J, picks, wolff = (0. if kind == "nosign_noreward" else -3.), 4, (0 if kind == "nosign_noreward" else 80)
    if kind == "frozen_signs":
        # A random balanced coloring that never changes. The wiring alone adapts to it.
        picks, wolff = 0, 0
        S[0] = later.permutation(np.repeat([-1, 1], 32))
    stages = []
    for label, t, steps, p, q in law.build_burgers_8w_schedule():
        hot = label.startswith("p0") or "_h" in label
        stages.append((t, steps*(1 if kind == "hotonly" and not hot or kind == "coldonly" and hot else 8), p, q))
    if kind == "sorted":
        stages.sort(key=lambda s: -s[0])
    state = np.uint64(int(later.integers(1, 2**63-1)))
    A2, adj, deg, k, k2, c = law._compute_full_state(A)
    for t, steps, p, q in stages:
        k2, c, _, _, state = law._run_stage_numba(S, A, A2, adj, deg, k, k2, c, J, 0., 10., 7.5, 2., t, steps, picks, wolff, p, q, np.uint64(state))
    return j, flat(A.astype(int)), bent(k, A)


def hold(task):
    from emergence.compute import full_speed
    full_speed()
    import run_exp048 as law
    from check_071 import flat
    n, t, blocks, j = task
    arm = "long" if n == 64 else "large_long"
    with np.load(ROOT/"results/EXP-074/graphs.npz") as z:
        A, S = z[f"A_{arm}_{j}"].copy(), z[f"S_{arm}_{j}"].copy()
    A2, adj, deg, k, k2, c = law._compute_full_state(A)
    state = np.uint64(int(np.random.default_rng([740098, n, int(t*100), j]).integers(1, 2**63-1)))
    for b in range(blocks):
        k2, c, _, _, state = law._run_stage_numba(S, A, A2, adj, deg, k, k2, c, -3., 0., 10., 7.5, 2., t, 100_000, 4, 80, .005, .96, np.uint64(state))
        if bent(k, A) == 0 and flat(A.astype(int)):
            return j, (b+1)*100_000
    return j, None


if __name__ == "__main__":
    if sys.argv[1] == "schedule":
        work, jobs = schedule, [(sys.argv[2], j) for j in range(int(sys.argv[3]))]
    else:
        n, t, blocks = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
        work, jobs = hold, [(n, t, blocks, int(j)) for j in sys.argv[5:]]
    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(work, jobs))
    print(*sys.argv[1:4], "closed", sum(bool(r[1]) for r in rows), "of", len(rows), rows)
