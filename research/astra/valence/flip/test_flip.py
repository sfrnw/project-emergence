from itertools import combinations
import json
from pathlib import Path
import re
import subprocess

import flip_check as f


def excess(N, edges, signs):
    degree = [sum(i in edge for edge in edges) for i in range(N)]
    twice = sum((d-4)**2 for d in degree)
    assert twice % 2 == 0
    return twice//2 + 14*sum(signs[i] == signs[j] for i, j in edges)


def test_archive_and_independent_optimization():
    saved = json.loads((f.HERE/"checks.json").read_text("utf8"))
    replay = f.run()
    assert saved["witness_sizes"] == replay["witness_sizes"] == list(range(8, 129, 2))
    assert saved["exhaustive"] == replay["exhaustive"] == {
        "4": {"level": 23, "graphs": 38, "minimizers": 2},
        "6": {"level": 21, "graphs": 26704, "minimizers": 6}}
    for rows in (saved["optimization"], replay["optimization"]):
        assert [r["N"] for r in rows] == [4, 6, 8, 10, 18]
        for r, value in zip(rows, [23, 21, 18, 18, 18], strict=True):
            N, edges = r["N"], r["edges"]
            assert r["gap"] == 0 and 0 <= r["max_residual"] < 1e-7
            assert r["level"] == value
            assert r["energies"] == [value, value]
            assert f.direct(edges, f.signs(N), N-1) == (value, value)
            for sign in (-1, 1):
                assert excess(N, edges, f.signs(N)[:-1]+[sign]) == value


def test_all_neighbor_cases_small_orders():
    for N, expected in ((4, (27, 28, 23)), (6, (24, 25, 21))):
        n = N//2
        core = [(i, j) for i in range(n) for j in range(n, N-1)]
        for sites, level in zip(((0,), (n,), (0, n)), expected, strict=True):
            edges = core+[(i, N-1) for i in sites]
            assert max(f.direct(edges, f.signs(N), N-1)) == level


def test_connectivity_is_material():
    # K4,3 plus an isolated site has no frustrated edge before or after.
    core = [(i, j) for i in range(4) for j in range(4, 7)]
    assert f.direct(core, f.signs(8), 7) is None
    for sign in (-1, 1):
        assert excess(8, core, f.signs(8)[:-1]+[sign]) == 10


def test_vertex_permutation_and_frustration():
    for n in (8, 18, 64):
        _, w = f.witnesses(n)
        # Rebuild in increasing label order after shifting the marked site.
        adj = {tuple(sorted(((i+3) % n, (j+3) % n))) for i, j in w}
        rebuilt = [e for e in combinations(range(n), 2) if e in adj]
        s = f.signs(n)
        assert f.direct(rebuilt, s[-3:]+s[:-3], 2) == (18, 18)
        assert min(f.direct(w+[(0, 1)], s, n-1)) >= 28


def test_lean_arithmetic():
    source = f.HERE/"Flip.lean"
    assert not re.search(r"\b(sorry|admit|axiom|unsafe|implemented_by|native_decide)\b",
                         source.read_text(encoding="utf8"))
    lean = Path.home()/".elan/toolchains/leanprover--lean4---v4.37.1/bin/lean.exe"
    result = subprocess.run([str(lean), source.name], cwd=f.HERE, capture_output=True,
                            text=True, encoding="utf8", timeout=150, check=True)
    entries = re.findall(r"'Flip\.(\w+)' depends on axioms: \[([^\]]*)\]", result.stdout)
    assert {name for name, _ in entries} == {
        "squareNonnegative", "unitDeviation", "endpoint", "lower"}
    for _, deps in entries:
        assert set(deps.split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
