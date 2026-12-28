# Session 32 | Saturated and vanished couplings

24 December 2026 | [Design frozen at 1b5e099](../../experiments/EXP-008u/SPECIFICATION.md) | [Decisions](../../results/EXP-008u/decisions.csv) | [Role 6](../negative_results/adversarial_review_session32.md)

**H056a, H056b and H056c [OBSERVED].** No stage credit. H056b was nearly guaranteed by construction and adds little evidence of its own. LOCALITY stays at 2/4.

## Design

The rule is the local update of EXP-008m on 64 vertices with ten candidate neighbors each. Twelve supports were never sampled before. Three arms share the start and the random stream at every step. S estimates mutual information (MI) from 350 samples and L from 3,500. E uses the same 3,500 configurations and sums out both spins of each pair exactly given the rest. At fixed weights this lowers the root-mean-square error of a pair correlation from about 0.017 to 0.0009 ([comparison](../verification/estimator_precision.json)).

An edge is saturated at half the cap or more (0.106) and vanished below 0.01.

## Results over 12 supports

| Quantity (min, median, max) | S, 350 samples | L, 3,500 samples | E, conditional |
|---|---|---|---|
| Saturated edges at epoch 120 | 35, 38, 43 | 38, 40, 44 | 41, 44.5, 48 |
| Saturated edges kept, epochs 80 to 120 | 0.53, 0.58, 0.74 | 0.95, 1.00, 1.00 | 0.96, 1.00, 1.00 |
| Mutual top-six edges kept | 0.23, 0.27, 0.32 | 0.30, 0.32, 0.36 | 0.48, 0.51, 0.58 |
| Share of top-six changes on vanished edges | 0.48, 0.54, 0.59 | 1, 1, 1 | 1, 1, 1 |
| Largest saturated component, of 64 | 4, 7, 12 | 5, 6.5, 9 | 5, 8, 12 |
| Largest top-six component, of 64 | 64, 64, 64 | 64, 64, 64 | 60, 62, 64 |

Each registered count was 12 of 12, exact 95% interval [0.735, 1]. The thresholds were 11 of 12. The verdicts for L and E hold at saturation cutoffs 0.25q and 0.5q. At 0.75q one L support drops to 0.875. At vanishing cutoff 0.002 the L share of changes on vanished edges stays above 0.993.

## How much this test could have failed

Role 6 rates the severity as low and we agree. The archived 3,500-sample runs of EXP-008n already showed the pattern for H056a and H056c. For H056b, no vertex in arm L has more than three edges at or above 0.01, so those edges always rank in the top six and cannot change. The informative parts are the repeat on unused supports, the contrast with S, and arm E, which shows that removing most of the sampling noise does not join the fragments.

The pilot quoted in the specification printed only top-six statistics. The saturation numbers behind the thresholds are now archived in [pilot_008u_saturation.json](../verification/pilot_008u_saturation.json). With 35,000 conditional samples the pilot's top-six graph kept 88% to 95% of its edges in one connected piece. Most of those edges weigh less than 0.01. The old persistence gate would have passed on them.

## Consequence for earlier sessions

For runs with 3,500 samples (EXP-008n long arm) and for runs with that information frozen (EXP-008o to EXP-008t), turnover of the top-six graph describes the ranking of vanished couplings. The archived verdicts stay as recorded because they were stated for that graph. For runs with 350 samples (EXP-008m and the EXP-008n short arm) saturated edges are also lost and gained. That turnover is real in the weights.

Vanished edges are not inert. They enter the update through the curvature factor, which is computed on the top-six graph. EXP-008v replaces that graph with one restricted to live links.

## Verification

The [verifier](../verification/check_008u.py) replayed 108 updates from raw generator words with a different information formula, a different transport solver and direct rank counts, and checked all 4,356 masks. Maximum errors are 8.7e-16 for MI, 3.1e-13 for curvature and 2.3e-14 for weights. A Swendsen-Wang cluster estimator reproduced the final correlations of all 12 E runs with root-mean-square z between 0.95 and 1.08. Role 6 reran nine runs and obtained identical files.

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python reports/verification/check_008u.py
python -m pytest -q tests/test_session32.py
```

The primary run took 107 seconds of 420 allowed.

## Limits

One rule, one size, a supplied sparse support. Half the cap is a convention, and at 0.9 of the cap L passes in only 7 of 12 supports. Persistence of isolated fragments is not locality.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
