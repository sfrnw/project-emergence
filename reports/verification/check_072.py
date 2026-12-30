"""Independent check of EXP-072. No experiment imports.

Part one recomputes every reported number and gate from the stored moments. Part two simulates the
rules again with other algorithms: clusters for Ising, ordered sweeps for the three-state model and
an explicit follow-then-flip coin for the majority rule. It covers all networks of 36 and 64 dots.
"""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import numba as nb
import numpy as np
from numpy.polynomial import Polynomial

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT/"results/EXP-072"
T = np.array([.68, .76, .84, .92, 1., 1.08])
BASE = (.44068679350977147, 2.512305623976115, 1/1.69378)


def check(ok, *what):
    if not ok:
        raise ValueError(" ".join(map(str, what)))


def root(u0, u1, x0, x1, ratio):
    f = Polynomial.fit(T, u1-u0, 4)
    zeros = f.roots()
    zeros = np.real(zeros[abs(np.imag(zeros)) < 1e-9])
    zeros = [z for z in zeros if T[0] <= z <= T[-1] and f.deriv()(z) > 0]
    if len(zeros) != 1:
        return np.nan, np.nan
    return zeros[0], Polynomial.fit(T, (x1-x0)/np.log(ratio), 4)(zeros[0])


def reduce(block_means, n):
    m2, m4 = block_means[..., 1].mean(-1), block_means[..., 2].mean(-1)
    return 1-m4/m2**2/3, np.log(m2)+np.log(n)


def table(U, X, n0, n1):
    return np.array([[root(U[n0][g, r], U[n1][g, r], X[n0][g, r], X[n1][g, r], n1/n0) for r in range(3)] for g in range(2)])


