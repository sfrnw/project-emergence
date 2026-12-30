"""Descriptive decomposition after registration. No new tests or reruns."""
from pathlib import Path
import numpy as np


def describe(path):
    with np.load(path) as a:
        balanced = (a["M"] == 0) & (a["F"] == 0)
        outside = balanced.copy()
        outside[:, 0] = False
        ids = a["ids"]
        # Adjacent edges commute within a half sweep. On odd rounds
        # slot two can reach slot zero in two moves.
        arrivals = np.nonzero(a["swaps"][:, 0])[0]
        source = 1 + ((arrivals % 2 == 1) & a["swaps"][arrivals, 1]).astype(int)
        clean = balanced[arrivals, source]
        low = clean & (a["W"][arrivals, source] <= 8)
        prior = balanced[arrivals, 0]
        return dict(supplied_clean=bool(outside.any()), arrivals=len(arrivals),
                    any_clean_arrival=bool(clean.any()), clean_arrivals=int(clean.sum()),
                    qualifying_arrivals=int(low.sum()), changes_to_clean=int((~prior & clean).sum()),
                    changes_from_clean=int((prior & ~clean).sum()),
                    from_second=int((low & (source == 1)).sum()),
                    from_third=int((low & (source == 2)).sum()),
                    distinct_top=len(set(ids[:, 0]) | set(ids[arrivals, source])))


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[2] / "results/EXP-070b"
    for size in (36, 48):
        series = [describe(folder / f"{size}_{j}_on.npz") for j in range(8)]
        print(size, {k: sum(row[k] for row in series) for k in series[0]})
        print("qualifying arrivals per run", [row["qualifying_arrivals"] for row in series])
