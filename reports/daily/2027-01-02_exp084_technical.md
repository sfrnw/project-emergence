# EXP-084 | Comparing each network with its nearest flat sheet

2 January 2027 · SCALE 2/4 · [Summary](2027-01-02_exp084_summary.md) · [Independent review](../negative_results/adversarial_review_exp084.md)

**Decision. Stop at development.** A travel measure separates all 10,272 distant-switch controls from clean sheets and from the particular parallel damage paired with them. It misses the planned comparison with 100-dot grown networks. The spectral candidate fails by much more. No registration, fresh growth, proof credit or change to the stage. Follow-up to [EXP-083](2027-01-01_exp083_technical.md). [Recovery figure](../../docs/notebook/108.html).

The review's connectivity statement refers to the 108 starts used for the growth comparison. In the separate unsigned EXP-074 control arm the cut disconnected 17 of 24 starts.

## What was compared

The [development plan](../../research/geometry/matched/DEVELOPMENT.md) at dfc7df3 preceded this comparison. The [additional checks](../../research/geometry/matched/STRESS.md) at 8caafa4 followed the first two size tables. These are familiar archives. No significance claim rests on them.

The [matches](../../research/geometry/matched/data/matches.csv) include all 72, 144, 96 and 132 primary matrices from EXP-073, 074, 075 and 079 respectively, plus the 96 paired end states of 075. The [cohorts](../../research/geometry/matched/data/cohorts.csv) separate fixed-time, closure-selected, unsigned and follow-up data. All 179 original closure flags agree with graph isomorphism, with no other matches. In 075, 36 of the 39 closed observations are still exact sheets at follow-up. Blank follow-up flags mean no separate label.

| Dots | A01 shapes | Two-colorable | Exact / primary | Fixed-time arm | Exact / starts | Unresolved distance ties in arm |
|---:|---:|---:|---:|---|---:|---:|
|64|33|17|121/208|073, 64|3/36|4|
|100|60|25|57/176|074, large short|0/36|4|
|144|129|65|1/60|073, 144|0/36|34|

Generate each admissible quotient using [A01](../../research/astra/A01/census.py), including the 100-dot census. Compare canonical graphs first, ignoring vertex names and signs. Otherwise minimize the sum of absolute differences of cumulative pair-distance counts divided by n(n−1), counting ordered distinct pairs. This is the one-dimensional Wasserstein distance for these integer histograms. Keep the lexical first minimum among two-colorable grids, every tie, the next strictly larger cost gap and the range of spectral errors. An exact identity overrides 18 primary distance ties. Among 265 open primaries, 73 have tied minima. Allowing all 222 shapes changes 138 primary choices, including 16, 18 and 32 of the 36 fixed-time starts in size order. The larger bank has no corresponding full switch experiment.

A match seldom reconstructs the parent. For one distant parity-preserving switch the nearest choice recovers 25/408, 39/600 and 55/1,560 parents. Even accepting all ties gives only 25, 40 and 305. See [recovery by group](../../research/geometry/matched/data/recovery.csv). Matching by distance absorbs part of the damage being measured. Open networks need not have had any flat parent.

## Measurements and controls

* **Spectral error** is the mean absolute log ratio of corresponding first eight positive combinatorial Laplacian eigenvalues to the matched reference, counting multiplicity. There is no unfolding or fit. The oracle column substitutes the true synthetic parent only where known. Comparing a grown graph with itself up to relabeling gives zero within rounding.
* **Travel saved** is the mean of 1 − d/d′ over distinct pairs. Here d′ is distance after deleting all links without a simple four-cycle in one simultaneous pass. A disconnected pair contributes one and is recorded separately. This score is reference-free. The reference selects the comparison bank. Zero means exactly that every edge survives, since an endpoint pair of a removed link must take a longer route. This says nothing about perfect local rings. In fact 139/265 open primaries also score zero. Among all 540 archived matrices, only 17 unsigned controls from 074 fragment.
* Each of 107 two-colorable grids gets 24 draws in each of eight groups. Exchange endpoints of one or two pairs of links, keeping all endpoints distinct, degrees fixed and the result simple and connected. Both distant links per exchange span more than three original steps, with parity either unrestricted or preserved. Compare to parallel exchanges across one or two squares giving lengths two or three respectively. Pair by parent, count and replicate. Randomness is independent between groups. These fixed counts are different densities across sizes.
* The three periodic degree-four diamond fixtures of the [plan](../../research/geometry/matched/DEVELOPMENT.md) have spectral errors 0.476, 0.585 and 0.630 and exceed every corresponding distant control on both primary scores. All 128, 200 and 288 links respectively disappear. Travel saved is one entirely from fragmentation. These fixtures distinguish the supplied cases only. The formal powers obtained by repeating one fixture have no population interpretation.

Both scores beat clean parents every time. For the parallel local comparison the worst group-average spectral win rates are 0.532, 0.760 and 0.711. At least one parent at each size has zero wins in a group. With actual synthetic parents the lowest average at each size exceeds 0.987 and the worst parent has at least 22/24. This gain does not carry over to open growth. All parallel single-switch local controls keep full square support. The [broader exploratory exchanges](../../research/geometry/matched/data/stress.csv) remove that advantage. Travel saved becomes positive in 2,302/2,568 length-two and 879/2,568 length-three cases. Distant exchanges still win 363/408, 570/600 and 1,541/1,560 comparisons with length two, and parity-preserving exchanges win 403/408, 597/600 and 1,550/1,560 with length three. One 64-dot parent gives just 13/24 against length two. For ordinary one-switch draws without a length condition, 366/408, 576/600 and 1,490/1,560 beat zero without a parity requirement, and 336, 545 and 1,454 with it. Positive travel alone cannot identify a shortcut.

