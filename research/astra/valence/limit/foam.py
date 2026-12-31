"""Equilibrium sampler for connected two-colorable networks with four links at every dot.

On such a network the curvature of a link is (t-2)/4. Here t is the largest number of disjoint squares that pair the
other three neighbors of one end with those of the other. The energy 10*sum(curvature^2) + 2*sum((common-2)^2) of the
growth law is stored in units of 1/40, that is 25*(t-2)^2 per link and 80*(common-2)^2 per pair with more than two
common neighbors.
"""
from itertools import permutations

import numpy as np
from numba import njit

TABLE = np.zeros(512, np.int8)
for _m in range(512):
    TABLE[_m] = max(sum((_m >> (3*i+p[i])) & 1 for i in range(3)) for p in permutations(range(3)))

@njit
def match(A, nb, i, j, T):
    m = 0; r = 0
    for p in range(4):
        x = nb[i, p]
        if x == j: continue
        c = 0
        for q in range(4):
            y = nb[j, q]
            if y == i: continue
            if A[x, y]: m |= 1 << (3*r+c)
            c += 1
        r += 1
    return T[m]

@njit
def setup(A, T):
    n = len(A); nb = np.zeros((n, 4), np.int64); A2 = np.zeros((n, n), np.int64); t = np.zeros((n, n), np.int8)
    for i in range(n):
        k = 0
        for j in range(n):
            if A[i, j]: nb[i, k] = j; k += 1
        assert k == 4
    for i in range(n):
        for p in range(4):
            for q in range(4):
                if p != q: A2[nb[i, p], nb[i, q]] += 1
    e = 0
    for i in range(n):
        for p in range(4):
            j = nb[i, p]; t[i, j] = match(A, nb, i, j, T)
            if i < j: e += 25*(int(t[i, j])-2)**2
        for j in range(i+1, n):
            if A2[i, j] > 2: e += 80*(A2[i, j]-2)**2
    return nb, A2, t, e

@njit
def cong(A2, x, y, d):
    old = A2[x, y]; new = old+d; A2[x, y] = new; A2[y, x] = new
    return 80*(max(new-2, 0)**2-max(old-2, 0)**2)

@njit
def relink(A, A2, nb, u, v, w):
    """Replace the link u-v by u-w on the side of u only for common-neighbor counts of v and w. Returns the change of congestion."""
    dc = 0
    for p in range(4):
        if nb[u, p] == v: s = p
    for p in range(4):
        if p != s:
            x = nb[u, p]; dc += cong(A2, v, x, -1); dc += cong(A2, w, x, 1)
    nb[u, s] = w
    return dc

@njit
def swap(A, A2, nb, a, c, b, d):
    """a-c, b-d become a-d, b-c."""
    A[a, c] = A[c, a] = A[b, d] = A[d, b] = 0
    dc = relink(A, A2, nb, a, c, d)+relink(A, A2, nb, b, d, c)+relink(A, A2, nb, c, a, b)+relink(A, A2, nb, d, b, a)
    A[a, d] = A[d, a] = A[b, c] = A[c, b] = 1
    return dc

@njit
def joined(nb, a, c, seen, stack, stamp):
    seen[a] = stamp; stack[0] = a; top = 1; count = 1
    while top:
        top -= 1; v = stack[top]
        for p in range(4):
            w = nb[v, p]
            if seen[w] != stamp: seen[w] = stamp; stack[top] = w; top += 1; count += 1
    return count == len(nb)

