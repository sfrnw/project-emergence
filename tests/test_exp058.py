"""Pre-data unit tests for EXP-058 and the companion Proposed Theorem.

Tests:
  1. Exact bijectivity, involution (K^2=Id, R^2=Id, F_{Vc}^2=Id), momentum-inversion
     time-reversal symmetry (R T_+^T R = T_-^T), mass & geodesic signed-current
     conservation (ISPG), and Ising bond-energy conservation (CF-Q2R) across tori,
     axial/diagonal Klein bottles, and random bipartite 4-regular graphs.
  2. Exact coordinate-free permutation equivariance under random vertex relabelings
     (A' = P A P^T) for BOTH ISPG (including irregular/ambiguous graphs) and CF-Q2R.
  3. Strict discrete Lieb-Robinson causal lightcone bound (d_G(v, v_0) > t => 0 damage)
     in BOTH forward and backward directions for ISPG and CF-Q2R.
  4. Theorem Parts 4-5 exact locks: dispersionless 2-particle parallel solitons,
     exact 6-half-step CF-Q2R square breathers + K_{2,3} congestion leakage test,
     chiral orientation obstruction on Klein bottles, and exact 3-way holonomy
     trichotomy across skewed tori, axial Klein (k=0 & k=1), and diagonal Klein.
  5. Source-code coordinate-free lock on EXP-058 dynamical kernels.
"""

from __future__ import annotations

import inspect
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-058"))

import run_exp058 as exp58


def _all_test_graphs() -> list[tuple[str, np.ndarray, bool]]:
    rng = np.random.default_rng(202658)
    return [
        ("torus-6-0-6", exp58.build_canonical_surface("torus", (6, 0, 6)), True),
        ("torus-12-5-3", exp58.build_canonical_surface("torus", (12, 5, 3)), True),
        ("axial-6-6-0", exp58.build_canonical_surface("axial", (6, 6, 0)), True),
        ("axial-7-6-1", exp58.build_canonical_surface("axial", (7, 6, 1)), True),
        ("diagonal-6-6-0", exp58.build_canonical_surface("diagonal", (6, 6, 0)), True),
        ("diagonal-16-3-0", exp58.build_canonical_surface("diagonal", (16, 3, 0)), True),
        ("bip-rrg4-36", exp58.sample_bip_rrg4(36, rng), False),
    ]


