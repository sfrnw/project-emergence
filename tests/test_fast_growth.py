"""The faster kernel follows the original law bit for bit when signs are fixed."""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"experiments/EXP-075"), str(ROOT/"experiments/EXP-048")]
import run_exp048 as law
import run_exp075 as study
from emergence import fast_growth

HEAT = [(t, 3000, .5, .35) for t in (4.5, 2., 1.25, .84, .56)]


def test_same_path_from_disorder():
    for n, seed, cold in ((36, 1, (.43, 60_000, .005, .96)), (64, 2, (.43, 60_000, .005, .96)), (100, 3, (1., 30_000, .1, .5)), (50, 4, (.6, 40_000, .1, .4))):
        rng = np.random.default_rng(seed)
        A = law.make_initial_connected_er(n, rng)
        S = rng.permutation(np.repeat([-1, 1], n//2)).astype(np.int8)[None]
        ends = []
        for fast in (False, True):
            B, state, counts = A.copy(), np.uint64(seed+11), []
            s = list(law._compute_full_state(B))
            for t, steps, p, q in HEAT+[cold]:
                if fast:
                    s[4], s[5], a, b, state = fast_growth.run(S, B, *s, -3., 10., 7.5, 2., t, steps, p, q, np.uint64(state))
                else:
                    s[4], s[5], a, b, state = law._run_stage_numba(S, B, *s, -3., 0., 10., 7.5, 2., t, steps, 0, 0, p, q, np.uint64(state))
                counts.append((a, b))
            ends.append((B, state, counts, s))
        (B, x, c, s), (C, y, d, r) = ends
        assert (B == C).all() and x == y and c == d and s[4] == r[4] and s[5] == r[5] and all((s[k] == r[k]).all() for k in (0, 2, 3))
        exact = law._compute_full_state(C)
        assert (exact[0] == r[0]).all() and abs(exact[3]-r[3]).max() < 1e-12


def test_grows_an_archived_sheet_again():
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]["fixed"]
    best = min((r for r in runs if r["closed"]), key=lambda r: r["closed"])
    _, j, start, later = next(q for q in study.plan() if q[:2] == ("fixed", best["start"]))
    net = study.Growth(100, start, later, True)
    s = [net.A2, net.adj, net.deg, net.k, net.k2, net.c]
    for _ in range(best["closed"]//study.BLOCK):
        s[4], s[5], _, _, net.rng = fast_growth.run(net.S, net.A, *s, -3., 10., 7.5, 2., study.T, study.BLOCK, .005, .96, np.uint64(net.rng))
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        assert (net.A == z[f"A_fixed_{j}"]).all() and (net.S.ravel() == z[f"S_fixed_{j}"].ravel()).all()
