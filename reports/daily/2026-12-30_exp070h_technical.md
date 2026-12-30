# Offer order for the slot-five walker under energy-dependent exchange

30 December 2026 · Aleksandr Safronov, in collaboration with AI

[Summary](2026-12-30_exp070h_summary.md) · [Protocol](../../experiments/EXP-070h/SPECIFICATION.md) · [Runner](../../experiments/EXP-070h/run_exp070h.py) · [Archive](../../results/EXP-070h/summary.json) · [Independent review](../negative_results/adversarial_review_exp070h.md)

**H110a is refuted under its operational criterion [REFUTED].** The label means that the frozen success criterion was not met. With two discordant pairs, the direction of any real effect remains unresolved. The fixed odd-first order did not raise the number of visits to slot zero by the walker that held slot five after the local updates of round 66.

## Design and provenance

Commit `2019bf3` froze the protocol. Commit `881f93e` supplied the runner, six passing pre-data tests and the independent checker. Commit `ed12ab8` archived the only run. It took 146 seconds on three workers and occupies 2.5 MB. There were 32 new matched starts, 16 at each of N = 36 and 48. Exchanges were off through round 65. The complete state was then copied, and rounds 66 to 75 used ordinary energy-based acceptance under FIX (odd edges first every round) or ALT (odd first in round 66, reversed each round after that).

## Primary comparison

| Size | FIX visits | ALT visits | FIX only | ALT only | Ties | One-sided p |
|---|---:|---:|---:|---:|---:|---:|
| 36 | 1/16 | 1/16 | 0 | 0 | 16 | 1 |
| 48 | 3/16 | 3/16 | 1 | 1 | 14 | 0.75 |
| Pooled | 4/32 | 4/32 | 1 | 1 | 30 | 0.75 |

The criterion required more wins than losses at both sizes and a pooled p of at most 0.05. Neither held. The 95% interval for the conditional win probability runs from 0.013 to 0.987, so the two discordant pairs carry almost no information about direction.

## Description

- Accepted offers in the last ten rounds were 504 of 2,080 under FIX and 478 of 2,080 under ALT, or 24.2% and 23.0%.
- The arrival rounds were 74 and 74, 68 and 70, 68 and 71 in the three pairs where both walkers arrived, listing FIX first. The remaining arrivals were round 75 under FIX and round 72 under ALT, in different pairs.
- The share of post-exchange target observations meeting both sign criteria was 44.1% under FIX and 43.4% under ALT.
- First arrivals by starting slot are archived for every run. No test was planned for them.

## Why this test could hardly detect the calculated advantage

This comparison was made after the data were seen. In the [independent-offer model](2026-12-30_exp070g_technical.md) with p = 0.236, the pooled acceptance rate here, the slot-five visit probability is about 4.2% for FIX and 3.3% for ALT with seven slots, and 3.9% and 3.2% with eight. The large advantage of FIX in that model appears at high acceptance. Using the observed acceptance rate of each link instead of one average gives a gap of about 1.2 points, near 5.2% against 4.0% at both sizes. In either version, 32 pairs had less than a 1% chance of reaching a pooled p of at most 0.05. [EXP-070f](2026-12-30_exp070f_technical.md) had already shown about 24% acceptance under the same alternating schedule, so this low power could have been calculated before the run.

The observed 4/32 has an individual 95% interval of 3.5% to 29.0%. The FIX predictions of the single-rate model fall inside it and the ALT predictions fall just below it. If that model were exact, four or more arrivals in 32 would occur about 4% of the time under FIX and 2% under ALT. This unplanned comparison hints that the single-rate model may understate arrivals. It says nothing about which order is better. Acceptance also depends on the energies, which both versions ignore.

## Verification and scope

The [checker](../verification/check_070h.py) imports no experiment code. It recomputed every energy, sign check, draw, exchange decision and walker history in the 64 archived paths, confirmed identical paths through the exchanges of round 66 and the local updates of round 67, and reproduced all statistics. The [replay](../verification/replay_070h.py) of index 48 matched all 13 arrays at both sizes under both orders without branching. ALT also matched the unmodified OA schedule of EXP-070e. All 128 starts across EXP-070c, d, e, f and h are distinct.

The systems question is whether an ordering advantage survives acceptance that depends on state. The mathematical control states when an advantage should be large. The computation finds too few discordant pairs to detect a small one. A larger run of the same design is a poor use of effort, since a gap of roughly one percentage point, as the independent-offer model suggests, would require about 2,400 to 4,200 pairs for 80% power. No equivalence, geometry, mixing or larger-size claim follows. The ledger stays at 16/28.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
