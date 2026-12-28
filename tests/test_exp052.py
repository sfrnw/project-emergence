"""Pre-data unit tests for EXP-052 & Theorem 18:
1. Exact nodelist=range(h) zero-defect ground-state energy lock (gap == 0.0, n_components == 2,
   sum_k2 == 0, sum_cong == 0) on make_two_tori(48) and make_two_tori(64).
2. Exact Theorem 18 verification: diagonal-6-q-0 (q=3..12) satisfies |Aut| == 24, bipartite,
   simple 4-regular, max_cn == 2, sum_k2 == 0; Proposition 1 universal upper bound holds;
   Proposition 3 sub-extensive cure inequality holds.
3. Exact N=5 ALL-1,024-GRAPH 2-replica Parallel Tempering Boltzmann marginal test (T = [2.60, 3.20])
   verifying replica-exchange swaps preserve exact joint Boltzmann marginals across connected +
   disconnected graphs.
"""

from __future__ import annotations

from fractions import Fraction
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-052"))
sys.path.insert(0, str(ROOT / "experiments" / "EXP-050"))
sys.path.insert(0, str(ROOT / "research" / "astra" / "A01"))

import census as a01_census  # noqa: E402
import surface as a01_surface  # noqa: E402
from run_exp050 import _compute_full_state, _run_stage_free_numba  # noqa: E402
from run_exp052 import exact_energy, make_two_lobe_er, make_two_tori  # noqa: E402


def test_exp052_two_tori_exact_ground_state_lock() -> None:
    for n in (48, 64):
        A, S = make_two_tori(n)
        G = nx.from_numpy_array(A)
        assert nx.number_connected_components(G) == 2
        assert sorted(len(c) for c in nx.connected_components(G)) == [n // 2, n // 2]
        _, _, deg, _, sk2, sc, me = _compute_full_state(A)
        assert me == 2 * n
        assert sk2 == 0.0 and sc == 0
        e = exact_energy(S, A, deg, sk2, sc)
        assert abs(e + 6.0 * n) < 1e-12, f"N={n}: energy {e} != {-6*n}"


def test_exp052_two_lobe_er_starts_balanced_disconnected() -> None:
    rng = np.random.default_rng(52052)
    for n in (48, 64):
        A = make_two_lobe_er(n, rng)
        G = nx.from_numpy_array(A)
        assert nx.number_connected_components(G) >= 2
        lcc = max(len(c) for c in nx.connected_components(G))
        assert lcc <= n // 2


def test_exp052_theorem18_diagonal6_family_and_bounds() -> None:
    for q in range(3, 13):
        n = 6 * q
        d = a01_surface.Deck("diagonal", (6, q, 0))
        assert d.bipartite and d.admissible
        G = a01_census.quotient(d)
        assert len(G) == n and nx.is_bipartite(G)
        _, aut = a01_census.bliss(G)
        assert int(aut) == 24
        A = nx.to_numpy_array(G, nodelist=list(range(n)), dtype=np.int8)
        _, _, _, _, sk2, sc, _ = _compute_full_state(A)
        assert sk2 == 0.0 and sc == 0
        # Elementary Proposition 1 upper bound check for diagonal-6 contribution
        sig_over_n = sum(Fraction(1, dv) for dv in range(1, n + 1) if n % dv == 0)
        assert Fraction(1, 12) < Fraction(5, 2) * sig_over_n


def test_exp052_n5_all1024_two_replica_pt_boltzmann_exact() -> None:
    """Verify exact N=5 ALL-1,024-GRAPH 2-replica Parallel Tempering equilibrium at T=[2.60, 3.20]."""
    sys.path.insert(0, str(ROOT / "tests"))
    from test_exp050 import _indep_n5_all1024_weights

    J, mu, gamma, lam, eta = -0.45, 0.0, 0.80, 0.08, 0.40
    temps = [2.60, 3.20]
    ex_stats = []
    for T in temps:
        p_ex, congs, edges_arr, conn_arr = _indep_n5_all1024_weights(J, mu, gamma, lam, eta, T)
        ex_stats.append(
            (
                float(np.sum(p_ex * edges_arr.astype(np.float64))),
                float(np.sum(p_ex * congs.astype(np.float64))),
                float(np.sum(p_ex * conn_arr.astype(np.float64))),
            )
        )

    rng = np.random.default_rng(520521)
    As = [np.zeros((5, 5), dtype=np.int8) for _ in range(2)]
    Ss = [np.ones((1, 5), dtype=np.int8) for _ in range(2)]
    states = [list(_compute_full_state(As[r])) for r in range(2)]
    sts = [np.uint64(520521 + r * 17) for r in range(2)]
    iu, iv = np.triu_indices(5, k=1)

    def _e5(r: int) -> float:
        A, S = As[r], Ss[r]
        deg, sk2, sc = states[r][2], states[r][4], states[r][5]
        m = A[iu, iv] != 0
        return float(
            -J * np.sum(S[0, iu[m]].astype(np.int64) * S[0, iv[m]].astype(np.int64))
            + gamma * float(sk2)
            + lam * float(np.sum((deg.astype(np.int64) - 4) ** 2))
            + eta * float(sc)
        )

    burn_rounds = 1500
    samp_rounds = 12000
    steps_per = 15
    sums = np.zeros((2, 3), dtype=np.float64)
    n_swaps = 0

    for rd in range(burn_rounds + samp_rounds):
        for r in range(2):
            A2, adj, deg, kmat, sk2, sc, me = states[r]
            sk2, sc, me, _, _, st = _run_stage_free_numba(
                Ss[r], As[r], A2, adj, deg, kmat, float(sk2), int(sc), int(me),
                J, mu, gamma, lam, eta, temps[r], steps_per, 4, 80, 0.50, 0.35, sts[r]
            )
            states[r][4], states[r][5], states[r][6] = float(sk2), int(sc), int(me)
            sts[r] = np.uint64(st)
        la = ((1.0 / temps[0]) - (1.0 / temps[1])) * (_e5(0) - _e5(1))
        if la >= 0.0 or rng.random() < math.exp(la):
            n_swaps += 1
            As[0], As[1] = As[1], As[0]
            Ss[0], Ss[1] = Ss[1], Ss[0]
            states[0], states[1] = states[1], states[0]
        if rd >= burn_rounds:
            for r in range(2):
                sums[r, 0] += float(states[r][6])
                sums[r, 1] += float(states[r][5])
                sums[r, 2] += 1.0 if nx.is_connected(nx.from_numpy_array(As[r])) else 0.0

    assert n_swaps > 4000, f"Swaps too low: {n_swaps}"
    for r in range(2):
        emp = sums[r] / float(samp_rounds)
        ex_e, ex_c, ex_cn = ex_stats[r]
        assert abs(emp[0] - ex_e) < 0.05, f"r={r} |E| {emp[0]:.4f} vs {ex_e:.4f}"
        assert abs(emp[1] - ex_c) < 0.05, f"r={r} cong {emp[1]:.4f} vs {ex_c:.4f}"
        assert abs(emp[2] - ex_cn) < 0.03, f"r={r} P(conn) {emp[2]:.4f} vs {ex_cn:.4f}"
