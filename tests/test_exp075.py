"""Controls for EXP-075 on small networks and planted times."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np
from scipy.stats import CensoredData, logrank

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"experiments/EXP-075"))
import run_exp075 as e


def test_plan():
    jobs = e.plan()
    assert len(jobs) == 96 and len({np.random.default_rng(q[3]).random() for q in jobs}) == 96
    start = {a: [np.random.default_rng(q[2]).random() for q in jobs if q[0] == a] for a in e.ARMS}
    assert start["moving"] == start["fixed"] and len(set(start["moving"]+start["large"])) == 60


def test_fixed_signs_stay_and_state_is_exact():
    for fixed in (True, False):
        net = e.Growth(36, np.random.SeedSequence(3), np.random.SeedSequence(4), fixed)
        signs, links = net.S.copy(), net.A.copy()
        net.run(4.5, 997, .5, .35)
        assert (links != net.A).any() and nx.is_connected(nx.from_numpy_array(net.A))
        assert (signs == net.S).all() == fixed
        if fixed:
            assert net.S.sum() == 0
        A2, _, deg, k, k2, c = net.law._compute_full_state(net.A)
        assert (A2 == net.A2).all() and (deg == net.deg).all() and abs(k-net.k).max() < 1e-12 and abs(k2-net.k2) < 1e-9 and c == net.c


def test_blocks_follow_the_same_path_when_repeated():
    a, b = (e.Growth(36, np.random.SeedSequence(5), np.random.SeedSequence(6), False) for _ in range(2))
    for net in (a, b):
        for _ in range(3):
            net.run(e.T, 5000)
    assert (a.A == b.A).all() and (a.S == b.S).all()


def test_rate_and_logrank():
    k, low, high = e.rate([10_000_000, -1, 30_000_000], 60_000_000)
    assert abs(k-.02) < 1e-15 and low < .02 < high
    assert e.rate([-1]*4, 25_000_000)[0] == 0 and abs(e.rate([-1]*4, 25_000_000)[2]-3.6889/100) < 1e-5
    rng = np.random.default_rng(2)
    x, y = (np.minimum(rng.integers(1, q, 40), 100) for q in (150, 300))
    # Ties between arms are included. SciPy serves as the reference.
    data = [CensoredData.right_censored(q, q >= 100) for q in (x, y)]
    assert abs(e.logrank([int(t) if t < 100 else -1 for t in x], [int(t) if t < 100 else -1 for t in y], 99)-logrank(*data).pvalue) < 1e-10


def test_gates():
    times = dict(moving=[5]*4+[-1]*32, fixed=[5]*4+[-1]*32, large=[5]+[-1]*23)
    calm = [np.zeros(100)]*9
    assert all(e.judge(times, calm)[q] for q in ("H116a", "H116b", "H116c", "H116d"))
    assert not e.judge(dict(times, moving=[5]*3+[-1]*33), calm)["H116a"] and not e.judge(dict(times, fixed=[-1]*36), calm)["H116b"]
    assert not e.judge(dict(times, large=[-1]*24), calm)["H116c"]
    assert not e.judge(times, calm[:7]+[np.full(100, .03)]*2)["H116d"] and not e.judge(times, calm[:4])["H116d"]
