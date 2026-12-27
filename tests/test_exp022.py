"""Unit tests for EXP-022: bipartite graph CA bijectivity & geodesic light cone,
blind precision vertex-permutation equivariance, and 4-regular bipartite RRG sampling.
"""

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


exp22 = _load("exp022_test_mod", "experiments/EXP-022/run_exp022.py")


def test_bipartite_rrg4_sampler_properties() -> None:
    rng = np.random.default_rng(101)
    nb = exp22.make_random_bipartite_4reg(36, rng)
    assert nb.shape == (36, 4)
    # Check symmetry, simplicity, degree 4, bipartiteness
    for u in range(36):
        assert len(set(nb[u].tolist())) == 4
        assert u not in nb[u]
        for v in nb[u]:
            assert u in nb[v]
    color, dist = exp22.bfs_bipartition_and_dist(nb)
    assert int(color.sum()) == 18
    assert dist.min() == 0 and dist.max() >= 3


def test_bipartite_graph_ca_exact_reversibility_and_geodesic_lightcone() -> None:
    rng = np.random.default_rng(202)
    nb = exp22.make_random_bipartite_4reg(48, rng)
    color, dist = exp22.bfs_bipartition_and_dist(nb)
    s0 = (rng.random(48) < 0.50).astype(np.uint8)

    sf = exp22.evolve_bipartite_ca(s0, nb, color, 40, 0, False)
    sr = exp22.evolve_bipartite_ca(sf, nb, color, 40, 39, True)
    assert np.array_equal(s0, sr), "Forward->backward CA reversal failed!"

    sb = exp22.evolve_bipartite_ca(s0, nb, color, 40, -1, True)
    sret = exp22.evolve_bipartite_ca(sb, nb, color, 40, -40, False)
    assert np.array_equal(s0, sret), "Backward->forward CA reversal failed!"

    rmax, mass = exp22.bipartite_ca_damage_profile(s0, 0, nb, color, dist[0], 16)
    assert np.all(rmax <= np.arange(17, dtype=np.int32)), "Geodesic light-cone violated!"
    assert int(mass[0]) == 1 and int(mass[-1]) > 5


def test_blind_precision_estimator_is_strictly_permutation_equivariant() -> None:
    rng = np.random.default_rng(303)
    nb = exp22.make_random_bipartite_4reg(24, rng)
    spins = exp22._wolff_ising_samples_numba(nb, 0.26, 100, 4000, 2, np.uint64(42))
    adj1 = exp22.blind_precision_bonferroni_graph(spins, alpha=0.05)

    # Full vertex reversal
    rev = np.arange(23, -1, -1)
    adj2 = exp22.blind_precision_bonferroni_graph(spins[:, rev], alpha=0.05)
    assert np.array_equal(adj1[np.ix_(rev, rev)], adj2), "Precision estimator broke vertex permutation equivariance!"
