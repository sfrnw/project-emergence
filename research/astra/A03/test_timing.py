"""Independent event-level reweighting and primary reconciliation."""
import csv
from collections import Counter
from fractions import Fraction

import pytest

from balanced import HERE


def table(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def test_timing():
    data = table("replicates.csv")
    primary = {r["n"]: r for r in table("summary.csv")}
    timing = table("timing.csv")
    assert len(timing) == 16
    for target in timing:
        n, t = target["n"], target["start"]
        sample = [r for r in data if r["n"] == n]
        events = []
        counts = Counter()
        for r in sample:
            for a in range(2):
                k = t+"IB"[a]
                for onset, damage in zip(r[k+"_times"].split(), r[k+"_sample"].split(), strict=True):
                    if int(onset):
                        cell = (r["deck"], onset)
                        counts[cell, a] += 1
                        events.append((a, cell, int(damage)-1, int(r["aut"])))
        norm = sum(Fraction(8, int(r["aut"])) for r in sample)
        for a in range(2):
            kept = weighted = branched = Fraction(0)
            for arm, cell, excess, aut in events:
                if arm == a:
                    w = min(Fraction(1), Fraction(counts[cell, 1-a], counts[cell, a]))/aut
                    weighted += w*excess
                    kept += w
                    branched += Fraction(1, aut)
            for key, expected in [("common_mass", kept/norm), ("matched_"+"IB"[a], weighted/kept),
                                  ("coverage_"+"IB"[a], kept/branched)]:
                assert float(target[key]) == pytest.approx(float(expected), abs=1e-10)
        m = primary[n]
        gap = float(m[t+"I_mean"])-float(m[t+"B_mean"])
        shared = float(target["common_mass"])*(float(target["matched_I"])-float(target["matched_B"]))
        assert float(target["total_gap"]) == pytest.approx(gap)
        assert float(target["overlap_gap"]) == pytest.approx(shared)
        assert float(target["unmatched_gap"]) == pytest.approx(gap-shared)
