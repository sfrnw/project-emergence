from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path
import json
import re
import subprocess
import pytest
import star_check as s
import routes


def load(name):
    return json.loads((s.HERE/name).read_text(encoding="utf8"))


def test_screen_by_degree():
    counts, keep = s.screen()
    assert sum(counts.values()) == 34359738367
    assert min(counts) == 72 and counts[72] == 68
    assert min(w for w in counts if w > 72) == 76
    # Independent truncation. Degrees >=3 incur at least two frustrated
    # edges in one sign. Scan the rest by the original Hamiltonian.
    assert 2*56 > s.BOUND
    seen = []
    for d in (1, 2):
        for nodes in combinations(range(1, 36), d):
            A = s.torus.CORE.copy()
            A[0, list(nodes)] = A[list(nodes), 0] = 1
            base = 32*36+4*sum(comb(int(k), 2) for k in A.sum(axis=0))
            levels = []
            for t in (1, -1):
                signs = s.torus.BASE.copy()
                signs[0] = t
                levels.append(base+14*int(signs @ A @ signs))
            if max(levels) <= s.BOUND:
                seen.append(nodes)
            elif d == 1:
                assert max(levels) >= 80
    assert seen == keep


def test_complete_screen_replay():
    archive = load("checks.json")
    assert json.loads(json.dumps(s.run())) == archive
    rows = archive["candidates"]
    winners = [r for r in rows if Q(r["H"]) == Q(751, 10)]
    assert [r["neighbors"] for r in winners] == [[1, 19], [5, 23], [6, 9], [30, 33]]
    assert all(r["K"] == "31/100" and r["congestion"] == 0 for r in winners)
    assert min(Q(r["H"]) for r in rows) == Q(751, 10)
    assert Counter((Q(r["H"]) > s.BOUND)-(Q(r["H"]) < s.BOUND) for r in rows) == {
        -1: 4, 0: 8, 1: 56}


def test_all_routes():
    data = load("routes.json")
    assert json.loads(json.dumps(routes.run())) == data
    assert len(data) == 56
    assert {tuple(d["path"][0][1]) for d in data} == set(combinations(s.torus.SECOND, 3))
    from functools import lru_cache
    lookup = lru_cache(None)(s.evaluate)
    for row in data:
        assert max(map(Q, row["levels"])) == Q(751, 10)
        # Recompute wedge maxima even when optimizing the full energy.
        assert max(lookup(tuple(x))["Wplus" if sign == 1 else "Wminus"]
                   for sign, x in row["path"]) == 72


def test_shortcuts_rejected():
    # 1 and 19 are too far apart in the core for a direct deletion.
    with pytest.raises(AssertionError):
        routes.check_step((1, (1, 19)), (1, (1,)))
    with pytest.raises(AssertionError):
        routes.check_step((1, (1, 19)), (-1, (1, 7)))


def test_lean():
    lean = Path.home()/".elan/toolchains/leanprover--lean4---v4.37.1/bin/lean.exe"
    source = s.HERE/"Star.lean"
    assert not re.search(r"\b(sorry|admit|axiom|unsafe|implemented_by|native_decide)\b",
                         source.read_text(encoding="utf8"))
    res = subprocess.run([str(lean), source.name], cwd=s.HERE, text=True,
                         encoding="utf8", capture_output=True, timeout=150, check=True)
    assert "'Star.candidate' does not depend on any axioms" in res.stdout
    deps = re.findall(r"'Star.screen' depends on axioms: \[([^\]]*)\]", res.stdout)
    assert len(deps) == 1 and set(deps[0].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
