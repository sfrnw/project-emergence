"""Rival networks for EXP-072, written by the independent reviewer. Own simulator and estimator.

Usage: rivals_072.py a (lattices and bipartite twins) or b (tori after random swaps). Two minutes each.
Prints crossing and exponent for Ising, majority and three states, then U(large) - U(small) by coupling.
"""
import sys,json,numpy as np,networkx as nx,numba as nb
from concurrent.futures import ProcessPoolExecutor
T=np.array((.68,.76,.84,.92,1.,1.08));K=(np.log(1+2**.5)/2,np.log(.925/.075),1/1.69378)
def order(A):
    c=nx.greedy_color(nx.from_numpy_array(A),'DSATUR');return np.array(sorted(range(len(A)),key=lambda v:c[v]))
@nb.njit(cache=True)
def run(nbr,deg,rule,k,sweeps,burn,seed,rand):
    np.random.seed(seed);n=len(deg);acc=np.zeros((4,3))
    for rep in range(4):
        s=np.ones(n) if rep%2 else np.where(np.random.random(n)<.5,1.,-1.)
        for t in range(burn+sweeps):
            for j in range(n):
                v=np.random.randint(n) if rand else j
                h=0.
                for i in range(deg[v]):h+=s[nbr[v,i]]
                u=np.random.random()
                if rule==0:s[v]=1. if u*(1+np.exp(-2*k*h))<1 else -1.
                elif rule==1:
                    q=.5 if h==0 else 1/(1+np.exp(-k if h>0 else k));s[v]=1. if u<q else -1.
                else:
                    a=np.exp(k*h);b=1/a;u*=a+b+1;s[v]=1. if u<a else(-1. if u<a+b else 0.)
            if t>=burn:
                m=abs(s.mean());acc[rep,0]+=m;acc[rep,1]+=m*m;acc[rep,2]+=m**4
    return acc/sweeps
def job(a):
    A,sw,seed,rand=a;A=np.asarray(A).astype(int);o=order(A);A=A[np.ix_(o,o)]
    d=A.sum(1);N=np.zeros((len(A),d.max()),int)
    for i in range(len(A)):N[i,:d[i]]=np.flatnonzero(A[i])
    # majority is not reversible: sweep order alters the stationary law -> random site for rule 1
    return np.array([[run(N,d,r,K[r]*t,sw,sw//10,(seed*18+r*6+i)%(2**31),r==1 or rand).mean(0) for i,t in enumerate(T)] for r in range(3)])
def sims(As,sw,seed,rand=False,w=3):
    job((nx.to_numpy_array(nx.cycle_graph(5)),10,1,False))
    with ProcessPoolExecutor(w) as ex:return np.array(list(ex.map(job,[(A,sw,seed+i,rand) for i,A in enumerate(As)])))
def UX(M,n):return 1-M[...,2]/3/M[...,1]**2,np.log(n*M[...,1])
def cross(U0,X0,U1,X1,r,deg=4):
    o=[]
    for k in range(3):
        f=np.polynomial.Polynomial.fit(T,U1[k]-U0[k],deg);z=f.roots();z=[x.real for x in z if abs(x.imag)<1e-9 and .68<=x.real<=1.08 and f.deriv()(x.real)>0]
        o.append((round(z[0],3),round(float(np.polynomial.Polynomial.fit(T,X1[k]-X0[k],deg)(z[0])/np.log(r)),3)) if len(z)==1 else (None,len(z)))
    return o


def torus(a,b):return nx.to_numpy_array(nx.convert_node_labels_to_integers(nx.grid_2d_graph(a,b,periodic=True)))
def kag(a,b):
    G=nx.Graph();f=lambda i,j,s:(i%a,j%b,s)
    for i in range(a):
        for j in range(b):
            for u,v in(((i,j,0),(i,j,1)),((i,j,0),(i,j,2)),((i,j,1),(i,j,2)),((i,j,1),(i+1,j,0)),((i,j,2),(i,j+1,0)),((i,j,2),(i-1,j+1,1))):G.add_edge(f(*u),f(*v))
    return nx.to_numpy_array(G)
def dia(a,b,c):
    G=nx.Graph()
    for i in range(a):
        for j in range(b):
            for k in range(c):
                for d in((0,0,0),(1,0,0),(0,1,0),(0,0,1)):G.add_edge((i,j,k,0),((i-d[0])%a,(j-d[1])%b,(k-d[2])%c,1))
    return nx.to_numpy_array(G)
def rew(A,m,rng,bip=False):
    A=A.astype(int).copy();G=nx.from_numpy_array(A);col=nx.bipartite.color(G) if bip else None;k=0
    while k<m or not nx.is_connected(nx.from_numpy_array(A)):
        e=np.argwhere(np.triu(A));(a,b),(c,d)=e[rng.choice(len(e),2,replace=False)]
        if bip:
            if col[a]!=col[c]:c,d=d,c
        elif rng.random()<.5:c,d=d,c
        if len({a,b,c,d})<4 or A[a,d] or A[c,b]:continue
        A[a,b]=A[b,a]=A[c,d]=A[d,c]=0;A[a,d]=A[d,a]=A[c,b]=A[b,c]=1;k+=1
    return A
if __name__=='__main__':
    rng=np.random.default_rng(4);g=np.load('results/EXP-071/graphs.npz')
    cen=json.load(open('results/EXP-071/summary.json'))['census'];ns={n:[g[f"A_{n}_{c['seed']}"].astype(int) for c in cen if c['n']==n] for n in(36,64)}
    fam=[]
    if sys.argv[1]=='a':
        fam.append(('bipartite twins of grown',[rew(A,1500,rng,True) for A in ns[36]],[rew(A,2500,rng,True) for A in ns[64][::4]],8000))
        fam.append(('torus 6x6->8x8',[torus(6,6)]*2,[torus(8,8)]*2,30000))
        fam.append(('kagome 36->60',[kag(3,4)]*2,[kag(4,5)]*2,30000))
        fam.append(('kagome 36->108',[kag(3,4)]*2,[kag(6,6)]*2,20000))
        fam.append(('diamond 36->64',[dia(2,3,3)]*2,[dia(2,4,4)]*2,30000))
        fam.append(('tube 4x9->4x16',[torus(4,9)]*2,[torus(4,16)]*2,30000))
        fam.append(('tori 6x6->4x16',[torus(6,6)]*2,[torus(4,16)]*2,30000))
        fam.append(('tori 4x9->8x8',[torus(4,9)]*2,[torus(8,8)]*2,30000))
    else:
        for m in(1,2,4,8,16):fam.append((f'square torus with {m} (36) and {round(m*64/36)} (64) random swaps',[rew(torus(6,6),m,rng) for _ in range(12)],[rew(torus(8,8),round(m*64/36),rng) for _ in range(12)],6000))
    allA=[];
    for i,(nm,a,b,sw) in enumerate(fam):
        n0,n1=len(a[0]),len(b[0]);S=sims(a+b,sw,10000*i+31)
        U0,X0=UX(S[:len(a)],n0);U1,X1=UX(S[len(a):],n1)
        print(nm,cross(U0.mean(0),X0.mean(0),U1.mean(0),X1.mean(0),n1/n0),'dU',(U1.mean(0)-U0.mean(0)).round(3).tolist(),flush=True)
