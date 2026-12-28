# Session 24 | Mutual edge selection on supplied sparse graphs

24 December 2026 · [EXP-008m design](../../experiments/EXP-008m/SPECIFICATION.md) frozen at `149a71a` · [Primary results](../../results/EXP-008m/summary.json) · [Role 6 review](../negative_results/adversarial_review_session24.md)

**H048a [OBSERVED]** for the conditional update. **H048b [REFUTED]** for the prospective joint criterion. LOCALITY remains 2/4 and the ledger remains 12/28.

## What changed

The [corrected EXP-008k/l analysis](../verification/README.md) retained a global ranking step. Here each of six seeds supplied one 10-regular graph on 64 vertices, initial weights, tie priorities and common random streams for three arms. L kept edges ranked among the best six at both endpoints. G kept the strongest 192 edges globally. M used its own global ranking with the number selected by L at each epoch. M depends on L in one direction. The supplied support and weight normalization also changed from the earlier study, so only within-pilot contrasts isolate the choice of selection rule.

For 120 updates, the Glauber sampler used the full weighted support (50 burn-in steps, 350 samples, thinning 2). The update used empirical binary mutual information in bits on candidate edges. Selected edges also contributed uniform-neighbor entropic transport curvature K with regularization 0.05 and marginal tolerance 1e-13. Each endpoint divided a budget of 0.85 in proportion to `(MI + 1e-6)^1.5 exp(-1.6 K)`, with K zero outside the selection. The new weight mixed 65% of its old value with 35% of the smaller proposal capped at 0.2125. Unspent weight was allowed. The pilot measures behavior with finite sampled histories and cannot separate estimation noise from weight dynamics.

## Seed-level results

Intersect the selected sets at epochs 80, 90, 100, 110 and 120. C is the largest component of that intersection divided by 64. R is the intersection size divided by the final selected count. On the final selection, f is the share with absolute K at most 0.15 and SD is the population standard deviation of K. Budget columns give final weighted degree across vertices. Values below are rounded from [decisions.csv](../../results/EXP-008m/decisions.csv).

| Seed | Arm | C | R | f | SD | Mean budget | Min budget |
|---:|:---:|---:|---:|---:|---:|---:|---:|
| 0 | L | 0.2188 | 0.2831 | 0.0301 | 0.2397 | 0.3413 | 0.2358 |
| 0 | G | 0.7344 | 0.3021 | 0.1302 | 0.1991 | 0.3436 | 0.2455 |
| 0 | M | 0.1875 | 0.2410 | 0.1024 | 0.2326 | 0.3618 | 0.2191 |
| 1 | L | 0.1719 | 0.2384 | 0.0523 | 0.2280 | 0.3602 | 0.2383 |
| 1 | G | 0.6094 | 0.2969 | 0.1146 | 0.1968 | 0.3510 | 0.1421 |
| 1 | M | 0.2188 | 0.2558 | 0.0349 | 0.2160 | 0.3657 | 0.2288 |
| 2 | L | 0.2188 | 0.2667 | 0.0424 | 0.2320 | 0.3415 | 0.1521 |
| 2 | G | 0.7500 | 0.3021 | 0.1042 | 0.1859 | 0.3463 | 0.1061 |
| 2 | M | 0.2969 | 0.2848 | 0.0364 | 0.2083 | 0.3227 | 0.1839 |
| 3 | L | 0.1562 | 0.2647 | 0.0118 | 0.1972 | 0.3453 | 0.1748 |
| 3 | G | 0.7500 | 0.3229 | 0.0833 | 0.1889 | 0.3667 | 0.2381 |
| 3 | M | 0.2031 | 0.2647 | 0.1000 | 0.2169 | 0.3361 | 0.1582 |
| 4 | L | 0.1719 | 0.2647 | 0.0647 | 0.2292 | 0.3430 | 0.1888 |
| 4 | G | 0.3281 | 0.2865 | 0.1458 | 0.2191 | 0.3526 | 0.1728 |
| 4 | M | 0.2969 | 0.2765 | 0.0471 | 0.1901 | 0.3587 | 0.1888 |
| 5 | L | 0.1250 | 0.2440 | 0.0536 | 0.2469 | 0.3357 | 0.1899 |
| 5 | G | 0.3594 | 0.2969 | 0.0990 | 0.1985 | 0.3464 | 0.2269 |
| 5 | M | 0.1875 | 0.3036 | 0.0357 | 0.2029 | 0.3550 | 0.2420 |

