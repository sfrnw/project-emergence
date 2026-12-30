"""Controls for EXP-073 without evaluation networks."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"experiments/EXP-073"))
import run_exp073 as e


def test_lattices():
    for q in e.SMALL+e.LARGE:
        A = e.diamond(*q)
        G = nx.from_numpy_array(A)
        assert len(A) == 2*np.prod(q) and (A.sum(1) == 4).all() and nx.is_connected(G) and nx.is_bipartite(G)
    assert np.allclose(e.shape(e.diamond(6, 6, 6))[1:], (5, 17, 41)) and np.allclose(e.shape(e.torus(12, 12))[1:], (5, 13, 25))


def test_schedule_scales_and_is_restored(monkeypatch):
    import run_exp048 as rule
    base, seen = rule.build_burgers_8w_schedule(), {}

    def fake(job):
        seen["steps"] = [q[2] for q in rule.build_burgers_8w_schedule()]
        return {}, job[9], job[10], None
    monkeypatch.setattr(rule, "_run_single_job", fake)
    for n in (64, 144):
        A, _, _, _ = e.grow((n, 0, np.random.SeedSequence(5), 7))
        assert len(A) == n and seen["steps"] == [q[2]*n//64 for q in base]
        assert rule.build_burgers_8w_schedule() == base


def planted(n, t0=.95, y=.8, u=.6):
    U = np.stack([u+.2*(e.T-t0)*(n/64)**.5]*3)
    return U, np.stack([y*np.log(n)+(e.T-t0)]*3)


def test_estimator_recovers_planted_values():
    (U0, X0), (U1, X1) = planted(64), planted(144)
    assert np.allclose(e.points(U0, X0, U1, X1, 144/64), [[.95, .8, .6]]*3, atol=1e-8)
    assert np.isnan(e.points(U1, X1, U0, X0, 64/144)).all()
    batch = e.points(np.stack([U0, U1]), np.stack([X0, X1]), np.stack([U1, U0]), np.stack([X1, X0]), 144/64)
    assert np.allclose(batch[0], [[.95, .8, .6]]*3) and np.isnan(batch[1]).all()


def test_gates_can_fail():
    est, twin = np.array([[1., .87, .60]]*3), np.array([[.8, .67, .42]]*3)
    solid = np.full((3, 4, 3, 3), .8)
    solid[..., 2] = .5
    good = e.judge(est, est-.02, solid, solid[1, 1], twin)
    assert good == dict(H114a=True, H114b=True)
    worse = solid.copy()
    worse[2, 3, 0, 1] = .86
    assert not e.judge(est, est-.02, worse, solid[1, 1], twin)["H114a"]
    assert not e.judge(est, est-.02, solid, np.array([[1, .8, .59]]*3), twin)["H114b"]
    lost = est.copy()
    lost[1] = np.nan
    assert not any(e.judge(lost, lost-.02, solid, solid[1, 1], twin).values())
    empty = np.full_like(twin, np.nan)
    assert e.judge(est, est-.02, solid, solid[1, 1], empty)["H114a"]


def test_repeated_shapes():
    rng = np.random.default_rng(1)
    A, B = e.torus(6, 6), e.torus(4, 9)
    order = rng.permutation(36)
    assert e.kinds([A, A[np.ix_(order, order)], B, B], []) == [0, 2]
    assert e.kinds([A, B], [B[np.ix_(order, order)]]) == [0]


def test_three_dimensions_differ_from_two():
    """A short run separates the two references at equal sizes."""
    rng, out = np.random.default_rng(4), []
    for a, b in ((e.torus(8, 8), e.torus(12, 12)), (e.diamond(2, 4, 4), e.diamond(3, 4, 6))):
        m = [np.array([[e.spins.chain(*e.spins.pack(A), r, e.spins.K[r]*t, 2000, 30000, 8, int(rng.integers(1, 2**62))) for t in e.T] for r in range(3)])[None]
             for A in (a, b)]
        out.append(e.pair(*m, 64, 144))
    assert (out[0][::2, 1] > out[1][::2, 1]+.05).all()
