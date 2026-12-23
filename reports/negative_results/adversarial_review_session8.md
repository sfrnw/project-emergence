# Session 8 | Independent Role 6 review

Routine within-session review, 23 December 2026. No weekly referee invocation.

**Decision: withhold both promotions.** Treat candidate yields and the finite-time behavior of connectivity penalties as observations. Neither experiment establishes a law of emergent particles or the existence or impossibility of emergent space.

## H032 | The detector fails its null

I checked [the design](../../experiments/EXP-007f/SPECIFICATION.md), [implementation](../../experiments/EXP-007f/run_exp007f.py), and all 180 [trial rows](../../results/EXP-007f/exp007f_trials.csv). Each rule and regime contributes 15 seeds.

| Gate | Archived implementation | Decision |
|---|---|---|
| Zero candidates on white noise | Soup seed 1 has one mobile candidate, seed 5 has one oscillator candidate. No droplet false positives. | Miss, 2/30 trials positive. |
| Random B/S mean below 0.25 | Zero in each regime. | Pass for these sampled rules. |
| All 15 specified one-sided comparisons below 0.0001 | Largest nominal p = 0.0000124647 for HighLife droplets. | Pass for the implemented detector only. |
| Glider contact at least 75% | 65/65 included interventions have both a patch difference and endpoint damage. | Numerical pass on selected cases. Veto a prospective collision claim. |

**Sensitivity to the written protocol.** The count classifier accepts elapsed times of 24 steps. The design specifies at least 28. Activity uses four transitions ending at the sample instead of the next three. I replayed all 180 trials in memory, changing only the retrospective count classifier to require 28 elapsed steps and measure changes on frames t0 through t0+3 at the sampled center. To reproduce, replace the count guard with `elapsed_steps >= 28` and the count activity call's first two arguments with `traj[t_check:], 3`. Leave prospective features untouched. The detector still selects the more productive of the two phases. All 12 group totals below agree with the separate [28-step replay](../../results/EXP-007f/census28/exp007f_trials.csv). Use that replay for the written count gates. The 24-step run remains a distinct exploratory record.

| Active candidates summed over 15 seeds | Critters | Life | HighLife | Gas | Random B/S | IID |
|---|---:|---:|---:|---:|---:|---:|
| Droplet | 61 | 70 | 20 | 0 | 0 | 0 |
| Soup | 126 | 113 | 54 | 0 | 0 | 1 |

The seed 1 IID track spans frames 112 to 140, displacement 13.68314, straightness 0.89685. It survives the stricter lifetime threshold. Seed 5 spans 58 to 82 and drops out. All three HighLife droplet comparisons now give one-sided Mann-Whitney p = 0.0002949154, above the gate. This sensitivity check uses the same seeds. The reported p-values follow the runner's nominal test. Several rules share initial states from the same seed, so a future analysis should use paired seed-level contrasts.

**Constructive false oscillator.** Put a stationary Life block at `g[9:11,9:11] = 1` and a blinker at `g[13,12:15] = 1` on an otherwise empty 32 by 32 torus. Evolve 100 steps and run `track_disjoint_dual_phase` with its defaults. The block stays occupied at every step and the grid returns exactly every two steps. The tracker reports two active oscillators and zero frozen tracks. Any change in the 7 by 7 patch suffices, even if a different component caused it. Freeze exclusion and period detection remain unverified.

### Intervention audit

I regenerated all 90 Life, HighLife and Critters trajectories from the runner's seeds, checked every active count against the CSV and replayed candidates individually. The table counts interventions, with multiple interventions per seed.

| Filter | Glider | Oscillator |
|---|---:|---:|
| Candidates in selected phase before truncation | 83 | 457 |
| First four retained per category per run | 78 | 242 |
| Enough trajectory for the endpoint | 70 | 235 |
| Included after future density and reference matching | 65 | 194 |
| Flip on background | 65 | 191 |
| Difference in the predicted patch | 65 | 193 |
| Damage to reference cells at step 20 | 65 | 179 |
| Endpoint IoU at least 0.50 | 0 | 18 |

- The local classification features stop at the seventh sample. Selection still uses future data. Both phase scores use full trajectories, and the first four candidates come from a list ordered by track completion. The evaluator further requires a nearby unperturbed reference at step 20. Of the 65 included glider interventions from 37 trial rows, 61 already meet displacement 8 at assignment. The others meet the weaker prospective threshold 4.
- For oscillators, minimum toroidal Manhattan distance from the flipped cell to the sampled object's cells is 1 in 108 cases, 2 in 84 cases and above 2 in two cases. The centered offset does not enforce distance 2 from the object. Three flips land on other foreground.
- The 11 by 11 test patch includes the survival endpoint. Damage is real for these selected gliders. Independent pre-endpoint contact and track lineage remain unmeasured. The null shifts the reference by a random offset without checking vacancy. Nearby single-frame components need no persistence or velocity to count as post-collision objects. The data support zero endpoint overlaps above threshold in selected gliders. They do not measure two-body scattering or identify an intrinsic time arrow.
- The separate [symmetry summary](../../results/EXP-007f/summary.json) reports 47 forward, 50 reverse and 0 mass-matched shuffled Critters gliders. Archive paired per-seed counts next time. Freeze phase and selection order before intervention, keep exclusions in the denominator, test contact before recovery, and require repeated component-specific shape and velocity recovery against sham and off-path controls.

