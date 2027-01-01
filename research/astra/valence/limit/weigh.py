"""ln(weight of networks with flaws / weight of perfect sheets) at every temperature, from the histograms and two exact counts."""
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from count import lead


def step(h0, h1, gap):
    """Bennett's estimate of ln(Z1/Z0) from energy histograms at neighboring inverse temperatures."""
    e = np.arange(len(h0))/8
    m = np.log(h1.sum()/h0.sum())

    def balance(d):
        return (h1/(1+np.exp(np.clip(-gap*e-d+m, -700, 700)))).sum()-(h0/(1+np.exp(np.clip(gap*e+d-m, -700, 700)))).sum()
    return brentq(balance, -gap*e[-1]-50, 50)


def curve(rows, beta, n):
    rows = rows.astype(float)
    return lead(n)+np.concatenate([[0], np.cumsum([step(rows[k], rows[k+1], beta[k+1]-beta[k]) for k in range(len(rows)-1)])])


def crossing(beta, value):
    """The temperature at which both classes weigh the same, or None."""
    k = np.flatnonzero((value[:-1] > 0) & (value[1:] <= 0))
    if not len(k):
        return None
    k = k[0]
    return 1/(beta[k]+(beta[k+1]-beta[k])*value[k]/(value[k]-value[k+1]))


def load(n, folder="histograms"):
    for p in sorted((HERE/folder).glob(f"{n}_*.npz")):
        with np.load(p) as z:
            yield p.stem, z["rows"], z["beta"]


if __name__ == "__main__":
    folder = "flawed" if "flawed" in sys.argv else "histograms"
    for n in (int(a) for a in sys.argv[1:] if a.isdigit()):
        for name, rows, beta in load(n, folder):
            v = curve(rows, beta, n)
            at = np.interp(1/.43, beta, v) if beta[-1] >= 1/.43 else None
            print(name, "start", round(v[0], 3), "last T", round(1/beta[-1], 3), "switch T", crossing(beta, v), "ln ratio at .43", at)
