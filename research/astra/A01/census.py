"""Deterministic A01 census. Run from any working directory."""
import csv
from collections import Counter
from fractions import Fraction
from itertools import product
from math import factorial
from pathlib import Path
from random import Random

import igraph as ig
import networkx as nx
import numpy as np

from surface import Deck, NotSurface, add, apply, classify, orbit, reduce_point, shape

HERE = Path(__file__).resolve().parent
SIZES = (36, 48, 64, 72, 96, 144, 240, 480)
SHAPES = ("compact", "intermediate", "thin")
EXPECTED = {
    (36, "no_cn2_af_ricci_sa_wolff_N36_s1"): ("torus", 72),
    (36, "no_cn2_af_ricci_sa_wolff_N36_s4"): ("diagonal", 24),
    (38, "pure_3term_eta00_N36_s0"): ("diagonal", 24),
    (38, "pure_3term_eta00_N36_s3"): ("torus", 72),
}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def factors(n):
    for a in range(1, n+1):
        if n % a == 0:
            yield a, n // a


def candidates(n):
    for a, c in factors(n):
        for b in range(a):
            lattice = a, b, c
            if lattice == min(orbit(lattice)):
                yield Deck("torus", lattice)
        for k in range(2 if c % 2 == 0 else 1):
            yield Deck("axial", (a, c, k))
        yield Deck("diagonal", (a, c, 0))


def quotient(deck):
    """Fold a translation fundamental cell by the remaining involution, if any."""
    lattice = deck.translations
    a, _, c = lattice
    glide = deck.glide

    def vertex(x):
        u = reduce_point(x, lattice)
        if not glide:
            return u
        matrix, offset = glide
        return min(u, reduce_point(add(apply(matrix, u), offset), lattice))

    g = nx.Graph()
    for x, y in product(range(a), range(c)):
        u = vertex((x, y))
        g.add_edge(u, vertex((x+1, y)))
        g.add_edge(u, vertex((x, y+1)))
    return nx.convert_node_labels_to_integers(g, ordering="sorted")


def bliss(g):
    h = ig.Graph(n=len(g), edges=list(g.edges()))
    key = tuple(sorted(h.permute_vertices(h.canonical_permutation()).get_edgelist()))
    return key, h.count_automorphisms()


def rebuild(g, order):
    """Start with new numeric labels and insert edges in new numeric order."""
    out = nx.Graph()
    out.add_nodes_from(range(len(g)))
    out.add_edges_from(sorted((min(order[u], order[v]), max(order[u], order[v]))
                              for u, v in g.edges()))
    return out


def verify(g, rng):
    deck = classify(g)
    key, aut = bliss(g)
    require(aut == deck.aut and deck.labelled * aut == factorial(len(g)), deck.key)
    labels = list(range(len(g)))
    rev = labels[::-1]
    rng.shuffle(labels)
    for perm in (rev, labels):
        require(classify(rebuild(g, perm)) == deck, "Label dependence " + deck.key)
    return deck, key


