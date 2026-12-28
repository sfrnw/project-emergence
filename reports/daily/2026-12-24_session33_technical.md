# Session 33 | A connected persistent backbone from all-to-all couplings

24 December 2026 | [Design frozen at b19d9da, budget amended at 7bf0fe4 before any result](../../experiments/EXP-008v/SPECIFICATION.md) | [Decisions](../../results/EXP-008v/decisions.csv) | [Role 6](../negative_results/adversarial_review_session33.md)

**H057a, H057b and H057c [OBSERVED]. H057d [REFUTED].** No stage credit. The reviewer vetoed a promotion of LOCALITY, which stays at 2/4. The backbone is sparse, connected and persistent. It grows from random initial differences, it looks like a random graph, and measured information is not needed to produce it.

## Rule

N agents start with every pair coupled at the same weight up to 3% random noise. Each pair also carries a random rank that breaks ties in the neighbor selection used for curvature. The specification did not mention this rank. At each step a pair's drive grows with its mutual information (MI) and falls with transport curvature on live links. Every agent splits a budget of 0.85 in proportion to the drives, and a pair gets the smaller of its two proposals, capped at q = 0.85/K. The [capacity lemma](../../mathematics/proofs/saturation_capacity_and_dimension_obstruction.md) shows that an agent can hold at most K-1 links at the cap. MI comes from the low-noise conditional estimator of Session 32. An edge is saturated at half the cap or more.

## Results

| Arm | N | K | Curvature | Seeds | Largest component (min, median) | Links kept, steps 80 to 120 | Mean degree | Mean clustering |
|---|---:|---:|---|---:|---|---:|---:|---:|
| A | 64 | 16 | on | 12 | 62, 64 | 100% | 4.0 | 0.00 |
| B | 128 | 16 | on | 6 | 125, 127 | 100% | 3.7 | 0.00 |
| C | 256 | 16 | on | 4 | 248, 251.5 | 100% | 3.6 | 0.00 |
| F, equal weights, random tie ranks | 64 | 16 | on | 6 | 61, 63 | 100% | 4.0 | 0.00 |
| D | 64 | 4 | on | 12 | 5, 6.5 (max 11) | 100% | 1.4 | 0.00 |
| E | 64 | 16 | off | 12 | 14, 14 (max 15) | 100% | 4.1 | 1.00 |

* **H057a and H057b.** All registered conditions held in 12 of 12 seeds in A, 12 of 12 in D, 6 of 6 in B and 4 of 4 in C. Exact 95% intervals are [0.735, 1], [0.735, 1], [0.541, 1] and [0.398, 1].
* **H057c.** Without curvature the largest component never exceeded 15 vertices in 12 seeds, and it was a complete graph in every one.
* Verdicts are the same at saturation cutoffs 0.25q and 0.75q.

## Is the backbone a space?

| N | Mean distance, backbone | Same degrees, rewired | Ratio (max over seeds) | Flat torus | Obstruction index | Rewired |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | 2.81 | 2.92 | 0.968 | 4.00 | 0.671 | 0.532 |
| 128 | 3.59 | 3.71 | 0.970 | not run | 0.600 | 0.519 |
| 256 | 4.25 | 4.35 | 0.979 | 8.00 | 0.558 | 0.545 |

Distances are medians over seeds on the two-core of the largest component. The first registered condition of H057d held in all 22 seeds: distances are slightly shorter than in rewired graphs with the same degrees. The torus controls had ratios from 1.23 to 1.82. The second condition required the index at N = 256 to be at least 0.85 times its value at N = 64. The ratio is **0.831**, so **H057d is refuted as registered**.

The index is the spectral gap times the mean distance. If it grew without bound along a family, no normed space of bounded dimension could hold the family with bounded distortion. Here it falls. Mean degree also falls with N, from 4.0 to 3.6, and at N = 256 the index is within 3% of the rewired value. The index therefore gives no obstruction at these sizes. The distance comparison shows no sign of a lattice either. Median distance grows by 0.78 and then 0.66 per doubling, which is what logarithmic growth looks like. Three sizes cannot settle the asymptotic form.

