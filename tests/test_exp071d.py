"""EXP-071d design and archive checks."""
from collections import defaultdict
import json
from pathlib import Path
import runpy

import numpy as np
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"results/EXP-071d"
impl = runpy.run_path(str(ROOT/"experiments/EXP-071d/run.py"))


def test_development_and_power():
    d = 0
    for p in (ROOT/"results/EXP-071c").glob("A_48_*.json"):
        rows = json.loads(p.read_bytes())["natural"]
        d += len(rows)-len({(h, k, l) for h, m, k, l, y in rows})
    assert d == 7929
    lo, hi = chi2.ppf([.025, .975], 7500)
    for r, expected in ((1.05, .849707), (1.10, .999940)):
        assert abs(chi2.cdf(lo/r, 7500)+chi2.sf(hi/r, 7500)-expected) < 1e-6


def test_reference_rank_and_degenerate_cases():
    rank = impl["rank_p"]
    assert rank(1, np.ones(1999)) == 1
    assert rank(0, np.ones(1999)) == .001
    assert rank(3, np.arange(1999)) == .005
    assert impl["analyze"]({0: [[12, 0, 0, 1]]})["reject"]


def test_archive_dispersions():
    report = json.loads((OUT/"summary.json").read_text())
    total, d = 0., 0
    assert len(report["draws"]) == 22
    for j, draw in report["draws"].items():
        rows = json.loads((OUT/f"A_48_{j}.json").read_bytes())
        assert len(rows) == 512
        strata = defaultdict(list)
        for h, k, l, x in rows:
            assert max(0, k+4*h-96)+max(0, l-4*h) <= x <= min(4*h, k)+min(96-4*h, l)
            strata[h, k, l].append(x)
        assert draw["df"] == 512-len(strata)
        score = sum(np.var(x)*len(x)*95*576/(h*(24-h)*(k*(96-k)+l*(96-l)))
                    for (h, k, l), x in strata.items())
        assert abs(draw["ratio"]-score/draw["df"]) < 1e-12
        total += score
        d += draw["df"]
    assert d == report["df"] == 8004
    assert abs(report["ratio"]-total/d) < 1e-12
    assert impl["rank_p"](total/d, np.array(report["reference"])) == report["p"] == .225
    assert not report["reject"]


def test_synthetic_overdispersion():
    wide = {0: [[12, 48, 48, x] for x in [36, 60]*16]}
    output = impl["analyze"](wide)
    assert output["ratio"] > 10 and output["reject"] and output["below_plan"]
