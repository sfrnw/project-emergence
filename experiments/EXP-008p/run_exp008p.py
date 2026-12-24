"""EXP-008p, exact continuation from binary coefficients. Frozen 2d3faea."""
import csv
import json
import time
import traceback
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
from scipy.stats import binomtest
from emergence.provenance import collect_provenance

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/EXP-008p"
BUDGET, CAP = Q(17, 20), Q(17, 80)
RADII = [Q(0)] + [Q(1, 10**k) for k in range(12, 0, -1)]


class Cell:
    def __init__(self, weights, priority, drive):
        self.p = priority
        self.nodes = range(len(weights))
        self.neighbors = [list(map(int, np.flatnonzero(row))) for row in priority]
        self.edges = [(i, j) for i in self.nodes for j in self.neighbors[i] if i < j]
        self.w = {(i,j): Q(float(weights[i,j])) for i,j in self.edges}
        self.d = {(i,j): Q(float(drive[i,j])) for i,j in self.edges}
        self.totals = [sum(self.d[self.key(i,j)] for j in js) for i, js in enumerate(self.neighbors)]
        self.top = [self.choose(i, self.w) for i in self.nodes]
        self.mutual = self.graph(self.top)
        self.initial_gap = self.gap(self.w, self.w)
        self.nominal = self.targets(Q(0))

    @staticmethod
    def key(i, j):
        return (i,j) if i < j else (j,i)

    def choose(self, i, w):
        order = sorted(self.neighbors[i], key=lambda j: (w[self.key(i,j)], self.p[i,j]), reverse=True)
        return frozenset(order[:6])

    def graph(self, top):
        return {(i,j) for i,j in self.edges if j in top[i] and i in top[j]}

    def vertex_gap(self, i, low, high):
        return (min(low[self.key(i,j)] for j in self.top[i]) -
                max(high[self.key(i,j)] for j in self.neighbors[i] if j not in self.top[i]))

    def gap(self, low, high):
        return min(self.vertex_gap(i, low, high) for i in self.nodes)

    def targets(self, shift):
        # The smaller proposal uses the larger total, for a symmetric numerator.
        result = {}
        for (i,j), d in self.d.items():
            own = d*(1+shift)
            others = (max(self.totals[i], self.totals[j])-d)*(1-shift)
            result[i,j] = min(CAP, BUDGET*own/(own+others))
        return result

    def certificate(self, r):
        return min(self.initial_gap, self.gap(self.targets(-r), self.targets(r)))

    def intervene(self, edge, factor, horizon=40):
        target = self.nominal.copy()
        totals = self.totals.copy()
        touched = set()
        for i in edge:
            totals[i] += self.d[edge]*(factor-1)
            touched.update(self.key(i,j) for j in self.neighbors[i])
        for i,j in touched:
            d = self.d[i,j]*(factor if (i,j) == edge else 1)
            target[i,j] = min(CAP, BUDGET*d/max(totals[i], totals[j]))
        return self.first_change(target, horizon)

    def first_change(self, target, horizon):
        # Strictly separated rows at both endpoints are invariant on the segment.
        unstable = [i for i in self.nodes if self.vertex_gap(i, target, target) <= 0]
        if not unstable:
            return 0, 0
        check = {self.key(i,j) for i in unstable for j in self.neighbors[i]}
        first = 0
        for t in range(1, horizon+1):
            alpha = Q(13,20)**t
            at_t = {e: alpha*self.w[e]+(1-alpha)*target[e] for e in check}
            top = self.top.copy()
            for i in unstable:
                top[i] = self.choose(i, at_t)
            if top != self.top:
                first = first or t
                if self.graph(top) != self.mutual:
                    return first, t
        return first, 0


def controls():
    p = np.zeros((8,8), int)
    p[np.triu_indices(8,1)] = np.arange(1,29)
    p += p.T
    x = (p > 0).astype(float)
    if Cell(x,p,x).certificate(0) > 0:
        raise ValueError("Tied initial cutoff accepted")
    w = x.copy()
    for i in range(0,8,2):
        w[i,i+1] = w[i+1,i] = .25
    c = Cell(w,p,w)
    if c.certificate(Q(0)) <= 0:
        raise ValueError("Separated control rejected")
    # Swapping vertices 1 and 2 changes the excluded matching.
    perm = [0,2,1,3,4,5,6,7]
    changed = Cell(w,p,w[np.ix_(perm,perm)])
    first, mutual = changed.first_change(changed.nominal, 40)
    if not 1 <= first <= mutual <= 40:
        raise ValueError("Swap control missed")
    return mutual


def seed_cell(s):
    with np.load(ROOT/f"results/EXP-008n/long_{s}.npz") as z:
        p, info = z["priority"], z["MI"][8]
    with np.load(ROOT/f"results/EXP-008o/D_{s}.npz") as z:
        w, k, a = z["W"][-1], z["K"][-1], z["selected"][-1]
    drive = (info+1e-6)**1.5*np.exp(-1.6*k)*(p > 0)
    if not np.isfinite(drive).all() or not np.array_equal(drive > 0, p > 0):
        raise ValueError("Invalid coefficients")
    for x in (drive, w, p):
        np.testing.assert_array_equal(x, x.T)
    c = Cell(w,p,drive)
    if len(c.edges) != 320 or c.mutual != set(zip(*np.triu(a,1).nonzero())):
        raise ValueError("Source mismatch")
    np.savez_compressed(OUT / f"{s}.npz", W=w, priority=p, drive=drive)
    return c


def main():
    start = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    try:
        summary = dict(swap_tick=controls(), seeds=[])
        with (OUT/"perturbations.csv").open("x", newline="") as file, (OUT/"decisions.csv").open("x", newline="") as decisions:
            out = csv.writer(file)
            out.writerow(["seed","i","j","sign","directed","mutual"])
            report = csv.writer(decisions)
            report.writerow(["seed","start_gap","nominal_gap","guard_gap","radius","directed_count","mutual_count"])
            for s in range(6):
                c = seed_cell(s)
                gaps = {r: c.certificate(r) for r in RADII}
                if c.initial_gap <= 0:
                    raise ValueError("Initial tie invalidates shortcut")
                radius = max((r for r,gap in gaps.items() if gap > 0), default=None)
                directed = mutual = 0
                witness = None
                for i,j in c.edges:
                    for sign in (-1,1):
                        dt, mt = c.intervene((i,j), Q(100+sign,100))
                        out.writerow([s,i,j,sign,dt,mt])
                        directed += int(dt > 0)
                        mutual += int(mt > 0)
                        if mt and witness is None:
                            witness = [i,j,sign,dt,mt]
                    if time.perf_counter()-start > 180:
                        raise TimeoutError("Primary budget exceeded")
                report.writerow([s,float(c.initial_gap),float(gaps[0]),float(gaps[Q(1,10**8)]),
                                 float(radius) if radius is not None else "",directed,mutual])
                summary["seeds"].append(dict(seed=s, first_witness=witness, initial_gap=str(c.initial_gap),
                                             exact_gaps={str(r):str(g) for r,g in gaps.items()}))
                print(s, radius, directed, mutual, flush=True)
        hits = sum(x["first_witness"] is not None for x in summary["seeds"])
        cert = all(Q(x["exact_gaps"]["1/100000000"]) > 0 for x in summary["seeds"])
        summary.update(H051a_certified=cert, H051b_count=hits, H051b_pass=hits >= 5,
                       interval=list(binomtest(hits,6).proportion_ci()), elapsed_seconds=time.perf_counter()-start,
                       provenance=collect_provenance())
        (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False))
    except Exception:
        (OUT/"failure.txt").write_text(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
