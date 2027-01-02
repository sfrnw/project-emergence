"""EXP-084. Preserve the shape ambiguity, the local challenge and the failed gate."""
from collections import Counter
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parents[1] / "research/geometry/matched"
DATA = HERE / "data"
sys.path.insert(0, str(HERE))
import budget
import panel
import power


def test_exact_beats_distance_ties_and_permutations():
    bank = panel.Bank(64)
    selected = next(r for r in power.read(DATA, "matches")
                    if r["exact"] and "|" in r["ties"] and r["n"] == "64")
    a, d = bank.samples[bank.names.tolist().index(selected["exact"])]
    assert panel.saving(a, d) == (0, 0, 0)
    perm = np.random.default_rng(1084).permutation(len(a))
    match = bank.compare(a[np.ix_(perm, perm)])
    assert match["match"] == match["exact"] == selected["exact"]
    assert match["score"] < 1e-10 and match["ties"] == selected["ties"]


def test_support_removal_preserves_distinction_from_fragmentation():
    bank = panel.Bank(64)
    a, d = bank.samples[np.flatnonzero(bank.bip)[0]]
    pools = panel.pools(a, d)
    for tag in ("free", "parity", "local2", "local3"):
        b, _ = panel.change(a, pools[tag], 1, np.random.default_rng(2084))
        np.testing.assert_array_equal(b.sum(1), a.sum(1))
        saved, lost, removed = panel.saving(b, panel.distance(b))
        assert lost == 0
        assert (saved > 0) == (removed > 0) == (tag in ("free", "parity"))
    for n in panel.SIZES:
        b = panel.diamond(n)
        assert panel.saving(b, panel.distance(b)) == (1, 1, 2*n)


def test_archive_and_gates():
    entries = power.read(DATA, "matches")
    original = [r for r in entries if r["time"] == "A"]
    assert len(entries) == 540 and len(original) == 444
    assert all(bool(r["exact"]) == (r["closed"] == "1") for r in original)
    assert sum(bool(r["exact"]) for r in original) == 179
    assert sum(not r["exact"] and "|" in r["ties"] for r in original) == 73
    assert sum(not r["exact"] and float(r["saved"]) == 0 for r in original) == 139
    expected = {64: [830]*5, 100: [685,684,685,684,685], 144: [722,681,747,694,734]}
    for n, study, arm in sorted(power.PANEL):
        selected = [r for r in original if r["study"] == study and r["arm"] == arm]
        controls = power.read(DATA, f"controls{n}")
        assert len(selected) == 36
        assert len(controls) == {64:17,100:25,144:65}[n]*8*24
        assert set(Counter((r["parent"],r["kind"],r["k"]) for r in controls).values()) == {24}
        assert budget.tie_ranges(selected, controls).tolist() == expected[n]
    stress = power.read(DATA, "stress")
    assert len(stress) == 10272
    assert sum(r["kind"] == "two" and float(r["saved"]) > 0 for r in stress) == 2302


def test_exact_tail_and_discreteness():
    assert power.CRITICAL[23] == 18
    def tail(q):
        return sum(math.comb(24,j)*q**j*(1-q)**(24-j) for j in range(18,25))
    assert tail(.5) < .025 < tail(.5) + math.comb(24,17)/2**24
    assert tail(688/864) < .8 < tail(689/864)
    q = 685/864
    assert abs(power.power(q)-tail(q)) < 1e-12
    assert power.minimum(q) == 23 and power.power(q) < .8
    for metric in ("score", "oracle", "saved", "worst_saved"):
        rates = [float(r["p"]) for r in power.read(DATA, "power")
                 if r["method"] == metric and r["gate"] == "1" and r["unit"] == "start"]
        assert len(rates) == 12 and power.power(min(rates)) < .8
        if metric == "saved":
            marginal, joint = budget.bounds(rates)
            assert abs(joint[35] - .9207419349136465) < 1e-10
            assert np.all(joint <= marginal) and np.all(marginal[24:] >= .8)
