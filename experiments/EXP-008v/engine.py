"""Fast exact-information plasticity with a configurable cap and curvature graph."""
import runpy
import sys
from functools import lru_cache
from pathlib import Path

import networkx as nx
import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"experiments/EXP-008u"))
import exact_information as x

BUDGET, FLOOR, MIX = .85, 1e-6, .35


@lru_cache
def base():
    return runpy.run_path(str(ROOT/"experiments/EXP-008m/run_exp008m.py"))


@njit(cache=True, fastmath=False)
def correlations(w, nbr, ei, ej, burn, samples, thin, seed):
    """Same estimator and random stream as EXP-008u, with tanh subtraction formulas."""
    n, d = nbr.shape
    np.random.seed(seed)
    s = np.empty(n)
    for i in range(n):
        s[i] = 1. if np.random.random() < .5 else -1.
    m = len(ei)
    total, tj, th = np.zeros(m), np.empty(m), np.empty(n)
    for e in range(m):
        tj[e] = np.tanh(w[ei[e], ej[e]])
    for t in range(burn+samples*thin):
        for _ in range(n):
            i = np.random.randint(0, n)
            f = 0.
            for a in range(d):
                f += w[i, nbr[i, a]]*s[nbr[i, a]]
            s[i] = 1. if np.random.random() < 1/(1+np.exp(-2*f)) else -1.
        if t < burn or (t-burn) % thin:
            continue
        for i in range(n):
            f = 0.
            for a in range(d):
                f += w[i, nbr[i, a]]*s[nbr[i, a]]
            th[i] = np.tanh(f)
        for e in range(m):
            i, j, q = ei[e], ej[e], tj[e]
            u, v = q*s[j], q*s[i]
            yz = (th[i]-u)/(1-th[i]*u)*(th[j]-v)/(1-th[j]*v)
            total[e] += (q+yz)/(1+q*yz)
    return total/samples


@njit(cache=True, fastmath={"reassoc", "contract", "nsz"})
def field(row, s):
    f = 0.
    for j in range(len(s)):
        f += row[j]*s[j]
    return f


@njit(cache=True, error_model="numpy")
def pair_block(a, si, row, s, th, out):
    """Conditional correlation of one spin with all later spins. Denominators stay positive
    because every tanh is below one, so the zero-division check is dropped to allow SIMD."""
    for j in range(len(row)):
        u, v = row[j]*s[j], row[j]*si
        top, low = (a-u)*(th[j]-v), (1-a*u)*(1-th[j]*v)
        out[j] += (row[j]*low+top)/(low+row[j]*top)


@njit(cache=True)
def dense_correlations(w, burn, samples, thin, seed):
    """Complete candidate lists. Contiguous loops, same generator calls as `correlations`."""
    n = len(w)
    np.random.seed(seed)
    s = np.empty(n)
    for i in range(n):
        s[i] = 1. if np.random.random() < .5 else -1.
    q, total, th = np.tanh(w), np.zeros((n, n)), np.empty(n)
    for t in range(burn+samples*thin):
        for _ in range(n):
            i = np.random.randint(0, n)
            s[i] = 1. if np.random.random() < 1/(1+np.exp(-2*field(w[i], s))) else -1.
        if t < burn or (t-burn) % thin:
            continue
        for i in range(n):
            th[i] = np.tanh(field(w[i], s))
        for i in range(n-1):
            pair_block(th[i], s[i], q[i, i+1:], s[i+1:], th[i+1:], total[i, i+1:])
    return total/samples


def sparse_start(n, seed, tag, degree=10):
    """Random regular support, weights uniform on [.08, .09] as in EXP-008m, scaled to the degree."""
    rng = np.random.default_rng(np.random.SeedSequence([tag, n, seed]))
    g = nx.random_regular_graph(degree, n, seed=int(rng.integers(2**32)))
    a = nx.to_numpy_array(g, nodelist=range(n)) > 0
    return _weights(a, rng.uniform(.08, .09, n*degree//2)*10/degree, rng)


def complete_start(n, seed, tag, spread=.03):
    rng = np.random.default_rng(np.random.SeedSequence([tag, n, seed]))
    a = ~np.eye(n, dtype=bool)
    return _weights(a, BUDGET/(n-1)*(1+spread*rng.uniform(-1, 1, n*(n-1)//2)), rng)


def _weights(a, values, rng):
    i, j = np.nonzero(np.triu(a, 1))
    p, w = np.zeros(a.shape, int), np.zeros(a.shape)
    p[i, j], w[i, j] = rng.permutation(len(i))+1, values
    return w+w.T, p+p.T


def run(w, p, slots, alpha=1.5, eta=1.6, potential="linear", graph="top", live=.05,
        steps=120, samples=3500, stream=None, keep_every=1):
    b = base()
    cap, cache = BUDGET/slots, {}
    ei, ej = np.nonzero(np.triu(p, 1))
    nbr, complete = x.neighbor_table(p), len(ei) == len(p)*(len(p)-1)//2
    out = []
    for t in range(steps+1):
        if t % keep_every == 0:
            out.append(w[ei, ej])
        if t == steps:
            break
        k = 0.
        if eta:
            a = b["select"](w, p, "L")
            if graph == "live":
                a &= w >= live*cap
            key = np.packbits(a).tobytes()
            if key not in cache:
                cache[key] = b["curvature"](a) if a.any() else np.zeros_like(w)
            k = cache[key]
            k = k*k if potential == "square" else k
        c = (dense_correlations(w, 50, samples, 2, stream(t))[ei, ej] if complete
             else correlations(w, nbr, ei, ej, 50, samples, 2, stream(t)))
        mi = np.zeros_like(w)
        mi[ei, ej] = mi[ej, ei] = x.information(c)
        d = (mi+FLOOR)**alpha*np.exp(-eta*k)*(p > 0)
        prop = BUDGET*d/d.sum(1, keepdims=True)
        w = (1-MIX)*w+MIX*np.minimum(cap, np.minimum(prop, prop.T))
    return np.array(out), (ei, ej), cap


def dense(values, edges, n):
    out = np.zeros((n, n), values.dtype)
    out[edges] = values
    return out | out.T if values.dtype == bool else out+out.T


def shape(g):
    s = nx.to_numpy_array(g)
    d = s.sum(1)
    squares = (np.trace(np.linalg.matrix_power(s, 4))-2*(d*d).sum()+d.sum())/8
    return dict(triangles=sum(nx.triangles(g).values())/3, squares=float(squares),
                path=nx.average_shortest_path_length(g), diameter=nx.diameter(g))


def largest(a):
    g = nx.from_numpy_array(a)
    return g.subgraph(max(nx.connected_components(g), key=len)).copy()


def rewired(g, seed, factor=10):
    """Connected degree-preserving switches. Nodes with degree one or stars may leave few options."""
    h = nx.convert_node_labels_to_integers(g)
    nx.connected_double_edge_swap(h, factor*h.number_of_edges(), seed=seed)
    return h
