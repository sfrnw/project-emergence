"""Encode labelled states through partial directed frame moves. Decode without vertex lookups."""
from itertools import combinations, permutations
from collections import deque
import networkx as nx

D4 = tuple(tuple((a + sign*i) % 4 for i in range(4))
           for a in range(4) for sign in (1, -1))


def star_frames(g, u):
    if len(g[u]) != 4:
        return []
    around = {x: set() for x in g[u]}
    for x, y in combinations(g[u], 2):
        corners = set(g[x]) & set(g[y]) - {u}
        if len(corners) > 1:
            return []
        if corners:
            around[x].add(y)
            around[y].add(x)
    if any(len(nb) != 2 for nb in around.values()):
        return []
    return [(u, p) for p in permutations(g[u])
            if all(p[i-1] in around[p[i]] for i in range(4))]


def partial_maps(g, rng):
    stars = {u: star_frames(g, u) for u in g}
    assert all(len(s) in (0, 8) for s in stars.values())
    frames = [f for group in stars.values() for f in group]
    rng.shuffle(frames)
    number = {f: i for i, f in enumerate(frames)}
    maps = []
    for direction in (0, 1):
        move = []
        for u, ports in frames:
            v = ports[direction]
            if not stars[v]:
                move.append(None)
                continue
            candidates = [(v, p) for _, p in stars[v] if p[direction-2] == u and all(
                g.has_edge(ports[j], p[j]) for j in ((direction-1) % 4, (direction+1) % 4))]
            assert len(candidates) == 1
            move.append(number[candidates[0]])
        maps.append(move)
    return frames, number, maps


def with_inverses(partial):
    inverse = []
    for move in partial:
        back = [None]*len(move)
        for i, j in enumerate(move):
            if j is not None:
                assert back[j] is None
                back[j] = i
        inverse.append(back)
    return [*partial, *inverse]


def forests(moves):
    seen = set()
    for i in range(len(moves[0])):
        if i in seen:
            continue
        queue = deque([i])
        seen.add(i)
        edges = []
        while queue:
            u = queue.popleft()
            for d, move in enumerate(moves):
                v = move[u]
                if v is not None and v not in seen:
                    queue.append(v)
                    seen.add(v)
                    edges.append((u, d, v))
        yield i, edges


def complete(partial, reverse):
    full, tags = [], []
    for d, move in enumerate(partial):
        misses = [i for i, x in enumerate(move) if x is None]
        targets = sorted(set(range(len(move)))-set(move), reverse=reverse)
        assert len(misses) == len(targets)
        perm = move.copy()
        for u, v in zip(misses, targets):
            perm[u] = v
            tags.append((d, u))
        full.append(perm)
    return full, tags


def encode(g, signs, rng, reverse):
    frames, number, partial = partial_maps(g, rng)
    full, tags = complete(partial, reverse)
    images = []
    for root, _ in forests(with_inverses(partial)):
        u, ports = frames[root]
        images.append([number[u, tuple(ports[i] for i in change)] for change in D4])
    good = list(dict.fromkeys(u for u, _ in frames))
    bad = sorted(set(g)-set(good))
    labels = good+bad
    slot = {v: i for i, v in enumerate(labels)}
    fringe, improper = [], []
    for x, y in g.edges:
        edge = tuple(sorted((slot[x], slot[y])))
        if edge[1] >= len(good):
            fringe.append(edge)
        if signs[x] == signs[y]:
            improper.append(edge)
    # "labels" is the final n! assignment. No frame-to-vertex map goes to the decoder.
    return dict(full=full, tags=tags, images=images, fringe=fringe,
                improper=improper, labels=labels, sign=signs[labels[0]])


def decode(code):
    partial = [p.copy() for p in code["full"]]
    for d, i in code["tags"]:
        partial[d][i] = None
    moves = with_inverses(partial)
    fibers = [set() for _ in partial[0]]
    trees = list(forests(moves))
    assert len(trees) == len(code["images"])
    for (root, tree), targets in zip(trees, code["images"]):
        for change, target in zip(D4, targets):
            image = {root: target}
            for u, d, v in tree:
                image[v] = moves[change.index(d)][image[u]]
                assert image[v] is not None
            for u, dest in image.items():
                fibers[u].add(dest)
                for d in range(4):
                    v = moves[d][u]
                    assert moves[change.index(d)][dest] == image.get(v)
    assert all(len(s) == 8 and i in s and all(fibers[j] == s for j in s)
               for i, s in enumerate(fibers))
    starts = sorted({min(s) for s in fibers})
    slot = {m: i for i, m in enumerate(starts)}
    ids = [slot[min(s)] for s in fibers]
    g = nx.Graph()
    g.add_nodes_from(range(len(code["labels"])))
    for move in partial:
        g.add_edges_from((ids[i], ids[j]) for i, j in enumerate(move) if j is not None)
    g.add_edges_from(code["fringe"])
    signs = {0: code["sign"]}
    improper = set(map(tuple, code["improper"]))
    for i, j in nx.bfs_edges(g, 0):
        signs[j] = signs[i] if tuple(sorted((i, j))) in improper else -signs[i]
    labels = dict(enumerate(code["labels"]))
    return nx.relabel_nodes(g, labels), {labels[i]: s for i, s in signs.items()}
