# Session 38 skeptical review of EXP-015

**Role 6.** Specification, runner and data came in order.

## Theorem

**Correct, with small gaps in the text [DERIVED].** I found no counterexample.

- An enumeration from a generic vertex, without the theorem, gives 3 classes at N = 26 and 6 at N = 28. They match my own list, with total weights 2/13 and 51/224. It reuses the repo search code, which I audited.
- Annealing at N = 26 to 42 gave 140 zero-action graphs, all listed. N = 44 gave none.

Gaps:

- Line 32 takes boundary lengths from line 34, which omits Mobius bands. Line 34 should say "sheets without right angles".
- Line 48 asserts periodicity. It follows from caps with 4, 8 or 10 vertices, 16, 8 or 16 symmetries and 16 gluings. Closed rings add 1/N.

Torus, Klein bottle and chain weights match my builders for even N from 26 to 44.

## Hypotheses

- **H062a [OBSERVED].** Passed, 0 unknown, matched by spectrum only.
- **H062b [OBSERVED].** Passed. Total variation 0.0117, largest score 3.45.
- **H062c [OBSERVED].** Passed. Chains 0.520, tori 0.226. The ladder standard error for chains is 0.065.

**Scores 2.97 and 3.45.** The two classes move together (block correlation 0.91). Block errors give 1.13 and 1.18. Ten new ladders gave 0.163 against 0.157 for the pair. All 16 ladders give block score 1.8 and ladder score 2.9. At N = 20 the sampler matched enumeration within 2.1 errors. Cause of the excess: [UNKNOWN], chance not excluded.

**The sampler did not mix at N = 32, 36 and 40 [OBSERVED].** Tori with shortest loop 8:

| N | Sampled | Exact | Classes never visited |
|---:|---:|---:|---:|
| 32 | 0.005 | 0.099 | 2 of 12 |
| 36 | 0.004 | 0.040 | 0 of 14 |
| 40 | 0.026 | 0.164 | 7 of 17 |

Chains were oversampled: 0.794 against 0.676 at N = 32, and 0.728 against 0.527 at N = 40. The report leaves these cells empty. Three longer ladders at N = 32 gave 0.121 for these tori, which points to slow mixing.

## Interpretation

"Does not select a sheet" holds for connected labelled graphs at action exactly zero. **The shares depend on that measure [DERIVED].** With one vote per isomorphism class, tori hold 0.988 and chains 0.002 at N = 10,000. Wide surfaces hold 0.42 instead of 0.14.

"None dominates" is too strong. For N from 1,000 to 1,198 chains exceed one half at 37 of 100 sizes, up to 0.67.

## Prior art (abstracts and search results)

Case 1 is close to the classification of locally grid graphs (Marquez, de Mier, Noy, Revuelta 2003). If every vertex is fully squared, the graph is a bipartite (0,2)-graph (Brouwer 2006). I found no source for chains.

## Not shown

Positive action, disconnected graphs, dynamics, any dimension.

**Avoid.** "Sampling confirms the weights", "none dominates", "typical" without the measure.
