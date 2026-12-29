"""Independent endpoint optimization in the original spin and wedge variables."""
import json
from itertools import combinations
from math import comb
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

HERE = Path(__file__).resolve().parent
TOL = 1e-7


def signs(N):
    return [1]*(N//2)+[-1]*(N//2-1)+[1]


def direct(edges, s, v):
    N = len(s)
    assert sum(s) == 2 and s[v] == 1
    adj = [set() for _ in range(N)]
    for i, j in edges:
        assert 0 <= i < j < N and j not in adj[i]
        adj[i].add(j)
        adj[j].add(i)
    reach, stack = {0}, [0]
    while stack:
        i = stack.pop()
        stack.extend(adj[i]-reach)
        reach.update(adj[i])
    if len(reach) != N:
        return None
    base = 8*N+sum(comb(len(a), 2) for a in adj)
    t = s.copy()
    t[v] = -1
    return tuple(base+7*sum(spin[i]*spin[j] for i, j in edges) for spin in (s, t))


def rebuild(edges, s, v):
    # Reverse the numerical labels, then reconstruct from the upper triangle.
    n = len(s)
    adj = np.zeros((n, n), dtype=bool)
    for i, j in edges:
        adj[n-1-j, n-1-i] = True
    new = [(i, j) for i in range(n) for j in range(i+1, n) if adj[i, j]]
    return direct(new, s[::-1], n-1-v)


def witnesses(N):
    n = N//2
    v = N-1
    Q = lambda k: n+(k-1)%n
    original = sorted((i, Q(i+j)) for i in range(n) for j in range(4))
    changed = sorted([(i, j) for i, j in original if j != v]+[(0, v), (Q(1), v)])
    return original, changed


def exhaustive(N):
    s = signs(N)
    edges = list(combinations(range(N), 2))
    connected = 0
    best, count = 10**9, 0
    for mask in range(1 << len(edges)):
        if mask.bit_count() < N-1:
            continue
        selected = [e for k, e in enumerate(edges) if mask >> k & 1]
        energies = direct(selected, s, N-1)
        if energies is None:
            continue
        connected += 1
        value = max(energies)
        if value < best:
            best, count = value, 0
        count += value == best
    return dict(level=best, graphs=connected, minimizers=count)


def independent(N):
    # Fix the signed labelling by permutation symmetry. Optimize over every
    # edge, with a signed continuous flow on each edge enforcing connectivity.
    s = signs(N)
    edges = list(combinations(range(N), 2))
    m = len(edges)
    # e[m] binary, flow[m] continuous, wedge[N] continuous, peak continuous.
    p = 2*m+N+1
    lower = np.zeros(p)
    lower[m:2*m] = 1-N
    upper = np.full(p, np.inf)
    upper[:m] = 1
    integrality = np.zeros(p)
    integrality[:m] = 1
    cost = np.zeros(p)
    cost[-1] = 1
    rows, lbs, ubs = [], [], []

    def add(row, lo=-np.inf, hi=np.inf):
        rows.append(row)
        lbs.append(lo)
        ubs.append(hi)

    for k in range(m):
        for sign in (-1, 1):
            a = np.zeros(p)
            a[m+k], a[k] = sign, 1-N
            add(a, hi=0)
    for i in range(N):
        a = np.zeros(p)
        a[m:2*m] = [int(i == u)-int(i == v) for u, v in edges]
        rhs = N-1 if i == 0 else -1
        add(a, rhs, rhs)
        # Exact epigraph of d choose 2 at all integer degrees.
        for k in range(1, N-1):
            a = np.zeros(p)
            a[2*m+i] = 1
            a[:m] = [-k*int(i in edge) for edge in edges]
            add(a, lo=-k*(k+1)//2)
    for flip in (1, -1):
        a = np.zeros(p)
        a[-1] = 1
        a[2*m:-1] = -1
        a[:m] = [-7*s[i]*s[j]*(flip if j == N-1 else 1) for i, j in edges]
        add(a, lo=8*N)
    A = np.stack(rows)
    sol = milp(cost, integrality=integrality, bounds=Bounds(lower, upper),
               constraints=LinearConstraint(A, lbs, ubs),
               options=dict(mip_rel_gap=0.0, time_limit=42.0))
    assert sol.success and sol.status == 0 and sol.mip_gap == 0, sol.message
    x = sol.x
    assert np.isfinite(x).all()
    residual = max(np.max(lower-x), np.max(x-upper), np.max(lbs-A@x),
                   np.max(A@x-ubs), np.max(abs(x[:m]-np.rint(x[:m]))))
    chosen = [edge for edge, flag in zip(edges, x[:m]) if flag > 0.5]
    pair = direct(chosen, s, N-1)
    assert pair is not None
    level = max(pair)
    residual = max(residual, abs(level-sol.fun), abs(level-sol.mip_dual_bound))
    assert residual < TOL, residual
    assert pair == rebuild(chosen, s, N-1)
    if N >= 8:
        assert sorted(s[i] for i, j in chosen if j == N-1) == [-1, 1]
        assert all(s[i] != s[j] for i, j in chosen if j != N-1)
    return dict(N=N, level=level, energies=list(pair), gap=float(sol.mip_gap),
                max_residual=float(residual), edges=[list(e) for e in chosen])


def run():
    tested = list(range(8, 129, 2))
    for N in tested:
        original, changed = witnesses(N)
        for edges, expected in ((original, (56, 0)), (changed, (18, 18))):
            assert direct(edges, signs(N), N-1) == expected
            assert rebuild(edges, signs(N), N-1) == expected
    small = {str(n): exhaustive(n) for n in (4, 6)}
    solved = [independent(n) for n in (4, 6, 8, 10, 18)]
    for row in solved:
        n = row["N"]
        assert row["level"] == (23 if n == 4 else 21 if n == 6 else 18)
        if n <= 6:
            assert small[str(n)]["level"] == row["level"]
    return dict(witness_sizes=tested, exhaustive=small, optimization=solved)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = run()
    path = HERE/"checks.json"
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf8"))
        # Multiple minimizers are possible. Compare optima, validate stored graphs.
        for a, b in zip(saved["optimization"], result["optimization"], strict=True):
            N = a["N"]
            assert (N, a["level"]) == (b["N"], b["level"])
            assert a["gap"] == 0 and a["max_residual"] < TOL
            assert tuple(a["energies"]) == direct(a["edges"], signs(N), N-1)
            assert max(a["energies"]) == a["level"]
        assert saved["exhaustive"] == result["exhaustive"]
        assert saved["witness_sizes"] == result["witness_sizes"]
    else:
        with path.open("x", encoding="utf8") as out:
            json.dump(result, out, indent=2)
            out.write("\n")
    print(result["exhaustive"])
    for row in result["optimization"]:
        print(row["N"], row["energies"], row["gap"], row["max_residual"])
