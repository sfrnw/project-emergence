"""Replay the four dynamic cases selected in the original verification scripts.

Default inputs are in this repository. Use --root to check a different worktree.
No result files are written. A mismatch or a missing value raises an exception.
"""
import argparse
import csv
import importlib
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

for name in ("OMP", "MKL", "OPENBLAS", "NUMEXPR", "NUMBA", "BLIS"):
    os.environ[name + "_NUM_THREADS"] = "1"
os.environ["NUMBA_CACHE_DIR"] = str(Path(tempfile.gettempdir()) / "nb_exp062d")
sys.dont_write_bytecode = True

import numpy as np


STREAMS = {"d": (62064, 317), "e": (62065, 353)}
CASES = (
    ("d", "coupled_2p", 36, 1, 16., 2/3),
    ("d", "ctrl_pt_B8_2p", 36, 3, 8., 0.),
    ("e", "coupled_2p", 36, 1, 16., 2/3),
    ("e", "ctrl_pt_B16_2p", 48, 4, 16., 0.),
)
SCHEDULE = [
    ("p1", 4.20, 4000, .25, .35),
    ("p2", 2.60, 10000, .25, .35),
    ("p3", 1.80, 14000, .22, .35),
    ("p4", 1.25, 16000, .16, .32),
    ("p5", .90, 16000, .08, .20),
    ("p6", .62, 14000, .04, .12),
    ("p7", .42, 10000, .02, .06),
]
LADDER = (1., .935, .870, .805, .740, .670, .595, .515, .430, .340, .250, .165, .080, 0.)
CONSTANTS = dict(
    J_SPIN=-6.5, LAM4=11., GAMMA=5., ALPHA_POS=3., ETA=2.,
    B_PRIMARY=16., T_MIX_PRIMARY=2/3, B_CTRL_PT_DIMER=8., B_CTRL_PT_WEIGHT=16.,
    T0=.32, SPIN_PICKS=4, MATTER_PICKS=12, FRAC_14=LADDER,
    P2_REMD=.004, P3_REMD=.012, PRE_SCHEDULE=SCHEDULE,
    REMD_BURN_ROUNDS=1400, REMD_BURN_STEPS_PER_ROUND=20, N_EQ_SAMPLES=30,
    REMD_SAMPLE_ROUNDS_PER_SNAP=10, REMD_SAMPLE_STEPS_PER_ROUND=20,
)
MISSING = {"R_probe", "Rbar_probe", "d_well"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def same_array(a, b):
    return (a.dtype.str == b.dtype.str and a.shape == b.shape
            and a.tobytes(order="C") == b.tobytes(order="C"))


def same_float(field, value):
    return math.isfinite(value) and struct.pack(">d", float(field)) == struct.pack(">d", value)


def compare_row(path, arm, n, row):
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        require(len(reader.fieldnames) == len(row) == 47 and set(reader.fieldnames) == row.keys(),
                "unexpected CSV columns")
        rows = [r for r in reader if (r["arm"], r["n"], r["seed_idx"]) == (arm, str(n), "0")]
    require(len(rows) == 1, "expected exactly one archived row")
    saved = rows[0]
    counters = dict(integers=0, binary64=0, missing=0, labels=0)
    for name, value in row.items():
        field = saved[name]
        if name == "runtime_s":
            continue
        if name == "arm":
            match = value == field == arm
            counters["labels"] += 1
        elif name in MISSING:
            match = field == "" and math.isnan(value)
            counters["missing"] += 1
        elif isinstance(value, (int, np.integer)):
            match = int(field) == value
            counters["integers"] += 1
        else:
            match = same_float(field, value)
            counters["binary64"] += 1
        require(match, f"{arm} {name} mismatch: {field!r} vs {value!r}")
    require(counters["missing"] == 3 and sum(counters.values()) == 46, "incomplete row")
    return counters


def check_streams(module, suffix, arm_id, n):
    stream = STREAMS[suffix]
    require(module.SEED_STREAM == stream, "wrong seed stream")
    seed = module.derive_slot_seed_u64 if suffix == "d" else module.derive_slot_seed_u64_062e
    swap = module.derive_swap_rng if suffix == "d" else module.derive_swap_rng_062e
    prefix = [*stream, 9000 + arm_id, n, 0]
    for slot in range(15):
        expected = np.random.SeedSequence(prefix + [slot]).generate_state(1, dtype=np.uint64)[0]
        require(seed(arm_id, n, 0, slot) == expected, f"wrong slot seed {slot}")
    require(swap(arm_id, n, 0).bit_generator.state ==
            np.random.default_rng(prefix + [99]).bit_generator.state, "wrong exchange stream")


def replay(root, index):
    suffix, arm, n, arm_id, B, t = CASES[index]
    exp = "EXP-062" + suffix
    sys.path.insert(0, str(root / "experiments" / exp))
    module = importlib.import_module("run_exp062" + suffix)
    core = module if suffix == "d" else module.core
    require(module.ROOT == core.ROOT == root, "runner from wrong checkout")
    for name, value in CONSTANTS.items():
        require(getattr(core, name) == value, f"wrong protocol constant {name}")
    require(core.make_B_ladder(B) == tuple(B * f for f in LADDER), "wrong ladder")
    check_streams(module, suffix, arm_id, n)
    run = module.run_dynamic_trajectory if suffix == "d" else module.run_dynamic_062e
    actual = run(dict(arm=arm, arm_id=arm_id, n=n, seed_idx=0, n_part=2, B0=B, t_mix=t))
    key = f"{arm}_N{n}_s0"
    require(actual["key"] == key, "wrong output key")
    directory = root / "results" / exp
    counts = compare_row(directory / "runs.csv", arm, n, actual["row"])
    arrays = {}
    with np.load(directory / "final_graphs.npz", allow_pickle=False) as archive:
        for name in ("A", "S", "phi", "R", "Rbar"):
            saved = archive[key + "__" + name]
            require(same_array(actual[name], saved), f"{key} {name} mismatch")
            arrays[name] = saved.nbytes
    print(json.dumps(dict(experiment=exp, key=key, array_bytes=arrays, **counts)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--case", type=int, choices=range(len(CASES)), help=argparse.SUPPRESS)
    args = parser.parse_args()
    root = args.root.resolve()
    if args.case is not None:
        replay(root, args.case)
        return
    require(same_float("1.0", 1.) and not same_float("1.0", math.nextafter(1., 2.))
            and not same_float("-0.0", 0.), "float self-test")
    a = np.array([0.0])
    require(same_array(a, a.copy()) and not same_array(a, -a)
            and not same_array(a, a.view(np.int64))
            and not same_array(a, a.reshape(1, 1)), "array self-test")
    for i in range(len(CASES)):
        subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "--root", str(root),
                        "--case", str(i)], check=True)
    print("All four replays matched.")


if __name__ == "__main__":
    main()
