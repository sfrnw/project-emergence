"""Replay the growth of the first 144-dot network of EXP-073 with snapshots for the notebook film.

The final links must equal the archived ones. The film enters no estimate.
"""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"src"), str(ROOT/"experiments/EXP-048")]
import run_exp048 as law


def main():
    n, i = 144, 36
    root = np.random.SeedSequence([73073, 331]).spawn(4)[0]
    starts, seeds = root.spawn(72), root.spawn(72)
    stages = law.build_burgers_8w_schedule()
    law.build_burgers_8w_schedule = lambda: [(s, t, k*n//64, p, q) for s, t, k, p, q in stages]
    rng = np.random.default_rng(starts[i])
    A0 = law.make_initial_connected_er(n, rng)
    S0 = rng.choice(np.array([-1, 1], dtype=np.int8), size=(law.Q_SPINS, n))
    arm = next(a for a in law.ARMS if a[0] == "local_zsw_b8w_eta20")
    _, A, _, film = law._run_single_job((*arm, n, 0, A0, S0, int(seeds[i].generate_state(1, np.uint64)[0] >> np.uint64(1)), True))
    if (A != np.load(ROOT/"results/EXP-073/graphs.npz")["A_144_0"]).any():
        raise ValueError("The replay differs from the archive")
    frames = film if isinstance(film, list) else film["frames"]
    keep = [{k: f[k] for k in ("step", "T", "edges", "edge_flat", "spin0")} for f in frames]
    (ROOT/"reports/verification/growth_073.json").write_text(json.dumps(dict(n=n, seed=0, frames=keep), separators=(",", ":"))+"\n", encoding="utf-8")
    print(len(keep), [round(float(np.mean(f["edge_flat"])), 2) for f in keep], [len(f["edges"]) for f in keep])


if __name__ == "__main__":
    main()
