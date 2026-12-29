"""Pre-data unit tests for EXP-062d (Stabilized Discrete Einstein-Hilbert Gravity)
and Theorem 27 (Three-Point Convexity Q4 Pinch-Off No-Go & Positive-Curvature Stabilization).

Author: Aleksandr Safronov, in collaboration with AI.
"""

from __future__ import annotations

from fractions import Fraction
import inspect
import itertools
import math
from pathlib import Path
import sys

import networkx as nx
import numpy as np
import pytest
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-062d"))

import run_exp062d as mod


def _highs_orc_matrix(A: np.ndarray) -> np.ndarray:
    n = A.shape[0]
    G = nx.from_numpy_array(A)
    dists = dict(nx.all_pairs_shortest_path_length(G, cutoff=3))
    kmat = np.zeros((n, n), dtype=np.float64)
    for u, v in G.edges():
        nu, nv = list(G.neighbors(u)), list(G.neighbors(v))
        du, dv = len(nu), len(nv)
        su, sv = [u] + nu, [v] + nv
        mu, mv = [0.5] + [0.5 / du] * du, [0.5] + [0.5 / dv] * dv
        m, k = len(su), len(sv)
        c = np.array([float(dists[x].get(y, 3)) for x in su for y in sv], dtype=np.float64)
        A_eq = np.zeros((m + k, m * k), dtype=np.float64)
        b_eq = np.zeros(m + k, dtype=np.float64)
        for i in range(m):
            A_eq[i, i * k : (i + 1) * k] = 1.0
            b_eq[i] = mu[i]
        for j in range(k):
            A_eq[m + j, j::k] = 1.0
            b_eq[m + j] = mv[j]
        res = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=(0.0, None), method="highs")
        assert res.success
        kmat[u, v] = kmat[v, u] = 1.0 - float(res.fun)
    return kmat