## Planning power against actual growth

The proposed unit is an independent growth start paired with one fresh comparison drawn for its reference. The development estimate averages the 24 control comparisons per start and then the 36 starts. **864 comparisons are not 864 independent trials.** Several starts use the same bank. Each entry below is a strict win count out of 864, distant minus grown greater than 10⁻⁹. Columns give the number of switches. The last columns refer to the single parity-preserving switch.

| Dots | Score | Free 1 | Free 2 | Parity 1 | Parity 2 | Parity 1 rate | Projected power at 24 |
|---:|---|---:|---:|---:|---:|---:|---:|
|64|Spectral|223|283|237|266|0.274|<0.001|
|100|Spectral|61|74|60|75|0.069|<0.001|
|144|Spectral|0|0|0|0|0|0|
|64|Travel|843|864|830|862|0.961|0.99997|
|100|Travel|715|831|685|817|0.793|0.78525|
|144|Travel|756|857|722|849|0.836|0.91415|

Use the exact upper binomial tail under the null of at most half wins for iid pairs, treating ties as losses. Allocate 0.025 per score, requiring all gates for that score. The threshold is 18/24 with null probability 0.011328. Power reaches 80% at a win rate of 0.79687146, or at least 689/864 on this development grid. This is a marginal planning rule for each contrast. It cannot guarantee joint power. Even giving synthetic switches their true parent leaves all spectral growth rates below half. A reverse direction cannot be selected after seeing the results. Excluding the three exact 64-dot starts gives a travel rate of 0.957 for one parity switch. The larger primary arms were already all open.

At 100 dots the same travel contrast gives 684–685 wins over all possible tie choices. Even the best fails. At 144 dots, 34 starts share one eleven-way tie. Picking consistently gives 694–734 wins, all passing. Picking separately after seeing each result admits 681–747 wins, an adversarial envelope. No fixed ordering realizes the lower endpoint. See the [complete power table](../../research/geometry/matched/data/power.csv), [parent breakdown](../../research/geometry/matched/data/by_parent.csv) and [review](../negative_results/adversarial_review_exp084.md).

## What size would help?

The [uncertainty check](../../research/geometry/matched/data/uncertainty.csv) resamples starts and each bank with replacement, sharing each redrawn bank among all starts using it. In 5,000 draws the central 95% ranges of parity-one win rates are 0.904–1.000, 0.659–0.911 and 0.721–0.931. These are descriptive, conditional on the reference rule and observed shapes.

* **Pairs.** Searching 1 through 10,000 independent pairs per contrast, 23 first clears every marginal travel target at the estimated rates, 24 fails because the discrete threshold rises, and 25 onward passes in this search. At 36 pairs, one minus the sum of failure probabilities across the twelve growth comparisons is 0.921, or 0.843 using rowwise adverse rates. This lower bound does not require independence between contrasts. At the twelve individual bootstrap lower endpoints the same calculation first passes at 88, misses at 89 and stays above target from 90 through 10,000. At 100 pairs it gives 0.849. These substitutions are sensitivity checks, not simultaneous confidence bounds or a revised protocol. See [budgets](../../research/geometry/matched/data/budget.csv).
* **Vertices.** For these clean synthetic cases 64 already suffices. Against growth, 64 and 144 pass the nominal travel comparison while 100 fails. With different growth preparations and switch densities, no monotone size threshold is identified. There is no evidence that 256 would fix parent recovery. More starts cannot fix the spectral direction at the observed rates or distinguish two causes of lost square support.
* **Next design.** Use the same grown network before and after a randomized near or distant exchange. Match endpoint damage and square support, separate fragmentation, hold cooling and switch density comparable, and recompute power before collecting fresh histories. Such an intervention would measure sensitivity to damage. Inferring which links arose spontaneously requires a separate validation.

## Reproduction

Use the [analysis directory](../../research/geometry/matched) and repository environment with the source directory on the module path. Run [panel.py](../../research/geometry/matched/panel.py) in an empty scratch directory, then [power.py](../../research/geometry/matched/power.py) with that directory as argument, [stress.py](../../research/geometry/matched/stress.py) with argument `generate`, then with the directory, then [budget.py](../../research/geometry/matched/budget.py) with the directory. All writers require new files. Seeds are 840101, 840102 and 840103. The archived [data](../../research/geometry/matched/data) gzip the three control tables losslessly. The power, cohort, parent, recovery and uncertainty tables reproduced byte for byte from the archive.

The [independent verifier](../verification/check_084.py) shares the A01 generator and numbering. It uses sorted distance samples, VF2, singular values and explicit three-step bypasses. The full replay with `--all-controls` verified the 222 references, 540 matrices, three solids and all 20,544 primary controls (3,264, 4,800 and 12,480 by size). A subsequent extension checked the 10,272 stress moves and their travel measurements. The default checks every move and stress score but samples 856 primary control measurements. These checks replay the recorded exchanges without auditing their random selection. The [separate review](../negative_results/adversarial_review_exp084.md) checked comparisons and sign tails independently.
