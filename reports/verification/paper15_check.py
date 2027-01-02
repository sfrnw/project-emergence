"""An independent sparse simulator and finite counterexamples for Moving Links and Fixed Cells."""
from emergence.compute import full_speed
if __name__ == "__main__":
    full_speed()

from collections import Counter
from itertools import combinations, permutations
from random import Random
import json

# A port is ((x, y), p), a walker (port, hand). Values 0,1,2,3 point E,N,W,S.
def shift(port, d):
    return port[0], (port[1]+d)%4


def grid(port):
    (x,y),p = port
    dx,dy = [(1,0),(0,1),(-1,0),(0,-1)][p]
    return (((x+dx,y+dy),(p+2)%4),1)


class Matching:
    def __init__(self, base=grid):
        self.base, self.changed = base, {}

    def read(self, p):
        return self.changed.get(p) or self.base(p)

    def set(self, p, q, s):
        if (q,s)==self.base(p):
            self.changed.pop(p,None)
        else:
            self.changed[p]=(q,s)

    def swaps(self, moves):
        # Move both ends of each old edge once, including edges between two swaps.
        route = {}
        for a,b,s in moves:
            assert a!=b and a not in route and b not in route
            route[a],route[b]=(b,s),(a,s)
        edges = [(p,*self.read(p)) for p in route]
        for p,q,sign in edges:
            u,x=route[p]
            v,y=route.get(q,(q,1))
            self.set(u,v,sign*x*y)
            self.set(v,u,sign*x*y)
        for p in self.changed:
            q,s=self.read(p)
            assert p!=q and self.read(q)==(p,s)

    def step(self, walkers, reverse=False):
        flights=[]
        for a,h in walkers:
            if reverse:
                prev,s=self.read(shift(a,2))
                flights.append(((prev,s*h),(a,h),s))
            else:
                q,s=self.read(a)
                flights.append(((a,h),(shift(q,2),s*h),s))
        ends=Counter(v for ((a,_),(b,_),_) in flights for v in (a[0],b[0]))
        free={i for i,((a,_),(b,_),_) in enumerate(flights)
              if ends[a[0]]==ends[b[0]]==1}
        self.swaps([(shift(a,h),shift(b,g),s)
                    for i,((a,h),(b,g),s) in enumerate(flights) if i in free])
        for (a,h),(b,g),s in flights:
            assert self.read(a)==(shift(b,2),s) and g==h*s
        return [f[0 if reverse else 1] for f in flights],free


def ride(k,m,hand):
    x=[0]
    for j in range(m):
        x.append(x[-1]+k+3*j)
    builders=[(((x[j],-3*j-1),0),1) for j in range(m)]
    start=builders+([(((0,k),3),hand)] if hand else [])
    net=Matching()
    walkers=start
    total=k+3*(m-1)+1
    misses=0
    for t in range(1,total+1):
        walkers,free=net.step(walkers)
        blocked=set()
        for j in range(m):
            contact=k+3*j
            if hand and t==contact+1:
                blocked={j,m}
            assert walkers[j]==(((x[j]+t,-3*j-1),0),1)
            lower=((x[j],-3*j),3)
            offset=min(t,contact) if hand else t
            assert net.read(lower)==(((x[j]+offset,-3*j-1),1),1)
        assert set(range(len(start)))-free==blocked
        misses+=bool(blocked)
        if hand:
            jumps=sum(t>k+3*j for j in range(m))
            assert walkers[-1]==(((x[jumps],k-t),3),hand)
    assert misses==(m if hand else 0)
    target=(x[-1],2-3*m)
    assert sum(a[0]==target for a,_ in walkers)==bool(hand)
    for _ in range(total):
        walkers,_=net.step(walkers,True)
    assert walkers==start and not net.changed
    return total,x[-1]


def signed_stress(count):
    # Two independent crossed signs act at opposite ends of one side edge.
    net=Matching()
    u,v=((0,1),0),((1,1),2)
    net.set(u,v,-1)
    net.set(v,u,-1)
    before=net.changed.copy()
    walkers=[(((0,0),0),1),(u,-1)]
    after,free=net.step(walkers)
    assert free=={0,1}
    assert net.read(((1,0),1))==(((1,1),1),-1)
    assert net.step(after,True)[0]==walkers and net.changed==before
    rng=Random(1531)
    for _ in range(count):
        ports=[((i,0),p) for i in range(8) for p in range(4)]
        rng.shuffle(ports)
        edges={}
        for a,b in zip(ports[::2],ports[1::2]):
            s=rng.choice((-1,1))
            edges[a],edges[b]=(b,s),(a,s)
        net=Matching(edges.__getitem__)
        walkers=rng.sample([(p,h) for p in ports for h in (-1,1)],rng.randrange(1,11))
        new,free=net.step(walkers)
        old,again=net.step(new,True)
        assert free==again and old==walkers and not net.changed


