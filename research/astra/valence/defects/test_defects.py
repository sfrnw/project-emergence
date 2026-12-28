"""Ordinary regressions for the conditional counting result."""
from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path
import random

import networkx as nx
import pytest

import frames
import pairs
import verify


def test_replay_and_nonvacuity():
    result = verify.run()
    assert result == json.loads(Path(__file__).with_name("checks.json").read_text(encoding="utf-8"))
    assert [r["classes"] for r in result["pairs"]] == [1, 4, 11, 43, 161]
    assert sum(r["labelled"] for r in result["pairs"]) == 15017
    archived = [r for r in result["graphs"] if r["name"].startswith("EXP-")]
    assert len(archived) == 112
    assert any(r["errors"][0] != r["errors"][1] for r in archived)
    assert any(r["completed_orbits"][0] != r["completed_orbits"][1] for r in archived)
    assert any(r["partial_orbits"] == 0 for r in archived)
    assert any(r["good_components"] > 1 for r in archived)


def test_disconnected_pair_requires_orbit_factor():
    identity = tuple(range(5))
    assert pairs.components(identity, identity) == 5
    assert sum(pairs.conjugate(identity, s) == identity for s in permutations(identity)) > len(identity)


def test_missing_marks_cannot_be_ignored():
    _, graph, spins = next(x for x in verify.fixtures() if x[0] == "bridge_6")
    code = frames.encode(graph, spins, random.Random(51), False)
    assert len(code["tags"]) == 32 and len(code["images"]) == 16
    assert set(code) == {"full", "tags", "images", "fringe", "improper", "labels", "sign"}
    reloaded = json.loads(json.dumps(code))
    out, recovered = frames.decode(reloaded)
    assert recovered == spins and nx.utils.graphs_equal(graph, out)
    broken = deepcopy(code)
    broken["tags"] = []
    with pytest.raises(AssertionError):
        frames.decode(broken)


def test_transport_with_unrestricted_distance_two_routes():
    for row in verify.transport():
        s = row["cross_pairs"]
        edges = [(0, 1)]+[(0, i) for i in range(2, 5)]+[(1, i) for i in range(5, 8)]
        edges += [(i+2, i+5) for i in range(s)]
        flow = nx.DiGraph()
        for u, v in edges:
            flow.add_edge(u, v, weight=1)
            flow.add_edge(v, u, weight=1)
        for u, demand in enumerate((-3, 3, -1, -1, -1, 1, 1, 1)):
            flow.nodes[u]["demand"] = demand
        assert nx.network_simplex(flow)[0] == row["cost_eighths"]


def test_nonorientable_archive_reconstruction_after_permuting_frame_numbers():
    _, graph, spins = next(x for x in verify.archived() if x[0] ==
                           "EXP-036/no_cn2_af_ricci_sa_wolff_N36_s4")
    for seed in range(5):
        code = frames.encode(graph, spins, random.Random(seed), False)
        assert not code["fringe"] and not code["improper"] and not code["tags"]
        assert len(code["images"]) == 4
        recovered, signs = frames.decode(code)
        assert signs == spins and nx.utils.graphs_equal(recovered, graph)