@njit
def run(A, A2, nb, t, e, beta40, steps, far, T, seed, hist, mark, seen, stack, stamp, side, flawed):
    """beta40 = 1/(40 T). A share far of the moves picks two links anywhere among those with t<2 (Hastings corrected).
    With flawed set, moves into a perfect sheet are refused."""
    n = len(A)
    if seed >= 0: np.random.seed(seed)
    eu = np.empty(64, np.int64); ev = np.empty(64, np.int64); enew = np.empty(64, np.int8)
    bu = np.empty(4*n, np.int64); bv = np.empty(4*n, np.int64)
    acc = 0
    for _ in range(steps):
        hist[min(e//5, len(hist)-1)] += 1
        corr = 1.
        if np.random.random() < far:
            m = 0
            for i in range(n):
                if side[i]: continue
                for p in range(4):
                    if t[i, nb[i, p]] < 2: bu[m] = i; bv[m] = nb[i, p]; m += 1
            if m < 2: continue
            x = np.random.randint(m); y = np.random.randint(m)
            a, c, b, d = bu[x], bv[x], bu[y], bv[y]; corr = float(m)*m
            glob = True
        else:
            z = np.random.randint(n); ia = np.random.randint(4); ib = np.random.randint(3); ib += ib >= ia
            a = nb[z, ia]; b = nb[z, ib]
            k = np.random.randint(3); c = nb[a, k]; c = nb[a, 3] if c == z else c
            k = np.random.randint(3); d = nb[b, k]; d = nb[b, 3] if d == z else d
            glob = False
        if a == b or c == d or a == d or b == c or A[a, d] or A[b, c]: continue
        limit = -np.log(np.random.random())/beta40
        de = swap(A, A2, nb, a, c, b, d)
        # old values of the two removed links
        de -= 25*((int(t[a, c])-2)**2+(int(t[b, d])-2)**2)
        stamp += 1; cnt = 0
        for u in (c, d):
            mark[u] = stamp
            for p in range(4): mark[nb[u, p]] = stamp
        for u in (a, b):
            for p in range(4):
                v = nb[u, p]                       # links at a and b
                eu[cnt] = u; ev[cnt] = v; cnt += 1
        for u in (c, d):
            for p in range(4):
                v = nb[u, p]
                if v != a and v != b: eu[cnt] = u; ev[cnt] = v; cnt += 1
        first = cnt; stamp2 = stamp
        for w in range(2):
            u = a if w == 0 else b
            for p in range(4):
                i = nb[u, p]
                if i == c or i == d or (w == 1 and A[a, i]): continue
                for q in range(4):
                    j = nb[i, q]
                    if j != a and j != b and mark[j] == stamp2: eu[cnt] = i; ev[cnt] = j; cnt += 1
        for k in range(cnt):
            u, v = eu[k], ev[k]; g = match(A, nb, u, v, T); enew[k] = g
            de += 25*(int(g)-2)**2
            if not ((u == a and v == d) or (u == b and v == c)): de -= 25*(int(t[u, v])-2)**2
        ok = True
        if glob:
            # number of ordered choices after the move
            m2 = int(corr**.5+.5)
            for k in range(cnt):
                u, v = eu[k], ev[k]
                if not ((u == a and v == d) or (u == b and v == c)): m2 -= t[u, v] < 2
                m2 += enew[k] < 2
            m2 -= int(t[a, c] < 2)+int(t[b, d] < 2)
            newin = True
            for k in range(cnt):
                u, v = eu[k], ev[k]
                if ((u == a and v == d) or (u == b and v == c)) and enew[k] >= 2: newin = False
            ok = newin
            if ok: limit += np.log(corr/(float(m2)*m2))/beta40
        ok = ok and de <= limit and not (flawed and e+de == 0)
        if ok and not joined(nb, a, c, seen, stack, stamp): ok = False
        if ok:
            e += de; acc += 1
            t[a, c] = t[c, a] = t[b, d] = t[d, b] = 0
            for k in range(cnt): t[eu[k], ev[k]] = t[ev[k], eu[k]] = enew[k]
        else: swap(A, A2, nb, a, d, b, c)
    return e, acc, stamp

def torus(a, b, s=0):
    """Square grid of a columns and b rows, glued with a shift s."""
    n = a*b; A = np.zeros((n, n), np.uint8)
    for x in range(a):
        for y in range(b):
            u = x*b+y; v = x*b+(y+1) % b; w = (x+1)*b+y if x+1 < a else (y+s) % b
            A[u, v] = A[v, u] = A[u, w] = A[w, u] = 1
    return A

class State:
    def __init__(self, A, T=TABLE):
        self.A = A.astype(np.uint8).copy(); n = len(A)
        self.nb, self.A2, self.t, self.e = setup(self.A, T)
        self.mark = np.zeros(n, np.int64); self.seen = np.zeros(n, np.int64); self.stack = np.zeros(4*n, np.int64); self.stamp = 0
        self.side = np.full(n, -1); self.side[0] = 0; q = [0]
        for v in q:
            for w in self.nb[v]:
                if self.side[w] < 0: self.side[w] = 1-self.side[v]; q.append(w)
                assert self.side[w] != self.side[v]
    def go(self, temp, steps, far, hist, seed=-1, flawed=False):
        self.e, acc, self.stamp = run(self.A, self.A2, self.nb, self.t, self.e, 1/(40*temp), steps, far, TABLE, seed, hist, self.mark, self.seen, self.stack, self.stamp, self.side, flawed)
        return acc
