"""Lean statements on reversible counting rules, checked against separate brute-force programs.

The first test compares the statements with expected types and audits the axioms. The others run
small independent simulations of the same statements, so that a slip in a definition would show.
"""
from __future__ import annotations

from itertools import permutations, product
import json
import os
from pathlib import Path
import random
import re
import subprocess

import numpy as np
import pytest

from test_lean_proofs import ALLOWED_AXIOMS, LEAN_DIR, ROOT, _find_lake

BORN = {2, 3, 5, 6, 7}
LINKED = [(1, 0), (-1, 0), (0, 1), (0, -1)]
AROUND = LINKED+[(1, 1), (1, -1), (-1, 1), (-1, -1)]


def test_statements_and_axioms() -> None:
    lake = _find_lake()
    if lake is None:
        pytest.skip("Lean 4 is unavailable")
    env = os.environ | {"PATH": str(Path(lake).parent)+os.pathsep+os.environ.get("PATH", "")}
    subprocess.run([lake, "build"], cwd=LEAN_DIR, env=env, timeout=400, check=True)
    done = subprocess.run([lake, "env", "lean", "CheckTravelers.lean"], cwd=LEAN_DIR, env=env,
                          capture_output=True, encoding="utf-8", timeout=300)
    assert done.returncode == 0, done.stdout+done.stderr
    wanted = re.findall(r"^#print axioms (\S+)", (LEAN_DIR/"CheckTravelers.lean").read_text(encoding="utf-8"), re.M)
    seen = {name: [] for name in re.findall(r"'([^']+)' does not depend on any axioms", done.stdout)}
    seen |= {name: re.split(r",\s*", used) for name, used in re.findall(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", done.stdout)}
    assert sorted(seen) == sorted(wanted) and len(set(wanted)) == len(wanted) == 18
    assert all(set(used) <= ALLOWED_AXIOMS for used in seen.values())
    # Main theorems are audited with the certified library. This list holds lemmas and variants.
    assert not set(wanted) & set(re.findall(r"^#print axioms (\S+)", (LEAN_DIR/"CheckAxioms.lean").read_text(encoding="utf-8"), re.M))


def tick(before, now, react, around):
    """One step on sets of live cells, without a boundary."""
    counts = {}
    for x, y in now:
        for dx, dy in around:
            counts[x+dx, y+dy] = counts.get((x+dx, y+dy), 0)+1
    changed = {v for v in counts.keys() | now if react[v in now, counts.get(v, 0)]}
    return now, changed ^ before


def ends(cells):
    xs, ys = zip(*cells)
    return max(xs), -min(xs), max(ys), -min(ys)


def test_growth_or_confinement_over_all_tables() -> None:
    """All 512 tables with F(0,0) = 0. Confined and periodic, or four sides at speed one."""
    rng = random.Random(7601)
    keys = [(False, n) for n in range(1, 5)]+[(True, n) for n in range(5)]
    for bits in product((False, True), repeat=9):
        react = {(False, 0): False} | dict(zip(keys, bits))
        cells = list(product(range(2), repeat=2))
        start = [frozenset(), frozenset()]
        while not start[0] | start[1]:
            start = [frozenset(v for v in cells if rng.random() < .5) for _ in range(2)]
        state, seen, sides = start, 0, []
        for t in range(1, 257 if not react[False, 1] else 17):
            state = tick(*state, react, LINKED)
            if react[False, 1]:
                assert state != tuple(start)
                sides.append(ends(state[1]) if state[1] else None)
            else:
                assert state[0] | state[1] <= set(cells)
                if list(map(set, state)) == list(map(set, start)):
                    seen = t
                    break
        if react[False, 1]:
            assert all(tuple(b-a for a, b in zip(p, q)) == (1, 1, 1, 1) for p, q in zip(sides[-5:], sides[-4:]))
        else:
            assert 0 < seen <= 4**4


def graph_rule(A):
    shared = A @ A
    np.fill_diagonal(shared, 0)
    M = ((A > 0) | (shared >= 2)).astype(int)
    born = np.isin(np.arange(len(A)+1), list(BORN))
    return lambda before, now: (now, (~now & born[M @ now]) ^ before)


def ring_test(A):
    """At every dot u, each neighbor has two partners among the others, by one further common neighbor."""
    for u in range(len(A)):
        near = np.flatnonzero(A[u])
        extra = A[near] @ A[near].T-1
        np.fill_diagonal(extra, 0)
        if extra.max() > 1 or (extra.sum(1) != 2).any():
            return False
    return True


def bipartite(A):
    color = -np.ones(len(A), int)
    for root in range(len(A)):
        if color[root] < 0:
            color[root], todo = 0, [root]
            while todo:
                u = todo.pop()
                for v in np.flatnonzero(A[u]):
                    if color[v] < 0:
                        color[v] = 1-color[u]
                        todo.append(v)
                    elif color[v] == color[u]:
                        return False
    return True


def sheet(width, height, slip=0):
    A = np.zeros((width*height,)*2, int)
    at = lambda x, y: (x+slip*(y//height)) % width+width*(y % height)
    for x, y in product(range(width), range(height)):
        for v in (at(x+1, y), at(x, y+1)):
            A[at(x, y), v] = A[v, at(x, y)] = 1
    return A


def share_running(A, ticks=30):
    """Share of all starting dominoes that stay a linked pair, and the number of starts."""
    step, kept, count = graph_rule(A), 0, 0
    for a in range(len(A)):
        for b in np.flatnonzero(A[a, a:])+a:
            for c in np.flatnonzero(A[a]):
                for d in np.flatnonzero(A[b] & A[c]):
                    if c != b and d != a:
                        before, now = np.zeros(len(A), bool), np.zeros(len(A), bool)
                        before[[c, d]] = now[[a, b]] = True
                        for _ in range(ticks):
                            before, now = step(before, now)
                            live = np.flatnonzero(now)
                            if len(live) != 2 or not A[live[0], live[1]]:
                                break
                        else:
                            kept += 1
                        count += 1
    return kept/count, count


def broken(A, a, b, c, d):
    """How many dots are close to both a and b, and whether a pair follows {c, d}, {a, b}."""
    before, now = np.zeros(len(A), bool), np.zeros(len(A), bool)
    before[[c, d]] = now[[a, b]] = True
    first = graph_rule(A)(before, now)[1]
    return int(graph_rule(A)(np.zeros(len(A), bool), now)[1].sum()), first.sum() != 2


def conditions(A, a, b):
    """Squares at the link a-b, common neighbors, and far dots with two neighbors shared with each end."""
    shared = A @ A
    squares = [(c, d) for c in np.flatnonzero(A[a]) for d in np.flatnonzero(A[b] & A[c]) if c != b and d != a]
    far = [v for v in range(len(A)) if not A[v, a] and not A[v, b] and v not in (a, b) and min(shared[v, a], shared[v, b]) >= 2]
    return squares, int(shared[a, b]), far


def test_no_triangle_and_no_far_dot_are_both_needed() -> None:
    # A large torus stands in for the plane. The extra dot touches one link only.
    plane = sheet(12, 12)
    (c, d), (e, f) = conditions(plane, 0, 12)[0]
    assert conditions(plane, 0, 12)[1:] == (0, []) and broken(plane, 0, 12, c, d) == (4, False)
    extra = np.zeros((145, 145), int)
    extra[:144, :144] = plane
    extra[144, [0, 12]] = extra[[0, 12], 144] = 1
    assert conditions(extra, 0, 12) == ([(c, d), (e, f)], 1, []) and broken(extra, 0, 12, c, d) == (5, True)
    twisted = sheet(11, 3, 2)
    squares, common, far = conditions(twisted, 0, 11)
    assert len(squares) == 2 and len(set(sum(squares, ()))) == 4 and common == 0 and len(far) > 0
    assert broken(twisted, 0, 11, *squares[0]) == (4+len(far), True)


def test_dominoes_on_small_sheets() -> None:
    good = sheet(6, 6)
    assert ring_test(good) and bipartite(good) and share_running(good) == (1.0, 144)
    # Odd sheets can work as well. Bipartite is sufficient and not necessary.
    assert ring_test(sheet(5, 7)) and not bipartite(sheet(5, 7)) and share_running(sheet(5, 7))[0] == 1
    # A triangle around a narrow sheet breaks the pairs that lie along it.
    assert ring_test(sheet(3, 8)) and share_running(sheet(3, 8))[0] == .5
    # No triangle, yet a loop of five links makes a far dot close to both ends of a link.
    twisted = sheet(11, 3, 2)
    assert ring_test(twisted) and np.trace(twisted @ twisted @ twisted) == 0
    assert share_running(twisted)[0] == .5
    # A loop of four links fails the ring test itself.
    assert bipartite(sheet(4, 8)) and not ring_test(sheet(4, 8)) and share_running(sheet(4, 8))[0] < 1


def test_archived_closed_sheets_satisfy_the_hypotheses() -> None:
    runs = json.loads((ROOT/"results/EXP-075/summary.json").read_text(encoding="utf-8"))["runs"]
    closed = 0
    with np.load(ROOT/"results/EXP-075/runs.npz") as z:
        for arm in runs:
            for run in runs[arm]:
                A = (z[f"A_{arm}_{run['start']}"] > 0).astype(int)
                assert ring_test(A) == bool(run["closed"])
                closed += bool(run["closed"])
                assert bipartite(A) or not run["closed"]
    assert closed == 39


def test_silent_states_reverse_history() -> None:
    """On random starts the history turns at a silent state or between two equal states, and nowhere else."""
    rng, turned = np.random.default_rng(7603), 0
    for A in (sheet(3, 3), sheet(4, 4), sheet(3, 8)):
        step = graph_rule(A)
        for _ in range(60):
            before, now = rng.random((2, len(A))) < .12
            states = [before, now]
            for _ in range(60):
                states.append(step(states[-2], states[-1])[1])
            code = [s.tobytes() for s in states]
            silent = [t for t in range(1, 60) if (step(np.zeros(len(A), bool), states[t])[1] == 0).all()]
            equal = [t for t in range(60) if code[t] == code[t+1]]
            for m in range(1, 60):
                back = code[m+1] == code[m-1]
                assert back == (m in silent)
                if back:
                    turned += 1
                    assert all(code[m+k] == code[m-k] for k in range(min(m, 61-m)+1))
            pairs = {(code[t], code[t+1]): t for t in range(61)}
            if not silent and not equal:
                # A pair and its mirror image may meet only across a turning point.
                assert not any((b, a) in pairs for a, b in pairs)
    assert turned > 20


def test_equilibrium_weighs_shapes_by_symmetry() -> None:
    """Metropolis moves over all 64 graphs on four labels, energy = number of triangles."""
    n, links = 4, [(i, j) for i in range(4) for j in range(i)]
    states = [frozenset(l for l, on in zip(links, bits) if on) for bits in product((0, 1), repeat=6)]
    place = {s: i for i, s in enumerate(states)}
    cost = lambda s: sum({(j, i), (k, i), (k, j)} <= s for i in range(n) for j in range(i) for k in range(j))
    P = np.zeros((64, 64))
    for s in states:
        for link in links:
            other = s ^ {link}
            P[place[s], place[other]] = min(1, .3**(cost(other)-cost(s)))/7
        P[place[s], place[s]] = 1-P[place[s]].sum()
    values, vectors = np.linalg.eig(P.T)
    law = np.real(vectors[:, np.argmax(values.real)])
    law /= law.sum()
    move = lambda s, g: frozenset(tuple(sorted((g[i], g[j]), reverse=True)) for i, j in s)
    group = list(permutations(range(n)))
    ties = [s for s in states if cost(s) == 0]
    tied_law = sum(law[place[s]] for s in ties)
    for s in ties:
        shape = {move(s, g) for g in group}
        fixed = sum(move(s, g) == s for g in group)
        assert np.isclose(sum(law[place[t]] for t in shape)/tied_law, 24/(len(ties)*fixed))
