"""Verify energy and transition certificates, including exact proposal weights."""
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent


def edge(u, v):
    assert u != v
    return (min(u, v), max(u, v))


def template(n):
    assert n >= 4
    def p(i):
        return i % n

    def q(i):
        return n + i % n

    v = q(0)
    edges = {edge(p(i), q(i+j)) for i in range(n) for j in range(4)}
    paths = [(v, p(i+1), q(i+1), p(i)) for i in (-3, -2)]
    paths.extend([(v, p(0), q(1), p(-1)), (v, p(0), q(1)), (v,),
                  (v, q(1), p(0)), (v, q(1), p(0), q(2)), (v, q(1), p(0), q(3))])
    return edges, [1]*n+[-1]*n, paths


def adjacency(edges, N):
    adj = [set() for _ in range(N)]
    for i, j in edges:
        assert 0 <= i < j < N and j not in adj[i]
        adj[i].add(j)
        adj[j].add(i)
    reach, stack = {0}, [0]
    while stack:
        nxt = adj[stack.pop()]-reach
        reach.update(nxt)
        stack.extend(nxt)
    assert len(reach) == N
    return adj


def measure(edges, s):
    N = len(s)
    adj = adjacency(edges, N)
    degree = list(map(len, adj))
    D = sum((d-4)**2 for d in degree)
    bad = sum(s[u] == s[v] for u, v in edges)
    E = 8*N+sum(comb(d, 2) for d in degree)+7*sum(s[u]*s[v] for u, v in edges)
    assert 2*E == D+28*bad
    return [sum(s), D, bad, E]


def proposal(adj, s, path):
    """Conditional on family, summed over all witnesses of this toggle."""
    N = len(s)
    assert len(set(path)) == len(path)
    assert all(v in adj[u] for u, v in zip(path, path[1:]))
    u, v = path[0], path[-1]
    d = list(map(len, adj))
    if len(path) == 1:
        assert sum(s[j] for j in adj[u]) == 0
        return F(1, 2*N)
    if len(path) == 3:
        return sum(F(2, N*d[z]*(d[z]-1)) for z in adj[u] & adj[v])
    assert len(path) == 4
    return sum(F(d[i]+d[j], N*d[i]*d[j]*(d[i]-1)*(d[j]-1))
               for i in adj[u]-{v} for j in adj[i] & adj[v]-{u})


def enumerate_choices(adj, s, path):
    # Generate ordered choices from each possible first center. Retain
    # only choices that can give the required unordered pair.
    N = len(s)
    if len(path) == 1:
        v = path[0]
        before = sum(7*s[v]*s[j] for j in adj[v])
        assert before == -before
        return F(1, N)/2
    pair = {path[0], path[-1]}
    mass = F(0)
    for i, neighbors in enumerate(adj):
        d = len(neighbors)
        for u in neighbors:
            if u not in pair:
                continue
            for j in neighbors:
                if j == u:
                    continue
                prob = F(1, N*d*(d-1))
                if len(path) == 3:
                    if j in pair:
                        mass += prob
                elif len(adj[j]) >= 2:
                    for w in adj[j]:
                        if w != i and w != u and w in pair:
                            mass += prob/(len(adj[j])-1)
    return mass


TRACE = [[0, 0, 0, 0], [0, 2, 0, 1], [0, 6, 0, 3], [0, 12, 0, 6],
         [0, 8, 1, 18], [2, 8, 1, 18], [2, 14, 0, 7], [2, 10, 0, 5], [2, 8, 0, 4]]


def replay(edges, spins, paths, expected):
    s, e = spins.copy(), set(edges)
    rows = [measure(e, s)]
    weights = []
    for path in paths:
        adj = adjacency(e, len(s))
        p = proposal(adj, s, path)
        assert p == enumerate_choices(adj, s, path) and 0 < p <= 1
        if len(path) == 1:
            s[path[0]] *= -1
        else:
            e.symmetric_difference_update({edge(path[0], path[-1])})
        rows.append(measure(e, s))
        weights.append(str(p))
    assert rows == expected
    return e, s, weights


def verify(n, reverse_labels):
    edges, spins, paths = template(n)
    if reverse_labels:
        old = edges
        edges = {(i, j) for i, j in combinations(range(2*n), 2)
                 if (2*n-1-j, 2*n-1-i) in old}
        spins = spins[::-1]
        paths = [tuple(2*n-1-i for i in path) for path in paths]
    a, sa, up = replay(edges, spins, paths, TRACE)
    b, sb, down = replay(a, sa, paths[::-1], TRACE[::-1])
    assert b == edges and sb == spins and down == up[::-1]
    return down


def run():
    from search_check import search
    rows = []
    for n in range(4, 65):
        mass = verify(n, False)
        assert mass == verify(n, True)
        rows.append(dict(N=2*n, conditional_mass=mass))
    results = [search(n) for n in (4, 5, 9)]
    assert all(row["peak"] == 18 for row in results)
    return dict(columns=["M", "D", "F", "E"], direction="A to B", states=TRACE[::-1],
                moves=["L3", "L3", "L2", "spin", "L2", "L3", "L3", "L3"],
                checks=rows, independent=results)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = run()
    path = HERE/"checks.json"
    if path.exists():
        assert json.loads(path.read_text(encoding="utf8")) == result
    else:
        with path.open("x", encoding="utf8") as out:
            json.dump(result, out, indent=2)
            out.write("\n")
    print(len(result["checks"]), result["checks"][0], result["independent"])
