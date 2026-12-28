"""Pre-data correctness & detailed-balance unit tests for EXP-047."""

from __future__ import annotations

import importlib.util
import math
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("run_exp047_mod", ROOT / "experiments" / "EXP-047" / "run_exp047.py")
assert _spec is not None and _spec.loader is not None
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def _make_torus_6x6() -> np.ndarray:
    adj = np.zeros((36, 36), dtype=np.uint8)
    for r in range(6):
        for c in range(6):
            u = r * 6 + c
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                v = ((r + dr) % 6) * 6 + ((c + dc) % 6)
                adj[u, v] = 1
    return adj


def test_blind_af_heatbath_unpermutation_recovery():
    """Verify blind AF heat-bath recovery achieves F1 >= 0.97 and rho_S >= 0.97 under random relabeling."""
    adj = _make_torus_6x6()
    dist = mod.all_pairs_dist(adj)
    rng = np.random.default_rng(202647)
    perm = rng.permutation(36).astype(np.int32)
    adj_p = mod.permute_adj(adj, perm)
    ptr_p, nbr_p = mod.adj_to_csr(adj_p)
    spins = mod._af_heatbath_samples_numba(ptr_p, nbr_p, mod.BETA_PART_A, 400, 16000, 6, np.uint64(1234567))
    adj_hat_p = mod.blind_precision_bonferroni_graph(spins, alpha=0.05)
    adj_hat = mod.unpermute_adjacency(adj_hat_p, perm)
    ev = mod.evaluate_inferred_graph(adj_hat, adj, dist)
    assert ev["connected"] is True
    assert ev["f1"] >= 0.97, f"Expected F1 >= 0.97, got {ev['f1']}"
    assert ev["rho_s"] >= 0.97, f"Expected rho_S >= 0.97, got {ev['rho_s']}"


def test_general_degree_af_heatbath_and_fm_wolff_exact_boltzmann():
    """Verify exact Boltzmann distribution of BOTH AF heat-bath (J=-1) and FM Wolff (J=+1)
    on a non-regular non-bipartite 5-vertex graph with a triangle (degrees 2,3,4).
    """
    edges = [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 0), (1, 4)]
    adj = np.zeros((5, 5), dtype=np.uint8)
    for u, v in edges:
        adj[u, v] = adj[v, u] = 1
    ptr, nbr = mod.adj_to_csr(adj)
    beta = 0.40

    # Exact enumeration over all 2^5 = 32 spin configurations
    e_af_num, e_fm_num, m2_fm_num, z_af, z_fm = 0.0, 0.0, 0.0, 0.0, 0.0
    for mask in range(32):
        s = np.array([1 if (mask >> i) & 1 else -1 for i in range(5)], dtype=np.int8)
        sum_sisj = sum(int(s[u]) * int(s[v]) for u, v in edges)
        e_af = float(sum_sisj)       # H_AF = + sum s_i s_j (J = -1)
        e_fm = float(-sum_sisj)      # H_FM = - sum s_i s_j (J = +1)
        w_af = math.exp(-beta * e_af)
        w_fm = math.exp(-beta * e_fm)
        z_af += w_af
        z_fm += w_fm
        e_af_num += w_af * e_af
        e_fm_num += w_fm * e_fm
        m2_fm_num += w_fm * float((s.mean()) ** 2)

    exact_e_af = e_af_num / z_af
    exact_e_fm = e_fm_num / z_fm
    exact_m2_fm = m2_fm_num / z_fm

    sp_af = mod._af_heatbath_samples_numba(ptr, nbr, beta, 500, 40000, 4, np.uint64(9876543))
    emp_e_af = float(np.mean([sum(int(row[u]) * int(row[v]) for u, v in edges) for row in sp_af]))
    assert abs(emp_e_af - exact_e_af) < 0.04, f"AF heat-bath E mismatch: {emp_e_af} vs {exact_e_af}"

    sp_fm = mod._wolff_fm_samples_numba(ptr, nbr, beta, 500, 40000, 3, np.uint64(7654321))
    emp_e_fm = float(np.mean([-sum(int(row[u]) * int(row[v]) for u, v in edges) for row in sp_fm]))
    emp_m2_fm = float(np.mean(sp_fm.mean(axis=1) ** 2))
    assert abs(emp_e_fm - exact_e_fm) < 0.05, f"FM Wolff E mismatch: {emp_e_fm} vs {exact_e_fm}"
    assert abs(emp_m2_fm - exact_m2_fm) < 0.015, f"FM Wolff m2 mismatch: {emp_m2_fm} vs {exact_m2_fm}"


def test_bipartite_ca_bijectivity_and_lightcone():
    """Verify exact 0-error time reversibility, geodesic light cone, and exact echo on C6 x C6."""
    adj = _make_torus_6x6()
    color = mod.bfs_bipartition(adj)
    assert color is not None
    dist = mod.all_pairs_dist(adj)
    nb4 = np.array([np.flatnonzero(adj[u]) for u in range(36)], dtype=np.int32)
    rng = np.random.default_rng(47001)
    for _ in range(10):
        s0 = (rng.random(36) < 0.5).astype(np.uint8)
        sf = mod.evolve_bipartite_ca(s0, nb4, color, 40, 0, False)
        sr = mod.evolve_bipartite_ca(sf, nb4, color, 40, 39, True)
        assert np.array_equal(sr, s0)
        sb = mod.evolve_bipartite_ca(s0, nb4, color, 40, -1, True)
        sret = mod.evolve_bipartite_ca(sb, nb4, color, 40, -40, False)
        assert np.array_equal(sret, s0)
        x0 = int(rng.integers(0, 36))
        rmax, _ = mod.bipartite_ca_damage_profile(s0, x0, nb4, color, dist[x0], 16)
        assert all(int(rmax[t]) <= t for t in range(17))