## H031 | Weighted connectivity and active coverage diverge

The [design](../../experiments/EXP-008g/SPECIFICATION.md) uses the arithmetic mean across seeds for each of the three primary sizes. The [runner](../../experiments/EXP-008g/run_exp008g.py) fits log mean LCC diameter on log N, excludes 144 and uses six seeds. The threshold is a fraction of the observed mean row sum. The spectral gate uses the second eigenvalue of the full unnormalized weighted Laplacian. This includes weak couplings discarded from the active graph.

**Why the size 144 stress test is different.** I replayed the six baseline trajectories, collecting the second eigenvalue of `diag(W.sum(axis=1)) - W` immediately before each of the 120 training epochs. All 18 checkpoint matrices matched the archive exactly. By seed, minimum pre-update gaps were 0.517837, 0.496663, 0.476421, 0.477517, 0.461666 and 0.470720. The trigger is 1.36/144 = 0.009444. Both adaptive gains therefore vanish throughout these baseline paths. The implementation uses common random numbers across modes. At this size the adaptive comparison provides no evidence about the effect of an active penalty.

**Seed scope.** There are 2,712 distinct training RNG seeds among 2,880 size-seed-epoch combinations per updating mode. Evaluation seeds 11072 and 11684 also occur in training at different sizes (64 evaluation versus 36 training, 100 evaluation versus 144 training). I found no same-size evaluation/training reuse. Separate RNG streams by purpose and size before interpreting cross-size uncertainty.

### Independent recomputation at epoch 120

I rebuilt the three threshold graphs from each of the 144 [weight archives](../../results/EXP-008g/weights), tested symmetry, nonnegativity, zero diagonals and the edge cap, and compared nine observables with the [trial CSV](../../results/EXP-008g/exp008g_trials.csv). All LCC fractions, the central diameter, membership in cliques of size at least five and in exact isolated five-cliques, clustering and row residuals matched. Maximum absolute unnormalized gap discrepancy was below 2e-15. Predictive gains below are aggregated from the CSV. Each adaptive variant matched all 18 baseline snapshots at N = 144 exactly.

All minima and maxima below range over the three primary size means. The slope uses the same three points.

| Mode | Min LCC | Min gap | Max clique share | Max clustering | Min gain, bits | Diameter slope |
|---|---:|---:|---:|---:|---:|---:|
| Unpenalized | 0.4367 | 0.00004 | 0.7656 | 0.8697 | 0.03388 | 0.7614 |
| Adaptive Fiedler | 0.4300 | 0.01278 | 0.7883 | 0.8831 | 0.02895 | 0.5505 |
| Constant Fiedler | 0.6406 | 0.02426 | 0.6250 | 0.7786 | 0.01140 | 0.8568 |
| Adaptive resistance | 0.4483 | 0.00445 | 0.7517 | 0.8668 | 0.03094 | 0.5251 |
| Torus | 1 | 0.08117 | 0 | 0 | 0.01516 | 0.5000 |
| Random regular | 1 | 0.13486 | 0 | 0.0880 | 0.01368 | 0.2097 |

**Decision.** All three spectral modes miss the registered conjunction. Every one reaches the adverse clique or clustering criterion at N = 64. That pattern does not hold uniformly across sizes. Constant Fiedler at 100 attains mean LCC 0.9800 and mean clique share zero, but its predictive gain is only 0.01140 bits. A universal no-go claim is vetoed. All slopes exceed the random graph benchmark, including the fragmented baseline. Measuring diameter on a changing fraction of nodes cannot settle large-system scaling.

- Across 18 primary trials per mode, the active LCC reaches 0.98 in 0 adaptive Fiedler, 0 adaptive resistance, 8 constant Fiedler, 0 unpenalized and all 18 in each fixed control.
- At N = 144, mean LCC at thresholds 0.04, 0.08 and 0.12 is 0.9965, 0.0475 and 0.0231 in the baseline and both adaptive arms. Constant Fiedler gives 0.9572, 0.0162 and 0.0139. Both controls remain connected throughout. The stress-test result is highly threshold dependent.
- The largest endpoint absolute row-budget error is 0.0132645 (adaptive Fiedler, N = 64, seed 3), about 1.56% of the nominal budget. Report approximate normalization. In a follow-up, predefine a residual tolerance, save trigger histories, and compare weighted and thresholded persistence at matched active mass before fitting spatial exponents.
