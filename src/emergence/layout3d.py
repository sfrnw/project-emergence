"""Three-dimensional drawing positions for graphs, used by the animated dashboard panels.

Positions come from stress majorization of path lengths. They are for drawing only and carry no result.
"""
from __future__ import annotations

import networkx as nx
import numpy as np


def positions(graph: nx.Graph, before: np.ndarray | None = None, loose: list | None = None, rounds: int = 300) -> np.ndarray:
    """Coordinates for vertices 0..n-1. `loose` links tie separate pieces together at three times the length.

    With `before` the result is turned to match an earlier frame as closely as possible.
    """
    n = graph.number_of_nodes()
    g = nx.empty_graph(n)
    g.add_edges_from((u, v, {"weight": 1.0}) for u, v in graph.edges)
    if loose:
        g.add_edges_from((u, v, {"weight": 3.0}) for u, v in loose if not g.has_edge(u, v))
    dist = np.full((n, n), np.nan)
    for u, row in nx.all_pairs_dijkstra_path_length(g):
        for v, d in row.items():
            dist[u, v] = d
    far = np.nanmax(dist)
    dist = np.where(np.isnan(dist), far * 0.6 + 2.5, dist)
    want = 1 / np.maximum(dist, 1) ** 2
    np.fill_diagonal(want, 0)
    inverse = np.linalg.pinv(np.diag(want.sum(1)) - want)
    x = before.copy() if before is not None else np.random.default_rng(1).normal(size=(n, 3)) * 2
    for _ in range(rounds):
        gap = x[:, None] - x
        size = np.sqrt((gap ** 2).sum(2))
        np.fill_diagonal(size, 1)
        b = -want * dist / np.maximum(size, 1e-9)
        np.fill_diagonal(b, 0)
        np.fill_diagonal(b, -b.sum(1))
        x = inverse @ (b @ x)
    x = x - x.mean(0)
    if before is not None:
        u, _, vt = np.linalg.svd(x.T @ before)
        x = x @ (u @ vt)
    return x


def packed(x: np.ndarray) -> list:
    """Scale to a unit ball and round for the page."""
    return np.round(x / np.sqrt((x ** 2).sum(1)).max(), 2).tolist()
