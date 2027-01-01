"""Exact counts of random networks and of perfect sheets."""
from fractions import Fraction
from math import lgamma, log

import numpy as np
from numba import njit


@njit
def lnM(n):
    # state: c4,c3,c2 columns still needing 4,3,2; c1 from the total
    C=np.zeros((n+1,5))
    for i in range(n+1):
        C[i,0]=1.
        for k in range(1,5): C[i,k]=C[i,k-1]*(i-k+1)/k
    cur=np.zeros((n+1,n+1,n+1)); cur[n,0,0]=1.; lg=0.
    for row in range(n):
        rem=4*(n-row); new=np.zeros((n+1,n+1,n+1))
        for c4 in range(n+1):
            for c3 in range(n+1-c4):
                for c2 in range(n+1-c4-c3):
                    w=cur[c4,c3,c2]
                    if w==0.: continue
                    c1=rem-4*c4-3*c3-2*c2
                    for k4 in range(min(4,c4)+1):
                        for k3 in range(min(4-k4,c3)+1):
                            for k2 in range(min(4-k4-k3,c2)+1):
                                k1=4-k4-k3-k2
                                if k1>c1: continue
                                new[c4-k4,c3-k3+k4,c2-k2+k3]+=w*C[c4,k4]*C[c3,k3]*C[c2,k2]*C[c1,k1]
        s=new.max(); new/=s; lg+=np.log(s); cur=new
    return lg+np.log(cur[0,0,0])
def lnR(N):
    """labelled bipartite 4-regular graphs with equal classes, colouring forgotten (connected ones have two)."""
    n=N//2; return lnM(n)+lgamma(N+1)-2*lgamma(n+1)-log(2)


def mass(N):
    """Sum of 1/|Aut| over two-colorable closed flat square surfaces with N dots, by the diagonal coordinates of A01."""
    total = Fraction(0)
    for a in range(1, N//2+1):
        if N//2 % a == 0:
            c = N//2//a
            for b in range(a):
                height = min([a]+[max(c*j, min(b*j % a, -b*j % a)) for j in range(1, (a-1)//c+1)])
                total += Fraction(1, 8*N) if height >= 3 else 0
    for p in range(1, N+1):
        if N % p == 0:
            q = N//p
            total += Fraction(1, 8*p) if q % 2 == 0 and min(q, p+p % 2) >= 6 else 0
            total += Fraction(1, 4*p) if p % 2 == 0 and min(2*q, p) >= 6 else 0
    return total


def lead(N):
    """ln(labelled random networks / labelled perfect sheets). Both classes carry the same two colorings."""
    return lnR(N)-lgamma(N+1)-log(mass(N))
