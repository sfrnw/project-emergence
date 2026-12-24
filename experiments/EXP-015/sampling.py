"""Frequencies of zero-action classes from parallel tempering, for comparison with exact weights."""
import sys
from pathlib import Path

import networkx as nx
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tempering as t

BETAS = np.exp(np.linspace(np.log(.8), np.log(3.2), 8))


def fingerprint(nb):
    """Family and spectrum. The spectrum separates all classes at the sizes used here, which is checked."""
    a = np.zeros((len(nb), len(nb)))
    a[np.repeat(np.arange(len(nb)), 4), nb.ravel()] = 1
    return tuple(np.round(np.sort(np.linalg.eigvalsh(a)), 4)+0.)


def visits(n, seed, rounds, sweeps=10, every=2, tag=841):
    """{fingerprint: [counts in ten equal time blocks]} over all replicas that sit at zero action."""
    out, start = {}, rounds//11

    def record(r, k, nb, e):
        if r >= start and r % every == 0 and e < 1e-9:
            block = min(9, (r-start)*10//(rounds-start))
            out.setdefault(fingerprint(nb), np.zeros(10))[block] += 1
    _, trace, rate, trips = t.temper(n, seed, BETAS, rounds, sweeps, True, tag, record)
    return out, dict(zero_share=float((trace[start:] < 1e-9).mean()), exchange=float(rate.min()), trips=int(trips.sum()))


def classes(n, limit=None):
    """[(family, systole or None, |Aut|, fingerprint)] for all connected zero-action graphs on n vertices."""
    import exact_shapes as e
    found = []
    for a in range(2, n+1, 2):
        if n % a:
            continue
        for s in range(a):
            if (s+n//a) % 2:
                continue
            nb = e.build("torus", a, n//a, s)
            if len(nb[0]) != 4 or any(len(set(r)) < 4 for r in nb) or t.f.tables(nb)[0].max() > 2:
                continue
            kind = t.surface(nb)
            if kind and kind[1] >= 6:
                found.append(("torus", kind[1], nb))
    found += [("klein", k[3], e.build(k[0], k[1], k[2])) for k in e.klein(n)]
    chain, _ = e.chains(n)
    found += [("chain", None, nb) for nb, _ in chain.get(n, [])]
    out, graphs = [], []
    for family, systole, nb in found:
        g = t.f.graph(nb)
        if any(nx.is_isomorphic(g, h) for h in graphs):
            continue
        graphs.append(g)
        out.append((family, systole, e.symmetries(g), fingerprint(nb)))
    if len({c[3] for c in out}) != len(out):
        raise ValueError("Spectra do not separate the classes")
    return out
