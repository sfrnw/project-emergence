# EXP-071c | Can a count predict what the gas remembers?

1 January 2027 · H112e · RQ04 and RQ06 · Prospective, fixed surfaces · No stage credit

Use the 22 eligible 48-site draws in [EXP-071](../../results/EXP-071/summary.json) at db141b7. EXP-071b is development only. No replacements, fitting or new growth. The goal is to predict the mean residual after neighboring errors and challenge the proposed mechanism by changing the preparation.

## Prediction before rewinding

Label the center's color plus and its opposite minus. Each of the 24 vertices of each color has four ports. A collision preserves count locally, crossing exchanges colors, and 64 reverse steps are even. Let K+ and K- be the occupied port counts by color immediately after flipping two bits at the turn. Let h of the 24 designated near vertices be plus. Write M for near minus far particles initially. For each start predict return

    P = (h - 12) (K+ - K-) / (12 M).

This is the conditional expectation if the particles are shuffled uniformly within each color. A plus particle sees near probability h/24, a minus particle sees (24-h)/24. Uniform unrestricted shuffling at the same total predicts zero. Observe R = recovered near minus far particles divided by M. No post-rewind inputs to P. No claim of full uniformity or of a count-only prediction of individual starts.

## Intervention and execution

One batch of 512 paired starts per surface. Use PCG64 seeded by [71032027, 48, draw index]. Draw centers uniformly, then a 512 by 48 iid uniform array of distance tie keys, then a 512 by 192 array of uniform occupancy keys, then a 512 by 3 array of independent uniform integers in 0 through 3 for center port, neighbor index and neighbor port. Numeric neighbor order. Reuse keys, centers and error locations across all three arms. The natural arm takes the nearest 24 vertices. The balanced arm takes the nearest 12 of each color. The enriched arm takes the nearest 16 plus and 8 minus. Sort by graph distance then key. Near and far ports fill independently at .95 and .05. Use the intrinsic EXP-071 main dynamics for 64 forward steps, toggle both specified incoming bits, then undo 64 steps. Require clean rewind, count exchange each step and exact independent replay after rebuilding on reversed labels. Stop for any violation or zero M. Archive all starts. CPU budget 33,792 preparations plus checks.

## One joint decision

Use the mean of per-start ratios in each arm of each batch. Require all three absolute differences between mean R and mean P at most .010. Also require the absolute error of the color forecast to beat that of zero by at least .005 in the natural and .050 in the enriched arm. In the balanced arm both predictions are identically zero. H112e passes with at least 18 of 22 successful batches. Otherwise reject this finite claim. Report every miss and arm. Changes to the near set may affect dynamics beyond color. Repeated shapes and conditioning restrict inference.

## Design power computed before implementation

On the old 64-start natural batches, using initial counts as proxies gave predicted means about .028 to .065 and within-batch residual SD below .09. This informed planning only. At independent batch pass probabilities bounded above by .60 the chance of at least 18 is at most .026582 by binomial coupling. It is .937866 with common probability .90.

As a planning scenario take natural and enriched mean predictions at least .025 and .070, respectively. Then the error tolerance implies the two margins. Suppose each arm's mean error is Gaussian with SD .09/sqrt(512) and absolute bias at most .002. With Q the upper normal tail, a union bound gives batch success at least q = 1 - 3 [Q(.008 sqrt(512)/.09) + Q(.012 sqrt(512)/.09)] = .929734, without assuming independent arms. The binomial tail at q is .983568 for independent batches. With .005 bias the analogous lower bound drops to .133843. These are assumptions, not guaranteed power.
