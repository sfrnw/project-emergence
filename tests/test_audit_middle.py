"""Prevent the notebook from conflating samples, observations and guarantees."""
import csv
import json
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
NOTES = {d["n"]: d for d in json.loads((ROOT/"reports/notebook/025-048.json").read_text(encoding="utf8"))}


def rows(exp, name):
    with (ROOT/"results"/exp/name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def test_final_link_denominator_and_checkpoint_scope():
    strong = rows("EXP-008u", "decisions.csv")
    long = [r for r in strong if r["arm"] == "L"]
    assert len(long) == 12 and min(float(r["strong_retained"]) for r in long) == .95
    assert "final strong links" in NOTES[32]["lead"] and "five checkpoints" in NOTES[32]["lead"]
    assert sum(int(r["changes"]) for r in long) == sum(int(r["faint_changes"]) for r in long) == 19203
    main = [r for r in rows("EXP-008v", "decisions.csv") if r["arm"] == "A"]
    assert len(main) == 12 and min(float(r["R"]) for r in main) == 1
    assert min(int(r["component"]) for r in main) == 62
    assert "five checkpoints" in NOTES[33]["body"][1]
    assert "Throughout the final 40 updates" not in str(NOTES[33])


def test_small_graph_exceptions_and_finite_penalty():
    assert "more than 24 points" in str(NOTES[38])
    assert "at least six steps" in str(NOTES[41]) and "four-by-four" in str(NOTES[41])
    finite = [r for r in rows("EXP-018", "weights.csv") if float(r["ratio"]) > .25]
    assert len(finite) == 24 and sum(float(r["best_flat"]) < float(r["best_other"]) for r in finite) == 2
    assert "two of 24" in NOTES[41]["limit"] and "six more" in NOTES[41]["limit"]


def test_magnet_and_rewind_populations_and_rounding():
    field = [r for r in rows("EXP-022b", "part_b_criticality.csv") if r["beta_name"] == "beta_2d"]
    waves = rows("EXP-022b", "part_c_causal_ca.csv")
    assert len(field) == 118 and {r["group"] for r in field} == {"surface", "rrg4"}
    assert len(waves) == 133 and sum(r["group"] == "chain" for r in waves) == 15
    magnetic, rewind = NOTES[43]["body"]
    assert "chain" not in magnetic and "15 thin chains" in rewind and "118 networks" in rewind
    assert "unperturbed" in rewind and "2,128" in rewind
    assert all(int(r["total_rev_errors"]) == int(r["total_lc_violations"]) == 0 for r in waves)
    groups = [[float(r["chi_conn"]) for r in field if r["n"] == "80" and r["group"] == group]
              for group in ("surface", "rrg4")]
    assert list(map(len, groups)) == [3, 3] and "three surfaces and three random networks" in magnetic
    ratio = mean(groups[0])/mean(groups[1])
    assert f"{ratio:.2f}" in magnetic and "3.16" not in magnetic


def test_lazy_walk_complete_graph_rounding():
    # A walker stays with probability 1/2, otherwise chooses uniformly among the other 31 dots.
    p, returns = 1., []
    for t in range(1, 17):
        p = p/2 + (1-p)/62
        if t >= 2:
            returns.append(p)
    estimate = -2*np.polyfit(np.log(np.arange(2, 17)), np.log(returns), 1)[0]
    assert f"{estimate:.3f}" in str(NOTES[46])
