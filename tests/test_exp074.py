"""Controls for EXP-074 without evaluation networks."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"experiments/EXP-074"))
import run_exp074 as e


def torus(a, b, twist=False):
    G = nx.Graph()
    for i in range(a):
        for j in range(b):
            G.add_edge((i, j), (i, (j+1) % b))
            G.add_edge((i, j), (i+1, j) if i+1 < a else (0, -j % b if twist else j))
    return nx.to_numpy_array(G, nodelist=sorted(G), dtype=np.int8)


def test_classifier_and_description():
    good = e.describe(torus(8, 8))
    assert good["closed"] and good["kind"] == "torus" and good["bent"] == 0 and good["groups"] == [] and good["odd"] == 0
    assert e.describe(torus(8, 8, True))["kind"] == "Klein bottle"
    A = torus(10, 10)
    u, v, x, y = 0, 1, 55, 56
    assert A[u, v] and A[x, y]
    for a, b, q in ((u, v, 0), (x, y, 0), (u, y, 1), (x, v, 1)):
        A[a, b] = A[b, a] = q
    bad = e.describe(A)
    assert not bad["closed"] and bad["bent"] > 0 and bad["odd"] == 0


def test_plan_pairs_starts_and_separates_later_seeds():
    jobs = e.plan()
    assert len(jobs) == 144 and len({q[6] for q in jobs}) == 144
    for a, b in (("short", "long"), ("short", "control"), ("large_short", "large_long")):
        left, right = ([q[5] for q in jobs if q[0] == arm] for arm in (a, b))
        assert [np.random.default_rng(s).random() for s in left] == [np.random.default_rng(s).random() for s in right]
    assert len({np.random.default_rng(q[5]).random() for q in jobs}) == 60


def test_steps_scale_and_parts_resume(monkeypatch, tmp_path):
    import run_exp048 as law
    base, seen = law.build_burgers_8w_schedule(), []

    def fake(job):
        seen.append([q[2] for q in law.build_burgers_8w_schedule()])
        return {}, job[9], job[10], None
    monkeypatch.setattr(law, "_run_single_job", fake)
    monkeypatch.setattr(e, "OUT", tmp_path)
    (tmp_path/"parts").mkdir()
    job = next(q for q in e.plan() if q[0] == "large_long")
    first, again = e.grow(job), e.grow(job)
    assert seen == [[q[2]*1600//64 for q in base]] and (first[0] == again[0]).all() and law.build_burgers_8w_schedule() == base


def fill(**closed):
    runs = {}
    for a, (_, _, _, k) in e.ARMS.items():
        runs[a] = [dict(closed=j < closed.get(a, 0), bent=5 if a == "large_long" else 9) for j in range(k)]
    return runs


def test_gates():
    good = e.judge(fill(long=16, short=2, large_long=1))
    assert good["H115a"] and good["H115b"] and good["H115c"] and good["pairs"]["patience"] == (14, 0)
    assert not e.judge(fill(long=11, large_long=1))["H115a"]
    assert not e.judge(fill(long=16, short=11))["H115a"]
    assert not e.judge(fill(long=16, control=3))["H115b"]
    assert not e.judge(fill(long=16))["H115c"]
    assert e.sign_test(7, 0) == 1/128 and e.sign_test(0, 0) == 1
    assert np.allclose(e.interval(0, 24), (0, 1-.025**(1/24))) and e.interval(24, 24)[1] == 1
