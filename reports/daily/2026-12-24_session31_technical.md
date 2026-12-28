# Session 31 | Partial renewal of a measurement, and what the switch was made of

24 December 2026 | [Design frozen at d7abe42](../../experiments/EXP-008t/SPECIFICATION.md) | [Decisions](../../results/EXP-008t/decisions.csv) | [Role 6](../negative_results/adversarial_review_session31.md)

**H055a [OBSERVED], H055b [REFUTED].** No stage credit. A post hoc audit also changes how Sessions 27 to 31 should be read. Both edges of the studied switch weigh 0.0002, about a thousandth of the weight cap.

## Design

EXP-008s replaced the whole mutual information (MI) estimate and lost the paired contrast in 31 of 32 long histories. EXP-008t replaced a fraction x of the original estimate with the archived fresh one and repeated the single update from the same state. Sixteen fractions, two window lengths, two arms and 32 streams give 2,048 conditions. Success for a pair means that vertex 47 keeps only 41 after the pulse and only 14 after the sham.

The draft runner inherited from the previous session computed a population SD where the design asks for a sample SD. This was repaired and tested before any data existed (commit "Repair draft EXP-008t runner").

## Outcome

| Fraction replaced | Pairs, 350 samples | Pairs, 3,500 samples | Pulse arm alone, 3,500 | Sham arm alone, 3,500 |
|---:|---:|---:|---:|---:|
| up to 0.0001 | 32 | 32 | 32 | 32 |
| 0.001 | 26 | 32 | 32 | 32 |
| 0.003 | 20 | 30 | 32 | 30 |
| **0.01** | 18 | **26** | 32 | 26 |
| 0.03 | 17 | 19 | 32 | 19 |
| 0.1 | 8 | 18 | 32 | 18 |
| 0.3 | 6 | 17 | 32 | 17 |
| 0.5 | 4 | 10 | 24 | 15 |
| 1 | 1 | 1 | 10 | 12 |

H055b predicted at most 8 long successes at 0.01. We counted 26, exact 95% interval [0.636, 0.928] conditional on the two starting states. Short minus long at 0.01 has mean -0.25 and sample SD 0.672. Every loss at 0.01 comes from the sham arm, where the two competing weights start only 3.8e-7 apart. Totals fall steadily, yet four individual series recover after a loss (three focal, one whole graph).

## What the two edges weigh

The [archive audit](../verification/weak_edge_audit.json) looked up the weights behind the selected edges. At the start of the switch, edges 14,47 and 41,47 weigh 0.000199 and 0.000198. The cap is 0.2125. The pulsed edge 14,27 sits at the cap. Sessions 27 to 31 therefore followed the rank order of two couplings that had almost disappeared. The certificates and counts in those reports stay correct as statements about ranks. They say nothing about a change in who interacts with whom.

The same reading applies more widely. In the six long runs of EXP-008n, 128 to 134 of about 167 selected edges weigh less than 0.01. The 35 to 37 edges near the cap kept 95% to 100% of their identity across the five checkpoints, against 30% to 35% for the selected graph as a whole. This audit was not preregistered. [EXP-008u](../../experiments/EXP-008u/SPECIFICATION.md) tests it on unused supports.

## Verification

The [verifier](../verification/check_008t.py) rebuilt MI from the archived binary histories with a different formula, mixed the estimates in a different algebraic form and counted ranks directly. All 2,048 masks, 64 event records and both endpoints agree. The largest weight error is 6.7e-15 and the smallest rank gap 1.6e-9. Role 6 wrote a third implementation and reached the same counts. It also notes that the byte comparison at x = 1 tests determinism only.

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python reports/verification/check_008t.py
python reports/verification/weak_edge_audit.py
python -m pytest -q tests/test_session31.py
```

## Limits

One network, one pair of edges chosen for a near tie, one update. The original estimate came from an earlier weight state, so the fresh minus original difference mixes sampling error with a change of state. The result gives no critical fraction and does not soften the earlier failure under full replacement.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
