"""Fresh paired trajectories using the frozen Session 8 update."""
import importlib.util
import time
from pathlib import Path

import numpy as np
import pandas as pd

from emergence.provenance import collect_provenance, save_json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/EXP-008i"
SIZES = (36, 64, 100)
MODES = ("const_fiedler_mi", "birkhoff_box_cap_mi_ep120")


def stream(n, seed, slot):
    return int(np.random.SeedSequence([810, n, seed, slot]).generate_state(1)[0])


def validate_seeds():
    slots = [*range(122), 500, *range(2800, 2805), *range(3200, 3205)]
    values = [stream(n, s, slot) for n in SIZES for s in range(6) for slot in slots]
    if min(values) <= 60000 or len(values) != len(set(values)):
        raise ValueError("Seed collision or overlap with the original study")
    return len(values)


def main():
    start = time.perf_counter()
    count = validate_seeds()
    spec = importlib.util.spec_from_file_location("plasticity", ROOT / "experiments/EXP-008g/run_exp008g.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    OUT.mkdir(exist_ok=True, parents=True)
    records = []
    for n in SIZES:
        for seed in range(6):
            schedule = tuple(stream(n, seed, slot) for slot in range(122))
            for mode in MODES:
                row, _ = mod.run_exp008g_trial(mode, n, seed=seed, archive=OUT / "weights",
                                              seed_schedule=schedule)
                records.append(row)
        print(f"Finished N={n}", flush=True)
    pd.DataFrame(records).to_csv(OUT / "full_model.csv", index=False)
    save_json(OUT / "provenance.json", collect_provenance({
        "distinct_seed_count": count, "elapsed": time.perf_counter() - start
    }))


if __name__ == "__main__":
    main()