def test_exact_bijection_involution_and_conservation() -> None:
    rng = np.random.default_rng(101)
    for name, A, is_surf in _all_test_graphs():
        n = A.shape[0]
        ports = exp58.build_ispg_ports(A)
        rev, pair, active, p0 = ports["rev"], ports["pair"], ports["active"], ports["p0_local"]
        X0 = (rng.random((8, 4 * n)) < 0.5).astype(np.uint8)

        # Involution checks: K^2 = Id and R^2 = Id
        K1 = exp58.ispg_apply_K_batch(X0, pair, active, p0, scatter=True)
        K2 = exp58.ispg_apply_K_batch(K1, pair, active, p0, scatter=True)
        assert np.array_equal(K2, X0), f"{name}: K^2 != Id"
        assert np.array_equal(X0[:, rev][:, rev], X0), f"{name}: R^2 != Id"

        # Forward T=20 + Backward T=20 exact recovery, mass, and signed geodesic currents
        gammas, gbars, _ = exp58.geodesic_orbits_and_currents(ports)
        m0 = X0.sum(axis=1)
        c0 = [X0[:, g].sum(axis=1, dtype=np.int64) - X0[:, gb].sum(axis=1, dtype=np.int64) for g, gb in zip(gammas, gbars)]
        Xf = X0.copy()
        for _ in range(20):
            Xf = exp58.ispg_step_batch(Xf, rev, pair, active, p0, backward=False, scatter=True)
            assert np.array_equal(Xf.sum(axis=1), m0), f"{name}: ISPG mass changed"
            if is_surf:
                for cur0, g, gb in zip(c0, gammas, gbars):
                    cur1 = Xf[:, g].sum(axis=1, dtype=np.int64) - Xf[:, gb].sum(axis=1, dtype=np.int64)
                    assert np.array_equal(cur1, cur0), f"{name}: geodesic current changed"
        Xb = Xf.copy()
        for _ in range(20):
            Xb = exp58.ispg_step_batch(Xb, rev, pair, active, p0, backward=True, scatter=True)
        assert np.array_equal(Xb, X0), f"{name}: ISPG T_-^20 T_+^20 != Id"

        # Momentum-inversion time reversal: R T_+^20 R = T_-^20
        X_tr = X0[:, rev].copy()
        X_inv = X0.copy()
        for _ in range(20):
            X_tr = exp58.ispg_step_batch(X_tr, rev, pair, active, p0, backward=False, scatter=True)
            X_inv = exp58.ispg_step_batch(X_inv, rev, pair, active, p0, backward=True, scatter=True)
        assert np.array_equal(X_tr[:, rev], X_inv), f"{name}: R T_+^20 R != T_-^20"

        # CF-Q2R involution, reversibility, and Ising bond energy conservation
        color, _ = exp58.bfs_bipartition_and_dist(A)
        v0, v1 = (color == 0), (color == 1)
        S0 = (rng.random((8, n)) < 0.5).astype(np.uint8)
        assert np.array_equal(exp58.q2r_half_step_batch(exp58.q2r_half_step_batch(S0, A, v0), A, v0), S0)
        assert np.array_equal(exp58.q2r_half_step_batch(exp58.q2r_half_step_batch(S0, A, v1), A, v1), S0)
        E0 = exp58.ising_bond_energy_batch(S0, A)
        Sf = S0.copy()
        for t in range(20):
            Sf = exp58.q2r_half_step_batch(Sf, A, v0 if (t % 2 == 0) else v1)
            assert np.array_equal(exp58.ising_bond_energy_batch(Sf, A), E0), f"{name}: Q2R energy changed"
        Sb = Sf.copy()
        for t in range(19, -1, -1):
            Sb = exp58.q2r_half_step_batch(Sb, A, v0 if (t % 2 == 0) else v1)
        assert np.array_equal(Sb, S0), f"{name}: Q2R rewind failed"


