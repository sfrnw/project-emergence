"""Coordinate-free obstruction to living in a normed space of fixed dimension.

Poincare inequality on a connected graph with stationary law pi and spectral gap g gives, for every
Hilbert-valued f with |f(u)-f(v)|^2 <= dist(u,v), mean |f(u)-f(v)|^2 <= 1/g. Hence the squared
quadratic average distortion of the square-root metric is at least g * E[dist]. Naor's average John
theorem bounds the same quantity by C a log(2d) for any subset of a d-dimensional normed space
reached with distortion a. An index that grows without bound along a family therefore excludes
every norm of every fixed dimension. A small index proves nothing.
"""
import networkx as nx
import numpy as np


def index(g):
    """Spectral gap of the simple random walk times the pi x pi mean graph distance."""
    if g.number_of_nodes() < 3 or not nx.is_connected(g):
        raise ValueError("Connected graph with at least three vertices required")
    nodes = list(g)
    a = nx.to_numpy_array(g, nodelist=nodes)
    d = a.sum(1)
    pi = d/d.sum()
    gap = 1-np.linalg.eigvalsh(a/np.sqrt(np.outer(d, d)))[-2]
    dist = np.asarray(nx.floyd_warshall_numpy(g, nodelist=nodes))
    return float(gap), float(pi @ dist @ pi)


def core(g):
    """Two-core of the largest component. Any subset with the ambient metric is allowed; this one
    drops trees that would hide expansion behind bottlenecks. Distances inside equal ambient ones."""
    big = g.subgraph(max(nx.connected_components(g), key=len))
    return nx.k_core(big, 2).copy()


def summary(g):
    c = core(g)
    if c.number_of_nodes() < 3:
        return dict(core=0, gap=0., distance=0., index=0.)
    gap, dist = index(c)
    return dict(core=c.number_of_nodes(), gap=gap, distance=dist, index=gap*dist)
