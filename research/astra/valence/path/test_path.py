import json
from pathlib import Path
import re
import subprocess
import pytest
import path_check as pc


def test_replay():
    result = pc.run()
    assert result == json.loads((pc.HERE/"checks.json").read_text(encoding="utf8"))
    assert [r["N"] for r in result["checks"]] == list(range(8, 129, 2))
    assert [r[-1] for r in result["states"]] == [4, 5, 7, 18, 18, 6, 3, 1, 0]
    assert result["checks"][0]["conditional_mass"] == [
        "1/15", "1/30", "1/80", "1/16", "1/48", "1/48", "1/24", "1/16"]


def test_search_routes_in_primary_labels():
    rows = json.loads((pc.HERE/"checks.json").read_text(encoding="utf8"))["independent"]
    assert [r["N"] for r in rows] == [8, 10, 18]
    for row in rows:
        N = row["N"]
        n = N//2
        base, spins, _ = pc.template(n)
        core = {e for e in base if n not in e}
        assert row["states"] == 254
        prev = None
        for sign, near, energy in row["route"]:
            edges = core | {pc.edge(n, i-1 if i <= n else i) for i in near}
            s = spins.copy()
            s[n] = sign
            assert pc.measure(edges, s)[-1] == energy
            if prev is None:
                assert sum(s) == 2 and energy == 4
            else:
                old, t = prev
                if s != t:
                    assert old == edges
                else:
                    diff = edges ^ old
                    assert len(diff) == 1
                    edge = diff.pop()
                    p, q = pc.adjacency(old, N), pc.adjacency(edges, N)
                    for length in (3, 4):
                        path = (edge[0],)+(None,)*(length-2)+(edge[1],)
                        fwd = pc.enumerate_choices(p, s, path)
                        rev = pc.enumerate_choices(q, s, path)
                        assert fwd == rev
                        if fwd > 0:
                            break
                    else:
                        raise AssertionError("No proposal in either move family")
            prev = edges, s
        assert prev == (base, spins)
        assert max(r[2] for r in row["route"]) == row["peak"] == 18


def test_leaf_bridge_cannot_be_deleted():
    edges = {(0, 1), (1, 2), (2, 3)}
    adj = pc.adjacency(edges, 4)
    for path in ((0, 2, 1), (0, 2, 3, 1)):
        assert pc.enumerate_choices(adj, [1, 1, -1, -1], path) == 0
        with pytest.raises(AssertionError):
            pc.proposal(adj, [1, 1, -1, -1], path)


def test_wrong_peak_rejected():
    edges, s, paths = pc.template(4)
    damaged = [row.copy() for row in pc.TRACE]
    damaged[5][-1] = 17
    with pytest.raises(AssertionError):
        pc.replay(edges, s, paths, damaged)


def test_lean_path_arithmetic():
    source = pc.HERE/"PathBound.lean"
    assert not re.search(r"\b(sorry|admit|axiom|unsafe|implemented_by|native_decide)\b",
                         source.read_text(encoding="utf8"))
    lean = Path.home()/".elan/toolchains/leanprover--lean4---v4.37.1/bin/lean.exe"
    res = subprocess.run([str(lean), source.name], cwd=pc.HERE, text=True,
                         encoding="utf8", capture_output=True, timeout=150, check=True)
    assert "'PathBound.peak' does not depend on any axioms" in res.stdout
    deps = re.findall(r"'PathBound\.(\w+)' depends on axioms: \[([^\]]*)\]", res.stdout)
    assert {name for name, _ in deps} == {"positive", "noCrossing", "lengthBound"}
    for _, names in deps:
        assert set(names.split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
