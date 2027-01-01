"""Notebook 49–72. Keep examples separate from aggregates and check the counted sets."""
import csv
import json
from pathlib import Path

import numpy as np
import pytest


ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "docs/notebook"
NOTES = {r["n"]: r for r in json.loads((ROOT / "reports/notebook/049-072.json").read_text(encoding="utf8"))}


def results(exp):
    return ROOT / "results" / f"EXP-{exp}"


def runs(exp, arm):
    with (results(exp) / "runs.csv").open(encoding="utf8") as stream:
        return [r for r in csv.DictReader(stream) if r["arm"] == arm]


def panels(exp):
    source, = (PAGES / "data").glob(f"exp{exp}-*.js")
    data = json.loads(source.read_text(encoding="utf8").split("]=", 1)[1].strip().rstrip(";"))
    assert (ROOT / data["source"]).parent == results(exp)
    return data["panels"]


@pytest.mark.parametrize("exp", "034 036 038 040 042 044 046 048 050 052 054 056 060 062 064 062b 068 066 062c".split())
def test_final_film_links_match_archived_examples(exp):
    with np.load(results(exp) / "final_graphs.npz") as archive:
        examples = [archive[k] for k in archive.files if k.startswith("A_") and k.endswith("_s0")
                    or k.endswith(("_s0_A", "_s0__A"))]
        for panel in panels(exp):
            links = np.asarray(panel["f"][-1]["l"]).reshape(-1, 3)
            shown = np.zeros((panel["n"], panel["n"]), dtype=int)
            shown[links[:, 0], links[:, 1]] = 1
            assert shown.sum() == len(links)
            assert any(np.array_equal(shown + shown.T, graph) for graph in examples)


@pytest.mark.parametrize("no,exp,arm,totals", [
    (53, "042", "phase0_cyclic_eta05", (5, 0)),
    (54, "044", "local_zsw_eta30", (7, 2)),
    (55, "046", "local_zsw_8w_eta20", (8, 7)),
])
def test_examples_are_not_the_successes(no, exp, arm, totals):
    records = runs(exp, arm)
    assert tuple(sum(r["spin_blind_flat_surface"] == "True" for r in records if r["n"] == n)
                 for n in ("36", "48")) == totals
    assert len(panels(exp)) == 2
    for panel in panels(exp):
        assert panel["n"] == 48
        assert "100% flat" not in panel["f"][-1]["s"]
    assert "shown here" in NOTES[no]["lead"] and "defects" in NOTES[no]["lead"]


def test_repeated_measurements_and_final_distance():
    pairs = [r for r in runs("062", "coupled_2p") if r["n"] == "36"]
    averaged = {r["seed_idx"] for r in pairs if float(r["mean_d12"]) >= 3.3}
    final = {r["seed_idx"] for r in pairs if int(r["d12_final"]) == 4}
    assert len(pairs) == 10 and averaged == {"1", "4", "8", "9"} and final == {"1", "4", "9"}
    assert "four of ten runs averaged" in NOTES[65]["body"][1]
    assert "Three ended" in NOTES[65]["body"][1]


@pytest.mark.parametrize("no,exp,arm,sizes,means", [
    (64, "060", "af_info_ricci", (36, 48), (19.6, 14.2)),
    (69, "066", "af_plaq_local", (48, 64), (55.3, 47.2)),
    (70, "066b", "af_plaq_local", (48, 64), (56.8, 52.8)),
])
def test_fraction_of_final_links_already_present(no, exp, arm, sizes, means):
    with np.load(results(exp) / "final_graphs.npz") as graphs:
        for n, mean in zip(sizes, means):
            shares = []
            for j in range(8):
                label = f"{arm}_N{n}_s{j}"
                first, final = (np.triu(graphs[key + label], 1) != 0 for key in ("A1_", "A_"))
                kept = (first & final).sum()
                shares.append(100 * kept / final.sum())
                if no == 69 and n == 64 and j == 4:
                    assert (first.sum(), kept, final.sum()) == (135, 43, 127)
                    assert "43 of those 127 final links" in NOTES[69]["body"][1]
            assert round(float(np.mean(shares)), 1) == mean
    assert "final links" in json.dumps(NOTES[no])


def test_balance_comparison_uses_only_matched_seeds():
    def by_start(arm):
        return {(r["n"], r["seed"]): r for r in runs("070", arm)}
    group = by_start("lambda_hremd_local_2d")
    single = by_start("single_replica_local_ref")
    assert len(single) == 16 and len(group) == 20
    assert {n for n, j in group.keys() - single.keys()} == {"64"}
    scores = [int(float(group[k]["abs_magnetization"]) == 0) -
              int(float(single[k]["abs_magnetization"]) == 0) for k in single]
    assert (scores.count(1), scores.count(-1), scores.count(0)) == (6, 1, 9)
    assert "Four extra exchange runs" in NOTES[71]["limit"]
