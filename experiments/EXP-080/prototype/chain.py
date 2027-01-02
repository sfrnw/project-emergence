"""Check the relay construction: M builders, one passenger."""
import sys; sys.path[:0]=["experiments/EXP-080/prototype"]
from slip import *
def grid(W,H):
    """torus W x H with ports 0 right,1 up,2 left,3 down ; dot = y*W+x"""
    n=W*H; mu=np.zeros(4*n,np.int64)
    for y in range(H):
        for x in range(W):
            v=y*W+x
            for p,(dx,dy) in enumerate(((1,0),(0,1),(-1,0),(0,-1))): mu[4*v+p]=4*(((y+dy)%H)*W+(x+dx)%W)+(p+2)%4
    return mu,np.ones(4*n,np.int64)
def relay(M,k,gapc=3,passenger=True):
    # passenger starts at height k above first X0 ; builders: rows descending
    c=gapc; W=M*(k+c*M)+20+k; H=k+c*M+12; mu,sg=grid(W,H); at=lambda x,y:y*W+x
    top=H-3; y1=top-k-0; x=5; tok=[]
    # passenger at (x, top) heading down reaches X0=(x,y1) at tick k: y1=top-k ; builder row y1-1
    if passenger: tok.append([4*at(x,top)+3,1])
    t=k; y=y1-1; xs=x
    for j in range(M):
        tok.append([4*at(xs,y)+0,1])     # heads right, hand +1 = up
        xs=xs+t; y-=c; t+=c
    T=k+c*(M-1)+1; m,s,Hh=run(mu,sg,tok,T)
    return T,[(int(h[0,0])//4%W,int(h[0,0])//4//W) for h in Hh] if passenger else None,{int(a)//4 for a in Hh[-1][:,0]},W
if __name__=="__main__":
    for M,k in((1,6),(2,6),(4,8),(8,16),(12,24)):
        T,p,occ,W=relay(M,k); _,_,occ0,_=relay(M,k,passenger=False); x0,y0=p[0]; x1,y1=p[-1]; print(M,k,"ticks",T,"passenger from",p[0],"to",p[-1],"grid distance",abs(x1-x0)+abs(y1-y0),"per tick",round((abs(x1-x0)+abs(y1-y0))/T,1),"end dot occupied without passenger",(y1*W+x1) in occ0, [q for q in p if 1][:0])