def checkerboard_masses(n):
    """Second bipartite count in diagonal coordinates, without canonical forms."""
    out = Counter()
    if n % 2:
        return out
    for a, c in factors(n//2):
        for b in range(a):
            # In (1,1),(1,-1) coordinates the graph norm is twice L-infinity.
            height = a
            for j in range(1, (a-1)//c + 1):
                height = min(height, max(c*j, min(b*j % a, -b*j % a)))
            if height >= 3:
                out["torus", 2*height] += Fraction(1, 8*n)
    for p, q in factors(n):
        length = min(q, p + p % 2)
        if q % 2 == 0 and length >= 6:
            out["axial", length] += Fraction(1, 8*p)
        length = min(2*q, p)
        if p % 2 == 0 and length >= 6:
            out["diagonal", length] += Fraction(1, 4*p)
    return out


def census(n, rng):
    classes, forms = [], {}
    primary = Counter()
    for deck in candidates(n):
        if not deck.admissible:
            continue
        observed, key = verify(quotient(deck), rng)
        require(observed == deck, f"Round trip {observed} vs {deck}")
        require(key not in forms, "Duplicate class " + deck.key)
        forms[key] = deck
        classes.append(deck)
        if deck.bipartite:
            primary[deck.kind, deck.systole] += deck.mass
    require(primary == checkerboard_masses(n), f"Independent count failed at {n}")
    return sorted(classes), forms


def archive_scan(forms, rng):
    hits = {}
    for exp, expected_size in ((36, 64), (38, 48)):
        path = HERE.parents[2] / "results" / f"EXP-{exp:03}" / "final_graphs.npz"
        with np.load(path, allow_pickle=False) as data:
            keys = sorted(k for k in data.files if k.startswith("A_"))
            require(len(set(keys)) == len(keys) == expected_size, "Archive size")
            for key in keys:
                a = data[key]
                require(a.ndim == 2 and a.shape[0] == a.shape[1] and
                        np.array_equal(a, a.T) and not a.diagonal().any()
                        and np.isin(a, [0, 1]).all(), "Malformed matrix " + key)
                g = nx.from_numpy_array(a)
                try:
                    deck = classify(g)
                except NotSurface:
                    continue
                observed, canonical = verify(g, rng)
                require(forms[len(g)][canonical] == observed == deck, key)
                hits[exp, key[2:]] = deck
    require({k: (v.kind, v.aut) for k, v in hits.items()} == EXPECTED, "Historical hits")
    require(len(set(hits.values())) == 3, "Wrong number of historical classes")
    return hits


def record(d):
    a, b, c = d.translations
    return dict(n=d.n, deck=d.key, topology="T" if d.kind == "torus" else "K",
                family=d.kind, tx=a, shear=b, ty=c,
                glide="" if d.glide is None else str(d.glide[1]),
                bipartite=int(d.bipartite), systole=d.systole,
                shape=shape(d.n, d.systole), aspect=f"{d.aspect:.12g}",
                aut=d.aut, reduced_mass=d.mass, labelled_graphs=d.labelled)


def aggregate(n, classes):
    sectors = {"bipartite": [d for d in classes if d.bipartite],
               "all": classes, "nonbipartite": [d for d in classes if not d.bipartite],
               "long": [d for d in classes if d.systole > 4]}
    for sector, selected in sectors.items():
        for family in ("all", "torus", "axial", "diagonal"):
            group = [d for d in selected if family == "all" or d.kind == family]
            mass = sum((d.mass for d in group), Fraction())
            row = dict(n=n, sector=sector, family=family, classes=len(group), mass=mass)
            sizes = Counter(shape(n, d.systole) for d in group)
            weights = Counter()
            for d in group:
                weights[shape(n, d.systole)] += d.mass
            for s in SHAPES:
                row[s + "_classes"] = sizes[s]
                row[s + "_mass"] = weights[s]
                row[s + "_share"] = weights[s] / mass if mass else ""
            row["equal_compact_share"] = Fraction(sizes["compact"], len(group)) if group else ""
            row["H1"] = row["H2"] = ""
            if sector == "bipartite" and family == "all":
                require(group, f"Unresolved empty primary cell {n}")
                row["H1"] = weights["compact"] > weights["thin"]
                row["H2"] = row["compact_share"] >= row["equal_compact_share"]
            yield row


def write_csv(name, rows):
    with (HERE / name).open("w", newline="", encoding="ascii") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    rng = Random(10101)
    rows, totals, forms = [], [], {}
    for n in SIZES:
        group, forms[n] = census(n, rng)
        rows.extend(map(record, group))
        totals.extend(aggregate(n, group))
        print(f"N={n} verified {len(group)} classes", flush=True)
    hits = archive_scan(forms, rng)
    historical = [dict(experiment=f"EXP-{exp:03}", run=key, **record(d))
                  for (exp, key), d in hits.items()]
    write_csv("classes.csv", rows)
    write_csv("totals.csv", totals)
    write_csv("archive.csv", historical)
    for gate in ("H1", "H2"):
        print(gate, "failed at", [r["n"] for r in totals if r[gate] is False])


if __name__ == "__main__":
    main()
