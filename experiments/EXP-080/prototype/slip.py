import numpy as np, numba as nb
def ports(A):
    """ports from links of a flat sheet: nbr[v,p] = (dot,port), sign"""
    n=len(A); C=A@A; R=[]
    for v in range(n):
        N=[int(x) for x in np.flatnonzero(A[v])]; a=N[0]; opp=[x for x in N[1:] if C[a,x]==1]
        if len(opp)!=1: return None
        o=opp[0]; b,d=[x for x in N[1:] if x!=o]; R.append([a,b,o,d])
    mu=np.zeros((n,4),np.int64); sg=np.ones((n,4),np.int64); pos=[{x:i for i,x in enumerate(r)} for r in R]
    for v in range(n):
        for p in range(4):
            x=R[v][p]; q=pos[x][v]; mu[v,p]=4*x+q
            # side port p+1 at v leads to y; square v,y,z,x: z neighbor of x on the same side
            y=R[v][(p+1)%4]; side=[j for j in (1,3) if A[y,R[x][(q+j)%4]]]
            if len(side)!=1: return None
            # heading into x means heading port q+2 ; same hand +1 would be q+2+1=q+3
            sg[v,p]=1 if side[0]==3 else -1
    return mu.reshape(-1),sg.reshape(-1)
@nb.njit(cache=True)
def step(mu,sg,tok,act):
    """tok rows: port index 4*v+p (at v, heading p), hand. In place."""
    k=len(tok); U=np.zeros(k,np.int64)
    for i in range(k):
        a=tok[i,0]; b=mu[a]; U[i]=a; tok[i,0]=(b//4)*4+(b%4+2)%4; tok[i,1]*=sg[a]
    for i in range(k):
        if not act[i]: continue
        u,v=U[i]//4,tok[i,0]//4; ok=u!=v
        for j in range(k):
            if j!=i and (U[j]//4==u or U[j]//4==v or tok[j,0]//4==u or tok[j,0]//4==v): ok=False
        if not ok: continue
        s=sg[U[i]]; hu=tok[i,1]*s; a=u*4+(U[i]%4+hu)%4; b=v*4+(tok[i,0]%4+tok[i,1])%4; x,y=mu[a],mu[b]
        if x==b: continue
        sa,sb=sg[a]*s,sg[b]*s
        mu[b]=x; mu[x]=b; mu[a]=y; mu[y]=a; sg[b]=sg[x]=sa; sg[a]=sg[y]=sb
@nb.njit(cache=True)
def unstep(mu,sg,tok,act):
    k=len(tok); U=np.zeros(k,np.int64)
    for i in range(k): U[i]=mu[(tok[i,0]//4)*4+(tok[i,0]%4+2)%4]
    for i in range(k):
        if not act[i]: continue
        u,v=U[i]//4,tok[i,0]//4; ok=u!=v
        for j in range(k):
            if j!=i and (U[j]//4==u or U[j]//4==v or tok[j,0]//4==u or tok[j,0]//4==v): ok=False
        if not ok: continue
        s=sg[U[i]]; hu=tok[i,1]*s; a=u*4+(U[i]%4+hu)%4; b=v*4+(tok[i,0]%4+tok[i,1])%4; x,y=mu[a],mu[b]
        if x==b: continue
        sa,sb=sg[a]*s,sg[b]*s
        mu[b]=x; mu[x]=b; mu[a]=y; mu[y]=a; sg[b]=sg[x]=sa; sg[a]=sg[y]=sb
    for i in range(k): tok[i,1]*=sg[U[i]]; tok[i,0]=U[i]
def adj(mu):
    n=len(mu)//4; A=np.zeros((n,n),int)
    for a in range(4*n): A[a//4,mu[a]//4]+=1
    return A
def squares(mu):
    """number of corners (v,p,p+1) that lie on a 4-cycle closed through ports turning the same way; 4n on a flat sheet"""
    n=len(mu)//4; A=adj(mu); good=0
    for v in range(n):
        for p in range(4):
            x,y=mu[4*v+p]//4,mu[4*v+(p+1)%4]//4
            good+=any(z!=v and A[x,z] and A[y,z] for z in range(n))
    return good
def run(mu,sg,tok,T,act=None):
    mu,sg,tok=mu.copy(),sg.copy(),np.array(tok,np.int64).copy(); act=np.ones(len(tok),bool) if act is None else np.array(act); H=[tok.copy()]; 
    for _ in range(T): step(mu,sg,tok,act); H.append(tok.copy())
    return mu,sg,np.array(H)
