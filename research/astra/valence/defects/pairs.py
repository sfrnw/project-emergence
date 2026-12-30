"""Exhaustive challenge to the pair-count lemma using exact integer arithmetic."""
from collections import Counter
from itertools import permutations, product
from math import factorial, prod


def cycles(p):
    remaining = set(range(len(p)))
    out = []
    while remaining:
        i = min(remaining)
        parts = []
        while i in remaining:
            parts.append(i)
            remaining.remove(i)
            i = p[i]
        out.append(parts)
    return out


def components(x, y):
    todo = set(range(len(x)))
    count = 0
    while todo:
        stack = [todo.pop()]
        count += 1
        while stack:
            i = stack.pop()
            for j in (x[i], y[i]):
                if j in todo:
                    stack.append(j)
                    todo.remove(j)
    return count


def conjugate(p, change):
    result = [-1]*len(p)
    for i, j in enumerate(p):
        result[change[i]] = change[j]
    return tuple(result)


def verify(m):
    perms = list(permutations(range(m)))
    size = factorial(m)
    image = {p: [conjugate(p, s) for s in perms] for p in perms}
    types = {x: tuple(sorted(map(len, cycles(x)))) for x in perms}
    by_type = Counter(types.values())
    fixed = {x: {s for s, z in enumerate(image[x]) if z == x} for x in perms}
    for x in perms:
        z = prod(a**u * factorial(u) for a, u in Counter(types[x]).items())
        assert z == len(fixed[x]) and by_type[types[x]] * z == size
    canonical = {}
    labelled = Counter()
    seen_types = {}
    for x, y in product(perms, repeat=2):
        bad = {i for i in range(m) if x[y[i]] != y[x[i]]}
        k = len(bad)
        c = components(x, y)
        assert len(set(types[x])) <= k+c
        for walk in cycles(x):
            if bad.isdisjoint(walk):
                assert sorted(y[i] for i in walk) in [sorted(w) for w in cycles(x)]
        key = min(zip(image[x], image[y]))
        assert canonical.setdefault(key, (k, c)) == (k, c)
        labelled[k, c] += 1
        seen_types.setdefault((k, c), set()).add(types[x])
        assert len(fixed[x] & fixed[y]) <= m**c
    # Burnside count by summing the number of ordered pairs fixed by each relabeling.
    burnside = Counter()
    for s in range(size):
        commutant = [x for x in perms if s in fixed[x]]
        for x, y in product(commutant, repeat=2):
            k = sum(a != b for a, b in zip(conjugate(x, y), x))
            burnside[k, components(x, y)] += 1
    counts = Counter(canonical.values())
    assert burnside == Counter({key: value*size for key, value in counts.items()})
    assert sum(counts.values()) * size == sum(len(v)**2 for v in fixed.values())
    assert sum(labelled.values()) == size**2
    for k in range(m+1):
        for c in range(1, m+1):
            keys = [(i, j) for i in range(k+1) for j in range(1, c+1)]
            t = len(set().union(*(seen_types.get(key, set()) for key in keys)))
            actual = sum(counts[key] for key in keys)
            pairs = sum(labelled[key] for key in keys)
            assert t <= (m+1)**(2*(k+c))
            assert pairs <= t*size*(m+1)**k
            assert actual*size <= pairs*m**c
            assert actual <= (m+1)**(3*(k+c))
    identity = perms[0]
    assert components(identity, identity) == m and len(fixed[identity]) == size
    return dict(m=m, labelled=size**2, classes=len(canonical), commuting=sum(
        v for (k, c), v in counts.items() if not k), strata=[
            dict(errors=k, orbits=c, classes=v, pairs=labelled[k, c])
            for (k, c), v in sorted(counts.items())])


def run():
    return [verify(m) for m in range(1, 6)]