def surface(length=9,height=7,skew=0):
    # Quotient by (length,0) and (skew,height).
    def base(p):
        ((x,y),d),s=grid(p)
        turns,y=divmod(y,height)
        return (((x-skew*turns)%length,y),d),s
    return Matching(base)


def adjacent(net, vertices):
    return {v:{net.read((v,p))[0][0] for p in range(4)} for v in vertices}


def pair_counts(neighbors,v):
    return sorted(len(neighbors[a]&neighbors[b]) for a,b in combinations(neighbors[v],2))


def slip():
    length=9
    defects=[]
    for height,skew in [(7,0),(4,1)]:
        net=surface(length,height,skew)
        vertices=[(i,j) for i in range(length) for j in range(height)]
        walkers=[(((0,0),0),1)]
        for t in range(length+1):
            adj=adjacent(net,vertices)
            perfect=[pair_counts(adj,v)==[1,1,2,2,2,2] for v in vertices]
            if t==0:
                assert all(perfect)
            if t==length-1:
                assert all(perfect)==(height==7)
                if height==4:
                    assert pair_counts(adj,(0,0))==[1,2,2,2,2,2]
            partners=[net.read(((i,0),1))[0][0] for i in range(length)]
            if t<length:
                assert partners==[((i+1 if i<t else 0 if i==t else i),1)
                                  for i in range(length)]
            else:
                assert partners[0]==(0,1) and partners[-1]==(1,1)
            if height==7:
                defects.append(sum(partners[(i+1)%length] not in adj[partners[i]]
                                   for i in range(length)))
            walkers,_=net.step(walkers)
    assert defects==[0,2,3,3,3,3,3,2,0,2]
    return defects


def endpoint_count():
    """Audit the revised count, including the allowed triangular period."""
    for length in [3,*range(5,25)]:
        net=surface(length,7)
        vertices=[(i,j) for i in range(length) for j in range(7)]
        adj=adjacent(net,vertices)
        for v,nbr in adj.items():
            assert pair_counts(adj,v)==[1,1,2,2,2,2]
            assert all(sum(len(adj[x]&adj[y])==2 for y in nbr-{x})==2 for x in nbr)
        walkers=[(((0,0),0),1)]
        for k in range(1,length):
            walkers,free=net.step(walkers)
            assert free=={0}
            side=[net.read(((i,0),1))[0][0] for i in range(length)]
            current=adjacent(net,vertices)
            missing=sum(y not in current[x] for x,y in zip(side,side[1:]+side[:1]))
            expected=0 if k==length-1 or length==3 else 2 if k in (1,length-2) else 3
            assert missing==expected,(length,k,missing)


def ring_counterexample():
    # Adjacent transpositions give the cubic truncated octahedron graph.
    graph={}
    for p in permutations(range(4)):
        for t in (0,1):
            nbr={(p,1-t)}
            for i in range(3):
                q=list(p)
                q[i],q[i+1]=q[i+1],q[i]
                nbr.add((tuple(q),t))
            graph[p,t]=nbr
    for v,nbr in graph.items():
        assert pair_counts(graph,v)==[1,1,2,2,2,2]
        degree=sorted(sum(len(graph[a]&graph[b])==2 for b in nbr if a!=b) for a in nbr)
        assert degree==[1,2,2,3]
    return len(graph)


if __name__=="__main__":
    signed_stress(1000)
    endpoint_count()
    cases={}
    for k,m in [(6,1),(6,2),(6,6),(7,3),(12,4),(24,12),(36,12),(60,20)]:
        for hand in (-1,0,1):
            cases[f"{k},{m}"]=ride(k,m,hand)
    print(json.dumps(dict(rides=cases,signed_trials=1000,open_by_step=slip(),
                          ring_counterexample=ring_counterexample()),indent=2))
