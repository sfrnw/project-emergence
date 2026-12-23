"""Independent reference calculations for the whole-tie filtration."""
import importlib.util
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("mass", ROOT / "experiments/EXP-008h/run_exp008h.py")
mass = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mass)


def test_ties_and_disconnected_controls():
    assert mass.controls()["ring"]["degree"] == 4
    w = np.ones((12, 12)) - np.eye(12)
    w[0, 1] = w[1, 0] = 1 - 1e-13
    levels, diag, _ = mass.filtration(w)
    assert all(r["degree"] == 11 for r in levels.values())
    assert diag["first_degree"] == 11


def test_matches_brute_force_prefixes():
    rng = np.random.default_rng(2026)
    for n in range(5, 23):
        w = np.triu(rng.integers(0, 10, (n, n)), 1)
        w += w.T.copy()
        levels, diag, _ = mass.filtration(w)
        first = None
        seen = set()
        for cutoff in range(9, 0, -1):
            g = nx.from_numpy_array(w >= cutoff)
            coverage = max(map(len, nx.connected_components(g))) / n
            frac = w[w >= cutoff].sum() / w.sum()
            if coverage >= .98 and first is None:
                first = frac
            for target, row in levels.items():
                if target not in seen and frac >= target / 100:
                    assert row["lcc"] == coverage
                    assert row["degree"] == 2 * len(g.edges) / n
                    assert np.isclose(row["mass"], frac)
                    seen.add(target)
        assert np.isclose(diag["first_mass"], first)


def test_invalid_weights():
    for w in [np.zeros((4, 4)), np.eye(4), np.array([[0, 1], [0, 0]]),
              np.full((2, 2), np.nan), -np.ones((4, 4))]:
        with pytest.raises(ValueError):
            mass.filtration(w)


def test_shuffle_permutation_matches_explicit_reconstruction():
    w = np.load(mass.SOURCE / "weights/birkhoff_box_cap_mi_ep120_64_0.npz")["ep120"]
    u, v = np.triu_indices(64, 1)
    perm = np.random.default_rng([809, 1, 64, 0, 120, 0]).permutation(len(u))
    shuffled = np.zeros_like(w)
    shuffled[u[perm], v[perm]] = w[u, v]
    shuffled += shuffled.T.copy()
    row = mass.filtration(shuffled)[0][90]
    sites = perm[mass.filtration(w)[2]]
    assert row["lcc"] == mass.components(64, u[sites], v[sites])["lcc"]


def test_archive_and_late_persistence():
    data = pd.read_csv(mass.OUT / "trials.csv")
    assert len(data) == 432
    assert (data.mass >= .90 - 1e-12).all()
    assert data[data["mode"].isin(mass.FIXED)].joint_pass.all()
    late = data[data.epoch > 40].pivot(index=["mode", "N", "seed"], columns="epoch", values="joint_pass")
    observed = (late[80] & late[120]).groupby(["mode", "N"]).sum()
    summary = pd.read_csv(mass.OUT / "summary_table.csv").set_index(["mode", "N"])
    assert observed.equals(summary.joint)
