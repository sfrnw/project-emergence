"""Bitwise replay checks using the original kernel, separate from the independent audit."""
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/EXP-070b"))
import run_exp070b as runner


def replay(n, arm):
    with np.load(runner.OUT / f"{n}_0_{arm}.npz") as original:
        actual = runner.trajectory(n, 0, arm)
        if set(actual) != set(original.files):
            raise AssertionError("Mismatched archive keys")
        for key, x in actual.items():
            y = original[key]
            if x.shape != y.shape or x.dtype != y.dtype or x.tobytes() != y.tobytes():
                raise AssertionError((n, arm, key))
        print(n, arm, len(actual), "arrays matched", flush=True)


if __name__ == "__main__":
    for size in (36, 48):
        for condition in ("on", "off"):
            replay(size, condition)
