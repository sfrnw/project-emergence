# EXP-071d | Does the two-color shuffle predict the spread?

1 January 2027 · H112f · RQ04, RQ06 · No stage change

Use the 22 eligible 48-site draws in [EXP-071](../../results/EXP-071/summary.json) at f407232. EXP-071c is development only. The natural arm is the primary target because it showed the original residual. One fresh batch of 512 starts per fixed graph, no pooling of identical shapes across graphs, substitutions or stopping by outcome. Reproduce the [natural protocol](../EXP-071c/SPECIFICATION.md) including input order, neighbor flips and checks with PCG64 seed [71042027,48,draw index]. No quota arms. Require exact clean rewind, color count exchange each step and independent replay with numeric relabeling.

## Single conditional test

Stratify within each graph by the triple (h,K+,K-) of near plus vertices and two occupied port counts after perturbing the turn. Use the recovered number X of particles on near vertices, before normalization. Under the null each start independently fills K+ of 96 plus slots and K- of 96 minus slots uniformly within color, independently between colors. X is the sum of two independent hypergeometrics with 4h and 96-4h marked slots respectively. The variance is

    V = (h/24)(1-h/24) [K+(96-K+) + K-(96-K-)] / 95.

Drop zero-variance strata from the statistic only if all their values are forced by the null, otherwise reject the null directly. Singletons supply no variance information. Sum squared deviations from each stratum's **own sample mean**, divided by its V. Divide the sum by D, the sum of stratum sizes minus one per stratum. T has null expectation one. This tests spread without counting a common error of the stratum mean as extra variation.

Order strata lexicographically by integer draw and triple. Draw 1,999 conditional reference datasets with PCG64 seed 71042028. Use NumPy hypergeometric samples, plus then minus across the repeated strata in each replicate. Use p = min(1, 2 min(1 + count(Tsim >= T), 1 + count(Tsim <= T))/2000), inclusive ties. Reject the independent uniform shuffle at p <= .05. Otherwise record failure to reject. Flag any D below 7,500 as below the planned information level, without adding starts. Report the two-sided rank, D, central null range and dispersion by draw. The rival of unrestricted uniform shuffling preserves the total alone, predicting variance (K+ + K-)(192 - K+ - K-)/(4 x 191). Give its counterpart of T descriptively, without a second gate.

## Power before implementation

The 512 old natural starts per draw gave D = 7,929. In the planning model of independent Gaussian counts with the specified variances multiplied by r, D T/r has the chi-square law with D degrees of freedom. Using its nominal two-sided .05 cutoffs at D = 7,500 gives T limits .968247 and 1.032258 and power .849707 for r = 1.05 and .999940 for r = 1.10. This approximation ignores discreteness and finite random reference ranks. The actual decision uses simulated conditional draws. The null concerns one count conditional on the specified information. A pass cannot certify equilibrium, distributional equality or all shapes. Opposing departures can cancel.
