"""Compute display layouts for the interactive figures. Run once after registering a new film.

Usage: python -m emergence.film_layouts [film name ...]
The archived positions often fold a flat sheet into itself. A layout here depends only on the
recorded links. It starts from several shapes, keeps the one that reproduces path lengths best,
and prefers the shape of the moment before, so that a reader can follow the dots.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import json
import sys

import networkx as nx
import numpy as np

from emergence import film_data
from emergence.layout3d import positions


def spectral(g):
    n = g.number_of_nodes()
    x = np.zeros((n, 3))
    for k, part in enumerate(sorted(nx.connected_components(g), key=len, reverse=True)):
        part = sorted(part)
        lap = nx.laplacian_matrix(g.subgraph(part), nodelist=part).toarray().astype(float)
        vec = np.linalg.eigh(lap)[1][:, 1:4]
        vec = vec*np.where(vec[np.abs(vec).argmax(0), range(vec.shape[1])] < 0, -1, 1)
        x[part, :vec.shape[1]] = vec*len(part)
        x[part, 0] += 6*k
    return x+np.random.default_rng(3).normal(size=x.shape)*.02


def stress(g, x):
    d = np.full((len(x), len(x)), np.nan)
    for u, row in nx.all_pairs_shortest_path_length(g):
        for v, w in row.items():
            d[u, v] = w
    ok = np.isfinite(d) & (d > 0)
    gap = np.sqrt(((x[:, None]-x)**2).sum(2))
    return float((((gap-d)/np.maximum(d, 1))**2)[ok].mean())


def layout(n, links, before):
    g = nx.empty_graph(n)
    g.add_edges_from(links)
    starts = [spectral(g), np.random.default_rng(1).normal(size=(n, 3))*2, np.random.default_rng(2).normal(size=(n, 3))*2]
    tried = [(stress(g, x), k, x) for k, x in enumerate(positions(g, s, rounds=220) for s in starts)]
    if before is not None:
        x = positions(g, before, rounds=220)
        tried.append((stress(g, x)*.9, -1, x))
    return min(tried, key=lambda t: t[:2])[2]


def build(name):
    from emergence.compute import full_speed
    full_speed()
    data = film_data.film(name, raw=True)
    out = []
    for panel in data["panels"]:
        frames, before, last = [], None, None
        for f in panel["f"]:
            if "l" not in f:
                continue
            links = [tuple(f["l"][i:i+2]) for i in range(0, len(f["l"]), 3)]
            if links != last:
                x = layout(panel["n"], links, before)
                before = film_data.settle(x, before)
            last = links
            frames.append(film_data.pack(before))
        out.append(frames)
    film_data.LAYOUTS.mkdir(exist_ok=True)
    (film_data.LAYOUTS/f"{name}.json").write_text(json.dumps(out, separators=(",", ":"))+"\n", encoding="utf-8")
    return name


if __name__ == "__main__":
    names = sys.argv[1:] or film_data.networks()
    with ProcessPoolExecutor(8) as pool:
        for name in pool.map(build, names):
            print(name, flush=True)
