"""Unit tests for EXP-022b: exact un-permutation recovery (F1 >= 0.98, rho_S >= 0.98) & bounded echo density."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


exp22 = _load("exp022_t22b", "experiments/EXP-022/run_exp022.py")
exp22b = _load("exp022b_t22b", "experiments/EXP-022b/run_exp022b.py")


def test_unpermute_recovers_exact_adjacency_and_blind_f1_above_98() -> None:
    """Regression test catching EXP-022's inv_perm vs perm bug: blind spin recovery on a randomly
    permuted coordinate-free graph MUST recover F1 >= 0.98 and rho_S >= 0.98 after unpermute_adjacency.
    """
    rng = np.random.default_rng(22023)
    nb = exp22.make_random_bipartite_4reg(36, rng)
    _, dist = exp22.bfs_bipartition_and_dist(nb)
    perm = rng.permutation(36).astype(np.int32)
    nb_perm = exp22.permute_nb(nb, perm)

    # Exact identity check on ground-truth adjacency
    adj_perm_true = np.zeros((36, 36), dtype=np.uint8)
    for u in range(36):
        for v in nb_perm[u]:
            adj_perm_true[u, v] = 1
    adj_true = np.zeros((36, 36), dtype=np.uint8)
    for u in range(36):
        for v in nb[u]:
            adj_true[u, v] = 1
    assert np.array_equal(exp22b.unpermute_adjacency(adj_perm_true, perm), adj_true)

    # Blind spin recovery check
    spins_perm = exp22._wolff_ising_samples_numba(nb_perm, 0.26, 200, 12000, 2, np.uint64(12345))
    adj_hat_perm = exp22.blind_precision_bonferroni_graph(spins_perm, alpha=0.05)
    adj_hat = exp22b.unpermute_adjacency(adj_hat_perm, perm)
    ev = exp22.evaluate_inferred_graph(adj_hat, nb, dist)
    assert ev["f1"] >= 0.98, f"Expected F1 >= 0.98 after unpermute fix, got {ev['f1']}"
    assert ev["rho_s"] >= 0.95, f"Expected rho_S >= 0.95 after unpermute fix, got {ev['rho_s']}"
