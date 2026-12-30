"""Locked archive comparison, independent replay and notebook source checks."""
import csv
import importlib.util
import json
from pathlib import Path
from statistics import mean

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "reports/verification/070h_links"


def module(name):
    spec = importlib.util.spec_from_file_location(name, DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


analysis = module("analyze")
comparator = module("verify")


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def test_locked_analysis():
    saved = read(DIR / "summary.json")
    actual = analysis.analyze()
    for row in actual["sizes"].values():
        key = "36" if len(row["selection"]) == 6 else "48"
        assert row.pop("conditional_ci") == pytest.approx(saved["sizes"][key].pop("conditional_ci"))
    assert actual == saved
    assert (actual["wins"], actual["losses"], actual["ties"]) == (9, 10, 5)
    assert not actual["passed"]


def test_replay_and_power():
    summary = read(DIR / "summary.json")
    assert comparator.verify(summary)[0] == 4160
    assert [s["value"] for s in summary["power"]] == pytest.approx(
        [.032655, .326911, .871065, .797614], abs=5e-7)


def test_sign_controls():
    assert analysis.tail(0, 0) == 1
    assert not analysis.passed((12, 0), (1, 1))
    assert analysis.passed((12, 0), (1, 0))
    assert not analysis.passed((1, 0), (1, 0))
    rows = np.zeros((16, 3), dtype=int)
    assert analysis.contrast(rows)["ties"] == 12
    rows[:4, 1:] = 3
    rows[4:, 1] = 1
    v = analysis.contrast(rows)
    assert v["high"] == 1 and v["low"] == 0 and v["wins"] == 12


def test_corrupt_last_offer():
    with np.load(analysis.ARCHIVE / "36_48_FIX.npz") as file:
        data = dict(file)
    data["swaps"][-1, 0] ^= True
    with pytest.raises(ValueError, match="decisions"):
        comparator.replay(data, 36, True)


def test_chart_matches_selected_links():
    rows = read("reports/notebook/charts.json")["82"][3]
    html = (ROOT / "docs/notebook/082.html").read_text(encoding="utf-8")
    expected = []
    for n, result in read(DIR / "summary.json")["sizes"].items():
        for label in ("high", "low"):
            i = result[label]
            expected.append([f"{n} sites · slots {i}–{i+1}", f"{result['evaluation'][i]}/240"])
    assert [r[:2] for r in rows] == expected
    assert all(label in html and value in html for label, value in expected)


def test_small_decimal_figures_from_source():
    charts = read("reports/notebook/charts.json")
    with (ROOT / "results/EXP-001b/h008_geodesic_stitching.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    for i, family in enumerate(("lattice_2d", "tree")):
        values = [float(r["d_stitch_spearman"]) for r in rows
                  if r["family"] == family and r["n"] == "144"]
        assert len(values) == 10 and round(mean(values), 3) == charts["2"][3][i][1]
    replay = read("reports/verification/ricci/EXP-008k/summary.json")["summary"]
    gain, = (r["ce_gain_full"] for r in replay if r["N"] == 100 and r["mode"] == "ricci_flow_mi_strong")
    assert round(gain, 5) == charts["15"][3][0][1]
    assert (ROOT / "docs/notebook/015.html").read_text(encoding="utf-8").count(f"{gain:.5f}") >= 2
