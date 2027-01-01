"""EXP-079 archive verification without importing the experiment.

Use --forecast-only for the first lock, --growth-only for the new archive,
or no flags to check both. The first-move checker supplies the independent
assignment solver and counts of legal ordered local proposals. Only the
prepared labels, EXP-048 reference law and random generators are shared
with the primary implementation. For a 100-dot minimum above ten million,
compare just 250,000 cold steps against fast_growth as an additional control.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / d) for d in ("src", "experiments/EXP-048", "research/astra/A01", "reports/verification")]
if __name__ == "__main__":
    from emergence.compute import full_speed
    full_speed()

from collections import Counter
import gzip
import json

import networkx as nx
import numpy as np
from numba import njit
from scipy.special import entr, logsumexp
from scipy.stats import binomtest

from census import candidates, quotient
from check_077 import canon
from check_doors_079 import cost_squared, geometry, local_counts, require
import run_exp048 as ref

OUT = ROOT / "results/EXP-079"
DRAWS = 199999


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def close(got, target):
    np.testing.assert_allclose(got, target, atol=1e-11, rtol=1e-10)


def ci(k, n):
    return np.array(binomtest(int(k), int(n)).proportion_ci(method="exact"))


def census(n):
    table, labels = {}, {}
    for d in candidates(n):
        if d.admissible and d.bipartite:
            g = quotient(d)
            A = nx.to_numpy_array(g, nodelist=range(n), dtype=np.int8)
            canonical, aut = canon(A)
            require(canonical not in labels and aut == d.aut, d.key, "canonical census")
            labels[canonical] = d.key
            colors = nx.bipartite.color(g)
            table[d.key] = (A, np.array([[1 if colors[i] else -1 for i in range(n)]], np.int8), aut)
    require(len(labels) == {64: 17, 100: 25}[n], n, "census length")
    return table, labels


def proposal(A, S):
    """Match the specified stream order, with energies from the other checker."""
    n = len(A)
    pairs = np.column_stack(np.triu_indices(n, 1))
    edges = pairs[A[tuple(pairs.T)] == 1]
    m, holes = len(edges), len(pairs)-len(edges)
    i, j = np.tril_indices(m, -1)
    ordered = np.column_stack((edges[i].repeat(2, axis=0),
                               np.stack((edges[j], edges[j, ::-1]), axis=1).reshape(-1, 2)))
    a, b, x, y = ordered.T
    swaps = ordered[(a != x) & (b != y) & (A[a, x] == 0) & (A[b, y] == 0)]
    sign = 1 - 2*A[tuple(pairs.T)]
    changes = np.vstack((np.column_stack((pairs, -np.ones(len(pairs), int), sign)), swaps))
    excess, ids, mapping = geometry(A, changes, A @ A)
    sq = np.zeros(len(mapping))
    for code, idx in mapping.items():
        if idx:
            sq[idx] = cost_squared(code)
    energy = 2*excess + 10*sq[ids].sum(1)
    spins = S.T @ S
    a, b, x, y = swaps.T
    energy[:len(pairs)] += 15 + 3*sign*spins[tuple(pairs.T)]
    energy[len(pairs):] += 3*(spins[a, x]+spins[b, y]+2)
    # All energies are nonnegative. For additions even the minimum
    # energy 12 dominates the Hastings correction at both temperatures.
    prefactor = np.r_[np.where(sign == 1, .0025/(m+1), .0025/(holes+1)),
                      .035/(m*(m-1)) + local_counts(A, swaps)*.96/(108*n)]
    require(energy.min() >= 0 and energy[:len(pairs)].min() >= 12, "invalid initial energies")
    return changes, {t: np.cumsum(prefactor*np.exp(-energy/(t/100))) for t in (43, 50)}


def sheet(A, S, labels):
    if (A.sum(axis=0) == 4).all() and not np.any(A & (S.T == S)):
        return labels.get(canon(A)[0])
    return None


@njit
def to_candidate(A, S, square, adj, degrees, curv, energy, congestion, seed, T, steps, threshold):
    """Run the original EXP-048 law one attempted step per call until a possible hit."""
    for i in range(steps):
        energy, congestion, _, accepted, seed = ref._run_stage_numba(
            S, A, square, adj, degrees, curv, energy, congestion, -3., 0., 10., 7.5, 2.,
            T, 1, 0, 0, .005, .96, seed)
        if accepted:
            bent = np.count_nonzero(np.abs(curv) > 1e-9)//2
            if bent == 0 or bent >= threshold:
                return i+1, seed, energy, congestion
    return steps, seed, energy, congestion


def replay(A, S, seed, t, limit, labels, growth=False, compare_sparse=False):
    state = list(ref._compute_full_state(A))
    threshold = len(A)**2 if growth else {64: 11, 100: 16}[len(A)]
    if growth:
        for T in (4.5, 2., 1.25, 1., .84, .70, .56):
            state[4], state[5], _, _, seed = ref._run_stage_numba(
                S, A, *state, -3., 0., 10., 7.5, 2., T, 14000*len(A)//64, 0, 0, .50, .35, np.uint64(seed))
    if compare_sparse:
        from emergence.fast_growth import run
        B = A.copy()
        sparse = [v.copy() if isinstance(v, np.ndarray) else v for v in state]
        sparse_seed = seed
    elapsed = 0
    while True:
        bent = np.count_nonzero(np.abs(state[3]) > 1e-9)//2
        hit = "D" if bent >= threshold else sheet(A, S, labels) if bent == 0 else None
        if hit or elapsed == limit:
            return hit, elapsed
        block = min(limit-elapsed, 25000) if compare_sparse else limit-elapsed
        step, seed, state[4], state[5] = to_candidate(
            A, S, *state, np.uint64(seed), t/100, block, threshold)
        elapsed += step
        if compare_sparse:
            sparse[4], sparse[5], _, _, sparse_seed = run(
                S, B, *sparse, -3., 10., 7.5, 2., t/100, step, .005, .96,
                np.uint64(sparse_seed), np.zeros(2, np.int64), True)
            require(sparse_seed == seed and np.array_equal(A, B), "sparse path", elapsed)
            for idx in (0, 2, 3, 5):
                close(sparse[idx], state[idx])
            close(sparse[4], state[4])
            for i, d in enumerate(state[2]):
                require(np.array_equal(sparse[1][i, :d], state[1][i, :d]), "adjacency order", i, elapsed)


def subset_replay(A, S, row, labels, t):
    (a, b, x, y), seed, outcome, steps = row
    B = A.copy()
    for u, v in ([(a, b)] if x < 0 else [(a, b), (x, y), (a, x), (b, y)]):
        B[u, v] ^= 1
        B[v, u] ^= 1
    require(replay(B, S, seed, t, steps, labels) == (outcome, steps), "excursion replay", row)


def check_trials(n, table, labels, forecast, pilot, exits):
    seen, groups, prefixes, potential = set(), set(), [], []
    names = sorted(table)
    require([d["key"] for d in forecast["records"]] == names, "forecast order")
    for i, d in enumerate(forecast["records"]):
        name = names[i]
        A, S, aut = table[name]
        moves, cdf = proposal(A, S)
        base = pilot.pop((n, i, 43))
        mass = sum(base["mass"].values())
        trials = (2048 if n == 64 else 4096)*(4 if mass > 5e-6 else 1)
        batches = [base, pilot.pop((n, i, 50))]
        batches.extend(exits.pop((n, i, offset)) for offset in range(0, trials, 512))
        outcomes = []
        for b, batch in enumerate(batches):
            t = 50 if b == 1 else 43
            phase = 1 if b < 2 else 2
            size = 512 if phase == 2 else 32 if t == 43 else 8
            require(batch["key"] == name and batch["t"] == t and len(batch["rows"]) == size, "batch", n, i, b)
            require(abs(sum(batch["mass"].values())/cdf[t][-1]-1) < 1e-9, "first mass", n, i, t)
            if phase == 2:
                require(batch["mass"] == base["mass"] and batch["offset"] == len(outcomes), "block", i, b)
            for j, row in enumerate(batch["rows"], start=batch.get("offset", 0)):
                move, seed, hit, steps = row
                stream = np.random.default_rng([79079, phase, n, t, i, j])
                pos = cdf[t].searchsorted(stream.uniform(0, cdf[t][-1]))
                require(moves[pos].tolist() == move and int(stream.integers(1, 2**63-1)) == seed,
                        "move or stream", n, i, t, phase, j)
                require(seed not in seen and (hit == "D" or hit in table)
                        and isinstance(steps, int) and 0 <= steps <= (2000000 if phase == 1 else 100000000), "row", row)
                seen.add(seed)
                if phase == 2:
                    outcomes.append(hit)
                category = ("pilot", t) if phase == 1 else ("exit" if hit == "D" else "return" if hit == name else "conversion")
                if steps > 2000000:
                    category = "extended"
                    print("delayed passage", n, name, j, hit, steps, flush=True)
                if category not in groups:
                    subset_replay(A, S, row, labels, t)
                    groups.add(category)
        counts = Counter(outcomes)
        k = counts["D"]
        require(d["outcomes"] == counts and d["hits"] == k and d["trials"] == trials and
                d["aut"] == aut and d["mass"] == mass and d["conversions"] == trials-counts[name]-k,
                "outcomes", name)
        close([d["rate"]/mass, d["estimate"]/mass], [k/trials, (2*k+1)/(2*trials+2)])
        close(np.array(d["ci"])/mass, ci(k, trials))
        prefixes.append(np.array(outcomes) == "D")
        potential.append(mass/aut)
        print(n, name, "trials", trials, "hits", k, flush=True)
    w = np.array(potential)
    trials = np.array(list(map(len, prefixes)))
    weights = w*np.array([(p.sum()+.5)/(len(p)+1) for p in prefixes])
    close(forecast["p"], weights/weights.sum())
    K = int(.85*min(trials*w.sum()/w))
    selected = np.random.default_rng([79079, 3, n]).multinomial(K, w/w.sum())
    synthetic = None if any(selected > trials) else [int(y[:m].sum()) for y, m in zip(prefixes, selected)]
    require(forecast["K"] == K and forecast["selected"] == selected.tolist() and
            forecast["synthetic"] == synthetic, "synthetic prefix", n)
    print(n, "seeds checked", len(seen), "reference replays", len(groups), flush=True)


def probabilities(n, table, f):
    dev = read(ROOT / "results/EXP-077/summary.json")["runs"][str(n)]
    seen = Counter(r["shape"] for r in dev if r["closed"] is not None)
    data = np.array([seen[key] for key in sorted(table)])
    count = np.array([1/table[key][2] for key in sorted(table)])
    return {"doors": np.array(f["p"]), "counting": count/count.sum(),
            "equal": np.full(len(table), 1/len(table)), "empirical": data/data.sum()}, (data+.5)/(data.sum()+len(data)/2)


def statistics(x, law, alternative):
    score = x @ np.log(law)
    size = x.sum(axis=-1)
    dev = 2*(-size*np.log(size)-entr(x).sum(axis=-1)-score)
    return np.array([dev, x @ np.log(alternative)-score])


def check_power(n, table, f, power):
    laws, alternative = probabilities(n, table, f)
    for size, data in power.items():
        m = int(size)
        rng = np.random.default_rng([79079, 4, n, m])
        p = laws["doors"]
        null = statistics(rng.multinomial(m, p, 49999), p, alternative)
        critical = np.partition(null, 49374, axis=1)[:, 49374, None]
        for label, law in laws.items():
            samples = rng.multinomial(m, law, 10000)
            rejected = statistics(samples, p, alternative) > critical + 1e-9
            any_reject = rejected.any(axis=0)
            lead = (samples @ np.log(p)) > np.maximum(samples @ np.log(laws["counting"]),
                                                       samples @ np.log(laws["equal"]))
            for key, mask in zip(("deviance", "directional", "reject", "lead_both", "survive_and_lead"),
                                 (*rejected, any_reject, lead, lead & ~any_reject)):
                close(data[label][key], mask.mean())


def check_scores(n, table, f, x, result):
    require(result["counts"] == x.tolist(), "shape counts", n)
    if not x.sum():
        require(result["status"] == "no closures", "missing status", n)
        return {}
    laws, alternative = probabilities(n, table, f)
    rng = np.random.default_rng([79079, 5, n])
    size = int(x.sum())
    decisions = {}
    for key in ("doors", "counting", "equal"):
        p, test = laws[key], result["tests"][key]
        observed = statistics(x, p, alternative)
        values = statistics(rng.multinomial(size, p, DRAWS), p, alternative)
        hits = (values >= observed[:, None]-1e-9).sum(axis=1)
        close(test["values"], observed)
        close(test["mc95"], [ci(k, DRAWS) for k in hits])
        close(test["p"], (hits+1)/(DRAWS+1))
        require(test["exceed"] == hits.tolist() and test["reject"] == bool(hits.min() <= 2499), "test", key)
        decisions[key] = test["reject"]
    perm = result["permutation"]
    if f["synthetic"] and sum(f["synthetic"]):
        scores = np.log(alternative) - np.log(laws["counting"])
        pooled = x + f["synthetic"]
        hits = 0
        for start in range(0, DRAWS, 10000):
            sample = rng.multivariate_hypergeometric(pooled, size, min(10000, DRAWS-start))
            hits += int(((sample-x) @ scores >= -1e-9).sum())
        require(perm["exceed"] == hits, "permutation")
        close(perm["value"], x @ scores)
        close(perm["p"], (hits+1)/(DRAWS+1))
        close(perm["mc95"], ci(hits, DRAWS))
        decisions["permutation"] = hits <= 4999
    else:
        require(perm is None, "no synthetic sample")
    rows = f["records"]
    a = np.array([r["hits"]+.5 for r in rows])
    b = np.array([r["trials"]-r["hits"]+.5 for r in rows])
    factor = np.array([r["mass"]/r["aut"] for r in rows])
    raw = np.log(rng.beta(a, b, (20000, len(rows)))*factor)
    logscore = raw @ x - size*logsumexp(raw, axis=1)
    for key in ("counting", "equal"):
        rival = x @ np.log(laws[key])
        close(result["leads"][key]["point"], x @ np.log(laws["doors"])-rival)
        close(result["leads"][key]["posterior"], np.percentile(logscore-rival, [2.5, 50, 97.5]))
    return decisions


def check_graphs(n, table, labels, f):
    budget = read(ROOT/"experiments/EXP-079/budget.json")
    report = read(OUT/"summary.json")
    runs = report["runs"][str(n)]
    count, limit = budget[str(n)]
    require(len(runs) == count and sorted(r["j"] for r in runs) == list(range(count)), "budget", n)
    short = min((r for r in runs if r["closed"] is not None), key=lambda r: r["closed"], default=runs[0])
    closure = Counter()
    with np.load(OUT/"graphs.npz") as archive:
        require(len(archive.files) == 2*sum(v[0] for v in budget.values()), "graph archive size")
        for r in runs:
            j = r["j"]
            A, S = archive[f"A_{n}_{j}"], archive[f"S_{n}_{j}"]
            first, later = np.random.SeedSequence([79079, 6, n, j]).spawn(2)
            rng = np.random.default_rng(later)
            signs = rng.permutation(np.repeat([-1, 1], n//2)).astype(np.int8)[None]
            require(np.array_equal(signs, S) and A.shape == (n, n) and (A == A.T).all()
                    and not A.diagonal().any() and np.isin(A, [0, 1]).all() and nx.is_connected(nx.from_numpy_array(A)),
                    "network or signs", n, j)
            name = sheet(A.astype(np.int8), S, labels)
            require(name == r["shape"] and r["n"] == n and ((name is None) == (r["closed"] is None)), "shape", n, j)
            if name is not None:
                require(isinstance(r["closed"], int) and 0 <= r["closed"] <= limit, "time", n, j)
                closure[name] += 1
            if r is short:
                B = ref.make_initial_connected_er(n, np.random.default_rng(first))
                steps = limit if name is None else r["closed"]
                partial = n == 100 and steps > 15000000
                stop = 250000 if partial else steps
                hit = replay(B, signs, rng.integers(1, 2**63-1), 43, stop, labels,
                             growth=True, compare_sparse=partial)
                if partial:
                    require(hit == (None, stop), "unexpected closure in prefix", n, j)
                else:
                    require(hit == (name, stop) and np.array_equal(A, B), "growth replay", n, j)
                print("prefix comparison" if partial else "growth replay", n, j, hit, flush=True)
    x = np.array([closure[k] for k in sorted(table)])
    return check_scores(n, table, f, x, report["result"][str(n)])


def main(args):
    require(args in ([], ["--forecast-only"], ["--growth-only"]), "invalid arguments")
    forecast = read(OUT/"forecast.json")
    if "--growth-only" not in args:
        records = read(OUT/"pilot.json")
        pilot = {(r["n"], r["index"], r["t"]): r for r in records}
        require(len(pilot) == len(records) == 84, "pilot")
        with gzip.open(OUT/"exits.json.gz", "rt", encoding="utf8") as file:
            records = json.load(file)
        exits = {(r["n"], r["index"], r["offset"]): r for r in records}
        require(len(exits) == len(records), "duplicate exit blocks")
    decisions = {}
    for n in (64, 100):
        table, labels = census(n)
        f = forecast[str(n)]
        if "--growth-only" not in args:
            check_trials(n, table, labels, f, pilot, exits)
            check_power(n, table, f, read(OUT/"power.json")[str(n)])
        if "--forecast-only" not in args:
            decisions[n] = check_graphs(n, table, labels, f)
    if "--growth-only" not in args:
        require(not pilot and not exits, "unprocessed data")
    print(json.dumps({"checked": args or ["forecast and growth"], "rejected_by_size": decisions}))


if __name__ == "__main__":
    main(sys.argv[1:])
