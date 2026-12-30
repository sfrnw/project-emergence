"""Replay all eight index-20 paths from scratch, without branching."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/EXP-070e"))
import run_exp070e as engine
import run_exp070c as predecessor


def compare(actual, archived, label):
    if set(actual) != set(archived):
        raise ValueError(f"{label} key mismatch")
    for key in actual:
        x, y = actual[key], archived[key]
        if x.shape != y.shape or x.dtype != y.dtype or x.tobytes() != y.tobytes():
            raise ValueError(f"{label} mismatch in {key}")
    print(label, len(actual), "matched", flush=True)


def replay(n, arm):
    with np.load(engine.OUT / f"{n}_20_{arm}.npz") as z:
        data = dict(z)
    state = engine.initialize(n, 20)
    for r in range(75):
        engine.advance(state, r, r+1, arm[int(r >= 65)])
    compare(state[0], data, f"replay {n} {arm}")
    if arm in ("AA", "OO"):
        ref = predecessor.trajectory(n, 20, "alt" if arm == "AA" else "off")
        compare(ref, data, f"predecessor {n} {arm}")


if __name__ == "__main__":
    engine.full_speed()
    for size in (36, 48):
        for schedule in engine.ARMS:
            replay(size, schedule)
