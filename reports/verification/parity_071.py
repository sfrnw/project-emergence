"""Post-hoc control. Compare each single flip with the joint intervention in integers."""
import json
import numpy as np
from check_071 import DATA, SIZES, check, initial


def verify():
    report = json.loads((DATA/"summary.json").read_text())
    _, walks = np.random.SeedSequence([71071, 311]).spawn(2)
    arms = {(r["n"], r["seed"]): r for r in report["runs"]}
    below = dict.fromkeys(SIZES, 0)
    minimum, witness = 1, None
    tested = 0
    with np.load(DATA/"graphs.npz") as graphs:
        for record, seq in zip(report["census"], walks.spawn(sum(SIZES.values())), strict=True):
            if not record["used"]:
                continue
            n, j = record["n"], record["seed"]
            L, _, _, x, first, second, side = initial(graphs[f"A_{n}_{j}"].astype(int), np.random.default_rng(seq))
            y = x
            for _ in range(64):
                y = L.tick(y, "main")
            rewound = np.tile(y, (3, 1))
            rows = np.arange(len(y))
            for bit, offset in ((first, 0), (second, 1), (first, 2), (second, 2)):
                rewound[rows + offset*len(y), bit] ^= True
            for _ in range(64):
                rewound = L.back(rewound, "main")
            a, b, joint = np.split(rewound, 3)
            check(not ((a ^ x) & (b ^ x)).any(), "overlap", n, j)
            check(np.array_equal(joint, x ^ a ^ b), "joint state", n, j)

            def diff(z):
                return (z & side).sum(1) - (z & ~side).sum(1)

            start = diff(x)
            check((start > 0).all(), "initial contrast", n, j)
            check(np.array_equal(diff(joint) + start, diff(a) + diff(b)), "contrast", n, j)
            ratio = diff(a)/start
            for name, value in (("one", ratio), ("two", diff(joint)/start)):
                check(abs(value.mean() - arms[n, j]["main"][name]) < 1e-12, "mean", name)
            below[n] += int((2*diff(a) < start).sum())
            tested += len(x)
            if ratio.min() < minimum:
                minimum = float(ratio.min())
                i = int(ratio.argmin())
                witness = (n, j, i, int(diff(a)[i]), int(start[i]))
    return dict(starts=tested, below_half=below, minimum=minimum, witness=witness)


if __name__ == "__main__":
    print(verify())
