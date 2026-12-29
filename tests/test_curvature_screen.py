"""Audit the archived comparisons without modifying any primary output."""
from fractions import Fraction as Q
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1] / "reports/verification/062d_screen"


def read(path):
    return json.loads((HERE / path).read_text(encoding="utf-8"))


def test_reconstruct_placement_minima():
    spec = importlib.util.spec_from_file_location("screen", HERE / "screen.py")
    screen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(screen)
    screen.control()
    rows = read("results.json")["graphs"]
    assert len(rows) == 36
    for archive in "bc":
        with np.load(screen.ROOT / f"results/EXP-062{archive}/final_graphs.npz") as data:
            for n, count in [(36, 10), (48, 8)]:
                for seed in range(count):
                    row = screen.analyze(data, f"coupled_2p_N{n}_s{seed}")
                    assert row == rows[f"{archive}/{n}/{seed}"]
    for size, expected in [(36, "17/20"), (48, "-21/20")]:
        pool = {k: v for k, v in rows.items() if v["n"] == size}
        assert screen.pooled(pool, "neighbor")["margin"] == expected
        restricted = {k: v for k, v in pool.items() if v["restricted"]}
        assert screen.pooled(restricted, "neighbor")["margin"] == expected


def test_strict_preference_boundaries():
    scan = read("envelope/results.json")
    fixed = read("normalized/results.json")
    for group in ("all", "restricted"):
        samples = set()
        for row in scan[group]["cells"]:
            beta = Q(row["sample"])
            samples.add(beta)
            assert row["contact"] == (4 < beta and (group == "restricted" or beta < Q(1471, 140)))
        assert 4 in samples and (group == "restricted" or Q(1471, 140) in samples)
        for weight in ("19/4", "63/5"):
            cells = fixed[weight][group]
            assert {Q(0), Q(4, 5), Q(1)} <= {Q(r["sample"]) for r in cells}
            for row in cells:
                t = Q(row["sample"])
                assert row["contact"] == (weight == "63/5" and Q(4, 5) < t < 1)
                assert row["contact"] == all(Q(m) > 0 for m in row["margins"].values())
    assert fixed["19/4"]["counts"] == fixed["63/5"]["counts"] == fixed["147/5"]["counts"]
