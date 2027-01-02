"""Independent checks for Notebook 1–24, including review-only and repaired figures."""
from collections import Counter
import csv
import json
from math import log
from pathlib import Path
import re
from statistics import linear_regression, mean

import numpy as np
from scipy.sparse.csgraph import connected_components

ROOT = Path(__file__).resolve().parents[1]
NOTES = json.loads((ROOT / "reports/notebook/001-024.json").read_text(encoding="utf-8"))
BASE = "birkhoff_box_cap_mi_ep120"
STEADY = "const_fiedler_mi"
REPAIRS = ROOT / "reports/verification"


def data(code, name="trials", root=ROOT / "results"):
    with (root / f"EXP-{code}/{name}.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def subset(rows, **keys):
    return [r for r in rows if all(r[k] == str(v) for k, v in keys.items())]


def avg(rows, field):
    return mean(float(r[field]) for r in rows)


def review(i):
    name = f"adversarial_review_session{i}" if i != 7 else "cross_model_audit_astra_week1"
    return (ROOT / f"reports/negative_results/{name}.md").read_text(encoding="utf-8")


def check(n, *expected):
    """Check printed values and count the individual marks or measure the bars."""
    page = (ROOT / f"docs/notebook/{n:03}.html").read_text(encoding="utf-8")
    plate = re.search(r'<figure class="plate">(.*?)</figure>', page, re.S)[1]
    assert re.findall(r"<b>([^<>]+)</b>", plate) == list(expected), n
    if n == 14:
        assert len(re.findall(r"data-a=", plate)) == 4
        return
    tracks = re.findall(r'class="track">(.*?)</span>', plate)
    assert len(tracks) == len(expected)
    scale = {3: 266, 5: 100, 7: 100, 8: 100, 9: 50, 10: 100, 12: 100,
             15: .018, 16: 100, 20: 2, 21: 96, 22: 60, 24: 64}.get(n, 1)
    for marks, value in zip(tracks, expected):
        low = 0
        if "/" in value:
            count, total = map(int, value.split("/"))
            if total <= 36:
                assert marks.count("<i></i>") == count and marks.count("<i") == total
                continue
            high = count / total
        elif "–" in value:
            low, high = map(float, value.split("–"))
        else:
            high = float(value.lstrip("≈").rstrip("%"))
        left, width = map(float, re.findall(r"([\d.]+)%", marks))
        assert abs(left - 100 * low / scale) < .000051
        assert abs(left + width - 100 * high / scale) < .000101


def test_reconstruction_and_negative_controls():
    histories = subset(data("001", "main_trials"), metric="d_NVI")
    means = []
    for family in ("small_world", "lattice_2d", "regular", "dynamic_rewiring",
                   "scale_free", "erdos_renyi", "tree"):
        runs = subset(histories, family=family, condition="real")
        shuffled = subset(histories, family=family, condition="shuffled_histories")
        assert len(runs) == len(shuffled) == 30
        assert avg(runs, "spearman_geo") > avg(shuffled, "spearman_geo")
        means.append(f"{avg(runs, 'spearman_geo'):.3f}")
    check(1, *means)
    later = subset(data("001b", "dynamic_rewiring_fixed_eval"), window="full_1500_dNVI")
    assert f"{avg(later, 'spearman_vs_final'):.3f}" in NOTES[0]["limit"]

    stitched = subset(data("001b", "h008_geodesic_stitching"), n=144)
    scores = []
    for family in ("lattice_2d", "tree"):
        runs = subset(stitched, family=family)
        assert len(runs) == 10
        factor = avg(runs, "n_pred_edges") / avg(runs, "n_true_edges")
        assert f"{factor:.1f}" in NOTES[1]["body"][1]
        scores.append(f"{avg(runs, 'd_stitch_spearman'):.3f}")
    check(2, *scores, "0.85")
    assert '266' in review(3) and '188' in review(3)
    check(3, "266", "188")
    large = subset(data("001d", "h015_remediated_stitching"), n=256)
    grid = subset(large, family="lattice_2d")
    assert len(grid) == 5 and all(int(r["n_true_edges"]) == 480 for r in grid)
    check(4, *(f"{sum(float(r['cmi_edge_f1']) == 1 for r in runs)}/{len(runs)}"
               for runs in [grid, large]))
    assert "35 links" in NOTES[3]["limit"]

    trials = data("001e")
    for method in ("bartlett_precision_bonf", "ising_logistic_wald_bonf"):
        noise = subset(trials, regime="null_iid", method=method)
        split = subset(trials, regime="disconnected_ising", method=method)
        assert len(split) == 20 and avg(split, "exact_comp_match") == 1
        assert len(noise) == 60 and sum(float(r["fp"]) > 0 for r in noise) == 3
    assert "10/10" in review(13)
    check(13, "3/60", "10/10")
    assert "1/210" in review(14)
    check(14, *(str(int(x != y)) for x in range(2) for y in range(2)))
    totals, slow = [], []
    for method in ("bartlett_lag1_legacy", "flattop_pw_precision_bonf", "circular_shift_precision_fwer"):
        null = subset(data("001f"), group="global_null", estimator=method)
        assert len(null) == 120
        persistent = subset(null, regime="null_noisy_hmm")
        slow.append(f"{sum(int(r['fwer_event']) for r in persistent)}/{len(persistent)}")
        totals.append(sum(int(r["fwer_event"]) for r in null))
    assert totals == [33, 3, 4]
    check(19, *slow)


def test_wiring_and_corrections():
    cap = subset(data("008e", "exp008e_trials"), mode="birkhoff_box_cap_mi")
    passed = sum(r["passes_H026a_sparse_local"] == "True" for r in cap)
    assert "8/8" in review(6)
    check(6, f"{passed}/{len(cap)}", "8/8")
    initial = subset(data("008f", "exp008f_trials"), mode="birkhoff_box_cap_mi", N=100)
    assert len(initial) == 8 and "|100|.969|.644|.310|.239|" in review(7)
    check(7, f"≈{avg(initial, 'lcc_fraction_active'):.0%}", "≈24%")
    trials = data("008g", "exp008g_trials")
    stress = subset(trials, mode=BASE, N=144)
    assert len(stress) == 6
    check(8, f"{avg(stress, 'lcc_t04'):.1%}", f"{avg(stress, 'lcc_fraction_active'):.1%}")
    late = subset(data("008h"), mode=BASE, epoch=120)
    check(9, *(f"{avg(subset(late, N=n), 'degree'):.2f}" for n in (100, 144)), "6")
    shots = subset(data("008i", "snapshots"), mode=STEADY)
    late = [r for r in shots if r["epoch"] in ("80", "120")]
    assert len(late) == 36 and avg(late, "lcc") == 1
    runs = subset(data("008i", "decisions"), mode=STEADY, N=100)
    assert len(runs) == 6 and all(float(r["min_mass"]) < .90 for r in runs)
    check(10, f"{avg(runs, 'jaccard'):.0%}", "50%")
    groups = subset(data("008j", "decisions"), N=100)
    lasting = subset(groups, mode=STEADY)
    assert round(avg(lasting, "n_edges_cap")) == 103 and round(avg(lasting, "lcc_cap"), 2) == .55
    check(12, *(f"{avg(subset(groups, mode=m), 'mass_cap_120'):.0%}" for m in (STEADY, BASE)))

    original = subset(data("008k", "decisions"), mode="ricci_flow_mi_strong")
    assert len(original) == 18 and avg(original, "lcc_cap") == 1
    repaired = subset(data("008k", "decisions", REPAIRS / "ricci"), mode="ricci_flow_mi_strong", N=100)
    assert len(repaired) == 6 and sum(float(r["ce_gain_full"]) >= .015 for r in repaired) == 1
    assert round(avg(repaired, "mass_cap_120"), 2) == .91
    check(15, f"{avg(repaired, 'ce_gain_full'):.5f}", "0.015")
    repaired = subset(data("008l", "decisions", REPAIRS / "ricci"), N=100)
    check(16, *(f"{avg(subset(repaired, mode='ricci_quad_flat_' + m), 'lcc_cap'):.1%}"
                for m in ("sym", "asym")))


def test_patterns_and_collisions():
    echo = data("003b", "exp003b_trials")
    assert len(echo) == 40 and all(int(r["exact_reversal_bit_errors"]) == 0 for r in echo)
    check(5, "0%", *(f"{avg(subset(echo, rule=r), 'loschmidt_1bit_hamming_t200'):.1%}"
                     for r in ("margolus_critters", "margolus_gas")))
    cases = data("007g", "assignments")
    check(11, *(f"{sum(int(r['recovered']) for r in group)}/{len(group)}"
                for group in (subset(cases, arm=m) for m in ("sham", "off_path", "single", "internal", "block"))))
    with (REPAIRS / "objects/corrected/phase2_confirmation.csv").open(newline="") as stream:
        critters = subset(csv.DictReader(stream), rule_id="critters")
    assert sum(int(r["vac_tracks"]) for r in critters) == 40
    check(17, *(f"{sum(int(r['vac_tracks']) > 0 for r in runs)}/{len(runs)}"
                for runs in (subset(critters, condition=c) for c in ("localized_droplet", "matched_uniform"))))
    census = subset(data("007i", "phase1_c4_comp_census"), family="c4_comp_reversible")
    assert len(census) == 128 and sum(int(r["vac_tracks_8"]) > 0 for r in census) == 6
    for code, n, rules in [("007i", 18, ("critters", "c4comp_1_1_0_3")),
                           ("007l", 23, ("critters", "conway_life", "highlife"))]:
        cases = data(code, "phase2_unique_classes")
        check(n, *(f"{sum(int(r['full_orbit_pair']) for r in group)}/{len(group)}"
                   for group in (subset(cases, rule_id=m) for m in rules)))

    def mismatches(rows):
        return [r for r in rows if any(r[f"tracker_{key}_aligned"] != r[f"full_orbit_{key}"]
                                       for key in ("pair", "any"))]

    disagreements = mismatches(data("007j", "phase2_assignments"))
    assert Counter(r["rule_id"] for r in disagreements) == {"c4comp_1_0_0_3": 8, "c4comp_1_1_0_3": 6}
    assert all(r["true_contact"] == "0" for r in disagreements)
    assert "t = 86" in review(21) and "t = 88" in review(21)
    check(21, "86–88", "96")
    sweep = subset(data("007k", "phase2_assignments"), arm="sweep")
    assert len(sweep) == 844 and [r["rule_id"] for r in mismatches(sweep)] == ["conway_life"]
    assert "t = 58" in review(22)
    check(22, "56", "58")
    final = data("007l", "phase2_assignments")
    assert len(final) == 900 and not mismatches(final) and len(subset(final, arm="off_path")) == 56
    contact = subset(final, true_contact=1)
    assert len(contact) == 286 and len({(r["rule_id"], r["symmetry_class_key"]) for r in contact}) == 161
    assert {int(r["eval_t_start"]) - int(r["first_contact_tick"]) for r in contact} == {40, 41}
    assert {r["eval_t_start"] for r in subset(final, true_contact=0)} == {"56"}


def test_growth_slopes_and_persistent_edges():
    chains = data("006d", "chains")
    widths = (16, 24, 32, 40)
    estimates = []
    for model in ("ising_2d_wolff", "ising_2d_glauber", "majority_2d_noisy", "ising_meanfield_cw"):
        samples = [subset(chains, substrate=model, L=w) for w in widths]
        assert all(len(s) == 8 for s in samples)
        slope = linear_regression([log(w) for w in widths], [log(avg(s, "chi_full")) for s in samples]).slope
        estimates.append(f"{slope:.3f}")
    check(20, *estimates[:3], "1.75", estimates[3])

    counts, largest = [], []
    for arm in "LGM":
        for seed in range(6):
            with np.load(ROOT / f"results/EXP-008m/{arm}_{seed}.npz") as archive:
                snapshots = archive["selected"]
            assert snapshots.shape == (5, 64, 64)
            assert all(connected_components(graph, directed=False, return_labels=False) == 1
                       for graph in snapshots)
            if arm == "L":
                shared = snapshots.all(axis=0)
                counts.append(int(np.triu(shared, 1).sum()))
                _, labels = connected_components(shared, directed=False)
                largest.append(np.bincount(labels).max())
    assert max(largest) == 14
    check(24, f"{min(counts)}–{max(counts)}", str(58 - 1))
