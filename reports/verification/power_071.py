"""Pre-run transfer scenarios. No evaluation data or fresh surfaces are read."""
import sys
from collections import Counter
import csv
from pathlib import Path
import numpy as np
from scipy.stats import binom, betabinom
from math import prod
from networkx import from_numpy_array, is_bipartite

def calibration(root, bank):
    rates = Counter()
    rng = np.random.default_rng(719003)
    for code in ('046', '048'):
        d = root / ('results/EXP-'+code)
        with np.load(d/'final_graphs.npz') as data, (d/'runs.csv').open() as f:
            for r in csv.DictReader(f):
                if not r['arm'].startswith('local_zsw'):
                    continue
                n = int(r['n'])
                rates[n, 'attempts'] += 1
                A = data[f"A_{r['arm']}_N{n}_s{r['seed']}"].astype(int)
                if r['spin_blind_flat_surface'] != 'True':
                    continue
                near = [np.flatnonzero(row) for row in A]
                if all(sum((A[u] @ A[w]) == 1 for w in line) == 1 for line in near for u in line):
                    row, _ = e.study(A, rng)
                    bank[n].append([row[r][key] for r, key in (
                        ('main','peak'), ('inverse','peak'), ('main','drift'), ('inverse','drift'),
                        ('free','peak'), ('main','legacy_one'), ('main','legacy_two'), ('free','legacy_one'))])
                    rates[n, 'eligible'] += 1
                    rates[n, 'bipartite'] += int(is_bipartite(from_numpy_array(A)))
    return rates


def power(rates):
    fixed, predictive = [], []
    for n, draws, need in ((36, 12, 5), (48, 24, 10), (64, 48, 5)):
        k, m = rates[n, 'eligible'], rates[n, 'attempts']
        fixed.append(float(binom.sf(need-1, draws, k/m)))
        predictive.append(float(betabinom.sf(need-1, draws, k+1, m-k+1)))
    return fixed, prod(fixed), predictive, prod(predictive)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'experiments/EXP-071'))
import run_exp071 as e


def sensitivity(bank, rates, repetitions=50000):
    """Sample eligible counts then resample whole eligible development surfaces."""
    rng = np.random.default_rng(719004)
    enough = np.ones(repetitions, bool)
    b, c = enough.copy(), enough.copy()
    for n, draws, need in ((36, 12, 5), (48, 24, 10), (64, 48, 5)):
        k, m = rates[n, 'eligible'], rates[n, 'attempts']
        count = rng.binomial(draws, rng.beta(k+1, m-k+1, repetitions))
        enough &= count >= need
        data = np.asarray(bank[n])
        for number in np.unique(count[count >= need]):
            mask = count == number
            x = data[rng.integers(len(data), size=(int(mask.sum()), number))]
            main, inv, _, _, free, one, two, recover = x.mean(axis=1).T
            b[mask] &= ((main <= .30) & (inv <= .30) & (np.abs(main-inv) <= .05)
                        & (free > .80) & (x[:, :, 2:4].max(axis=(1, 2)) <= .18))
            c[mask] &= ((one >= .42) & (one <= .58) & (two >= -.10) & (two <= .12)
                        & (recover >= .97) & ((x[:, :, 7] > x[:, :, 5]) & (x[:, :, 5] > x[:, :, 6])).all(axis=1))
    return dict(repetitions=repetitions, enough=int(enough.sum()), mixing=int((enough & b).sum()),
                returns=int((enough & c).sum()), both=int((enough & b & c).sum()))


if __name__ == '__main__':
    samples = {n: [] for n in e.SIZES}
    r = calibration(ROOT, samples)
    print(r, power(r))
    print(sensitivity(samples, r))