def test_coordinate_free_permutation_equivariance() -> None:
    rng = np.random.default_rng(202)
    for name, A, _ in _all_test_graphs():
        n = A.shape[0]
        ports = exp58.build_ispg_ports(A)
        color, _ = exp58.bfs_bipartition_and_dist(A)

        for _ in range(3):
            perm = rng.permutation(n)
            inv_perm = np.argsort(perm)
            A_p = A[np.ix_(perm, perm)]
            ports_p = exp58.build_ispg_ports(A_p)
            arc_p = {(int(ports_p["tail"][i]), int(ports_p["owner"][i])): i for i in range(4 * n)}
            pmap = np.array([arc_p[(int(inv_perm[ports["tail"][i]]), int(inv_perm[ports["owner"][i]]))] for i in range(4 * n)])

            X0 = (rng.random((4, 4 * n)) < 0.5).astype(np.uint8)
            X0_p = np.empty_like(X0)
            X0_p[:, pmap] = X0
            Xa, Xb = X0.copy(), X0_p.copy()
            for _ in range(10):
                Xa = exp58.ispg_step_batch(Xa, ports["rev"], ports["pair"], ports["active"], ports["p0_local"], False, True)
                Xb = exp58.ispg_step_batch(Xb, ports_p["rev"], ports_p["pair"], ports_p["active"], ports_p["p0_local"], False, True)
            X_exp = np.empty_like(Xa)
            X_exp[:, pmap] = Xa
            assert np.array_equal(Xb, X_exp), f"{name}: ISPG permutation equivariance failed"

            # CF-Q2R anchored at source vertex src -> inv_perm[src]
            src = int(rng.integers(n))
            color_p, _ = exp58.bfs_bipartition_and_dist(A_p)
            v0_o = (color == color[src])
            v0_p = (color_p == color_p[int(inv_perm[src])])
            S0 = (rng.random((4, n)) < 0.5).astype(np.uint8)
            S0_p = np.empty_like(S0)
            S0_p[:, inv_perm] = S0
            Sa, Sb = S0.copy(), S0_p.copy()
            for t in range(10):
                Sa = exp58.q2r_half_step_batch(Sa, A, v0_o if (t % 2 == 0) else ~v0_o)
                Sb = exp58.q2r_half_step_batch(Sb, A_p, v0_p if (t % 2 == 0) else ~v0_p)
            S_exp = np.empty_like(Sa)
            S_exp[:, inv_perm] = Sa
            assert np.array_equal(Sb, S_exp), f"{name}: CF-Q2R permutation equivariance failed"

    # Also test irregular general graph equivariance using ispg_step_general
    G_irr = nx.karate_club_graph()
    A_irr = nx.to_numpy_array(G_irr, dtype=np.uint8)
    n_irr = A_irr.shape[0]
    perm = rng.permutation(n_irr)
    inv_perm = np.argsort(perm)
    A_irr_p = A_irr[np.ix_(perm, perm)]
    p1 = exp58.build_ispg_ports(A_irr)
    p2 = exp58.build_ispg_ports(A_irr_p)
    m_irr = int(p1["m_ports"])
    arc2 = {(int(p2["tail"][i]), int(p2["owner"][i])): i for i in range(m_irr)}
    pmap = np.array([arc2[(int(inv_perm[p1["tail"][i]]), int(inv_perm[p1["owner"][i]]))] for i in range(m_irr)])
    x0 = (rng.random(m_irr) < 0.5).astype(np.uint8)
    x0_p = np.empty_like(x0)
    x0_p[pmap] = x0
    xa, xb = x0.copy(), x0_p.copy()
    for _ in range(8):
        xa = exp58.ispg_step_general(xa, p1, False, True)
        xb = exp58.ispg_step_general(xb, p2, False, True)
    x_exp = np.empty_like(xa)
    x_exp[pmap] = xa
    assert np.array_equal(xb, x_exp), "General irregular graph ISPG permutation equivariance failed"
    for _ in range(8):
        xa = exp58.ispg_step_general(xa, p1, True, True)
    assert np.array_equal(xa, x0), "General irregular graph ISPG reversibility failed"


def test_strict_lieb_robinson_lightcone_bound() -> None:
    rng = np.random.default_rng(303)
    for name, A, _ in _all_test_graphs():
        n = A.shape[0]
        ports = exp58.build_ispg_ports(A)
        color, dist = exp58.bfs_bipartition_and_dist(A)
        rev, pair, active, p0 = ports["rev"], ports["pair"], ports["active"], ports["p0_local"]

        # ISPG forward AND backward lightcone bound
        for backward in (False, True):
            X0 = (rng.random((6, 4 * n)) < 0.5).astype(np.uint8)
            srcs = rng.integers(0, n, size=6)
            X1 = X0.copy()
            X1[np.arange(6), 4 * srcs] ^= 1
            Xa, Xb = X0.copy(), X1.copy()
            for t in range(1, 9):
                Xa = exp58.ispg_step_batch(Xa, rev, pair, active, p0, backward=backward, scatter=True)
                Xb = exp58.ispg_step_batch(Xb, rev, pair, active, p0, backward=backward, scatter=True)
                diff_v = (Xa != Xb).reshape(6, n, 4).any(axis=2)
                for bi in range(6):
                    dv = np.flatnonzero(diff_v[bi])
                    if len(dv) > 0:
                        assert int(dist[int(srcs[bi]), dv].max()) <= t, f"{name}: ISPG lightcone violated (bwd={backward})"

        # CF-Q2R lightcone bound
        S0 = (rng.random((6, n)) < 0.5).astype(np.uint8)
        srcs = rng.integers(0, n, size=6)
        S1 = S0.copy()
        S1[np.arange(6), srcs] ^= 1
        sub0 = (color[None, :] == color[srcs, None])
        Sa, Sb = S0.copy(), S1.copy()
        for t in range(1, 9):
            m = sub0 if ((t - 1) % 2 == 0) else ~sub0
            Sa = exp58.q2r_half_step_batch(Sa, A, m)
            Sb = exp58.q2r_half_step_batch(Sb, A, m)
            diff = Sa != Sb
            for bi in range(6):
                dv = np.flatnonzero(diff[bi])
                if len(dv) > 0:
                    assert int(dist[int(srcs[bi]), dv].max()) <= t, f"{name}: CF-Q2R lightcone violated"


