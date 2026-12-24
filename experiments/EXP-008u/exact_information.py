"""Low-variance binary mutual information for zero-field Ising weights.

For each recorded configuration, sum out both spins of a pair exactly given all others.
E[s_i s_j | rest] = (x + y z) / (1 + x y z) with x = tanh J_ij, y = tanh a_i, z = tanh a_j,
where a_i excludes the partner j. By the tower rule its mean is the exact pair correlation.
Zero field gives uniform marginals, so MI in bits is 1 - H2((1 + c)/2).
"""
import numpy as np
from numba import njit


@njit(cache=True)
def pair_correlations(w, edges_i, edges_j, nbr, burn, samples, thin, seed):
    n = len(w)
    np.random.seed(seed)
    s = np.empty(n)
    for i in range(n):
        s[i] = 1. if np.random.random() < .5 else -1.
    m = len(edges_i)
    total, square = np.zeros(m), np.zeros(m)
    tj = np.empty(m)
    for e in range(m):
        tj[e] = np.tanh(w[edges_i[e], edges_j[e]])
    h = np.empty(n)
    d = nbr.shape[1]
    for t in range(burn + samples*thin):
        for _ in range(n):
            i = np.random.randint(0, n)
            f = 0.
            for a in range(d):
                j = nbr[i, a]
                f += w[i, j]*s[j]
            s[i] = 1. if np.random.random() < 1/(1+np.exp(-2*f)) else -1.
        if t < burn or (t-burn) % thin:
            continue
        for i in range(n):
            f = 0.
            for a in range(d):
                j = nbr[i, a]
                f += w[i, j]*s[j]
            h[i] = f
        for e in range(m):
            i, j = edges_i[e], edges_j[e]
            yz = np.tanh(h[i]-w[i, j]*s[j])*np.tanh(h[j]-w[i, j]*s[i])
            c = (tj[e]+yz)/(1+tj[e]*yz)
            total[e] += c
            square[e] += c*c
    mean = total/samples
    return mean, np.sqrt(np.maximum(0, square/samples-mean**2)/samples)


def neighbor_table(p):
    counts = (p > 0).sum(1)
    if counts.min() != counts.max():
        raise ValueError("Regular support required")
    return np.nonzero(p)[1].reshape(len(p), -1)


def information(c):
    """MI in bits of two unbiased signs with correlation c."""
    if np.any(abs(c) >= 1):
        raise ValueError("Correlation out of range")
    return ((1+c)*np.log1p(c)+(1-c)*np.log1p(-c))/(2*np.log(2))


def information_matrix(w, p, samples, seed, burn=50, thin=2):
    i, j = np.nonzero(np.triu(p, 1))
    c, err = pair_correlations(w, i, j, neighbor_table(p), burn, samples, thin, seed)
    out = np.zeros_like(w)
    out[i, j] = out[j, i] = information(c)
    return out, c, err


def enumerate_correlations(w):
    """Exact pair correlations by complete enumeration. Small systems only."""
    n = len(w)
    if n > 16:
        raise ValueError("Too large")
    s = 1-2.*((np.arange(2**n)[:, None] >> np.arange(n)) & 1)
    e = .5*np.einsum("ti,ij,tj->t", s, w, s)
    prob = np.exp(e-e.max())
    prob /= prob.sum()
    return (s*prob[:, None]).T @ s
