"""Third computation. Sweeps every raw choice without the degree lemma, then prices every labelled graph.

The first two programs price one graph per symmetry class. This one prices all of them, with distances from bit
masks and transport by successive shortest augmenting paths on integer masses. It takes about fifteen minutes.
"""
from collections import Counter
from itertools import combinations
import time

import numpy as np
from numba import njit

@njit
def w1(cost, sup, dem, ns, nd):
    """Integer min-cost transport by Bellman-Ford augmentation."""
    f = np.zeros((8, 8), np.int64); s = sup.copy(); t = dem.copy(); total = 0
    while True:
        dS = np.full(8, 10**9); dT = np.full(8, 10**9); pS = np.full(8, -1); pT = np.full(8, -1)
        for i in range(ns):
            if s[i] > 0: dS[i] = 0
        for _ in range(ns+nd+1):
            ch = False
            for i in range(ns):
                if dS[i] < 10**8:
                    for j in range(nd):
                        if dS[i]+cost[i, j] < dT[j]:
                            dT[j] = dS[i]+cost[i, j]; pT[j] = i; ch = True
            for j in range(nd):
                if dT[j] < 10**8:
                    for i in range(ns):
                        if f[i, j] > 0 and dT[j]-cost[i, j] < dS[i]:
                            dS[i] = dT[j]-cost[i, j]; pS[i] = j; ch = True
            if not ch: break
        best = -1
        for j in range(nd):
            if t[j] > 0 and (best < 0 or dT[j] < dT[best]): best = j
        if best < 0: return total
        # bottleneck
        amt = t[best]; j = best
        while True:
            i = pT[j]
            if pS[i] < 0: amt = min(amt, s[i]); break
            amt = min(amt, f[i, pS[i]]); j = pS[i]
        j = best
        while True:
            i = pT[j]; f[i, j] += amt; total += amt*cost[i, j]
            if pS[i] < 0: s[i] -= amt; break
            j = pS[i]; f[i, j] -= amt; total -= amt*cost[i, j]
        t[best] -= amt

@njit
def dist(m, x, y):
    if x == y: return 0
    if (m[x] >> np.uint64(y)) & np.uint64(1): return 1
    return 2 if m[x] & m[y] else 3

@njit
def curv120(m, nb, deg, i, j):
    """120 times the half-lazy curvature of a present link (degrees dividing 60)."""
    # masses in 1/120
    src = np.empty(8, np.int64); sm = np.zeros(8, np.int64); dst = np.empty(8, np.int64); dm = np.zeros(8, np.int64)
    ns = deg[i]+1; nd = deg[j]+1
    src[0] = i; sm[0] = 60; dst[0] = j; dm[0] = 60
    for k in range(deg[i]): src[k+1] = nb[i, k]; sm[k+1] = 60//deg[i]
    for k in range(deg[j]): dst[k+1] = nb[j, k]; dm[k+1] = 60//deg[j]
    c = np.zeros((8, 8), np.int64)
    for a in range(ns):
        for b in range(nd): c[a, b] = dist(m, src[a], dst[b])
    return 120-w1(c, sm, dm, ns, nd)

@njit
def full(m, nb, deg, n):
    k = 0
    for i in range(n):
        for a in range(deg[i]):
            j = nb[i, a]
            if i < j: k += curv120(m, nb, deg, i, j)**2
    c = 0
    for i in range(n):
        for j in range(i+1, n):
            x = m[i] & m[j]; q = 0
            while x: x &= x-np.uint64(1); q += 1
            if q > 2: c += (q-2)**2
    return k, c

def nb4(v):
    x, y = divmod(v, 8); return [8*((x+1)%8)+y, 8*((x-1)%8)+y, 8*x+(y+1)%8, 8*x+(y-1)%8]
