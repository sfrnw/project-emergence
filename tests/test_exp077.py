"""Controls for EXP-077 without evaluation networks."""
from pathlib import Path
import sys

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"experiments/EXP-077"))
import run_exp077 as e


def test_census_weights_match_graph_automorphisms():
    from census import bliss, quotient
    from surface import classify, Deck
    names, kinds, loops, law = e.census(64)
    assert len(names) == 17 and len(e.census(100)[0]) == 25
    aut = []
    for k in names:
        kind, *params = k.split("-")
        g = quotient(Deck(kind, tuple(map(int, params))))
        assert classify(g).key == k and nx.is_bipartite(g) and len(g) == 64
        halves = nx.bipartite.sets(g)
        assert len(halves[0]) == len(halves[1]) == 32
        aut.append(bliss(g)[1])
    assert np.allclose(law["counting"], (1/np.array(aut))/sum(1/np.array(aut)))
    assert all(abs(w.sum()-1) < 1e-12 for w in law.values())


def test_every_sheet_has_the_same_energy():
    """Two-colorable flat sheets tie under the growth law, so only counting can tell them apart in equilibrium."""
    import run_exp048 as law
    from census import quotient
    from surface import Deck
    for k in e.census(64)[0]:
        kind, *params = k.split("-")
        A = nx.to_numpy_array(quotient(Deck(kind, tuple(map(int, params)))), nodelist=range(64), dtype=np.int8)
        _, _, deg, _, k2, congestion = law._compute_full_state(A)
        assert (deg == 4).all() and k2 < 1e-12 and congestion == 0


def test_comparison_accepts_counting_and_rejects_rivals():
    rng = np.random.default_rng(5)
    for n, m in ((64, 220), (100, 150)):
        names, _, _, law = e.census(n)
        sample = lambda w: [names[i] for i in rng.choice(len(names), m, p=w)]
        good = e.compare(n, sample(law["counting"]), rng)
        assert good["passed"] and good["p"] > 1e-3 and abs(sum(b for _, b in good["loops"].values())-m) < 1e-9
        assert not e.compare(n, sample(law["shapes"]), rng)["passed"] and not e.compare(n, sample(law["kinds"]), rng)["passed"]
    assert not e.compare(100, sample(law["counting"])[:99], rng)["passed"]


def test_seeds():
    jobs = e.plan()
    assert len(jobs) == 440 and len({np.random.default_rng(q).random() for j in jobs for q in j[2:]}) == 880
