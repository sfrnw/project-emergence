# Session 30 | First observation after withdrawal

24 December 2026 | [Design frozen at b7fd038](../../experiments/EXP-008s/SPECIFICATION.md) | [Decisions](../../results/EXP-008s/decisions.csv) | [Role 6](../negative_results/adversarial_review_session30.md)

**H054a [OBSERVED], H054b [REFUTED].** No stage credit. The previous certificates remain conditional on a frozen information array.

## Design

We reconstructed the rational first update for EXP-008q cases 0 and 4 (one-step +1% on drive 14,27 versus sham), casting to binary64 once. Both mutual masks survived the cast. The frozen EXP-008n information control reproduced each full mask on the next update. For the intervention, 32 fresh streams were paired between arms. We ran 50 burn-in sweeps and retained 3,500 samples at thinning two, using the first 350 as the short condition. Both arms used the curvature of their own post-pulse graph. Each row represents one update.

## Outcomes

| Samples | Arm | Only expected edge | Both | Neither | Only opposite | Whole graph unchanged |
|---:|---|---:|---:|---:|---:|---:|
| 350 | Pulse | 11 | 7 | 10 | 4 | 0 |
| 350 | Sham | 7 | 6 | 12 | 7 | 0 |
| 3500 | Pulse | 10 | 0 | 13 | 9 | 0 |
| 3500 | Sham | 12 | 0 | 13 | 7 | 0 |

Expected means 41,47 without 14,47 after the pulse, and the reverse for sham. The primary paired decision required both. The long result was 1/32 against a threshold of 24/32. The short result was also 1/32. The respective successful stream indices were 14 and 5. Each two-sided exact 95% binomial interval is [0.00079, 0.16217] conditional on these two starting states and the paired sampler. The paired long-minus-short difference had mean 0 and sample SD 0.254. Equal counts cannot establish equivalence.

The arms use common random numbers. All 32 short histories and 22 of 32 long histories matched their partner exactly. Only 18 of 7,168,000 long paired bit positions differed. Even identical histories feed two different weight and curvature states. The estimand is discrimination under shared noise. Independent-arm probabilities, generalization across networks, later recovery and a unique cause of the loss are outside the design.

## Verification

The [independent verifier](../verification/check_008s.py) reconstructed the initial rational states and all 64 long histories, checked both lengths and all 128 updates and masks. Maximum MI discrepancy was below 8.78e-16 and maximum weight discrepancy below 6.62e-15. The [verification record](../verification/check_008s.json) preserves both conditional verdicts. The primary archive is immutable.

From the repository root with the project environment active, run these checks.

~~~powershell
python reports/verification/check_008s.py
python -m pytest -q tests/test_session30.py
~~~

For a fresh primary replay, set PYTHONPATH to src and both OPENBLAS_NUM_THREADS and MKL_NUM_THREADS to 1. Load experiments/EXP-008s/run_exp008s.py with runpy.run_path and set the returned main function's globals entry OUT to a new absent directory inside reports/verification before calling it. Compare decisions, stored arrays and numerical summaries separately from timing.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
