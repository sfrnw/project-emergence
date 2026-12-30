# Exchange and sign balance at equal scheduled effort

30 December 2026 · Aleksandr Safronov, in collaboration with AI

[Summary](2026-12-30_exp070b_summary.md) · [Frozen protocol](../../experiments/EXP-070b/SPECIFICATION.md) · [Runner](../../experiments/EXP-070b/run_exp070b.py) · [Archive](../../results/EXP-070b/) · [Independent review](../negative_results/adversarial_review_exp070b.md)

**Both criteria failed.** A balanced target slot occurred in 7/16 trajectories per arm. The exchange arm supplied a qualifying state outside the target in only one run. SPACE remains at 3/4. The overall ledger remains at 16/28.

## Design and provenance

The [earlier comparison](2026-12-29_exp070_technical.md) used different spin budgets. [Paper XII](../../mathematics/papers/manuscripts/paper_12_replica_exchange.md) predicts an exchange preference conditional on the presented energies. We tested the separate empirical question of whether such proposals supply and deliver balanced states.

Commit `246cc91` froze the two criteria. Commit `1aecbb4` recorded the runner and four passing synthetic tests before observation. The primary archive is at `f80233e`. Fresh seeds [70071, 151] generated eight pairs at each size. Each pair shares its initial graph, signs, slot seeds and swap uniforms. The arm with exchanges disabled consumes the same draws. Internal streams may diverge when the states differ. The score uses only slot zero after 75 rounds. There is no final quench, best-replica selection, size 64 or crystal classification.

Both arms scheduled 1,077,000 graph attempts and 61,424,000 spin picks each. The exchange arm generated 922,659 valid graph proposals and accepted 51,050. The disabled arm generated 921,216 and accepted 48,498. Wall time was 343.86 seconds with three workers and the primary archive occupies 1,259,957 bytes. All 32 trajectories completed.

## H104a [REFUTED] · Target balance

| Vertices | Balanced ON | Balanced OFF | Wins / losses / ties | One-sided p | 95% interval for a win given a discordance |
|---|---:|---:|---:|---:|---:|
| 36 | 4/8 | 3/8 | 2 / 1 / 5 | 0.50000 | 0.094–0.992 |
| 48 | 3/8 | 4/8 | 1 / 2 / 5 | 0.87500 | 0.008–0.906 |
| Combined | 7/16 | 7/16 | 3 / 3 / 10 | 0.65625 | 0.118–0.882 |

The one-sided exact tail sums the fair binomial probabilities from three through six successes in six trials. The 48-vertex direction also missed the criterion. Only six pairs informed the directional test. The Clopper–Pearson intervals use independent starts and the combined interval assumes a common conditional win probability. A tie in observed totals cannot establish equivalence.

## H104b [REFUTED] · Supply and delivery

Qualification required signed magnetization M = 0, no like-sign edge (F = 0) and W = 2 Σ(d − 4)² at most eight. Each slot is observed after local updates. Exchange moves entire states without changing M, F or W. A single exchange into slot zero can count as a delivery. There is exactly one opportunity to cross this boundary in each round.

At 36 vertices the ON supply and delivery counts were both 1/8 (individual exact 95% intervals 0.003–0.527). At 48 vertices each was 0/8 (0–0.369). The thresholds were 6/8 for supply and 4/8 for delivery at each size. No OFF delivery occurred. The ON arm accepted 1,486 of 7,800 adjacent offers. No walker completed a cold–warmest–cold visit.

## Exploratory diagnostics

The [arrival breakdown](../verification/diagnose_070b.py) counts 203 entries to the target, including 11 balanced arrivals without like-sign edges. Only seven met the W cutoff. All seven came from the adjacent slot in the same 36-vertex run, seed 3. They replaced already qualifying states. Repeated arrivals in a single trajectory are dependent. Treating them as seven independent successes would overstate the evidence.

If every swap succeeds, the even-edge and odd-edge half sweeps are involutions. The second round reverses their order and the two-round label permutation is the identity. Actual acceptance was about 19%, so this limiting observation cannot explain the measured lack of trips by itself. A future paired schedule comparison should isolate the ordering effect.

## Verification

[Independent reconstruction](../verification/check_070b.py) covered 18,000 graph and sign snapshots and 15,600 attempted exchanges. It rebuilt initial graphs, checked connectivity, reconstructed energy from edge signs and degree counts, validated random draws and labels, traced complete trips, inverted exact binomial tails and reproduced both decisions. At round resolution local proposal counts can be bounded. The [four original-kernel replays](../verification/replay_070b.py) for seed zero at each size in each condition separately matched all 13 arrays per trajectory bit for bit. [Archive tests](../../tests/test_exp070b_archive.py) include corruption checks and chart consistency.

The theoretical and mathematical checks separated energy preference from actual transport. Computation and information checks tracked individual histories and used pairs as the observational units. The systems diagnosis distinguished supply from movement. Historical comparison preserved the previous protocol. Independent review and the final decision hold the score unchanged.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