The curvature gate used since Session 24 (45% of edges with absolute curvature at most 0.15) fails everywhere in A, B and C, where the share is at most 3%. Mean curvature is near -0.9.

## What decides which links survive

Role 6 traced the final links to the start. In arm A, 83% to 91% of them were already in the mutual top-six graph of the initial random weights. Arm F was meant to be a symmetric start, but the random tie ranks took over that role. There 88% to 98% of final links lie in the mutual top-six graph of the ranks, and a new set of ranks leaves an overlap of 0.04, the chance level. With ties left unbroken, sampling noise alone gave components covering 81% to 89% of the agents and met the registered conditions in 0 of 6 seeds. The connected backbone has therefore been shown to grow from injected random differences only.

A simple comparison explains much of the outcome. Random greedy pairing with the same degrees met the size and degree conditions in every draw at all three sizes, with distances within 5% of the backbone. The rule adds the avoidance of triangles and squares and the persistence. The maximum degree of six equals the neighbor count built into the curvature step.

## Measured information is not needed

After seeing the results we replaced each pair's MI by its value for an isolated pair with the same weight. This removes sampling and every indirect influence. With curvature on, the ablated rule gives the same picture: components of 63 or 64, 100% retention, mean degree 4.0 and a median edge overlap of 82% with the measured runs. Redrawing only the sampling noise gives about the same overlap (80%). Role 6 confirmed that the ablated rule also passes at N = 128 and 256. Competition for a limited budget, amplification of small differences and avoidance of triangles are enough. Without curvature the ablation matters. The cliques disappear, clustering falls from 1.00 to about 0.10 and edge overlap to 5%. Indirect correlations are what build the cliques. This [ablation](../verification/ablation_008v.json) was not registered.

Exploratory runs at intermediate curvature strengths switch from cliques to random-like graphs near eta = 0.3. We saw no lattice-like regime between them ([pilot](../../experiments/EXP-008v/pilot_window.py), two seeds per setting).

## Where the index comes from

The index was motivated by a manuscript on near neighbor search in general norms ([repository](https://github.com/thesasho/NNS-anynorm)), which restates Naor's expander argument. We rely on Naor's [average John theorem](https://doi.org/10.2140/gt.2021.25.1631) and on the short proofs in our own note. The search data structure itself has no use here.

## Verification

The [verifier](../verification/check_008v.py) replayed 36 updates from raw generator words with separate code for the sampler, estimator, transport and ranks (largest weight error 2.4e-14). It recomputed every component, retention, two-core and index, and drew its own rewirings, whose ratios differ from ours by at most 0.0075. The capacity lemma held in all 52 final states.

```powershell
$env:PYTHONPATH = 'src'; $env:OPENBLAS_NUM_THREADS = '1'; $env:MKL_NUM_THREADS = '1'
python reports/verification/check_008v.py
python experiments/EXP-008v/ablation.py
python -m pytest -q tests/test_session33.py
```

The outputs behind the exploratory statements are archived in [pilots_008v](../verification/pilots_008v/). The first launch was stopped without output because of processor contention, as the amendment records. The completed run took 315 seconds.

## Limits

The estimator removes nearly all sampling noise. Retention over 40 steps does not prove permanence. Sizes stop at 256.

---

### Project replay | After the split (A04)

A separate experiment follows three changed bits on a fixed 48-vertex graph.
Bright dots mark differences between two copies as the gas rewinds.

![A04 animation comparing intrinsic and balanced routes](../../research/astra/A04/preview.gif)

[Play the split](https://sfrnw.github.io/project-emergence/transport/split.html) |
[Transport report](../../research/astra/A04/REPORT.md) |
[Time and reversibility](https://sfrnw.github.io/project-emergence/time/recovery.html) |
[Browse by topic](../../research/README.md)
