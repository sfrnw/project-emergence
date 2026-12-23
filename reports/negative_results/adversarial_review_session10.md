# Session 10 | Independent Role 6 review

23 December 2026 · Routine within-session review

**Accept H034a as a finite-sample replication of coverage. Reject H034b under the registered rule. Withhold promotion.** All 36 late constant-feedback graphs were connected. All 360 degree-preserving rewires were also connected. Coverage by itself offers no evidence for a special geometry.

## Independent checks

I checked the [frozen protocol](../../experiments/EXP-008i/SPECIFICATION.md) against the [simulation](../../experiments/EXP-008i/simulate.py), [inherited update](../../experiments/EXP-008g/run_exp008g.py) and [analysis](../../experiments/EXP-008i/analyze.py). The seed schedule has 2,394 distinct reserved values across slots, sizes and run indices. The 18 evaluation seeds plus 71 used for selecting random neighbors introduce no collisions. The arms intentionally share paired seeds.

I read all 108 [matrices](../../results/EXP-008i/weights) and independently sorted distinct rounded weights, accumulated their multiplicities up to 3N and measured connected components with SciPy. Every selection used the full edge budget. I reproduced coverage, retained mass, original row residuals, degree, clustering, Jaccard and all [36 decisions](../../results/EXP-008i/decisions.csv). I checked the expected mass and coverage of all 12 constructed controls. I replayed evaluation from the final matrices using the original Glauber sampler and a separate two-column conditional count table. All full-model predictive gains agreed to within 5 × 10⁻¹⁶ bits. I did not retrain the models.

| Arm and size | Fully connected twice | Coverage and row gate | Strong joint gate |
|---|---:|---:|---:|
| Constant, 36 | 6/6 | 5/6 | 5/6 |
| Constant, 64 | 6/6 | 6/6 | 6/6 |
| Constant, 100 | 6/6 | 6/6 | 0/6 |
| Baseline, 36 | 2/6 | 1/6 | 1/6 |
| Baseline, 64 | 4/6 | 2/6 | 2/6 |
| Baseline, 100 | 1/6 | 1/6 | 1/6 |

Constant feedback at N = 36, seed 4 exceeded the .0085 residual bound at both late epochs (.01008 and .01864). At N = 100 the minimum retained mass across the two times ranged from .5584 to .6357 over the six seeds and Jaccard from .2295 to .2987. Every seed missed both gates. Only two met the .015-bit full-model predictive threshold. By contrast all 18 baseline runs met the mass, overlap and prediction criteria individually. Their failures arose from coverage or normalization.

## Discrimination and limits

I replayed all [360 rewires](../../results/EXP-008i/rewires.csv) with the specified swap counts and seeds. Each preserved every vertex degree. I matched the individual outcomes and [paired differences](../../results/EXP-008i/snapshots.csv) to within 10⁻¹². The mean constant-arm clustering excess over the five rewires per graph, averaged over both late times and seeds, was .324, .487 and .174 by ascending size. The corresponding baseline excess was larger at every size. Swaps do not preserve weights, and the five repeats do not establish uniform sampling.

**Exploratory persistence check.** I retained only edges present at both epochs 80 and 120, keeping every vertex. In the constant arm, the largest component covered at least 98% of vertices in 6/6, 1/6 and 0/6 runs by ascending size. At N = 100 the six fractions were .84, .74, .90, .68, .97 and .82 (mean .825). This diagnostic does not change the primary decision. Neither two connected snapshots nor their intersection establishes continuous persistence.

The global feedback rewards connectivity and the extraction rule enforces sparsity. The predictive score uses dynamics on the original weighted network. A future validation should freeze a time window and compare prediction on retained versus omitted links before claiming a stable predictive network.
