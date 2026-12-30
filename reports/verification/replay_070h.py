"""Replay index 48 without branching, and compare ALT with the unmodified OA schedule."""
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "experiments/EXP-070h")]
import run_exp070h as h
from replay_070f import compare


def replay(n, arm):
    with np.load(h.OUT / f"{n}_48_{arm}.npz") as z:
        data = dict(z)
    state = h.engine.initialize(n, 48)
    h.engine.advance(state, 0, 65, "O")
    h.advance_late(state, arm)
    compare(state[0], data, f"replay {n} {arm}")
    if arm == "ALT":
        state = h.engine.initialize(n, 48)
        for r in range(75):
            h.engine.advance(state, r, r+1, "OA"[int(r >= 65)])
        compare(state[0], data, f"unmodified schedule {n}")


if __name__ == "__main__":
    h.engine.full_speed()
    replay(int(sys.argv[1]), sys.argv[2])
