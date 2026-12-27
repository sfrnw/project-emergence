"""Unit tests for EXP-038:
1. Exact N=4 coupled Boltzmann detailed balance at gentle eta=0.50 + exact AF Wolff across all 38 connected graphs.
2. Regression checks for the two patched Proof #12 (ricci_flat_quantization_and_k23_nonmanifolds.md) Proof item 3 bounds:
   - Exact bal_cut(C_{2L}[2K_1]) == 8 including the c=1 contiguous split-layer block cut >= 10,
   - Exact lazy-walk return probability prefactor 1/(2*sqrt(pi*t)) on C_{2L}[2K_1] at L=200, t=100.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "EXP-038"))

from run_exp038 import (  # noqa: E402
    _compute_full_state,
    _is_connected_numba,
    _run_stage_numba,
    compute_balanced_cuts,
)


def test_exp038_gentle_eta05_exact_boltzmann_n4() -> None:
    """Verify exact detailed balance of _run_stage_numba across all 38 connected N=4 graphs
    at gentle eta=0.50 with AF Wolff cluster flips."""
    n = 4
    J, gamma, lam, eta, T = -1.20, 2.0, 0.70, 0.50, 1.50
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    bits = ((np.arange(1 << n)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    spins_all = 2 * bits - 1

    weights, m_vals, sk2_vals = [], [], []
    for g_idx in range(64):
        A = np.zeros((n, n), dtype=np.int8)
        for bk, (u, v) in enumerate(pairs):
            if (g_idx >> bk) & 1:
                A[u, v] = A[v, u] = 1
        if not _is_connected_numba(A):
            continue
        _, deg_g, _, sk2, sc = _compute_full_state(A)
        e_sp = 0.5 * np.sum((spins_all @ A.astype(np.float64)) * spins_all, axis=1)
        Z1 = float(np.sum(np.exp((J / T) * e_sp)))
        h_top = gamma * sk2 + lam * float(np.sum((deg_g - 4) ** 2)) + eta * float(sc)
        weights.append(Z1 * math.exp(-h_top / T))
        m_vals.append(int(A.sum()) // 2)
        sk2_vals.append(sk2)

    assert len(weights) == 38
    p = np.array(weights) / np.sum(weights)
    ex_m = float(np.sum(p * np.array(m_vals)))
    ex_k = float(np.sum(p * np.array(sk2_vals)))

    A = np.zeros((n, n), dtype=np.int8)
    A[0, 1] = A[1, 0] = A[1, 2] = A[2, 1] = A[2, 3] = A[3, 2] = 1
    S = np.ones((1, n), dtype=np.int8)
    A2, deg, kmat, sk2, sc = _compute_full_state(A)
    st = np.uint64(3803899)
    sk2, sc, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 4000, 4, 5, st)

    n_samp = 5000
    ms = np.empty(n_samp)
    sk2s = np.empty(n_samp)
    for k in range(n_samp):
        sk2, sc, _, _, st = _run_stage_numba(S, A, A2, deg, kmat, sk2, sc, J, gamma, lam, eta, T, 4, 4, 5, np.uint64(st))
        ms[k] = int(A.sum()) // 2
        sk2s[k] = sk2

    assert abs(float(np.mean(ms)) - ex_m) < 0.04
    assert abs(float(np.mean(sk2s)) - ex_k) < 0.04


def test_exp038_patched_prop3_bal_cut_and_lazy_walk_prefactor() -> None:
    """Lock both Role 6 EXP-036 Proof item 3 fixes in ricci_flat_quantization_and_k23_nonmanifolds.md:
    (1) exact bal_cut == 8 on C_{2L}[2K_1] with c=1 contiguous split-layer block cut == 10 >= 8,
    (2) exact lazy-walk return probability P_{G_{2L}}(t) ~ 1 / (2 * sqrt(pi * t))."""
    # Check all balanced layer vectors s in {0,1,2}^6 with sum(s)=6 on G_6 = C_6[2K_1]
    min_cut = 10**9
    for mask in range(3**6):
        s = [(mask // (3**i)) % 3 for i in range(6)]
        if sum(s) != 6:
            continue
        cut = sum(s[i] * (2 - s[(i + 1) % 6]) + (2 - s[i]) * s[(i + 1) % 6] for i in range(6))
        if cut < min_cut:
            min_cut = cut
    assert min_cut == 8
    # Explicit c=1 contiguous split block (2,2,1,1,0,0): split-incident=6 + homogeneous (2,0)=4 -> 10
    s_c1 = [2, 2, 1, 1, 0, 0]
    cut_c1 = sum(s_c1[i] * (2 - s_c1[(i + 1) % 6]) + (2 - s_c1[i]) * s_c1[(i + 1) % 6] for i in range(6))
    assert cut_c1 == 10

    # Lazy-walk return probability on C_{400}[2K_1] (L=200) at t=100: P = 0.5*P_{C_400}(100) + 0.5*(0.5)^100
    m = 400
    t = 100
    k = np.arange(m, dtype=np.float64)
    evals_c = 0.5 + 0.5 * np.cos(2.0 * math.pi * k / float(m))
    P_exact = 0.5 * float(np.mean(evals_c ** t)) + 0.5 * (0.5 ** t)
    asymp = 1.0 / (2.0 * math.sqrt(math.pi * float(t)))
    assert abs(P_exact - asymp) / asymp < 0.005
