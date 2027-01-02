# Project Emergence research roadmap

Can the same rule grow a space, move an object through it and let each change the other? **That joint test remains open.** We can grow small sheets and, under a different rule, send a walker across them. A second walker can read its trail after we remove the first.

2 January 2027 · Through [Notebook 107](docs/notebook/107.html) · [18 of 28 evidence checks](assets/progress.json) across seven stages. The score counts checks met under stated conditions. It gives no probability that a physical theory is true.

## What has held up

| Stage | Checks | Reviewed result | What still limits it |
| --- | --- | --- | --- |
| Metric | 3/4 | A [distance for fair bits](mathematics/proofs/symmetric_binary_correlation_metric_theorem.md) obeys the triangle inequality. A [longer memory correction](reports/negative_results/adversarial_review_session19.md) cut false alarms from 30/30 to 0/30 on one noise test. | Distinct bits can have zero distance. Slower signals still fool the estimator. |
| Space | 3/4 | [Holding one temperature](reports/negative_results/adversarial_review_exp075.md) closed 23 of 36 networks of 100 dots and 1 of 24 at 144. | The rule favors four links per dot and preserves connectivity. At this temperature flawed networks [outweigh perfect sheets](reports/negative_results/adversarial_review_session105.md) in equilibrium at 144 dots and above. |
| Locality | 3/4 | [Self-wiring scaled to 80 dots](reports/negative_results/adversarial_review_exp066c.md) (`50.1%` early links kept, `+0.436` distance match), and strictly local steady-temperature moves closed `4/8` (`48` dots) and `5/8` (`64` dots) exact flat sheets. | Closing a flat sheet under memoryless local healing erased both early links (`13.1%` at `64` dots) and original distances (`+0.015/+0.027`) on `16/16` runs. Simultaneous closure and retention remains open. |
| Time | 3/4 | [Exact reversal](reports/negative_results/adversarial_review_exp071.md) worked on 40 eligible graphs. The [paired error test](reports/negative_results/adversarial_review_exp071b.md) held on 39 of 40 selected draws. | The [mean](reports/daily/2027-01-01_exp071c_technical.md) and [spread](reports/daily/2027-01-01_exp071d_technical.md) tests leave the arrangement within each color unresolved. The graph stayed fixed. |
| Objects | 3/4 | A [pair of live dots](reports/negative_results/adversarial_review_exp076.md) moved straight for 200 ticks on all 39 closed sheets tested. | We chose the rule on a grid. Bent links often sent the pair back. Flatness is sufficient in these examples, with other routes possible. |
| Scale | 2/4 | [Order grew as on a sheet](reports/negative_results/adversarial_review_exp073.md) up to 144 dots. Shape changes [vibrations](reports/daily/2027-01-01_exp083_summary.md). The [matched travel test](reports/daily/2027-01-02_exp084_summary.md) missed its power target at 100 dots. | Compare near and distant damage on the same grown network at matched cooling and density. |
| Reality | 1/4 | [At equal weight](reports/negative_results/adversarial_review_exp062e.md) pairs stayed closer in 18/18 comparisons; [EXP-062f](reports/negative_results/adversarial_review_exp062f.md) separated averaging (binding, 17/18) from positive-curvature stiffness (suppressing 6/18 spontaneous connected $Q_4-e$ handles to 0/18, 18/18), and [Paper XV](mathematics/papers/paper_15_connected_q4_handle_and_crossed_stabilization.pdf) proved the connected-sector window in Lean 4. | [H104c failed](reports/negative_results/adversarial_review_exp062f.md) on 1/18 frozen flat-torus run; literal trips show incomplete equilibration in site-only runs (`14/18` zero trips) and `7/8` non-bipartite `N=48` runs. The [trail experiment](reports/negative_results/adversarial_review_exp078.md) shows one-way influence. |

## Next tests

These are proposals. The [working plan](NEXT_SESSION.md) gives the controls and power calculations to settle before registering a new run.

1. **Keep both walkers present.** [Notebook 100](docs/notebook/100.html) reports 49,102 turns at old links on crossing paths. Predict a change to the first walker caused by the second through links alone. Compare with the same memory stored in cells on a fixed grid. Check whether the network still supports a sheet.
2. **Predict which sheet forms first.** [Counting by symmetry](reports/negative_results/adversarial_review_exp077.md) missed the individual shapes. The [escape-rate forecast](reports/negative_results/adversarial_review_exp079.md) expected 24.50 twisted squares in 100 fresh closures at 64 dots and saw 49. Only 19 of 32 runs closed at 100 dots. Test whether a damaged network remembers its last shape, keeping first arrivals from hot starts separate from long-run occupation.
3. **Test scale without selecting the winners.** Choose the temperature by size. [Notebook 105](docs/notebook/105.html) puts the balance at 0.42 for 144 dots and 0.38 for 256. Measure every network at the same deadline, including failures to close. Compare growth of order and distance together against grids with matched defects. [Notebook 99's review](reports/negative_results/adversarial_review_session99.md) found that the surface reading added little to distance prediction once the bent links were counted.
4. **Separate mixing from the starting conditions.** [Notebook 98](docs/notebook/098.html) changed local directions. [The second test in notebook 102](docs/notebook/102.html#spread-test) found no clear departure in pooled variance. Test whether occupied ports at the same vertex cluster more often than under a shuffle.
5. **Close the gap in the cost of a single sign reversal.** The [general lower bound](reports/negative_results/adversarial_review_session90.md) is 72.5. The minimum peak is 2687/36 [with deletions alone in the core](reports/negative_results/adversarial_review_session94.md) and [with at most one new core link on side eight](reports/negative_results/adversarial_review_session96.md). Can two new links lower it?

## Where the original plan went

The [opening roadmap](https://github.com/sfrnw/project-emergence/blob/db141b7a144a281bcafbc1701730531258e6bdf6/ROADMAP.md) recorded intended work before its outcomes were known. Its sessions and checkboxes describe that plan. The [Notebook](docs/notebook/index.html) records the actual sequence.

| Original phase | Evidence now available |
| --- | --- |
| 1 · Information and geometry | EXP-001 and EXP-002 compared inferred distances and rewriting rules. [First review](reports/negative_results/adversarial_review_session1.md) · [Knowledge graph](knowledge/knowledge_graph.json) · [Public dashboard](docs/index.html) |
| 2 · Reversibility, observers and curvature | EXP-003 through EXP-005 ran. The [second review](reports/negative_results/adversarial_review_session2.md) separates observer accuracy from target difficulty and curvature from graph structure. |
| 3 · Scale, objects and locality | EXP-006 through EXP-008 led to [scaling controls](reports/negative_results/adversarial_review_session20.md), [collision tests](reports/negative_results/adversarial_review_session23.md) and [limits on persistent links](reports/negative_results/adversarial_review_session24.md). |
| 4 · Proofs and failure boundaries | [Lean statement index](mathematics/lean/README.md) · [Theorem map and prior work](mathematics/FOUNDATIONAL_THEOREMS_MAP.md) · [Open questions RQ01–RQ15](OPEN_QUESTIONS.md) |