odd = [v for v in range(1, 64) if (v//8+v) % 2]; even = [v for v in range(1, 64) if (v//8+v) % 2 == 0]
core = [(p, q) for p in odd for q in nb4(p) if q]
cross = [(p, q) for p in odd for q in even if (p, q) not in set(core)]
assert (len(core), len(cross)) == (124, 868)
base = np.zeros(64, np.int64)
for e in core: base[list(e)] += 1
P = np.array(odd); Q = np.array(even); C = np.array(core); X = np.array(cross)
@njit
def sweep(base, C, X, P, Q, cuts, out):
    """cuts: rows of link indices (or -1). Counts all choices, keeps those with the smallest possible degree cost."""
    raw = n = 0
    for r in range(len(cuts)):
        d = base.copy()
        for k in cuts[r]:
            if k >= 0: d[C[k, 0]] -= 1; d[C[k, 1]] -= 1
        for a in range(-1, len(X)):
            if a >= 0: d[X[a, 0]] += 1; d[X[a, 1]] += 1
            s0 = 4  # dot 0 has two links
            for v in range(1, 64): s0 += (d[v]-4)**2
            for p in P:
                sp = s0+2*(d[p]-4)+1
                for q in Q:
                    s = sp+2*(d[q]-4)+1; raw += 1
                    if s <= 8:
                        assert s == 8   # W = 2 s + 56
                        if n < len(out): out[n, 0] = r; out[n, 1] = a; out[n, 2] = p; out[n, 3] = q
                        n += 1
            if a >= 0: d[X[a, 0]] -= 1; d[X[a, 1]] -= 1
    return raw, n
@njit
def reach(m, n):
    seen = np.uint64(1); front = np.uint64(1)
    while front:
        nxt = np.uint64(0)
        for v in range(n):
            if (front >> np.uint64(v)) & np.uint64(1): nxt |= m[v]
        front = nxt & ~seen; seen |= nxt
    c = 0
    while seen: seen &= seen-np.uint64(1); c += 1
    return c == n
@njit
def price(out, cuts, C, X, res):
    base = np.zeros((64, 64), np.bool_)
    for k in range(len(C)): base[C[k,0],C[k,1]] = base[C[k,1],C[k,0]] = True
    for z in range(len(out)):
        A = base.copy(); r, a, p, q = out[z]
        for k in cuts[r]:
            if k >= 0: A[C[k,0],C[k,1]] = A[C[k,1],C[k,0]] = False
        if a >= 0: A[X[a,0],X[a,1]] = A[X[a,1],X[a,0]] = True
        for v in (p, q): A[0, v] = A[v, 0] = True
        m = np.zeros(64, np.uint64); nb = np.zeros((64, 12), np.int64); deg = np.zeros(64, np.int64)
        for i in range(64):
            for j in range(64):
                if A[i, j]: m[i] |= np.uint64(1) << np.uint64(j); nb[i, deg[i]] = j; deg[i] += 1
        assert reach(m, 64)
        k, c = full(m, nb, deg, 64)
        res[z] = 103680+k+2880*c

if __name__ == "__main__":
    t = time.time(); report = {}
    for D in (0, 1, 2):
        cuts = np.array([list(c)+[-1]*(2-D) for c in combinations(range(124), D)]).reshape(-1, 2)
        out = np.zeros((500000, 4), np.int64)
        raw, n = sweep(base, C, X, P, Q, cuts, out); out = out[:n]
        print('cuts', D, 'raw', raw, 'at the least degree cost', n, round(time.time()-t), 's', flush=True)
        res = np.zeros(n, np.int64); price(out, cuts, C, X, res)
        for ins in (0, 1):
            x = res[(out[:, 1] >= 0) == bool(ins)]
            if len(x):
                h = sorted(Counter(x.tolist()).items())[:3]
                report[f'{D} cuts {ins} new'] = [len(x), h]; print(D, ins, len(x), h, round(time.time()-t), 's', flush=True)
        if D == 2:
            sel = out[out[:, 1] >= 0]; val = res[out[:, 1] >= 0]
            shared = np.array([C[a, 1] == C[b, 1] for a, b in cuts[sel[:, 0]]])
            print('shared negative end', shared.sum(), val[shared].min(), 'others', (~shared).sum(), val[~shared].min())
            # own classes: canonical code under the eight symmetries
            xy = [(a, b, s) for a in (1, -1) for b in (1, -1) for s in (0, 1)]
            def g(v, a, b, s):
                x, y = divmod(v, 8); x, y = (y, x) if s else (x, y); return 8*(a*x % 8)+b*y % 8
            T = np.array([[g(v, *k) for v in range(64)] for k in xy])
            c1, c2 = C[cuts[sel[:, 0], 0]], C[cuts[sel[:, 0], 1]]; key = None
            for M in T:
                a, b, new = M[c1], M[c2], M[X[sel[:, 1]]]
                ca, cb = a[:, 0]*64+a[:, 1], b[:, 0]*64+b[:, 1]
                code = np.minimum(ca, cb); 
                for part in (np.maximum(ca, cb), new[:, 0]*64+new[:, 1], M[sel[:, 2]]*64+M[sel[:, 3]]): code = code*4096+part
                key = code if key is None else np.minimum(key, code)
            print('classes', len(np.unique(key)))
    assert min(v[1][0][0] for v in report.values()) == 107480
