# First visits under two schedules with independent offers

30 December 2026 · Aleksandr Safronov, in collaboration with AI

[Summary](2026-12-30_exp070g_summary.md) · [Protocol](../../experiments/EXP-070g/SPECIFICATION.md) · [Forward calculation](../../experiments/EXP-070g/run_exp070g.py) · [Exact table](../../results/EXP-070g/summary.json) · [Independent review](../negative_results/adversarial_review_exp070g.md)

**Both finite predictions hold on the registered grid [DERIVED].** The control isolates offer order in a model of independent trades. Its results cannot be transferred directly to state-dependent exchange.

## Definition and provenance

The [marked-copy review](../negative_results/adversarial_review_exp070f.md) identified a post hoc difference between starting positions. Commit `2e82f45` froze two finite contrasts. Commit `95c057e` supplied the forward recurrence and four passing pre-data controls. Commit `a9a1c12` archived the table and reverse calculation. A single process evaluated the grid in 0.047 seconds. The table occupies 41,715 bytes.

Slots are numbered from zero. At each half sweep, disjoint edges with odd or even left endpoints independently swap with probability p. Both orders start odd then even. ALT reverses this order in the next round and alternates thereafter. FIX always starts odd. This phase matches round 66 under ALT. [EXP-070c](../../experiments/EXP-070c/SPECIFICATION.md) used an even-first FIX and measured complete trips.

For each nonzero starting slot assign unit mass there. For each offered edge (i,i+1) transfer net mass p times the difference between the right and left masses toward the left. At i = 0 omit the left mass from the difference, making the target absorbing. Each step conserves unit mass and keeps all entries nonnegative. At round t the mass at zero is the probability of at least one visit through t, including visits followed by departure in the unabsorbed process.

## Registered comparisons

The near column averages the three probabilities starting at slots 1, 2 and 3. The other column uses slot 5. All entries give first-visit probability by round ten, rounded for display.

| Slots | p | ALT near | ALT slot 5 | FIX near | FIX slot 5 |
|---|---:|---:|---:|---:|---:|
| 7 | 1/5 | 37.46% | 2.11% | 37.53% | 2.56% |
| 7 | 1/2 | 54.93% | 10.66% | 58.37% | 26.76% |
| 7 | 4/5 | 53.32% | 1.98% | 79.11% | 71.21% |
| 8 | 1/5 | 37.46% | 2.07% | 37.53% | 2.47% |
| 8 | 1/2 | 54.88% | 9.12% | 57.36% | 21.59% |
| 8 | 4/5 | 53.32% | 1.67% | 73.22% | 60.02% |

- **H109a [DERIVED].** The mean near probability exceeded the slot-5 probability in 12/12 comparisons. The smallest margin was about 7.901 percentage points for seven slots with FIX and p = 4/5. This average does not imply monotonicity in distance.
- **H109b [DERIVED].** FIX exceeded ALT for slot 5 in 6/6 comparisons. The smallest margin was about 0.398 percentage points for eight slots at p = 1/5. This says nothing about a universal advantage across positions or intermediate probabilities.

At p = 0 no arrival is possible. At p = 1 the ALT schedule undoes its own first round in the second. The label initially in slot 2 arrives before that reversal. No other nonzero start visits the target under ALT. FIX brings every nonzero start to zero within the ten rounds at both sizes. These controls sit outside the interior comparisons.

## Verification and scope

The [reverse verifier](../verification/check_070g.py) counts integer-weighted paths avoiding zero at each horizon. It separately tracks all labels under deterministic swaps. It reproduced 1,300 rational values, covering 13 starting positions across both sizes, two orders, five probabilities and ten horizons. [Archive tests](../../tests/test_exp070g_archive.py) guard against a changed intermediate value and compare every plotted entry. The probabilities have no sampling uncertainty. Values outside this grid remain untested.

The systems question concerns the role of schedule alone. The mathematical control removes energies and local updates, retaining only an absorbing visit indicator. The computation and its reverse check are independent. The historical comparison preserves the different offer phases. Independent review leaves the overall ledger at 16/28. No flat-space, mixing or physical claim follows.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
