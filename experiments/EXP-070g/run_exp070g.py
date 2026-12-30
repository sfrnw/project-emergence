"""Forward absorbing probabilities for the finite schedule control, frozen at 2e82f45."""
from fractions import Fraction as Q
import json
from pathlib import Path
import time

OUT = Path(__file__).resolve().parents[2] / "results/EXP-070g"
PROBS = (Q(0), Q(1, 5), Q(1, 2), Q(4, 5), Q(1))
ORDERS = ("ALT", "FIX")


def offers(k, order, r):
    """Two disjoint half sweeps in one round. The round counter starts at one."""
    if order not in ORDERS or r < 1:
        raise ValueError("Invalid schedule")
    first = 1 if order == "FIX" else r % 2
    for parity in (first, 1-first):
        yield tuple(range(parity, k-1, 2))


def passage(k, order, p, start, rounds):
    if not (0 <= p <= 1 and 0 <= start < k):
        raise ValueError("Invalid probability or label position")
    state = [Q(i == start) for i in range(k)]
    cumulative = []
    for r in range(1, rounds+1):
        for half in offers(k, order, r):
            for i in half:
                j = i+1
                # No mass leaves zero after the first visit.
                flow = p * (state[j] - (state[i] if i else 0))
                state[i] += flow
                state[j] -= flow
            if min(state) < 0 or sum(state) != 1:
                raise ArithmeticError("Lost probability")
        cumulative.append(state[0])
    return cumulative


def calculate():
    rows = []
    first_a = first_b = None
    for k in (7, 8):
        for p in PROBS:
            final = {}
            for order in ORDERS:
                final[order] = {}
                for start in range(1, k):
                    cdf = passage(k, order, p, start, 10)
                    rows.append(dict(k=k, p=str(p), order=order, start=start, cdf=list(map(str, cdf))))
                    final[order][start] = cdf[-1]
                f = final[order]
                if 0 < p < 1 and first_a is None and f[1]+f[2]+f[3] <= 3*f[5]:
                    first_a = [k, str(p), order]
            if 0 < p < 1 and first_b is None and final["FIX"][5] <= final["ALT"][5]:
                first_b = [k, str(p)]
    return dict(rows=rows, H109a=first_a is None, H109b=first_b is None,
                first_failure_a=first_a, first_failure_b=first_b)


if __name__ == "__main__":
    start_time = time.perf_counter()
    OUT.mkdir(exist_ok=False)
    report = calculate()
    report["seconds"] = time.perf_counter()-start_time
    with (OUT/"summary.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print({k: v for k, v in report.items() if k != "rows"})