The joint gates required C ≥ 0.90, R ≥ 0.50, f ≥ 0.45 and SD ≤ 0.35. Every arm passed only the SD gate on every seed. Joint counts were **0/6 each**, exact two-sided 95% binomial interval [0, 0.4593] for each arm under independent seed draws. L needed five joint passes plus a five-point f advantage over M on at least five seeds. It achieved neither. The paired seed is the unit of analysis.

| Difference in f | Seed 0 | 1 | 2 | 3 | 4 | 5 | Mean | Sample SD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| L minus M | -0.07229 | 0.01744 | 0.00606 | -0.08824 | 0.01765 | 0.01786 | -0.01692 | 0.04953 |
| L minus G | -0.10009 | -0.06226 | -0.06174 | -0.07157 | -0.08113 | -0.04539 | -0.07036 | 0.01879 |

**Post hoc explanation.** All 90 snapshots were connected. L retained just 41 to 47 edges across the five snapshots. A connected component on 58 vertices requires at least 57 edges. The failure is therefore already forced by the surviving edge count. Also, mean final K in L ranged from -0.576 to -0.479. The distribution was narrow but centered far below zero. Matching edge counts leaves both total weight and degree distribution unconstrained. The six seeds do not establish impossibility for other rules or graph sizes.

## Independent checks

The disjoint-clique control shifted G's selection in the untouched component from 55 to 11 edges. L's selection and local update there remained invariant. Rebuilding the graph under reversed labels with priorities and MI transported gave maximum update error below 1.2e-14. The single-edge and triangle baselines passed. At fixed histories, incident curvature costs need paths of at most three hops and local rank lists add one layer. The resulting four-hop bound concerns an individual conditional update. The spin sampler can convey information farther.

All six training graphs had diameter three, making radius-four truncation vacuous there. A separate circulant control in the [independent verifier](../verification/check_008m.py) preserved the focal update exactly when cropped to 42 of 64 vertices. The verifier used direct rank counts for all 90 snapshots and shortest paths with a separate log-dual solver for all 18 final curvature matrices. The first formulation failed a marginal check and was rejected. Including all log marginals with fixed gauge gave [maximum marginal error 2.28e-15 and maximum K difference 2.68e-13](../verification/check_008m.json). Only saved snapshots and final matrices support this independent numerical comparison.

## Reproduce in a fresh directory

The [runner](../../experiments/EXP-008m/run_exp008m.py) recorded 122.73 seconds against 480 allowed. Its summary records Python 3.13.2, NumPy 2.5.5, NetworkX 3.7 and the remaining versions. It checked 732 distinct seed slots from `SeedSequence([824, 64, seed, slot])`. From the repository root in an environment with these dependencies, use PowerShell. Tests read the archive. The simulation creates a new subdirectory and the verifier reads that replay.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:PYTHONPATH = 'src'
python -m pytest -q tests/test_session24.py
@'
import json, runpy, tempfile
from pathlib import Path
folder = Path(tempfile.mkdtemp(prefix="exp008m-", dir="reports/verification"))
dest = folder / "EXP-008m"
print(dest, flush=True)
main = runpy.run_path("experiments/EXP-008m/run_exp008m.py")["main"]
main.__globals__["OUT"] = dest
main()
verify = runpy.run_path("reports/verification/check_008m.py")["run"]
verify.__globals__["DATA"] = dest
print(json.dumps(verify(), indent=2))
'@ | python -
```

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
