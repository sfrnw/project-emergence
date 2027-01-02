# EXP-072 | Three spin rules on every self-grown network

30 December 2026 · [OBSERVED] · SCALE stays at 2/4 · 17/28 overall

On 84 networks grown without coordinates, three spin rules had their finite-size crossing within 3% of the couplings known for the infinite square lattice. Shuffled networks with the same degrees crossed at .79 to .87 of those couplings. All three registered gates passed. The growth exponent cannot separate two from three dimensions at 36 to 64 vertices, so the SCALE score does not change.

## What was locked

The [protocol](../../experiments/EXP-072/SPECIFICATION.md) froze at 12c7c4d and the [runner](../../experiments/EXP-072/run_exp072.py), tests and [comparator](../verification/check_072.py) at ed94d71, before any spin rule ran on these networks. The networks are the complete set of 84 terminal graphs from [EXP-071](2026-12-30_exp071_technical.md). That study used only 40 of them, because its gas needed a closed flat surface. Here no classifier intervenes. All 84 are connected and bipartite. All but two have degree four at every vertex. Up to relabeling there are 5, 12 and 45 distinct graphs at 36, 48 and 64 vertices.

Each network has a twin with the same degrees. Random double edge swaps, 20 successful swaps per edge, replaced 92% of its links on average. The rules are the Ising heat bath, majority vote with noise and the spin-one Blume–Capel heat bath without crystal field. The majority rule has no stationary detailed balance, which a [test](../../tests/test_exp072.py) confirms on an eight-vertex graph. The same tests compare each chain with the exact stationary law from its full transition matrix.

## Estimator

For each network and coupling the run records U = 1 − ⟨m⁴⟩/(3⟨m²⟩²) and X = N⟨m²⟩. The crossing t* is the coupling, in units of the square-lattice value, where the mean U at 64 vertices overtakes the mean at 36. The growth exponent y is the slope of ln X against ln N between the same sizes at t*. In two dimensions this class has y = 7/8. Mean-field theory on random graphs has y = 1/2 for large N. The majority and three-state couplings are numerical estimates.

## Results

Brackets are 95% percentile intervals from 20,000 resamples of whole networks with their twins.

| Rule | Grown, t* | Grown, y | Shuffled, t* | Shuffled, y | Square torus, t* | Square torus, y |
|---|---:|---:|---:|---:|---:|---:|
| Ising | 1.028 [1.005, 1.060] | .910 [.892, .930] | .850 [.837, .864] | .756 [.741, .772] | 1.008 | .893 |
| Noisy majority | 1.014 [.982, 1.057] | .882 [.857, .909] | .789 [.769, .810] | .701 [.677, .723] | .970 | .847 |
| Three states | 1.003 [.990, 1.017] | .869 [.856, .881] | .868 [.857, .881] | .723 [.707, .740] | .992 | .860 |

* **H113a passed.** Every grown crossing lies within .06 of 1. No coupling was fitted.
* **H113b passed.** Every grown exponent lies within .08 of .875, and their spread is .042.
* **H113c passed.** Every shuffled crossing is below .94 and at least .135 below its grown counterpart. Exponents differ by .146 to .182. The intervals do not overlap.

The crossings are 1.060, 1.048 and 1.011 between 36 and 48 vertices, and 1.012, .992 and .996 between 48 and 64. The torus columns use one 6 × 6 and one 8 × 8 graph and show what the same estimator gives on a supplied grid.

## What the review changed

The [independent review](../negative_results/adversarial_review_exp072.md) reproduced the estimates and then ran rivals through the same estimator ([script](../verification/rivals_072.py)).

* A diamond lattice in three dimensions gives y = .84, .81 and .80 and passes the exponent gate. H113b therefore does not identify two dimensions. The limit on the spread between rules is met by the shuffled twins as well.
* The crossing coupling is a property of the square lattice and not a universal number. The growth law has a term for about four links per vertex, a reward for zero curvature and a cap of two common neighbors. For flat networks the match is expected. The 42 networks of 64 vertices that are not flat match too. On networks with a few shortcuts magnets look two-dimensional at small sizes only ([Herrero 2002](https://arxiv.org/abs/cond-mat/0206079), [Hastings 2003](https://arxiv.org/abs/cond-mat/0304530)).
* Bipartite shuffles, a closer rival than ours, cross at .871, .830 and .890. Square tori after two and four random swaps still pass H113a and H113b.
* Flat tori of changing proportions, from 4 × 9 to 8 × 8, cross at .855, .791 and .876. A low crossing alone does not show that geometry is missing.
* All twelve networks of 36 vertices repeat shapes from the pilot. With one vote per shape the crossings are 1.043, 1.035 and 1.010.

A third SCALE check needs a universal quantity that separates dimensions at these sizes, matched proportions and a registered three-dimensional rival.

## Pilot and power

The first design compared the three rules at t = 1 only. In the pilot, shuffled graphs followed the same relation between rules as the grown graphs. That test had no power against the obvious rival and was dropped before freezing. The final design passed 99.8% of bootstrap repetitions on 48 older networks. This figure assumes that new networks resemble the older ones.

## Deviations

* The run took 880 seconds against a budget of 600. Worker processes received about a fifth of a core each. No setting changed.
* In 1.2% of resamples a crossing left the tested range at its upper end and was dropped. Counting these as larger than 1.08 moves the upper limits to 1.063, 1.058 and 1.017. The Ising interval then leaves the .06 band, while the registered gate uses the point estimate. H113c uses the lower limits of the grown crossings, so its outcome does not change.
* At 36 vertices every network is a flat surface, so the planned split between flat and other networks has no value for the others. Flat networks alone give crossings 1.022, 1.007 and 1.003.

## Separate simulation

The [comparator](../verification/check_072.py) shares no code with the experiment. It recomputed all estimates and gates from the stored moments. It then simulated all networks of 36 and 64 vertices again with cluster updates for Ising, ordered sweeps for three states and a follow-then-flip coin for the majority. Among 72 size averages the largest deviation is 2.7 standard errors and .006 in absolute value.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests\test_exp072.py
.\.venv\Scripts\python.exe -B reports\verification\check_072.py
```

## Scope

Two sizes below 65 vertices cannot establish a universality class or an asymptotic exponent. The growth law rewards zero edge curvature, so flatness is a target of the law. It also favors four links per vertex and caps common neighbors at two. Coordinates and a list of squares are absent from it. The spins do not act on the links. The [moments](../../results/EXP-072/moments.npz) hold all eight block means for every chain.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
