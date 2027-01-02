# Independent review of EXP-083 | A change of shape can imitate shortcuts

1 January 2027 · Skeptical review · SCALE stays at 2/4

**Verdict. Keep the measurements as development evidence. Decline registration of any tested single diagnostic.** The two slopes fail against different rivals. A falling spectral slope can occur on a perfectly regular sheet whose shape changes with size. The cause of any such fall in grown networks remains unresolved.

## What was fixed in advance

The [development plan](../../research/geometry/spectrum/SPECIFICATION.md) at `ddccbeb` disclosed preliminary spectral estimates and prior access to the growth data. The [additional controls](../../experiments/EXP-083/SPECIFICATION.md) at `96e6230` came with the first feature table. They extend a development comparison. Neither phase supplies a held-out test.

The primary sample keeps all 36 grown graphs at each of 64 and 144 vertices, including 4 and 16 with irregular degrees. Restricting to degree four moves the [spectral slope](../../results/EXP-083/slopes.csv) from 0.8780 to 0.8866 and the distance slope from 0.3612 to 0.3651. Only 3 and 0 graphs carry the closed label. Selecting closures would erase the upper endpoint. The 100-vertex growth arms have separate schedules and contribute no intermediate point.

## Where the diagnostics fail

The spectral statistic uses the mean of the eight lowest positive Laplacian eigenvalues, counting multiplicity. Its slope is the negative change in the log of the group mean per change in log size. The distance slope uses the positive sign. Here are the [planning rejection frequencies](../../results/EXP-083/power.csv) for the grown slope against each switched grid, with 36 graphs per random group per size and 10,000 simulated experiments.

| Switches per 64 vertices | Spectral slope | Distance slope |
|---|---:|---:|
| 2, free | 45.00% | 100% |
| 2, parity preserved | 23.48% | 100% |
| 4, free | 100% | 12.00% |
| 4, parity preserved | 100% | 19.56% |

Neither column meets 80% throughout. Taking the stronger column in each row would select a test after seeing the rival. The [individual graph ranks](../../results/EXP-083/auc.csv) also fail the 0.90 requirement even if comparisons are limited to grown graphs against the four switched groups. For instance, the spectral mean beats the free two-switch group in 84.3% and 85.5% of comparisons. The fraction of edges on exactly two squares beats it in 98.0% and then only 27.3%. The tie fraction discriminates the lower density but fails at the higher one. This failure does not rely on counting the identical 4 by 16 fixtures as two distinct shapes.

## A direct counterexample

[Observed trends](../../results/EXP-083/trends.csv) compare the 64 to 144 slope minus the 144 to 256 slope. All four freely placed or parity-constrained switch panels show declines of 0.0677 to 0.0868. Their one-sided rejection frequencies are at least 99.58%. These tests ask whether each control declines. They never compare that decline with a grown series. Over 64, 100 and 144 the parity-preserving lower density even changes sign.

On an ordinary periodic grid of sides $h,w$, the modes have eigenvalues $4-2\cos(2\pi i/h)-2\cos(2\pi j/w)$. Sorting them for **8 by 8, 12 by 12, 8 by 32** gives means 0.878680, 0.401924 and 0.278379. The slope falls from 0.96452 to 0.63834, a **0.32618 decline without a single switch**. Every edge still belongs to exactly two squares. This example avoids the extra four-cycles that wrap around a circumference of four. On a fixed-width four tube those cycles give half the edges a third square.

All four [local switch panels](../../results/EXP-083/local.csv) instead increase their slopes, by 0.0136 to 0.0362. Their rectangles are disjoint, while the other switches can reuse vertices. The two designs change placement as well as length. At 144 vertices the lower nominal density rounds 4.5 switches to 4, which also affects both adjacent slopes. A single chosen shape proves possibility only. The prevalence of such changes under growth is unknown.

## Independent checks

- The seven archived CSVs matched the analysis copies byte for byte. The two input tables contain 3,090 distinct group, size and replicate keys. I recomputed all 384 archived graph rows using squared singular values of oriented incidence matrices, breadth-first distances, neighbor sets for square counts and direct adjacency spectra for spacings. Maximum absolute error was below 4e-14. All 72 degree vectors matched their keyed twins.
- Replaying the supplied generators, I checked the switched and local graphs for connectivity, degree, simplicity and original grid length. Of 1,536 switched grids, 1,524 had at least one final edge spanning more than three original steps. All 1,152 local grids had only the prescribed two- or three-step replacements. Computing the low modes from adjacency on these regular graphs and the diamond blocks agreed within 2e-14. I checked the grid slopes separately by the formula above.
- I recomputed the [group means](../../results/EXP-083/means.csv), ranks by sorted counts with half-credit ties, slopes, contrast effects and standard errors. Twin draws stay paired. For inverse log-size steps $a,b$, the middle log mean enters the decline with coefficient $-(a+b)$, so its variance multiplier is $(a+b)^2$. The implementation includes this covariance. A separate simulation with multinomial graph counts, seed 11621 and 10,000 repeats agreed within 1.18 percentage points across the power and trend tables.
- The two rows comparing the degree-four subset to itself simulate independent draws under a null. They say nothing about the difference between the subset and the full cohort. All frequencies condition on the observed empirical distributions and fixed standard errors. Deterministic shapes provide no estimate of variation across shapes. A frequency of 100% means all simulated repeats rejected.

## Two post hoc stress tests

**Rounding matters.** I regenerated the 192 five-switch grids at 144 vertices and checked the [equal mixture](../../results/EXP-083/rounding.json) with four-switch grids. The decline survives but shrinks to 0.03255 for free switches and 0.04463 with parity preserved. I reproduced 7,894 and 9,428 rejections in 10,000 draws. The free case now falls just below 80%. This mixture fixes the expected move count, while individual graphs still vary. It reuses both endpoints and the four-switch sample. The [sensitivity check](../../experiments/EXP-083/ROUNDING.md) shows that the planning decision depends on rounding.

**The shorter schedule shows a decline.** I checked all 50 graphs from the [earlier review](adversarial_review_exp073.md) by the same independent methods and reproduced the [separate bootstrap](../../results/EXP-083/quarter.json), sharing each middle draw between slopes. At one quarter of the cooling steps, the spectral slope falls from 0.8620 to 0.7113 and the distance slope from 0.3468 to 0.2553. Descriptive 95% percentile intervals for the drops are 0.094 to 0.205 and 0.048 to 0.134. The fraction of edges on exactly two squares falls from 0.840 through 0.735 to 0.668. Degree-four graphs number 12/20, 4/20 and 0/10. Size and structural quality change together. These [exploratory data](../../experiments/EXP-083/QUARTER.md) cannot supply the missing primary 256-vertex group.

**Registration remains blocked.** A new test needs unselected grown graphs under comparable cooling at every size, shape controls, and a direct contrast against both switch rates with and without parity preservation. Fix the rounding rule and any joint decision rule before collecting fresh data. The present evidence rules out a unique shortcut interpretation of the decline. It leaves large-scale growth open.
