from copy import deepcopy
from fractions import Fraction as Q
import json
from pathlib import Path
import re
import subprocess
import pytest
import torus_check as p
import verify as v


@pytest.fixture(scope="module")
def record():
    return json.loads((p.HERE/"checks.json").read_text(encoding="utf8"))


@pytest.fixture(scope="module")
def landscape(record):
    costs, links, parts = p.state_data()
    assert p.report(costs, links, parts) == record
    core, bits = v.rebuilt()
    return v.independent_links(core, bits, links), v.check_energy(core, bits, costs, parts)


def test_independent_comparison(landscape, record):
    links, (costs, info) = landscape
    info["target_components_below_at"] = v.validate(record, links, costs)
    assert info == json.loads((p.HERE/"verification.json").read_text("utf8"))
    assert record["domain"] == 8190 and record["transitions"] == 51455
    assert info["orbits"] == 617 and info["edge_checks"] == 45664


def test_reject_damaged_peak_and_shortcut(landscape, record):
    links, (costs, _) = landscape
    for wrong in ("75", "76"):
        bad = deepcopy(record)
        bad["starts"][0]["H"]["peak"] = wrong
        bad["starts"][0]["H"]["rise"] = str(Q(wrong)-Q(bad["starts"][0]["H"]["start"]))
        with pytest.raises(AssertionError):
            v.validate(bad, links, costs)
    broken = deepcopy(record)
    broken["routes"]["H"].pop(1)
    with pytest.raises(AssertionError):
        v.validate(broken, links, costs)


def test_first_flip_costs(landscape):
    _, (costs, _) = landscape
    for key, peak, number in (("W", 72, 32), ("H", Q(13559, 180), 8)):
        gates = [max(costs[key][m, 1], costs[key][m, -1]) for m in p.MASKS]
        assert min(gates) == peak and gates.count(peak) == number


def test_start_dependence(record):
    start = [Q(row["H"]["start"])*180 for row in record["starts"]]
    assert all(x.denominator == 1 for x in start)
    assert (min(start), max(start)) == (3825, 4977)
    for row in record["starts"]:
        assert row["W"] == dict(start="16", peak="72", rise="56")
        assert Q(row["H"]["peak"]) == Q(13559, 180)
        assert Q(4291, 90) <= Q(row["H"]["rise"]) <= Q(4867, 90) < 56
    first = next(x for x in record["starts"] if x["neighbors"] == [7, 11, 31])
    assert first["H"] == dict(start="85/4", peak="13559/180", rise="4867/90")


def test_transport_controls():
    # Complete graphs K2 and K3. At K2 the endpoint measures coincide.
    assert p.curvature(((1, 0), (0, 1))) == 1
    assert p.curvature(((1, 0, 1), (0, 1, 1), (1, 1, 0))) == Q(3, 4)
    w, k, sc, edge = p.evaluate(p.adjacency(p.TARGET[0]), p.BASE, 0)
    assert (w[-1], w[1], k, sc) == (0, 224, 0, 0)
    assert len(edge) == 72 and not any(edge.values())


def test_lean_cut():
    source = p.HERE/"TorusCut.lean"
    assert not re.search(r"\b(sorry|admit|axiom|unsafe|implemented_by|native_decide)\b",
                         source.read_text(encoding="utf8"))
    lean = Path.home()/".elan/toolchains/leanprover--lean4---v4.37.1/bin/lean.exe"
    res = subprocess.run([str(lean), source.name], cwd=p.HERE, text=True,
                         encoding="utf8", capture_output=True, timeout=150, check=True)
    deps = re.findall(r"'TorusCut\.(\w+)' depends on axioms: \[([^\]]*)\]", res.stdout)
    assert {name for name, _ in deps} == {"lowerByCut", "comparison"}
    for _, names in deps:
        assert set(names.split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