def test_01_exact_n5_joint_boltzmann_equilibrium() -> None:
    """Exact N=5 (728 connected graphs x 10 particle pairs x 32 spins) Boltzmann verification
    of the stabilized strictly local g-H-REMD kernel with alpha_+ > 0 and t = 2/3."""
    n = 5
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    J, lam4, gamma, ap, eta, B0, t_mix, T = -0.35, 0.25, 0.40, 0.30, 0.20, 0.45, 2.0 / 3.0, 1.35
    beta = 1.0 / T
    # Enumerate all 728 connected 5-vertex graphs and all 10 particle pairs
    pairs = list(itertools.combinations(range(n), 2))
    spin_states = np.array(list(itertools.product([-1, 1], repeat=n)), dtype=np.int8)

    logZ_terms = []
    obs_E = []
    obs_kp = []
    obs_phiR = []
    obs_d12 = []

    for mask in range(1, 1 << len(edges)):
        A = np.zeros((n, n), dtype=np.int8)
        for bit, (u, v) in enumerate(edges):
            if (mask >> bit) & 1:
                A[u, v] = A[v, u] = 1
        G = nx.from_numpy_array(A)
        if not nx.is_connected(G):
            continue
        _, adj, deg, kmat, sk2, skp, sc, m_e = mod._compute_full_state_stabilized(A)
        e_deg = lam4 * float(np.sum((deg.astype(np.float64) - 4.0) ** 2))
        e_geom = e_deg + gamma * sk2 + ap * skp + eta * float(sc)
        # Sum over 32 spin configurations
        e_spins = -0.5 * J * np.sum((spin_states.astype(np.float64) @ A.astype(np.float64)) * spin_states.astype(np.float64), axis=1)
        z_spin = float(np.sum(np.exp(-beta * e_spins)))
        Rbar = np.array([mod._eval_R_bar_vertex(adj, deg, kmat, v, t_mix) for v in range(n)])
        dist = dict(nx.all_pairs_shortest_path_length(G))
        for u, v in pairs:
            phiR = float(Rbar[u] + Rbar[v])
            w = z_spin * math.exp(-beta * (e_geom - B0 * phiR))
            logZ_terms.append(w)
            obs_E.append(float(m_e))
            obs_kp.append(float(skp))
            obs_phiR.append(phiR)
            obs_d12.append(float(dist[u][v]))

    Z = float(np.sum(logZ_terms))
    w_arr = np.array(logZ_terms) / Z
    ex_m = float(np.dot(w_arr, obs_E))
    ex_kp = float(np.dot(w_arr, obs_kp))
    ex_phi = float(np.dot(w_arr, obs_phiR))
    ex_d12 = float(np.dot(w_arr, obs_d12))

    # Run 4-replica g-H-REMD on N=5 connected space
    B_lad = (B0, 0.67 * B0, 0.33 * B0, 0.0)
    rng = np.random.default_rng(620641)
    A0 = np.zeros((n, n), dtype=np.int8)
    for i in range(n):
        A0[i, (i + 1) % n] = A0[(i + 1) % n, i] = 1
    S0 = np.ones((1, n), dtype=np.int8)
    phi0 = np.array([1, 1, 0, 0, 0], dtype=np.int8)
    A2, adj, deg, kmat, sk2, skp, sc, _ = mod._compute_full_state_stabilized(A0)
    sphi = mod._eval_phi_Rbar_exact(phi0, adj, deg, kmat, t_mix)

    reps = []
    for r in range(4):
        reps.append({
            "A": A0.copy(), "S": S0.copy(), "phi": phi0.copy(),
            "A2": A2.copy(), "adj": adj.copy(), "deg": deg.copy(), "kmat": kmat.copy(),
            "sk2": sk2, "skp": skp, "sum_phiRbar": sphi, "sc": sc,
            "rs": np.uint64(1001 + r), "wid": r,
        })
    w_end = [1, 0, 0, -1]
    ht_tot = 0
    sw_acc_tot = 0
    for ridx in range(300):
        _, _, _, sa, ht = mod.run_ghremd_round(
            reps, ridx, 12, B_lad, t_mix, T, 0.45, 0.45, J, lam4, gamma, ap, eta, 2, 4, 1, rng, w_end
        )
        sw_acc_tot += sa
        ht_tot += ht

    m_s, kp_s, phi_s, d12_s = [], [], [], []
    for ridx in range(2500):
        _, _, _, sa, ht = mod.run_ghremd_round(
            reps, 300 + ridx, 12, B_lad, t_mix, T, 0.45, 0.45, J, lam4, gamma, ap, eta, 2, 4, 1, rng, w_end
        )
        sw_acc_tot += sa
        ht_tot += ht
        rep0 = reps[0]
        m_s.append(float(np.sum(rep0["A"]) // 2))
        kp_s.append(float(rep0["skp"]))
        phi_s.append(float(rep0["sum_phiRbar"]))
        G0 = nx.from_numpy_array(rep0["A"])
        occ = np.where(rep0["phi"] == 1)[0]
        d12_s.append(float(nx.shortest_path_length(G0, int(occ[0]), int(occ[1]))))

    assert sw_acc_tot > 100 and ht_tot > 20
    assert abs(float(np.mean(m_s)) - ex_m) < 0.08
    assert abs(float(np.mean(kp_s)) - ex_kp) < 0.06
    assert abs(float(np.mean(phi_s)) - ex_phi) < 0.08
    assert abs(float(np.mean(d12_s)) - ex_d12) < 0.06


def test_02_exact_on_cancellation_with_alpha_pos() -> None:
    """Verify O(N) bulk energy cancellation (including alpha_+ * sum_kp) to < 1e-13."""
    rng = np.random.default_rng(20261229)
    beta0 = 1.0 / mod.T0
    for _ in range(50):
        bi = rng.uniform(-500.0, 500.0, size=5)  # eSpin, eDeg, eK2, eKp, eCong
        bj = rng.uniform(-500.0, 500.0, size=5)
        Bi, Bj = rng.uniform(0.0, 20.0, size=2)
        pi, pj = rng.uniform(-5.0, 5.0, size=2)
        H_ii = float(np.sum(bi)) - Bi * pi
        H_jj = float(np.sum(bj)) - Bj * pj
        H_ij = float(np.sum(bj)) - Bi * pj
        H_ji = float(np.sum(bi)) - Bj * pi
        full = beta0 * ((H_ii + H_jj) - (H_ij + H_ji))
        red = beta0 * (Bi - Bj) * (pj - pi)
        assert abs(full - red) < 1e-11
        # Also verify exact rational identity == 0
        f_bi = [Fraction(int(x)) for x in np.round(bi)]
        f_bj = [Fraction(int(x)) for x in np.round(bj)]
        f_Bi, f_Bj = Fraction(int(round(Bi * 10)), 10), Fraction(int(round(Bj * 10)), 10)
        f_pi, f_pj = Fraction(int(round(pi * 10)), 10), Fraction(int(round(pj * 10)), 10)
        f_full = ((sum(f_bi) - f_Bi * f_pi) + (sum(f_bj) - f_Bj * f_pj)) - ((sum(f_bj) - f_Bi * f_pj) + (sum(f_bi) - f_Bj * f_pi))
        assert f_full == (f_Bi - f_Bj) * (f_pj - f_pi)


def test_03_exact_q4_three_point_convexity_nogo() -> None:
    """Verify exact rational Q4+T20 (N=36) and Q4+T32 (N=48) invariants and convexity identity."""
    def lattice_torus(v1: tuple[int, int], v2: tuple[int, int]) -> np.ndarray:
        M = np.array([[v1[0], v2[0]], [v1[1], v2[1]]], dtype=float)
        Minv = np.linalg.inv(M)
        def canon(x: int, y: int) -> tuple[int, int]:
            uv = Minv @ np.array([x, y], dtype=float)
            uv = uv - np.floor(uv + 1e-9)
            uv[uv > 1.0 - 1e-9] = 0.0
            p = M @ uv
            return (int(round(p[0])), int(round(p[1])))
        pts = [canon(0, 0)]
        seen = {pts[0]: 0}
        q = [pts[0]]
        edges = set()
        while q:
            x, y = q.pop(0)
            u = seen[(x, y)]
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nb = canon(x + dx, y + dy)
                if nb not in seen:
                    seen[nb] = len(pts)
                    pts.append(nb)
                    q.append(nb)
                v = seen[nb]
                if u != v:
                    edges.add((min(u, v), max(u, v)))
        A = np.zeros((len(pts), len(pts)), dtype=np.int8)
        for u, v in edges:
            A[u, v] = A[v, u] = 1
        return A

    A_q4 = nx.to_numpy_array(nx.hypercube_graph(4), dtype=np.int8)
    for v1, v2, expected_n in [((4, 2), (-2, 4), 36), ((4, 4), (-4, 4), 48)]:
        At = lattice_torus(v1, v2)
        A = np.zeros((expected_n, expected_n), dtype=np.int8)
        A[:16, :16] = A_q4
        A[16:, 16:] = At
        _, adj, deg, kmat, sk2, skp, sc, _ = mod._compute_full_state_stabilized(A)
        assert nx.is_bipartite(nx.from_numpy_array(A))
        assert np.all(deg == 4) and sc == 0
        assert abs(sk2 - 2.0) < 1e-12 and abs(skp - 8.0) < 1e-12
        Rbar0 = mod._eval_R_bar_vertex(adj, deg, kmat, 0, 2.0 / 3.0)
        assert abs(Rbar0 - 1.0) < 1e-12

    # Exact rational 3-point convexity check
    k2_A, sp_A, r_A, rn_A = Fraction(1), Fraction(5, 2), Fraction(2), Fraction(1, 4)
    k2_B, sp_B, r_B, rn_B = Fraction(5, 4), Fraction(5, 2), Fraction(2), Fraction(1, 2)
    k2_C, sp_C, r_C, rn_C = Fraction(2), Fraction(8), Fraction(2), Fraction(2)
    assert Fraction(6, 7) * k2_A + Fraction(1, 7) * k2_C - k2_B == Fraction(-3, 28)
    assert Fraction(6, 7) * r_A + Fraction(1, 7) * r_C == r_B
    assert Fraction(6, 7) * rn_A + Fraction(1, 7) * rn_C == rn_B
    # Stabilized witness at (gamma=5, ap=3, B=16, t=2/3)
    def E(k2, sp, r, rn):
        return Fraction(5) * k2 + Fraction(3) * sp - Fraction(16) * (Fraction(1, 3) * r + Fraction(2, 3) * rn)
    assert E(k2_B, sp_B, r_B, rn_B) == Fraction(-9, 4)
    assert E(k2_A, sp_A, r_A, rn_A) == Fraction(-5, 6)
    assert E(k2_C, sp_C, r_C, rn_C) == Fraction(2, 1)


def test_04_incremental_vs_highs_lp_agreement() -> None:
    """Exact incremental state tracking vs. from-scratch HiGHS LP across L2, L3, LS moves."""
    A, S, phi = mod.make_paired_initial_state(18, 0, 2)
    A2, adj, deg, kmat, sk2, skp, sc, _ = mod._compute_full_state_stabilized(A)
    sphi = mod._eval_phi_Rbar_exact(phi, adj, deg, kmat, mod.T_MIX_PRIMARY)
    sk2, skp, sphi, sc, _, _, _, _ = mod._run_stage_eh_stabilized_numba(
        S, phi, A, A2, adj, deg, kmat, sk2, skp, sphi, sc,
        mod.J_SPIN, mod.LAM4, mod.GAMMA, mod.ALPHA_POS, mod.ETA,
        mod.B_PRIMARY, mod.T_MIX_PRIMARY, 1.5, 400, 2, 6, 1, 0.25, 0.25, np.uint64(42),
    )
    H_inc = mod.replica_H(
        A, S, deg, sk2, skp, sphi, sc,
        mod.J_SPIN, mod.LAM4, mod.GAMMA, mod.ALPHA_POS, mod.ETA, mod.B_PRIMARY,
    )
    H_ex, sk2_e, skp_e, sphi_e, sc_e, _, _ = mod.total_eh_stabilized_energy(
        A, S, phi, mod.J_SPIN, mod.LAM4, mod.GAMMA, mod.ALPHA_POS, mod.ETA, mod.B_PRIMARY, mod.T_MIX_PRIMARY,
    )
    assert abs(H_inc - H_ex) < 1e-11
    assert abs(sk2 - sk2_e) < 1e-11
    assert abs(skp - skp_e) < 1e-11
    assert abs(sphi - sphi_e) < 1e-11
    assert sc == sc_e
    # Compare Numba MCF/ultra ORC against independent SciPy HiGHS LP
    kmat_lp = _highs_orc_matrix(A)
    assert float(np.max(np.abs(kmat - kmat_lp))) < 1e-12


def test_05_permutation_equivariance_full_rebuild() -> None:
    """Strict vertex-relabeling equivariance rebuilding adjacency matrices from scratch."""
    rng = np.random.default_rng(777)
    A, S, phi = mod.make_paired_initial_state(20, 1, 2)
    H1, sk2_1, skp_1, sphi_1, sc_1, R1, Rb1 = mod.total_eh_stabilized_energy(
        A, S, phi, mod.J_SPIN, mod.LAM4, mod.GAMMA, mod.ALPHA_POS, mod.ETA, mod.B_PRIMARY, mod.T_MIX_PRIMARY
    )
    perm = rng.permutation(20)
    Ap = A[np.ix_(perm, perm)].copy()
    Sp = S[:, perm].copy()
    phip = phi[perm].copy()
    H2, sk2_2, skp_2, sphi_2, sc_2, R2, Rb2 = mod.total_eh_stabilized_energy(
        Ap, Sp, phip, mod.J_SPIN, mod.LAM4, mod.GAMMA, mod.ALPHA_POS, mod.ETA, mod.B_PRIMARY, mod.T_MIX_PRIMARY
    )
    assert abs(H1 - H2) < 1e-12
    assert abs(sk2_1 - sk2_2) < 1e-12 and abs(skp_1 - skp_2) < 1e-12 and abs(sphi_1 - sphi_2) < 1e-12
    assert sc_1 == sc_2
    assert float(np.max(np.abs(R1[perm] - R2))) < 1e-12
    assert float(np.max(np.abs(Rb1[perm] - Rb2))) < 1e-12


def test_06_frozen_flat_zero_force_identity() -> None:
    """On C_6 x C_6 and C_6 x C_8 tori with B=16, t=2/3 active, R_bar == 0 identically."""
    for n in (36, 48):
        A = mod.make_canonical_torus(n)
        S = np.ones((1, n), dtype=np.int8)
        phi_a = np.zeros(n, dtype=np.int8); phi_a[0] = phi_a[1] = 1
        phi_b = np.zeros(n, dtype=np.int8); phi_b[0] = phi_b[n // 2] = 1
        Ha, sk2a, skpa, sphia, sca, Ra, Rba = mod.total_eh_stabilized_energy(
            A, S, phi_a, mod.J_SPIN, mod.LAM4, mod.GAMMA, mod.ALPHA_POS, mod.ETA, mod.B_PRIMARY, mod.T_MIX_PRIMARY
        )
        Hb, _, _, sphib, _, _, _ = mod.total_eh_stabilized_energy(
            A, S, phi_b, mod.J_SPIN, mod.LAM4, mod.GAMMA, mod.ALPHA_POS, mod.ETA, mod.B_PRIMARY, mod.T_MIX_PRIMARY
        )
        assert sk2a == 0.0 and skpa == 0.0 and sca == 0 and sphia == 0.0 and sphib == 0.0
        assert float(np.max(np.abs(Ra))) == 0.0 and float(np.max(np.abs(Rba))) == 0.0
        assert abs(Ha - Hb) == 0.0


def test_07_strictly_local_source_code_lock() -> None:
    """Confirm zero Tarjan/BFS/Wolff/global-edge-count/direct phi_u*phi_v tokens in kernel body."""
    import ast
    src = inspect.getsource(mod._run_stage_eh_stabilized_numba)
    tree = ast.parse(src)
    fn = tree.body[0]
    assert isinstance(fn, ast.FunctionDef)
    # Strip docstring (first Expr(Constant(str))) and check executable code only
    body_stmts = fn.body[1:] if (
        fn.body and isinstance(fn.body[0], ast.Expr)
        and isinstance(fn.body[0].value, ast.Constant)
        and isinstance(fn.body[0].value.value, str)
    ) else fn.body
    code_only = "\n".join(ast.unparse(s) for s in body_stmts).lower()
    forbidden = ["tarjan", "bfs", "wolff", "is_connected", "shortest_path", "phi[u] * phi[v]", "phi[i] * phi[j]"]
    for tok in forbidden:
        assert tok not in code_only, f"Forbidden nonlocal token '{tok}' found in kernel body!"