def test_theorem_parts_4_and_5_solitons_breathers_and_trichotomy() -> None:
    expected = {
        "torus-6-0-6": (True, True, 0, 0.0, 0, 0),
        "torus-12-5-3": (True, True, 0, 0.0, 0, 0),
        "axial-6-6-0": (False, True, 0, 1.0 / 6.0, 48, 0),
        "axial-7-6-1": (False, True, 0, 1.0 / 6.0, 0, 56),
        "diagonal-6-6-0": (False, False, 6, 0.0, 0, 0),
        "diagonal-16-3-0": (False, False, 48, 0.0, 0, 0),
    }
    for name, A, is_surf in _all_test_graphs():
        if not is_surf:
            continue
        ports = exp58.build_ispg_ports(A)
        color, dist = exp58.bfs_bipartition_and_dist(A)
        assert float(ports["active"].mean()) == 1.0

        # Part 4(2): dispersionless parallel solitons
        sol = exp58.parallel_soliton_and_mobius_probe(A, ports, dist, ports["pair"], ports["active"], ports["p0_local"], True)
        assert sol["pair_coh_t4"] == 1.0 and sol["pair_coh_t12"] == 1.0
        assert int(sol["pair_collisions"]) == 0

        # Part 4(3): exact 6-half-step Q2R square breathers on ALL N intrinsic 4-cycles
        cycles4 = exp58.enumerate_4cycles(A, cap=250)
        assert len(cycles4) == A.shape[0]
        _, surv = exp58.test_q2r_breathers(A, color, cycles4)
        assert surv == 1.0

        # Part 5: exact orientation obstruction & 3-way holonomy trichotomy
        topo = exp58.intrinsic_orientability_and_foliation(A, ports)
        exp_or, exp_fb, exp_sx, exp_mob, exp_2x, exp_sw = expected[name]
        assert topo["orientable_intrinsic"] is exp_or
        assert topo["F_bip"] is exp_fb
        assert topo["self_cross"] == exp_sx
        assert abs(sol["mobius_frac"] - exp_mob) < 1e-12
        assert int(sol["period_2x_count"]) == exp_2x
        assert int(sol["swapped_count"]) == exp_sw

    # Part 4(3) converse: K_{2,3} congestion defect causes immediate 1-step breather leakage!
    # Build K_{4,4} (4-regular bipartite, every pair on same side has A^2 = 4 >= 3)
    G_k44 = nx.complete_bipartite_graph(4, 4)
    A_k44 = nx.to_numpy_array(G_k44, dtype=np.uint8)
    col_k44, _ = exp58.bfs_bipartition_and_dist(A_k44)
    c4_k44 = exp58.enumerate_4cycles(A_k44, cap=50)
    assert len(c4_k44) > 0
    _, surv_k44 = exp58.test_q2r_breathers(A_k44, col_k44, c4_k44)
    assert surv_k44 == 0.0, "K_{4,4} congestion defect must leak on step 1!"


def test_source_code_coordinate_free_lock() -> None:
    """Assert dynamical kernels contain zero external coordinate arrays or lattice rolls."""
    kernels = [
        exp58.build_ispg_ports,
        exp58.ispg_apply_K_batch,
        exp58.ispg_step_batch,
        exp58.ispg_step_general,
        exp58.q2r_half_step_batch,
        exp58.intrinsic_orientability_and_foliation,
    ]
    forbidden = ("np.roll", "Lx", "Ly", "grid_2d", "coords", "position", "a01_surface")
    for fn in kernels:
        src = inspect.getsource(fn)
        for tok in forbidden:
            assert tok not in src, f"Forbidden coordinate token {tok!r} in {fn.__name__}"