@nb.njit(cache=True)
def again(A, rule, k, sweeps, seed):
    np.random.seed(seed)
    n = len(A)
    s = np.where(np.random.random(n) < .5, 1, -1)
    out, size = np.zeros((8, 3)), sweeps//8
    stack, seen = np.zeros(n, np.int64), np.zeros(n, np.bool_)
    for t in range(-sweeps//5, size*8):
        if rule == 0:
            for _ in range(4):
                seen[:] = False
                stack[0] = np.random.randint(n)
                seen[stack[0]], top = True, 1
                while top:
                    top -= 1
                    u = stack[top]
                    for v in range(n):
                        if A[u, v] and not seen[v] and s[v] == s[u] and np.random.random() < 1-np.exp(-2*k):
                            seen[v] = True
                            stack[top] = v
                            top += 1
                for v in range(n):
                    if seen[v]:
                        s[v] = -s[v]
        else:
            for step in range(n):
                v = step if rule == 2 else np.random.randint(n)
                h = 0
                for u in range(n):
                    if A[v, u]:
                        h += s[u]
                if rule == 1:
                    if h == 0:
                        s[v] = 1 if np.random.random() < .5 else -1
                    else:
                        lead = 1 if h > 0 else -1
                        s[v] = -lead if np.random.random() < 1/(1+np.exp(k)) else lead
                else:
                    a, c = np.exp(k*h), np.exp(-k*h)
                    r = np.random.random()*(a+1+c)
                    s[v] = 1 if r < a else (0 if r < a+1 else -1)
        if t >= 0:
            m = s.sum()/n
            out[t//size] += np.array([abs(m), m**2, m**4])
    return out/size


def rerun(job):
    A, rule, ts, seed = job
    return np.array([again(A, rule, BASE[rule]*t, 40_000, seed+i) for i, t in enumerate(ts)])


def main():
    report = json.loads((DATA/"summary.json").read_text(encoding="utf-8"))
    stored, twins = np.load(DATA/"moments.npz"), np.load(DATA/"twins.npz")
    moments = stored["moments"]
    census = json.loads((ROOT/"results/EXP-071/summary.json").read_text(encoding="utf-8"))["census"]
    links = np.load(ROOT/"results/EXP-071/graphs.npz")
    check(moments.shape == (170, 3, 6, 8, 3) and np.isfinite(moments).all() and (moments > 0).all() and (moments <= 1).all(), "moments")
    check(len(np.unique(stored["seeds"])) == 170*18, "seeds")
    check(all(abs(a-b) < 1e-12 for a, b in zip(report["couplings"], BASE)) and report["t"] == T.tolist(), "couplings")
    size, nets, changed = np.array([c["n"] for c in census]), [], []
    for c in census:
        name = f"A_{c['n']}_{c['seed']}"
        A, B = links[name].astype(int), twins[name].astype(int)
        check((B == B.T).all() and not B.diagonal().any() and set(np.unique(B)) == {0, 1} and (A.sum(0) == B.sum(0)).all(), "twin", name)
        reach = np.linalg.matrix_power(B+np.eye(len(B), dtype=int) > 0, 1).astype(float)
        for _ in range(7):
            reach = (reach @ reach > 0).astype(float)
        check(reach.all(), "connected", name)
        changed.append((A & ~B).sum()/A.sum())
        nets.append((A, B))
    pairs = np.stack([moments[:84], moments[84:168]], 1)
    each = {n: reduce(pairs[size == n], n) for n in (36, 48, 64)}
    U, X = ({n: v[i].mean(0) for n, v in each.items()} for i in (0, 1))
    est = table(U, X, 36, 64)
    check(np.allclose(est, report["estimate"], atol=2e-6, equal_nan=True), "estimate", est)
    for a, b in ((36, 48), (48, 64)):
        saved = np.array(report[f"sizes_{a}_{b}"], float)
        check(np.allclose(table(U, X, a, b), saved, atol=2e-6, equal_nan=True), "sizes", a, b)
    rng, boot = np.random.default_rng(5), []
    for _ in range(4000):
        u, x = {}, {}
        for n in (36, 64):
            w = rng.multinomial(len(each[n][0]), np.full(len(each[n][0]), 1/len(each[n][0])))/len(each[n][0])
            u[n], x[n] = np.tensordot(w, each[n][0], 1), np.tensordot(w, each[n][1], 1)
        boot.append(table(u, x, 36, 64))
    low, high = np.nanpercentile(boot, [2.5, 97.5], axis=0)
    check(abs(low-report["low"]).max() < .004 and abs(high-report["high"]).max() < .004, "intervals")
    t, y = est[..., 0], est[..., 1]
    gate = dict(H113a=(abs(t[0]-1) <= .06).all(), H113b=(abs(y[0]-.875) <= .08).all() and y[0].max()-y[0].min() <= .08,
                H113c=(t[1] < .94).all() and (t[0]-t[1] >= .06).all() and (y[0]-y[1] >= .05).all() and (high[1, :, 0] < low[0, :, 0]).all())
    check(all(bool(v) == report[k] for k, v in gate.items()), "gates", gate)

    again(nets[0][0], 0, .4, 8, 1)
    ids = [i for i in range(84) if size[i] != 48]
    windows = ((3, 4, 5), (1, 2, 3))
    jobs = [(nets[i][g], r, T[list(windows[g])], 1000*(6*i+3*g+r)+7) for i in ids for g in range(2) for r in range(3)]
    with ProcessPoolExecutor(12) as pool:
        fresh = np.array(list(pool.map(rerun, jobs, chunksize=4))).reshape(len(ids), 2, 3, 3, 8, 3)
    worst, largest = 0, 0
    for g in range(2):
        for n in (36, 64):
            keep = size[ids] == n
            old = pairs[size == n][:, g][:, :, list(windows[g])]
            for a, b in zip(reduce(fresh[keep][:, g], n), reduce(old, n)):
                d = a-b
                worst = max(worst, abs(d.mean(0)/(d.std(0, ddof=1)/keep.sum()**.5)).max())
                largest = max(largest, abs(d.mean(0)).max())
    check(worst < 5, "simulations disagree", worst)
    print(json.dumps(dict(gates={k: bool(v) for k, v in gate.items()}, estimate=est.round(4).tolist(), links_replaced=round(float(np.mean(changed)), 3),
                          worst_z=round(float(worst), 2), of=72, largest_difference=round(float(largest), 5))))


if __name__ == "__main__":
    main()
