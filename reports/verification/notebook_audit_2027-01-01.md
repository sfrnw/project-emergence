# Notebook audit, 1 January 2027

## What was checked

The scope is entries 1 through 97 based on 322b55b and 98 through 101 from db141b7. Each row links to the corrected page. It records the numerical comparison or reconstruction, limits from the report or review and subsequent work, the visual evidence, and the reading change. For short references use the [reports](../README.md), [reviews](../negative_results/) and [experiment archives](../../results/). Counts describe the named cohorts only.

The checks include recomputing selected statistics from saved trials, comparing endpoints with the archived networks, and checking labels and denominators. They do not rerun every simulation or certify every frame. Readability is an editorial assessment. No reader study was performed. Chrome loaded all 101 pages at 390 and 1100 pixels, with no horizontal overflow in 202 checks across the two audit batches. Selected phone screenshots included 43, 53, 54, 83, 89 and 97. The dashboard motion checks also ran in Chrome.

Regression checks cover [1 to 24](../../tests/test_audit_early.py), [25 to 48](../../tests/test_audit_middle.py) with [recounts](audit_middle.py), [49 to 72](../../tests/test_audit_late.py), [73 to 97](../../tests/test_audit_73_97.py) and [the handoff through 101](../../tests/test_research_handoff.py).

## Public summaries

- [README](../../README.md) reports average link retention. The [reader guide](../../START_HERE.md) distinguishes average rewind from a guarantee. The two averages for final links are 56.8% at 48 dots and 52.8% at 64.
- [Research state](../../RESEARCH_STATE.md) clarifies the distance and wave studies and reconciles the Lean counts. The 63.8% at 480 includes both surface families.
- [Progress](../../assets/progress.json) and its rendered banner keep the 18 of 28 score. The audit awards no evidence checks. Counts on this branch refer to its snapshot. Later issues require a fresh build at integration.

## Entry checks

| No. | Source and numerical check | Scope and later corrections | Figure and caption | Clarity or fix |
| --- | --- | --- | --- | --- |
| [1](../../docs/notebook/001.html) | EXP-001 main_trials.csv, 30 starts per family. Recomputed seven ranking means from 0.388 to 0.842, all above shuffled controls. | Review 1 flags the changing graph. EXP-001b dynamic_rewiring_fixed_eval.csv gives 0.418 against final paths. | Seven bars match. The 0.780 bar uses time-averaged paths. | Distinguished paths from wires and added the final-map check. |
| [2](../../docs/notebook/002.html) | EXP-001b h008_geodesic_stitching.csv, ten runs each at 144 sites. Mean link counts were 1,658 vs 264 and 2,581.5 vs 143. | Review 2, H008 failed. Agreement can travel along indirect paths. | Recomputed 0.402 and 0.044 against 0.85. | Replaced the unsupported upper ratio of 28 with 6.3 times for grids and 18.1 for trees. |
| [3](../../docs/notebook/003.html) | Review 3, EXP-007 noise challenge. 188 of 266 long tracks were mobile by the test, or 70.7%. | One reviewer example with 25% occupancy. The noise frames were not replayed here. | Both counts and the seven-in-ten caption match the review. | Distinguishes the tracker's label from real motion. |
| [4](../../docs/notebook/004.html) | EXP-001d h015_remediated_stitching.csv, 15/20 perfect link sets at 256 points including 5/5 grids with 480 links. | Week 1 cross-model review §5, forced connectivity invented 35 links in 10/10 noise trials. See 13. | Marks show 5/5 within 15/20. | Added the forced connections and the cost of more updates. |
| [5](../../docs/notebook/005.html) | EXP-003b exp003b_trials.csv, 20 runs per rule. Zero exact rewind errors. One-bit damage averaged 26.514% and 6.416%. | Review 5 and week 1, sensitivity on a supplied grid only. | Bars round to 0%, 26.5% and 6.4%. | The flip comes before reversal, so the two tests are distinct. |
| [6](../../docs/notebook/006.html) | EXP-008e exp008e_trials.csv, counted 12/15 sparse passes. Review 6 reports 8/8 at 64 sites separately. | Larger check is review evidence. Entries 7–8 limit the claim about lasting connectivity. | Marks match both counts for the sparse test only. | Separated the follow-up from the primary 36-site runs. |
| [7](../../docs/notebook/007.html) | EXP-008f exp008f_trials.csv, 8-run mean 0.96875 at round 40. Week 1 replay table reports 0.239 at round 160. | Review 7's shorter replay used different runs. Week 1 counts 10.375 isolated complete groups of five, excluding overlapping groups. | Rounded 97% and 24% match the longer replay. | The breakup concerns links above the cutoff. The later value is review-only. |
| [8](../../docs/notebook/008.html) | EXP-008g exp008g_trials.csv, six 144-site baseline runs. Mean largest groups were 99.653% and 4.745%. | Review 8 confirms inactive triggers. Best learned rule at 64 sites gave 64.063% at the higher cutoff. | 99.7% and 4.7% use the same runs with different cutoffs. | Identifies the 144-site comparison as a separate check. |
| [9](../../docs/notebook/009.html) | EXP-008h trials.csv, round 120 baseline means of 3.84 and 44.831 neighbors. Largest groups covered 33.17% and 100%. | Review 9 and entry 10 find connected maps with a different limit on link count. | Bars match the 90% weight rule and ceiling of six. | Clarified that 44.83 is the observed neighbor count under the weight rule. |
| [10](../../docs/notebook/010.html) | EXP-008i snapshots.csv and decisions.csv, 36/36 late rewarded snapshots connected. Mean overlap 0.27027 at 100 sites. | Review 10, all 360 rewired comparisons connected. One small run exceeded a separate weight tolerance. | 27% uses links in both divided by links in either. Target 50%. | Stated the 90% weight target missed by all six large runs. |
| [11](../../docs/notebook/011.html) | EXP-007g assignments.csv, recoveries by intervention 16, 16, 16, 0, 0 of 16. | Review 11 counts one block impact up to rotations and time shifts. | Five sets of marks agree with 80 deterministic placements. | Separated a stationary remnant after deletion from an empty board after block impact. |
| [12](../../docs/notebook/012.html) | EXP-008j decisions.csv, six 100-site rewarded runs averaged 102.83 lasting links and 54.67% connected. | Review 12, strength and history are confounded. Five snapshots cannot establish uninterrupted survival. | Final weight on lasting links was 44.97% vs 90.98%, rounding to 45% vs 91%. | Specified round 120 as the weight measurement. |
| [13](../../docs/notebook/013.html) | EXP-001e trials.csv, each new method had 3/60 noise runs with false links and 20/20 correct disconnected partitions. | Review 13 reports 10/10 one-step errors in a separate hidden-state challenge. See 19. | Checked 3/60 against the file and 10/10 against the review. | Counts runs with at least one error. Correct groups can contain wrong links. |
| [14](../../docs/notebook/014.html) | EXP-010 review 14 reports 1/210 blind hits in 2,000 candidate triples, near the chance expectation of 1.008. | The score at known positions uses supplied indices. The blind count comes from the review. | Checked all four truth table rows. Equal independent inputs justify the coin-toss caption. | Explained why reusing pair information weakens the triangle comparison. |
| [15](../../docs/notebook/015.html) | EXP-008k decisions.csv, 18/18 strong runs connected on lasting links. The ricci verification replay gives 91.15% weight at 100 sites. | Reviews 15 and 17. Corrected full-network gain was 0.013549 bits, only 1/6 at or above 0.015. | 0.01355 mean and 0.015 per-run threshold match the corrected file. | Distinguished the full predictor from the lasting links. |
| [16](../../docs/notebook/016.html) | Corrected ricci EXP-008l decisions.csv, six runs per rule at 100 sites. Largest persistent groups averaged 1.833% and 14.5%. | Reviews 16–17. The original 2.17% and 19.83% were superseded for this comparison. Both tests still fail. | Bars use corrected 1.8% and 14.5%. | Explained curvature as crossing cost and both changes to the penalty. |
| [17](../../docs/notebook/017.html) | EXP-007h verification objects/corrected/phase2_confirmation.csv, 40 verified Critters tracks across 15/20 patches and 0/20 scattered runs. | Review 17 treats the repair as provisional. Repeated collision views needed grouping in 18–23. | Marks count starting patterns, caption counts tracks. | Added why the early collision count needed a fresh check. |
| [18](../../docs/notebook/018.html) | EXP-007i phase1_c4_comp_census.csv and phase2_unique_classes.csv, 6/128 reversible rules and 5/9 vs 0/6 pairs. | Review 18 identifies six separate cells in four impacts. EXP-007l confirms the pair counts with aligned windows. | Both sets of marks count distinct impacts. | Corrected the lead to attribute the bar breakup to the rule actually shown. |
| [19](../../docs/notebook/019.html) | EXP-001f trials.csv, 33, 3 and 4 false alarms per 120 null runs. The long-memory subset gave 30, 0 and 1 of 30. | Review 19 reports failure on slower signals and missed true links from matching shifts. | Marks use the 30-run subset only. | Separates invented links from missed real ones. |
| [20](../../docs/notebook/020.html) | EXP-006d chains.csv, refitted log mean full susceptibility against log width for four widths and eight chains per width. | Review 20, supplied grids and approximate majority tipping point. The all-linked comparison uses the square root of site count. | Fitted 1.754, 1.725, 1.789 and 1.020. Benchmark 1.75. | Added the finite range and estimated tipping point. |
| [21](../../docs/notebook/021.html) | EXP-007j phase2_assignments.csv, counted 8 and 6 disagreements. All fourteen were no-contact placements. | Review 21 gives 128/2 = 64 extra steps after steps 22 or 24. Larger boards remove this source of error. | Range endpoints 86 and 88 both precede 96. | Clarified the two possible times and distinguished a close pass from interaction. |
| [22](../../docs/notebook/022.html) | EXP-007k phase2_assignments.csv, one Life disagreement in 844 sweep rows plus 56 off-path controls. | Review 22 locates the glider at 58. Entry 23 changes the test. The original perfect-agreement requirement failed. | Window start 56 and arrival 58 match the review. | Made the difference between 844 and 900 explicit. |
| [23](../../docs/notebook/023.html) | EXP-007l phase2_assignments.csv, zero disagreements in 900 placements. Regrouped 286 contacts into 161 rule and symmetry classes. | Review 23, a separate three-step delay changes a Life result. Contact windows start 40 or 41 steps later, other windows at 56. | Unique-class counts 5/9, 0/71 and 0/71 match. | Corrected the implication that all 900 placements had contact. |
| [24](../../docs/notebook/024.html) | EXP-008m, read 18 selected arrays. All 90 snapshots connected. Five-way link intersections in L have 47, 41, 44, 45, 45 and 41 edges. | Review 24, six paired runs on supplied candidate graphs. Recomputed maximum persistent group of 14/64. | 41–47 vs 57 required for 58 sites. Best case lacks ten. | Distinguished the three-rule total from the six mutual-choice runs. |
| [25](../../docs/notebook/025.html) | [008n](../../results/EXP-008n/decisions.csv) · [Report](../daily/2026-12-24_session25_technical.md). Probe masks give 28.20–31.97% vs 2.10–4.69% disagreement. The mean gain is 4.3277 points. | [Review](../negative_results/adversarial_review_session25.md). All six gains miss 15 points. Strong links counted separately in 32. | Bars round the ranges correctly. | Specified the denominator as final links. |
| [26](../../docs/notebook/026.html) | [008o](../../results/EXP-008o/decisions.csv) · [Report](../daily/2026-12-24_session26_technical.md). All 18 masks stay fixed from steps 60 to 100. Final differences between refreshed and frozen arms span 12–16 links. Near-flat share peaks at 10.40%. | [Review](../negative_results/adversarial_review_session26.md). Frozen measurements only. Entry 27 adds a conditional proof. | Three groups of 6/6 agree. | Changed networks to runs. Six starts were reused. |
| [27](../../docs/notebook/027.html) | [008p](../../results/EXP-008p/perturbations.csv) · [Report](../daily/2026-12-24_session27_technical.md). Of 3,840 interventions, four changed mutual links, all on start 4. Minimum reported guard gap is 1.29109 × 10⁻⁷. | [Review](../negative_results/adversarial_review_session27.md). Exact arithmetic after saving the inputs. Entry 31 limits the effect to ranks. | One of six starts changed, as drawn. | Bounded the changes relative to saved values so readers cannot infer cumulative drift. |
| [28](../../docs/notebook/028.html) | [008q](../../results/EXP-008q/paths.json) · [Report](../daily/2026-12-24_session28_technical.md). All four active pulses have paths A–B–B–A with fixed curvature and A–B with refreshed curvature. | [Review](../negative_results/adversarial_review_session28.md). One selected starting state. The [later audit](weak_edge_audit.json) found tiny weights. | Diagram shows 47 with 14 or 41 at the certified end. | Added fixed measurements and a pointer to 31. |
| [29](../../docs/notebook/029.html) | [008r](../../results/EXP-008r/arm_001.json) · [Report](../daily/2026-12-24_session29_technical.md). Recounted all eight arm files. Four pulses return at tick 2 with the other 31 changes alone and tick 3 with none. | [Review](../negative_results/adversarial_review_session29.md). Either focal change suffices. The other changes were switched together. | Four selected arms match the diagram. | Clarified that two very weak links exchanged ranks. |
| [30](../../docs/notebook/030.html) | [008s](../../results/EXP-008s/decisions.csv) · [Report](../daily/2026-12-24_session30_technical.md). Paired success occurred only at index 5 for 350 samples and 14 for 3,500. | [Review](../negative_results/adversarial_review_session30.md). One update only. Entry 31 tests partial replacement. | Both 1/32 bars and long-window target 24/32 agree. | Specified sample size in lead. |
| [31](../../docs/notebook/031.html) | [008t](../../results/EXP-008t/decisions.csv) · [Report](../daily/2026-12-24_session31_technical.md). Recounted 26/32 long pairs with 1% renewal. The saved start in EXP-008p has weights 0.00019855 and 0.00019817. | [Review](../negative_results/adversarial_review_session31.md). The [weight check](weak_edge_audit.json) supports the ranking caveat in 27–30. | 1, 26 and predicted maximum 8 are distinct and accurate. | The cap comparison explains scale. |
| [32](../../docs/notebook/032.html) | [008u](../../results/EXP-008u/decisions.csv) · [Report](../daily/2026-12-24_session32_technical.md). Weight arrays give 52.50–73.68% vs 95–100% retention. All 19,203 long-window changes involve weights below 0.01. | [Review](../negative_results/adversarial_review_session32.md). Few strong links, so the ranking test was weak. Maximum island size 12 across arms. | Rounded ranges agree. | Specified five checkpoints, final-set denominator and 40 transitions. |
| [33](../../docs/notebook/033.html) | [008v](../../results/EXP-008v/decisions.csv) · [Report](../daily/2026-12-24_session33_technical.md). Twelve A runs give minimum component 62, retention 1 and mean path ratio 0.961. | [Review](../negative_results/adversarial_review_session33.md). Early random differences matter. The reviewer vetoed locality credit. The [later check](ablation_008v.json) used a function of pair weight. | 62/64 is a lower bound. | Replaced continuous stability with five checkpoints and quantified overlap at about 82%. |
| [34](../../docs/notebook/034.html) | [011](../../results/EXP-011/decisions.csv) · [Report](../daily/2026-12-24_session34_technical.md). At 60 points, 18/20 scored −6 and 15/20 connected runs scored −4. All 20 ladders per size were ordinary at 40 and twisted at 42. | [Review](../negative_results/adversarial_review_session34.md). The connected ring is still circular at large scales. Parity is sufficient to explain alternation. | The two success bars agree. | Kept connectivity explicit in the ladder comparison. |
| [35](../../docs/notebook/035.html) | [012](../../results/EXP-012/graphs.npz) · [Report](../daily/2026-12-24_session35_technical.md). Shortest paths from 1,176 starts give four-step mean 40.9966, range 19–67 and 54 exact matches at all four radii. | [Review](../negative_results/adversarial_review_session35.md). Narrow tubes can pass. Reviewer-only slower runs gave 40.1 then 35.3. | Bar values agree. The 35.3 bar belongs to a separate comparison. | Distinguished rounded agreement from exact equality and named the separate check. |
| [36](../../docs/notebook/036.html) | [013](../../results/EXP-013/decisions.csv) · [Report](../daily/2026-12-24_session36_technical.md). All eight 32-point runs in S0 have 48 squares and two pieces of 16. Eight of 12 finite-strength trials reached the cube. | [Review](../negative_results/adversarial_review_session36.md). The limit is conditional. The separate error gate also failed, 0.476 against 0.25. | 1 and 1.5 are whole-graph square counts per point. | Excluded extra wrapping squares, as required by the exception in 41. |
| [37](../../docs/notebook/037.html) | [014](../../results/EXP-014/decisions.csv) · [Report](../daily/2026-12-24_session37_technical.md). Six-run medians are 209.78, 149.0925, 99.8825. Two-square shares rise from 68% to 77.44%. Final median distance 13.16. | [Review](../negative_results/adversarial_review_session37.md). No conclusion on equilibrium, dimensionality or a single tube. | The three rounded counts and grid value 145 agree. | Specified medians of averages. |
| [38](../../docs/notebook/038.html) | [015](../../results/EXP-015/exact.csv) · [Report](../daily/2026-12-24_session38_technical.md). [Large-size table](zero_action_large_sizes.json) reports means 44.61% chains and 15.17% wide surfaces. Used the saved means, no new enumeration. | [Review](../negative_results/adversarial_review_session38.md). Classification needs more than 24 points. Some small samplers mixed poorly. | 45% and 15% describe labeled counting. | Added the size assumption, averaging range and width cutoff. |
| [39](../../docs/notebook/039.html) | [016](../../results/EXP-016/summary.json) · [Report](../daily/2026-12-24_session39_technical.md). The formula gives 84.8018%. Archived count mean 85.0276%. All 18 recorded final energies are positive. | [Review](../negative_results/adversarial_review_session39.md). Half the width of the square torus differs from half the greatest possible width. The latter gives 69.6%. | Both percentages round correctly. | Specified the alternating two-color class. |
| [40](../../docs/notebook/040.html) | [017](../../results/EXP-017/decisions.csv) · [Report](../daily/2026-12-24_session40_technical.md). Two-square successes are 24/24, 23/24, 9/24 and 3/12. The 64-point gate required ten. | [Review](../negative_results/adversarial_review_session40.md). Local constraints favor sheets. The first-hit bias at 36 and 48 anticipates entry 97. | 26 frames match the saved torus film, one successful case. | Added the first-hit caveat. |
| [41](../../docs/notebook/041.html) | [018](../../results/EXP-018/weights.csv) · [Report](../daily/2026-12-24_session41_technical.md). Two of 24 comparisons above a quarter lose, both at ratio 0.3. The review found six more. | [Review](../negative_results/adversarial_review_session41.md). The [corrected theorem](../../mathematics/proofs/bits_make_closed_surfaces.md) requires no winding loop shorter than six. | 2/24 is explicitly the original search. | Added the small wrapped grid counterexample and network assumptions. |
| [42](../../docs/notebook/042.html) | [020c](../../results/EXP-020c/disk_echo_trials.csv) · [Report](../daily/2026-12-27_exp020c_technical.md). 320 echo and 160 thermal runs have zero reversal errors. The 12 ratios of mean disorder increases span 12.173–21.112. | [Review](../negative_results/adversarial_review_exp020c.md). The later window was fixed following failures in [020](../negative_results/adversarial_review_exp020.md) and [020b](../negative_results/adversarial_review_exp020b.md). | Both earlier films match four rules × 61 frames each. The final test used five rules. | The original failures and supplied grid are clear. |
| [43](../../docs/notebook/043.html) | [022b](../../results/EXP-022b/part_b_criticality.csv) · [Report](../daily/2026-12-27_exp022b_technical.md). 59 surfaces and 59 controls. Three of each at 80 give 2.003731/0.635146 = 3.154756. [Wave trials](../../results/EXP-022b/part_c_causal_ca.csv) include 15 more chains. | [Review](../negative_results/adversarial_review_exp022b.md). 133 × 16 starts, zero reversal or speed errors. Distance rank correlation at 48 is 0.95914 against 0.960. | Two 15-frame panels from EXP-022 show a wave only. | Separated the samples and tests, corrected rounding to 3.15 and specified unperturbed rewinds. |
| [44](../../docs/notebook/044.html) | [024](../../results/EXP-024/final_graphs.npz) · [Report](../daily/2026-12-27_exp024_technical.md). All 48 opposite-sign runs are connected and two-colorable. The review gives ratios 0.989 and 0.994 against matched two-color rewires. | [Review](../negative_results/adversarial_review_exp024.md). Those ratios cover the 24 runs penalizing excess shared neighbors only. All three predictions failed. | Three nine-frame panels at 40 points. The extra cost is a soft penalty. | Specified the 24-run subset. |
| [45](../../docs/notebook/045.html) | [026](../../results/EXP-026/final_graphs.npz) · [Report](../daily/2026-12-27_exp026_technical.md). Recounted 32/32 and 41/46 complete four-by-four islands. With extra costs, 0/8 connected at 32 and 8/8 at 48. | [Review](../negative_results/adversarial_review_exp026.md). Every penalized 48-point graph has an odd loop. No size law. | Three panels of nine frames at 32. The six-piece panel reuses four colors. | Explained repeated colors in the caption. |
| [46](../../docs/notebook/046.html) | [028](../../results/EXP-028/final_graphs.npz) · [Report](../daily/2026-12-27_exp028_technical.md). At 48 points the two mean degrees are 4.74479 and 25.55729. A lazy walk on the complete 32-point graph gives 1.944988. | [Review](../negative_results/adversarial_review_exp028.md). All four gates failed. The [later review](../negative_results/adversarial_review_exp030.md) accepted the revised proof. | Nine snapshots per panel show 32 points, starting with 31 links. | Used 1.945 and stated the measurement window. |
| [47](../../docs/notebook/047.html) | [030](../../results/EXP-030/final_graphs.npz) · [Report](../daily/2026-12-27_exp030_technical.md). Minimum vertex connectivity is 3 across 32 runs. The 16 with signs give mean ratios 1.12478 and 1.20455, none two-colorable. | [Review](../negative_results/adversarial_review_exp030.md). Neither prediction passed. The removal test alone cannot establish geometry. | Three nine-frame panels at 48 display link flatness and signs. No marked paths. | Specified the group of 32 and corrected the caption. |
| [48](../../docs/notebook/048.html) | [032](../../results/EXP-032/runs.csv) · [Report](../daily/2026-12-27_exp032_technical.md). Flat shares average 63.461% and 53.269%. Saved graphs give one two-color success in 16. Root mean squared errors with signs are 0.110 and 0.126. | [Review](../negative_results/adversarial_review_exp032.md). Both gates failed. Quarter-step curvature requires degree four and no triangle or five-cycle on that link. | Three nine-frame panels at 48. The film’s 56% endpoint is one run. | Kept the aggregate separate and named both failures. |
| [49](../../docs/notebook/049.html) | [EXP-034](../../results/EXP-034/runs.csv) Stronger signs yielded two-colorable graphs in 6/6 and 5/6 runs at 36 and 48 dots. | [Review](../negative_results/adversarial_review_exp034.md) Review found zero temperature round trips. Curvature and distance missed their targets. | [Figure](../../docs/notebook/049.html) Three 48-dot films end at 66%, 51% and 76% flat links. Final links match seed 0. | Named both sizes and distinguished two-coloring from flatness. |
| [50](../../docs/notebook/050.html) | [EXP-036](../../results/EXP-036/runs.csv) Without the penalty, 2/8 at 36 dots closed, one torus and one Klein bottle. With it, 0/16 cooling runs closed. | [Review](../negative_results/adversarial_review_exp036.md) The penalty removed excess common neighbors in all 16. The reviewed shapes use 72 links and 36 squares. | [Figure](../../docs/notebook/050.html) All three seed-0 examples have 48 dots and defects. Last frames match the archive. | Clarified that the successful sheets came from a different size. |
| [51](../../docs/notebook/051.html) | [EXP-038](../../results/EXP-038/runs.csv) All 16 gentle runs admit balanced coloring, yet 0/16 closed. Without the penalty 2/8 smaller ones closed. | [Review](../negative_results/adversarial_review_exp038.md) The review reports 110,000 frozen steps and 3/8 closures after exploratory reheating. No independent rerun of reheating here. | [Figure](../../docs/notebook/051.html) The three 48-dot final networks match seed 0. The gentle example ends with 84% flat links. | Identified the reheated group and the retrospective choice. |
| [52](../../docs/notebook/052.html) | [EXP-040](../../results/EXP-040/runs.csv) Each cycling schedule gave 5/8 sheets at 36 dots and 0/8 at 48. Seven larger results have 97 links. | [Review](../negative_results/adversarial_review_exp040.md) The review found no single downhill two-link switch for the nine regular misses. All three combined predictions failed. | [Figure](../../docs/notebook/052.html) The three seed-0 examples at 48 dots end at 61%, 90% and 91% flat links. | Specified that the excess-link count concerns the 48-dot runs. |
| [53](../../docs/notebook/053.html) | [EXP-042](../../results/EXP-042/runs.csv) Five of twelve 36-dot runs closed, zero at 48. Ten of twelve larger runs had over two shared neighbors. | [Review](../negative_results/adversarial_review_exp042.md) Review identifies a 6 × 6 torus at 36 dots, seed 0. The 92/96 near miss used 48 dots, seed 2. | [Figure](../../docs/notebook/053.html) Both final 48-dot graphs match seed 0, with 62% and 93% flat links. Neither is the grid or the 92/96 example. | Lead now separates the 36-dot success from both pictured failures. |
| [54](../../docs/notebook/054.html) | [EXP-044](../../results/EXP-044/runs.csv) Seven of twelve at 36 dots and two of twelve at 48 closed. The latter were a torus and a Klein bottle. Controls scored 0/24. | [Review](../negative_results/adversarial_review_exp044.md) The larger count missed the required three. The reviewed paired comparison there gives p = 0.25. | [Figure](../../docs/notebook/054.html) Neither seed-0 example is a success. The two 48-dot panels finish at 55% and 92% flat links. | Distinguished the two pictured failures and explained the local exchange. |
| [55](../../docs/notebook/055.html) | [EXP-046](../../results/EXP-046/runs.csv) The sign-blind counts were 8/12 and 7/12 against 0/24 controls. Minimum recorded main-group bisection was 12 links. | [Review](../negative_results/adversarial_review_exp046.md) Two sizes met the targets. The later 64-dot yield in EXP-048 was 3/12 under its own schedule. | [Figure](../../docs/notebook/055.html) The two 48-dot seed-0 networks end at 44% and 90% flat links. Both match their saved graphs. | Separated success counts from the two examples in the lead. |
| [56](../../docs/notebook/056.html) | [EXP-019](../../results/EXP-019/exact.csv) The exact table gives 5/136 total flat weight at 34 dots. The review reports zero visits to a 40% torus in two replays. | [Review](../negative_results/adversarial_review_exp019.md) The cube counting argument uses multiples of eight and fixed positive temperature. The stronger weighted-share assumption remained conditional. | [Figure](../../docs/notebook/056.html) Two saved 36-dot examples accompany shares for whole classes. The last row has 320,818 flat and 171 spherical visits out of 323,999. | Distinguished the 36-dot pictures from the 34-dot replay evidence. |
| [57](../../docs/notebook/057.html) | [EXP-047](../../results/EXP-047/part_a_metric.csv) Summing 15 recovered sheets gives 1,248 true links, 3 extras and 0 missed. The 48 wave rows record zero reversal or range errors. | [Review](../negative_results/adversarial_review_exp047.md) The review counts 768 trials. Five of twelve larger sign-free comparisons have narrow joins that can stretch distance. | [Figure](../../docs/notebook/057.html) The archived step-16 traces show 25 and 28 of 48 dots changed. The film concerns propagation, separate from reconstruction. | Identified which comparison produced the narrow joins. |
| [58](../../docs/notebook/058.html) | [EXP-048](../../results/EXP-048/runs.csv) Main sheets number 11/12 and 3/12. All 24 recorded main widths equal 1. | [Review](../negative_results/adversarial_review_exp048.md) The review recalculated widths with two-step connections, averaging 5.83 and 6.50. The failed original test stands. | [Figure](../../docs/notebook/058.html) The sign-favored 64-dot seed-0 example ends at 92% flat links. Its graph matches the archive. | Mapped each corrected width to its size. |
| [59](../../docs/notebook/059.html) | [EXP-050](../../results/EXP-050/runs.csv) All 24 main runs ended connected. Nine and two sheets formed. Seed 6 at 64 has a certified equal split of 6. | [Review](../negative_results/adversarial_review_exp050.md) Review distinguishes the 30 + 34 division with four joining links from the equal split. Eleven curved links were near the join. | [Figure](../../docs/notebook/059.html) The films show 64-dot seed 0. The illustrated sign-favored network has 89% flat links. The four-link join belongs to seed 6. | Clarified that the detailed example differs from the film. |
| [60](../../docs/notebook/060.html) | [EXP-052](../../results/EXP-052/runs.csv) All twelve random-group starts ended connected. Nine began in two components, one in three and two in four. All twelve torus starts ended disconnected. | [Review](../negative_results/adversarial_review_exp052.md) The counting table gives connected shares 0.8534, 0.6214 and 0.3608 at 48, 64 and 96 for minimum energy only. | [Figure](../../docs/notebook/060.html) The 48-dot seed-0 films both start with two pieces and end with one and two respectively. Both end with 100% flat links. | Separated initial groups from connected components and specified cold outcomes. |
| [61](../../docs/notebook/061.html) | [EXP-054](../../results/EXP-054/runs.csv) Loop outcomes were 8/8. At reward ratio 7 the sheets numbered 5/8 and 2/8. Mean six-neighbor share in four runs was 70.39%. | [Review](../negative_results/adversarial_review_exp054.md) Six neighbors cannot establish a three-dimensional structure. Each sheet count missed by one. | [Figure](../../docs/notebook/061.html) Four last frames match seed 0. Ratio 3 ends in three loops. Ratio 7 finishes with 51% flat links. | Specified 36 dots for loops and 38 for the high-reward trials. |
| [62](../../docs/notebook/062.html) | [EXP-056](../../results/EXP-056/runs.csv) All 50 rows end connected. Single-sign updates yielded 6/10 and 2/6 sheets. The review compares 5/8 with 7/8 on matched starts. | [Review](../negative_results/adversarial_review_exp056.md) The review flags a brittle time-limited bound comparison and checks the six larger cuts separately. Local moves preserve components. | [Figure](../../docs/notebook/062.html) The four 36-dot seed-0 final graphs match. Both update variants pictured end with all links flat. | Replaced a general advantage claim with the observed matched counts. |
| [63](../../docs/notebook/063.html) | [EXP-058](../../results/EXP-058/runs.csv) All 47 grown sheets have pair spacing success 1.0 at step 12 and square-pattern return 1.0. The original shuffled control averaged 0.805 for spacing. | [Review](../negative_results/adversarial_review_exp058.md) The review corrects the period to six half steps. The random-direction control averaged 0.170 and changes the update rule. | [Figure](../../docs/notebook/063.html) The four archived step-12 distances are 1, 1, 1 and 3. The last panel uses random directions. | Flagged the changed rule, reflection and the 36.3% activity miss against 35%. |
| [64](../../docs/notebook/064.html) | [EXP-060](../../results/EXP-060/runs.csv) Six of eight smaller and two of eight larger runs closed. First and final adjacency intersections divided by final edges averaged 19.62% and 14.19%. | [Review](../negative_results/adversarial_review_exp060.md) The independent review corrected time-limited split comparisons to 11 wins in 16, short of the statistical criterion. | [Figure](../../docs/notebook/064.html) All 48-dot seed-0 last frames match. The main example ends at 96% flat links. Dense pictures sample links. | Corrected the denominator and assigned the means to their sizes. |
| [65](../../docs/notebook/065.html) | [EXP-062](../../results/EXP-062/runs.csv) At 48 dots mean contact was 80.6% and distance 1.45 versus 3.32. At 36, four runs averaged at least 3.3 links apart, three ended at four. | [Review](../negative_results/adversarial_review_exp062.md) The review discusses four trapped runs, but seed 8 ended adjacent after averaging 3.3. All 16 paired occupied-site curvature differences were positive. | [Figure](../../docs/notebook/065.html) The four films end at the archived 36-dot seed-0 graphs. The coupled pair finishes adjacent. | Separated mean distances from final distances. |
| [66](../../docs/notebook/066.html) | [EXP-064](../../results/EXP-064/runs.csv) Seven runs with imbalance 2 have total degree deviation 8. One with imbalance 4 has deviation 16. Three of ten smaller networks closed. | [Review](../negative_results/adversarial_review_exp064.md) The count assumes every link joins opposite signs. The review limits a separate loop claim at the smallest size. | [Figure](../../docs/notebook/066.html) All three final 36-dot networks match seed 0. The wedge example has 86% flat links. | Specified the smaller size and explained what imbalance forces. |
| [67](../../docs/notebook/067.html) | [EXP-062b](../../results/EXP-062b/runs.csv) Ten fixed-network probes recorded zero distance from a peak. Two-particle contacts averaged 34.3% and 75.0%. Eleven of eighteen paired means fell. | [Review](../negative_results/adversarial_review_exp062b.md) Five smaller runs averaged at least three links apart. Fixed-network capture cannot demonstrate binding with mobile links. | [Figure](../../docs/notebook/067.html) The four saved final graphs match 36-dot seed 0. The illustrated coupled pair ends adjacent. | Reported the five-run average-distance criterion and named the comparator. |
| [68](../../docs/notebook/068.html) | [EXP-068](../../results/EXP-068/runs.csv) Balance counts were 10/16 and 8/16. At 36 dots sheet counts were 3/10 and 5/10. The exchange arm produced one 48-dot diagonal Klein bottle. | [Review](../negative_results/adversarial_review_exp068.md) Identical zero penalties for like-sign links give no preference between such configurations. Balance alone cannot predict sheet formation. | [Figure](../../docs/notebook/068.html) The three films show 36-dot seed 0. Only single-copy cooling shows 100% flat links. The larger Klein bottle is separate. | Added the smaller-size sheet comparison alongside the balance results. |
| [69](../../docs/notebook/069.html) | [EXP-066](../../results/EXP-066/runs.csv) Recounted overlap divided by final links. Means are 55.25% and 47.20%. The 64-dot seed 4 intersection has 43 links, with 135 early and 127 final. | [Review](../negative_results/adversarial_review_exp066.md) The review resolved timeouts separately. The observed 43/127 = 33.86% still misses 35%. | [Figure](../../docs/notebook/069.html) The 48-dot seed-0 film samples 300 of 1,128 initial links. Its last main frame matches the 95-link graph. | Corrected the denominator and stated both set sizes. |
| [70](../../docs/notebook/070.html) | [EXP-066b](../../results/EXP-066b/runs.csv) First-stage overlap divided by final links averaged 56.76% and 52.83%. Minimum shares were 42.71% and 43.85%. | [Review](../negative_results/adversarial_review_exp066b.md) All 16 main runs favor initially stronger pairs on average. No perfect main sheets formed. | [Figure](../../docs/notebook/070.html) The chart rounds both means and minima to one decimal across eight runs per size. | Title and body now describe the share of final links. |
| [71](../../docs/notebook/071.html) | [EXP-070](../../results/EXP-070/runs.csv) Matched by size and seed. Balance improved six times, worsened once and tied nine times. Both methods gave 3/16 sheets. | [Review](../negative_results/adversarial_review_exp070.md) The review gives one-sided p = 1/16 and notes unequal sign-update budgets. Four additional 64-dot exchange trials had no match. | [Figure](../../docs/notebook/071.html) The sixteen-run chart shows 12 versus 7 balanced and 3 versus 3 sheets. | Made the matched subset explicit and retained the budget caveat. |
| [72](../../docs/notebook/072.html) | [EXP-062c](../../results/EXP-062c/runs.csv) Contacts averaged 68.3% versus 13.3% and 65.4% versus 11.2%. Mean distance fell on 13/18 paired seeds. | [Review](../negative_results/adversarial_review_exp062c.md) The review records a failed distance criterion. The later [placement screen](062d_screen/README.md) reuses saved states and adds no independent samples. | [Figure](../../docs/notebook/072.html) The four final 36-dot graphs match seed 0. The coupled pair ends adjacent. One example cannot establish attraction. | Made the paired trial the unit of comparison despite 30 snapshots per trial. |
| [73](../../docs/notebook/073.html) | EXP-062d, 48-dot contacts 95.42% versus 91.25%. Eight of 18 wins over half weight. | Flat check also failed. No credit. | Signed bars use half weight, not the next comparison. | Explains why high contact is insufficient. |
| [74](../../docs/notebook/074.html) | EXP-062e, 18/18 wins at equal weight. Contact 95.33/54.00% and 97.08/40.83%. | Finite model only. Half weight is secondary. | Compared pairs by size and start, as in the bars. | Total weight 16 and the comparison unit are clear. |
| [75](../../docs/notebook/075.html) | EXP-070b, final sign sums give 7/16 in each arm, 3 wins and 3 losses. | No full trip. Balance and flatness differ. | Marks count target outcomes, not deliveries. | Defines the strongest slot. |
| [76](../../docs/notebook/076.html) | EXP-070c, both sign checks passed 11/16 versus 2/16. | Only round 75 passed the registered contrast. All 11 retained degree errors. | Two-check comparison matches end records. | Order change is explained with neighboring slots. |
| [77](../../docs/notebook/077.html) | EXP-070d, post-exchange sums 123 and 35. Paired outcomes 12/1/11. | Review found a 10/3 imbalance before the window. | Read each ten-cell row as repeated checks. | Now points to the copied-start test in 78. |
| [78](../../docs/notebook/078.html) | EXP-070e, late gains 2 and 79, combined 14/3/7. | Earlier exchange contrast failed its own test. Interaction untested. | Signed bars separate the two histories from their total. | Added the failed early contrast. |
| [79](../../docs/notebook/079.html) | EXP-070f, eligible counts 103 and 5. Marked identities supplied 99 of 103. | 15 of 32 selected. Six exact deliveries all in the first round. | Yellow exceptions distinct from marked passes. | Restricted the first-success statement to exchange on. |
| [80](../../docs/notebook/080.html) | EXP-070g, exact fractions for seven slots, start 5 at 4/5 give 71.21% versus 1.98%. | Independent offers only. Review confirms 1,2,3,2,1 cycle across half sweeps. | Curves show cumulative visits by round. | The deterministic example explains the trap. |
| [81](../../docs/notebook/081.html) | EXP-070h, 4/32 per arm and 30 paired ties. | Low power leaves equality open. | Traces follow label 5, bold means visited. | The one-point gap is an estimate. |
| [82](../../docs/notebook/082.html) | EXP-070i, [link records](070h_links/summary.json) give 56 and 75 at 36, 20 at 48 on link 6–7. | Selected on four starts. No causal bottleneck claim. | Bars count the next 240 offers per link only. | Names the off-route link. |
| [83](../../docs/notebook/083.html) | EXP-071, 40 surfaces × 64 starts. Mean 51.539%. [Integer replay](parity_071.py) gives 351+443+183 below half and minimum 19/62. | Individual bound vetoed. Fixed links and selected surfaces. | Six curves are forward evolution only. Changed heading accordingly. | New question title and explicit 977/2,560 exceptions. |
| [84](../../docs/notebook/084.html) | EXP-072, grown crossings 1.028/1.014/1.003, shuffled .850/.789/.868. | Finite crossings on 84 graphs, no universality inference. | Curves use 36 and 64 dots. The film is illustrative. | Clarified that order scores are averaged by size. |
| [85](../../docs/notebook/085.html) | EXP-073, recomputed slope .361176 from 72 distances. Order exponents .857/.844/.837. | Review rival .366 with four swaps per 64 dots. Short cooling confounds 256. | The final bars show distance growth, not shortcut counts. | Corrected the density and explained both readings. |
| [86](../../docs/notebook/086.html) | EXP-070j, OLD/NEW visits 5/17 and 15/16, totals 20/33. | Only one additional arrival at 48. No equilibration inference. | Solid and dashed cumulative paths use a common budget. | Separates trade counts and first visits. |
| [87](../../docs/notebook/087.html) | Session 87, [costs](../../research/astra/valence/curvature/checked.json) show 19 curved links and zero on both incident links. | Bound 72.025. Witness illustrates failure of the local test. | Grid layout marks which links cost energy. | Explains why counting must extend beyond the changing dot. |
| [88](../../docs/notebook/088.html) | Session 88, [histograms](../../research/astra/valence/shell/bounds.json) contain 140,485 cases. Minimum 486/1440 extra gives 72.3375. | Independent minima may be incompatible. Entry 90 strengthens this. | Four bars and separate touching case. | Labels P and Q introduced before use. |
| [89](../../docs/notebook/089.html) | EXP-074, final counts 1/24, 17/24, 0/36. [Replay](equal_steps_075.json) first hit 14,228,000. | Endpoints stand. The next wave undid a temporary closure. | Paired film labelled selected. Caption now says no open edge. | Distinguished finishing closed from ever closing. |
| [90](../../docs/notebook/090.html) | Session 90, [filter](../../research/astra/valence/squares/checked.json) gives 816 then 6+144+18 survivors. | Bound 72.5, no unrestricted minimum. | Five labels sum to an impossible odd total. | Double counting explained directly. |
| [91](../../docs/notebook/091.html) | Session 91, [route](../../research/astra/valence/paired/route.json) peaks at 107480/1440. | Only site 0 flips. Later extensions now signposted. | Eleven states, yellow link missing at steps 2–6. | Distinguishes route cost and waiting time. |
| [92](../../docs/notebook/092.html) | Session 92, [routes](../../research/astra/valence/lift/side8.json) cover 56 starts and at most eight approach moves. | One fixed cut, even sides from six. Full prefix connectivity not claimed. | Longest example then ten shared moves. | Defines the eight choices and triple count. |
| [93](../../docs/notebook/093.html) | EXP-075, 23/36, 15/36 and 1/24. Moving times 15.35–98.40 million. | Stability 38/39 uses average bent share at most 2%. One shape changed. | Curves show cumulative first closures, film shows the single large success. | Replaced vague stability and timing claims with the actual measurements. |
| [94](../../docs/notebook/094.html) | Session 94, [single-cut records](../../research/astra/valence/anycut/side14.json) expanded to 388 locations, eight best. | Any deletions, no insertions at the flip. See 96. | Seven-row crop distinguishes omitted distant cuts. | Any number applies to openings only. |
| [95](../../docs/notebook/095.html) | EXP-076, 15,776 placements reach tick 200. [Follow-up](lost_076.json) gives 12,776 returns among 24,870 departures. | Nine of 21 interactions on the grid, finite sheets need room. | Two recorded trajectories illustrate selected outcomes. | Named the two-tick memory and specified the reversal window. |
| [96](../../docs/notebook/096.html) | Session 96, 37,007 saved representatives. Lowest two-cut insertion 108930/1440. Review checks 293,864 labeled states. | Side eight and only site 0 flipping. | All five bars relative to 107480/1440. | One extra link is optional. |
| [97](../../docs/notebook/097.html) | EXP-077, 240+193 closures. At 100 dots 102 against 105.657 with loop 10. | Exact shape test rejected counting. [EXP-079](../negative_results/adversarial_review_exp079.md) rejected its replacement at 64. | Films show three examples. Four pairs of bars selected after the result. | Removed the unqualified passage claim and added the later test. |
| [98](../../docs/notebook/098.html) | [EXP-071b](../../results/EXP-071b/summary.json), recomputed gaps 48.651 and 48.570 points over 40 batches. Paired returns 2.7% and 51.3%. | One map per draw. Moving the error changes both color and distance. | The only miss, A_36_2, shifts by +6.67 points. | Say almost full for the 95% starting side. |
| [99](../../docs/notebook/099.html) | [Measurements](../../research/astra/valence/handles/measured.json) 140/171 eligible, all readable. [61 exploratory pairs](../../research/astra/valence/handles/swapped.json) give 2.2 vs 5.4 large faces. | The reading need not minimize the count. Three networks violate the shared-neighbor condition. | Selected run and post-review averages, 25.8 vs 38.5 bent links. | Scope the sample and present the rim cost as a possible explanation. |
| [100](../../docs/notebook/100.html) | [EXP-078](../../results/EXP-078/summary.json), all 49,102 crossing readers turned. Among 71,781 clear readers 5,125 turned later. | Twelve writers per sheet were removed. Readers began away from the marks. No mutual interaction established. | Two panels of 25 frames through tick 48. Zero departures applies only within the tested stretch. | Explain the two-tick rule, eligible starts and two allowed turn times. |
| [101](../../docs/notebook/101.html) | [EXP-079](shape_table_079.md), 49 vs 24.502 expected, 0 vs 7.850 for the long band. Recounted 19/32 at 100 dots. | [Review](../negative_results/adversarial_review_exp079.md) rejects the 64-dot forecast. Stationary passages are a separate claim. | Fastest closure at 558,250 steps. Three largest absolute misses and second most common shape verified. | Specify the escape condition and distinguish entries from disorder from all visits. |

## Text changes

This register compares the editable journal sources with db141b7. Each change includes the original and revised sentences in reading order. An empty side denotes an insertion or deletion. The reason is tied to the numerical and visual checks in the row above. Page furniture and repeated renderings of the same words are omitted.

### Entry 1

Distinguished paths from wires and added the final-map check.

**Lead**

- Before · Watching which bits changed together gave clues to the links in a hidden network.
- After · Switches that tended to agree gave clues to how far apart they were in a hidden network.

**Body 1**

- Before · We knew the wiring in advance, so we could compare the inferred distances with actual paths. The histories beat shuffled controls overall. On trees, though, the agreement between the two rankings of distances was only 0.388 on a scale where perfect agreement scores one.
- After · For each pair we compared two rankings of distance. One used how much the switches told us about each other. The other counted steps along the shortest path. All seven averages beat shuffled histories, but trees scored just 0.388 on a scale where 1 means perfect agreement.

**Limit**

- Before · The experiment measured how well a known network could be recovered. The origin of the wiring remains an open question.
- After · We supplied the wiring. Where links changed over time, the 0.780 score compares histories with paths averaged over time. In a follow-up, the score against the final map alone was only 0.418.

### Entry 2

Replaced the unsupported upper ratio of 28 with 6.3 times for grids and 18.1 for trees.

**Body 1**

- Before · The test admitted between six and 28 times as many links as it should have. Those shortcuts made many distant points look close. At 144 vertices, the distance rankings scored just 0.402 on a grid and 0.044 on a tree, below the target of 0.85.
- After · At 144 points, the test drew about 6.3 times as many links as the grid had and 18.1 times as many as the tree had, averaged over ten runs each. Those shortcuts made distant points look close. The distance rankings scored just 0.402 on the grid and 0.044 on the tree, below the target of 0.85.

### Entry 4

Added the forced connections and the cost of more updates.

**Limit**

- Before · All the test networks were connected, and the observation budget grew with size. Performance with a fixed budget was still unknown.
- After · We gave larger networks more updates between snapshots. We also forced the map to be connected. In a later check on 36 unrelated switches, the method invented 35 links in every one of ten trials.

### Entry 6

Separated the follow-up from the primary 36-site runs.

**Body 1**

- Before · The rule passed the combined checks for a sparse, well connected network in 12 of 15 runs with 36 sites and all eight runs with 64. Yet small groups were tightly linked inside, and paths between distant sites remained surprisingly short.
- After · At 36 sites, 12 of 15 runs passed the test for a sparse, well connected network. In a separate check at 64 sites, all eight runs passed. Even so, sites clustered in tight groups and paths between distant sites remained surprisingly short.

### Entry 9

Clarified that 44.83 is the observed neighbor count under the weight rule.

**Body 1**

- Before · In the baseline with 100 sites, the retained links gave each site an average of 3.84 neighbors.
- After · At round 120 the baseline rule left an average of 3.84 neighbors per site in the 100-site runs.

**Body 1**

- Before · With 144 sites everyone could reach everyone else, but that took 44.83 neighbors per site on average.
- After · In the 144-site runs, everyone could reach everyone else and the retained links gave each site 44.83 neighbors on average.

**Limit**

- Before · No learned rule met the full requirement at both checkpoints. These two examples came from existing runs and cannot establish a trend with size.
- After · No learned rule passed the full test at both checks across the required sizes. These were reused runs. Choosing links by count instead of weight later gave a sparse connected map.

### Entry 10

Stated the 90% weight target missed by all six large runs.

**Body 1**

- Before · The target was 50%. All six runs also missed the weight retention requirement.
- After · All six missed both targets of 50% overlap and 90% of the weight retained at each check.

### Entry 11

Separated a stationary remnant after deletion from an empty board after block impact.

**Lead**

- Before · A known glider passed every harmless test and disappeared after every direct hit in a small calibration exercise.
- After · A known glider stayed on course in all 48 harmless tests. After 32 direct interventions, it never recovered.

**Body 1**

- Before · Deleting a cell from the glider or putting a square block in its path produced contact in all 16 cases for each intervention. None recovered.
- After · Deleting one of its cells left a stationary pattern in all 16 cases. Putting a square block in its path left an empty board in all 16 cases.

### Entry 12

Specified round 120 as the weight measurement.

**Body 1**

- Before · Only about 103 of 300 links appeared in all five. Together these lasting links carried 45% of the weight, compared with 91% under the original rule.
- After · On average, about 103 of 300 links appeared in all five. At round 120 these links carried 45% of the weight. Under the original rule the lasting links carried 91%.

### Entry 13

Counts runs with at least one error. Correct groups can contain wrong links.

**Body 1**

- Before · Each new method drew a false link in just three of 60 independent noise trials.
- After · Each new method drew at least one false link in just three of 60 independent noise trials.

### Entry 14

Explained why reusing pair information weakens the triangle comparison.

**Body 1**

- Before · Given the right three sites, the measurement picked up the relationship clearly. Left to choose sites from pairwise evidence, the search found only one example. Even a seemingly strong match between the three-site score and triangle size drew much of its strength from quantities shared by both calculations.
- After · When we told the detector which three sites to check, it saw the rule clearly. When it had to choose sites using pairs, it found one hidden triple, about what random guessing would find. A second test comparing a three-site score with the distances around a triangle looked promising, but both calculations reused the same information about pairs.

### Entry 15

Distinguished the full predictor from the lasting links.

**Body 1**

- Before · In a later replay with a corrected calculation, lasting links in the 100-site networks carried about 91% of the weight on average. Yet the gain in predicting unseen data averaged only 0.01355 bits, below the target of 0.015 for an individual run.
- After · A later replay corrected how the cost was calculated. At 100 sites, lasting links carried about 91% of the weight on average. Using the full network to predict unseen data gained 0.01355 bits on average over using random neighbors. Only one of six runs reached the target of 0.015 bits.

**Limit**

- Before · Selecting the strongest links across the entire network also required information beyond each neighborhood.
- After · Choosing the strongest links across the entire network also required information beyond each neighborhood.

### Entry 16

Explained curvature as crossing cost and both changes to the penalty.

**Body 0**

- Before · A network can have average curvature near zero when tightly knit groups balance a few difficult crossings. We tried penalizing links on both sides of zero. One version charged equally for deviations in either direction. A second charged less for the bridges between groups.
- After · For each link, we measured how hard it was to move a spread of weight from one end's neighbors to the other's. Easy crossings score above zero and difficult bridges below. These scores, called curvature, can average to zero even when few links score near zero. We tried to bring each score close to zero. One rule penalized both directions equally. The other charged less for bridges and more for tight groups.

**Body 1**

- Before · In a later replay with a corrected calculation, the largest group joined by those links averaged just 1.8% of 100 sites under the equal penalty. Reducing the penalty on bridges raised that figure to 14.5%.
- After · After correcting how we calculated the scores, the largest group joined by those links averaged just 1.8% of 100 sites under the equal penalty. With the second rule it averaged 14.5%.

### Entry 17

Added why the early collision count needed a fresh check.

**Limit**

- Before · The repair came after the original test. Early collision results using the corrected tracker needed a fresh check.
- After · We repaired the tracker after the original test. Early collision counts also included repeated views of the same impact. A fresh test needed to group those views together.

### Entry 18

Corrected the lead to attribute the bar breakup to the rule actually shown.

**Lead**

- Before · Two reversible rules let colliding patterns break into travelling single cells, even though each update could be undone.
- After · One reversible rule let two moving bars break into six separate cells. Running the rule backward could still put the bars back together.

**Body 1**

- Before · Under another reversible rule, none of six impacts did. In four of those six, two three-cell bars broke into six separate moving cells.
- After · Under a rule that let three-cell bars travel, none of six impacts did. In four of those six, the bars broke into six separate moving cells.

**Limit**

- Before · Reversibility alone could not guarantee that a composite pattern survived. The comparison covered selected collisions on a supplied grid.
- After · Reversibility did not guarantee survival on this grid. The detectors used different time windows. A later test with matching windows confirmed the pair counts.

### Entry 20

Added the finite range and estimated tipping point.

**Limit**

- Before · The grid was supplied at the start. The experiment leaves open whether the same behavior can arise when the network itself must form.
- After · We supplied the grids and used an estimated tipping point for majority vote. Similar growth over four sizes leaves open what would happen on larger grids or on networks that form by themselves.

### Entry 21

Clarified the two possible times and distinguished a close pass from interaction.

**Body 1**

- Before · On the 128-by-128 board, two patterns that had passed without touching met again at steps 86 to 88. Our observation window ran to step 96. Two ways of counting the outgoing patterns disagreed in eight placements under one rule and six under another. Enlarging the board removed the discrepancy in a follow-up check.
- After · On the 128-by-128 board, two patterns that had passed without touching drew close again at step 86 or 88, depending on where they started. We watched through step 96. Two methods for counting outgoing patterns disagreed in eight placements under one rule and six under another. Enlarging the board removed these disagreements.

### Entry 22

Made the difference between 844 and 900 explicit.

**Lead**

- Before · Two detectors disagreed just once in 844 placements.
- After · Two detectors disagreed once in 844 test placements.

**Body 0**

- Before · This gave 71 distinct collision cases for each of two related rules, Life and HighLife.
- After · This gave 71 distinct impacts each for Life and HighLife. Another 56 placements kept the patterns apart as a check.

### Entry 23

Corrected the implication that all 900 placements had contact.

**Lead**

- Before · Two detectors agreed across all 900 placements when we timed each observation from the first moment of contact.
- After · After we changed when and how we looked for travelling patterns, two detectors agreed on all 900 placements.

**Body 0**

- Before · A newly formed glider had fooled one detector in the previous test. This time we checked every frame, including those before the tracker first recognized the shape. Starting the clock at contact also meant that equivalent collisions were observed at the same age.
- After · We checked the entire observation window, including frames before the tracker first recognized a shape. For the 286 collisions, the window began 40 or 41 steps after first contact. The other 614 placements, including 56 controls, used steps 56 to 96.

**Body 1**

- Before · Of the 900 placements, 286 produced contact. Grouping equivalent collisions left 161 distinct cases. Critters retained a pair of intact moving patterns in five of nine cases and at least one in all nine. Life and HighLife each retained a pair in zero of 71 cases.
- After · Grouping equivalent collisions left 161 distinct cases across five rules. Critters produced a pair of intact moving patterns in five of nine cases and at least one in all nine. Life and HighLife each produced a pair in zero of 71 cases.

**Limit**

- Before · A matching shape after impact does not establish that it is the same individual object. The tests covered five rules on supplied grids.
- After · A matching shape cannot prove an object's identity. Timing still mattered on these grids. In a separate check of one Life collision, starting three steps later revealed a glider that missed the original test.

### Entry 24

Distinguished the three-rule total from the six mutual-choice runs.

**Lead**

- Before · All 90 snapshots showed connected networks. Under local agreement, the largest group joined by lasting links reached only 14 of 64 sites.
- After · All 90 snapshots across three rules showed connected networks. When both ends had to choose a link, the largest group joined by lasting links reached at most 14 of 64 sites.

**Limit**

- Before · We supplied the list of possible neighbors. How sites could find such a list for themselves remains open.
- After · We supplied a list of possible neighbors for each run. These six runs leave open what would happen if sites had to find their own neighbors.

### Entry 25

Specified the denominator as final links.

**Body 1**

- Before · When the networks kept evolving, the fraction of links present at all five checkpoints rose by just 4.33 percentage points on average.
- After · When the networks kept evolving, the share of final links present at all five checkpoints rose by just 4.33 percentage points on average.

### Entry 26

Changed networks to runs. Six starts were reused.

**Lead**

- Before · All 18 networks kept every selected link through the last 40 updates when we reused the same measurements.
- After · All 18 runs kept every selected link through the last 40 updates when we reused the same measurements.

### Entry 27

Bounded the changes relative to saved values so readers cannot infer cumulative drift.

**Body 0**

- Before · We showed that the next update preserves a positive gap even if each link’s input changes by up to one part in 100 million.
- After · We showed that the next update preserves a positive gap even if each input stays within one part in 100 million of its saved value.

**Body 1**

- Before · We also tried much larger changes, raising or lowering the input of one link by 1%.
- After · We also tried much larger changes, holding the input of one link 1% higher or lower.

### Entry 28

Added fixed measurements and a pointer to 31.

**Lead**

- Before · In one saved network, a single nudge changed a neighbor for good when local geometry could respond.
- After · In one saved network, a single nudge changed a neighbor permanently under the exact rule with fixed measurements.

**Limit**

- Before · None
- After · Entry 31 explains why the two links carried very little weight.

### Entry 29

Clarified that two very weak links exchanged ranks.

**Limit**

- Before · This comparison isolates what sustained one particular switch.
- After · This comparison isolates what sustained one particular change of rank between two very weak links.

### Entry 30

Specified sample size in lead.

**Lead**

- Before · After one fresh measurement, only one of 32 pairs of networks retained the predicted difference between them.
- After · With 3,500 fresh observations, only one of 32 pairs kept the predicted difference in neighbors.

### Entry 32

Specified five checkpoints, final-set denominator and 40 transitions.

**Lead**

- Before · With longer measurements, all 12 new networks kept at least 95% of their strong links. Those links connected only small groups.
- After · With longer measurements, at least 95% of each network’s final strong links appeared at all five checkpoints but connected only small groups.

**Body 0**

- Before · With 3,500 observations per step, every change in the mutual top-six list involved weights below 0.01.
- After · We checked 12 networks at steps 80, 90, 100, 110 and 120. With 3,500 observations per step, every change during those last 40 steps in the mutual top-six list involved weights below 0.01.

**Body 1**

- Before · Only 53–74% of strong links survived, and some links moved between strength classes.
- After · Only 53–74% of the final strong links appeared at all five checkpoints, and some links moved between strength classes.

### Entry 33

Replaced continuous stability with five checkpoints and quantified overlap at about 82%.

**Body 1**

- Before · Throughout the final 40 updates, the strong links stayed in place. But paths between points were slightly shorter than in random networks with comparable connectivity. Even replacing the information measured between each pair with its current link strength produced nearly the same network.
- After · We counted a link as strong if it reached half the cap. Every final strong link appeared at all five checkpoints from step 80 to step 120. Paths were slightly shorter than in random networks with comparable connectivity. In a later check we estimated the information between two points using only their link strength. The resulting networks shared about 82% of their strong links with the originals.

### Entry 34

Kept connectivity explicit in the ladder comparison.

**Body 1**

- Before · Forbidding all odd loops gave a different pattern.
- After · Keeping the network connected and forbidding all odd loops gave a different pattern.

### Entry 35

Distinguished rounded agreement from exact equality and named the separate check.

**Lead**

- Before · The average neighborhood matched a square grid out to four steps.
- After · The average count within four steps was almost exactly the square grid’s 41.

**Body 1**

- Before · Giving the rule ten times as many attempts also pulled the four-step average down to 35.3.
- After · In a separate check, our reviewer increased the number of attempts tenfold. The four-step average fell from 40.1 to 35.3.

### Entry 36

Excluded extra wrapping squares, as required by the exception in 41.

**Body 1**

- Before · A flat grid wrapped into a surface has one square per point overall.
- After · Wrap a square grid into a surface with no new four-step loops around it. It has one square per point overall.

### Entry 37

Specified medians of averages.

**Body 0**

- Before · Across six trials the typical count fell from about 210 to 149 and then to 100.
- After · The median of six network averages fell from about 210 to 149 and then to 100.

### Entry 38

Added the size assumption, averaging range and width cutoff.

**Body 0**

- Before · We studied connected networks where each point has four links, no loop has odd length and any two points have at most two neighbors in common.
- After · We studied connected networks with more than 24 points where each point has four links, no loop has odd length and any two points have at most two neighbors in common.

**Body 1**

- Before · Counting each distinct labeling separately, chains took about 45% of the perfect networks on average near 1,000 points. Wide surfaces took about 15%.
- After · We counted each labeling separately and averaged over even sizes from 1,000 to 1,198 points. Chains took about 45%. Wide surfaces took 15%. We called a surface wide if its shortest loop around it had at least as many steps as the square root of the number of points.

### Entry 39

Specified the alternating two-color class.

**Lead**

- Before · About 85% of large labeled flat tori have at least half the width of a square one with the same number of points.
- After · About 85% of large labeled flat tori in this two-color class are at least half as wide as a square torus of the same size.

**Body 0**

- Before · None
- After · We kept only grids that can be colored with two alternating colors.

### Entry 40

Added the first-hit caveat.

**Limit**

- Before · The surprise is how often the whole network closed up.
- After · Counting the possible shapes did not predict which would close first at 36 and 48 points.

### Entry 41

Added the small wrapped grid counterexample and network assumptions.

**Body 0**

- Before · When bits lived only on points, the network gained from every square. We added a bit with value plus or minus one to each link and multiplied the four values around a square. Adding up the possible link values penalizes links that touch an odd number of squares.
- After · Each point has four links. The network stays connected, allows two alternating colors and has at most two shared neighbors per pair. Bits at the points reward squares. Now give each link a value of plus or minus one. Multiplying the four values around each square and summing over assignments penalizes links in an odd number of squares.

**Body 1**

- Before · In the limit of many weakly interacting copies, a penalty greater than a quarter of the square reward makes flat surfaces the most heavily weighted graphs in our class. We then added up all bit configurations on smaller networks at finite interaction strength. Flat surfaces lost two of 24 comparisons in our original search.
- After · In the weak interaction limit, a penalty above a quarter of the square reward favors sheets with exactly two squares per link, whenever such sheets exist. The shortest loop winding around the sheet must take at least six steps. On a four-by-four grid wrapped both ways, a four-step trip around the grid adds an extra square to each link.

**Limit**

- Before · A wider review found six more exceptions. The simulated networks often settled into small spheres joined by links that belonged to no square.
- After · At finite strength, rivals beat flat sheets in two of 24 comparisons. A wider review found six more losses. Having the largest weight also tells us little about how quickly a sheet will form.

### Entry 43

Separated the samples and tests, corrected rounding to 3.15 and specified unperturbed rewinds.

**Title**

- Before · Testing magnets on self-grown surfaces
- After · Magnets and a flipped bit on fixed networks

**Lead**

- Before · Magnets responded differently on the 59 saved surfaces and on matched random networks, even with four neighbors per point in both groups.
- After · A magnetic test distinguished 59 saved surfaces from 59 random networks with the same four links per point.

**Body 0**

- Before · We compared those surfaces with 59 random networks and 15 thin chains. One test asked how strongly the spins of a tiny magnet fluctuate together near the temperature where a large square grid starts to order. A stronger collective response can reveal structure that a count of links misses.
- After · We chose the temperature where an infinite square grid begins to order. We measured how much the strength of the magnet fluctuated, ignoring which way it pointed. At 80 points we had just three surfaces and three random networks. The average fluctuation score was 2.00373 on the surfaces and 0.63515 on the random networks, a ratio of about 3.15.

**Body 1**

- Before · At 80 points, the response on the surfaces was 3.16 times the response on the random networks at that temperature. A second probe flipped one bit and followed the disturbance along links. All 2,128 tests rewound exactly and respected the speed limit of one link per step.
- After · A separate test added 15 thin chains to those 118 networks. We tried 16 starts on each. All 2,128 unperturbed tests rewound exactly. When we flipped a bit, its effect traveled at most one link per step. The film shows two examples from the earlier wave experiment.

**Limit**

- Before · The early spread of the disturbance overlapped between groups. A separate attempt to infer distances from spins also fell just short of its target at 48 points.
- After · The early spread overlapped between groups. Inferring distances from spins also missed the target at 48 points. The surface rule already favored square grids, and these small magnets cannot establish a law for larger sizes.

### Entry 44

Specified the 24-run subset.

**Body 1**

- Before · Yet paths stayed within about 1% of the lengths found after random rewiring that preserved the coloring and each point’s link count.
- After · In those 24 runs, average paths stayed within about 1% of the lengths found after random rewiring that preserved the coloring and each point’s link count.

### Entry 46

Used 1.945 and stated the measurement window.

**Body 1**

- Before · Even a 32-point network with every possible link scored 1.95 in the chosen time window. Every destination there is just one step away.
- After · Even a 32-point network with every possible link scored about 1.945 when we used steps 2 to 16. Every other point there is just one step away.

### Entry 47

Specified the group of 32 and corrected the caption.

**Body 0**

- Before · In half the trials we also added four copies of spins that favored opposite signs on neighboring points.
- After · In half of these 32 runs we also added four copies of spins that favored opposite signs on neighboring points.

### Entry 48

Kept the aggregate separate and named both failures.

**Limit**

- Before · None
- After · Both predictions failed.

### Entry 49

Named both sizes and distinguished two-coloring from flatness.

**Body 1**

- Before · In the setting that gave more weight to signs, all six small networks and five of six larger ones allowed two colors with no equal neighbors.
- After · With a stronger reward for opposite signs, all six 36-dot networks and five of six 48-dot networks allowed two colors with no equal neighbors.

### Entry 50

Clarified that the successful sheets came from a different size.

**Limit**

- Before · The version with the extra charge produced no perfect sheet at either size. Even without the charge, none of the eight larger runs reached one.
- After · The examples shown here all have 48 dots. None of the eight larger runs without the extra charge made a sheet. With the charge, neither size produced one.

### Entry 51

Identified the reheated group and the retrospective choice.

**Body 1**

- Before · A second look at the eight larger networks tested a different cooling schedule. Starting from their saved shapes, the simulation warmed them up and cooled them down twice. Three reached perfectly flat surfaces. Their original energy rule stayed the same throughout the replay.
- After · After seeing the results, the researchers tried warming the eight larger networks from the lighter-penalty group. They started from the saved shapes and warmed and cooled them twice. Three formed perfectly flat surfaces under the same energy rule.

### Entry 52

Specified that the excess-link count concerns the 48-dot runs.

**Body 1**

- Before · The larger networks revealed two different problems. Seven of the sixteen ended with 97 links, one too many for a sheet with four links at every dot.
- After · Seven of the sixteen 48-dot networks ended with 97 links, one too many for a sheet with four links at every dot.

### Entry 53

Lead now separates the 36-dot success from both pictured failures.

**Lead**

- Before · One network grew into a square grid that wraps around in both directions. The 48-dot networks still had defects.
- After · One 36-dot network grew into a square grid that wraps around in both directions. The two 48-dot examples shown here both kept defects.

**Body 1**

- Before · One surface matched a six by six grid exactly. Following six steps straight along a row or column takes a traveler back to the starting dot. At the larger size, ten of twelve runs ended with at least one pair of dots sharing three or more neighbors.
- After · On the six-by-six grid, six steps straight along a row or column bring a traveler back to the start. At 48 dots, ten of twelve runs with a preference for opposite signs ended with at least one pair of dots sharing three or more neighbors.

**Limit**

- Before · Neither version formed a perfect 48-dot surface. One near miss had 92 flat links out of 96, enough to make an average look promising while hiding the defect.
- After · Neither rule formed a perfect 48-dot surface. One run ended with 92 flat links out of 96. A high average can hide a defect.

### Entry 54

Distinguished the two pictured failures and explained the local exchange.

**Lead**

- Before · At 48 dots the simulation produced a torus and a Klein bottle. The test required at least three perfect surfaces.
- After · Two 48-dot networks formed perfect sheets, one a torus and the other a Klein bottle. Both runs shown here kept defects.

**Body 0**

- Before · An added move lets the network use a nearby bridge to choose two links and exchange their ends. The reverse proposal has exactly the same probability. The experiment also changed the costs assigned to curvature and crowding. Each of the 48 runs used the same number of steps.
- After · The new move starts at one dot and picks two of its neighbors. Each neighbor trades a link with the other. The reverse move has the same chance of being proposed. The trial also changed the costs of bending links and sharing too many neighbors.

**Body 1**

- Before · With opposite signs favored, seven of twelve small networks and two of twelve large ones formed perfect sheets. The check used only the final shape, so the comparison networks could qualify even without the sign preference. None of those 24 networks passed.
- After · With opposite signs favored, seven of twelve 36-dot networks and two of twelve 48-dot networks formed perfect sheets. The shape test ignored the signs. None of the 24 networks grown without the sign preference passed.

**Limit**

- Before · The larger sample alone gave weak evidence for the difference between the two rules. The two successes missed the threshold set before the runs.
- After · The larger size needed at least three sheets. Two successes against zero gave weak evidence for a difference between the rules at that size.

### Entry 55

Separated success counts from the two examples in the lead.

**Lead**

- Before · Fifteen of 24 networks formed perfect sheets, enough to meet the original targets at both sizes.
- After · Fifteen of 24 networks formed perfect sheets, enough to meet both targets. The two 48-dot examples shown here still have defects.

**Body 1**

- Before · Eight of twelve smaller networks and seven of twelve larger ones formed flat surfaces.
- After · Eight of twelve 36-dot networks and seven of twelve 48-dot networks formed flat surfaces.

**Body 1**

- Before · A separate calculation asked how many links had to be cut to divide a network into equal halves. Every network in the main group required at least twelve cuts.
- After · To divide any network in the main group into equal halves, at least twelve links had to be cut.

### Entry 56

Distinguished the 36-dot pictures from the 34-dot replay evidence.

**Limit**

- Before · Sampling can miss important shapes even in small networks. Two replays at 34 dots never visited a torus accounting for 40% of the flat weight.
- After · The picture compares visits to two kinds of surface at 36 dots. In two separate replays at 34 dots, the simulation missed a torus that accounts for 40% of the flat weight.

### Entry 57

Identified which comparison produced the narrow joins.

**Limit**

- Before · Recovering neighbors did not guarantee a unique signature for flat sheets. Five of twelve larger comparison networks had two lobes joined by only two links, which also stretched distances.
- After · Recovery alone cannot identify a flat sheet. Five of twelve 48-dot networks grown without the sign preference had two lobes joined by only two links. This also stretched distances.

### Entry 58

Mapped each corrected width to its size.

**Limit**

- Before · A later calculation allowing two-step connections gave average widths of 5.83 and 6.50.
- After · A later calculation allowed two-step connections. Average width then rose to 5.83 at 48 dots and 6.50 at 64 dots.

### Entry 59

Clarified that the detailed example differs from the film.

**Body 1**

- Before · One larger network contained groups of 30 and 34 dots joined by four links. Every one of its eleven curved links lay at or within one step of the join.
- After · In a different 64-dot run from the one shown, just four links joined groups of 30 and 34 dots. All eleven curved links lay at or within one step of the join.

### Entry 60

Separated initial groups from connected components and specified cold outcomes.

**Lead**

- Before · All twelve pairs of random networks merged. All twelve pairs of already flat tori stayed separate.
- After · All twelve runs that started with two random groups ended connected. All twelve that started with two flat tori ended in two pieces.

**Body 0**

- Before · Each trial began with two disconnected halves, either random networks or perfect doughnut-shaped grids. Copies at twelve temperatures could exchange configurations while links changed. The difference between the two starting conditions persisted through the runs at both 48 and 64 dots.
- After · Each run began with two groups of dots and no links between groups. In three random starts, even the groups themselves contained separate pieces. The other starting rule made each group a doughnut-shaped grid. Copies at twelve temperatures could exchange networks. The coldest copy kept a strong memory of the start at both 48 and 64 dots.

### Entry 61

Specified 36 dots for loops and 38 for the high-reward trials.

**Body 1**

- Before · At a low reward, all eight networks ended as loops, sometimes several separate ones.
- After · At a low reward, all eight 36-dot networks ended as loops, sometimes several separate ones.

**Body 1**

- Before · With a still higher reward, about 70% of the dots in four trial networks had six neighbors.
- After · With a still higher reward, about 70% of the dots in four 38-dot networks had six neighbors.

### Entry 62

Replaced a general advantage claim with the observed matched counts.

**Body 1**

- Before · With the signs changing one at a time, six of ten smaller networks and two of six larger networks became flat sheets. Flipping groups of signs together still helped in a separate comparison. Among eight matched small networks, the group updates gave seven sheets against five with individual updates.
- After · With the signs changing one at a time, six of ten 36-dot networks and two of six 48-dot networks became flat sheets. In eight matched trials at 36 dots, flipping groups of signs together produced seven sheets against five with individual updates.

### Entry 63

Flagged the changed rule, reflection and the 36.3% activity miss against 35%.

**Limit**

- Before · The surfaces stayed fixed during these tests. The moving patterns could not change their surroundings, and one comparison group exceeded its allowed activity level.
- After · The sheets stayed fixed. The shuffled example also changes how the next link is chosen. Under the original rule, particles often bounced in place on shuffled wiring. Only 36.3% of dots let them move through, above the 35% limit for that comparison.

### Entry 64

Corrected the denominator and assigned the means to their sizes.

**Body 1**

- Before · The full process produced six perfect sheets in eight small networks and two in eight larger ones. The first round alone left distances close to those of shuffled networks. By the end, only about 14% to 20% of its links survived, below the comparison based on random wiring between the two groups.
- After · Six of eight 36-dot networks and two of eight 48-dot networks formed perfect sheets. The first round alone gave distances close to those on shuffled networks. On average, 19.6% of the final links at 36 dots and 14.2% at 48 dots were already present after the first round. Both shares fell below the averages expected from random wiring between the two groups.

### Entry 65

Separated mean distances from final distances.

**Lead**

- Before · The network curved around occupied dots, yet two particles sometimes settled four steps apart.
- After · The network curved around occupied dots. Two particles could still end up four steps apart.

**Body 1**

- Before · At 48 dots, the two particles spent about 81% of samples next to each other. Their mean distance was 1.45 links, compared with 3.32 without the feedback. At 36 dots, four of ten runs left the two particles in separate pockets of high curvature, four links apart.
- After · At 48 dots the particles were neighbors in 81% of samples. Their mean distance was 1.45 links, compared with 3.32 without feedback. At 36 dots, four of ten runs averaged at least 3.3 links apart. Three ended with the particles four links apart.

### Entry 66

Specified the smaller size and explained what imbalance forces.

**Limit**

- Before · Only three of the ten smaller networks became perfect sheets, short of the five required. The counting argument explains a constraint without telling us how often balance returns.
- After · Only three of ten 36-dot networks became perfect sheets, short of the five required. The count explains why uneven groups force defects. It cannot tell us how often balance returns.

### Entry 67

Reported the five-run average-distance criterion and named the comparator.

**Limit**

- Before · Five of ten smaller runs left the particles in separate pockets. The combined comparison found shorter distances in only eleven of eighteen pairs of runs.
- After · In five of ten 36-dot runs, the particles averaged at least three links apart. Across both sizes, distances were shorter in only eleven of eighteen paired runs compared with the rule that ignored curvature.

### Entry 68

Added the smaller-size sheet comparison alongside the balance results.

**Limit**

- Before · The difference in balance was too small to establish an advantage. The example shows that a sheet can form under these rules, while its typical frequency remains uncertain.
- After · Equal sign counts alone could not predict success. At 36 dots, three of ten exchange runs formed sheets against five of ten single-copy runs. The difference in balance across both sizes was too small to establish an advantage.

### Entry 69

Corrected the denominator and stated both set sizes.

**Lead**

- Before · A rule that rewarded arrangements of squares left roughly half the first links in place after local rewiring.
- After · About half the final links were already there after the first stage, which rewarded arrangements of squares.

**Body 1**

- Before · On average, 55% of the first links survived at 48 dots and 47% at 64. One larger network kept only 43 of its original 127 links. That falls just below the minimum of 35% set for every run.
- After · On average, 55% of the final links at 48 dots and 47% at 64 dots came from the first stage. One 64-dot network had 135 links after the first stage and 127 at the end. Only 43 of those 127 final links were in both sets. That falls below the 35% minimum set for every run.

### Entry 70

Title and body now describe the share of final links.

**Title**

- Before · More than half the early links survived on average
- After · More than half the final links came from the first stage

**Lead**

- Before · The networks kept over half their early links on average at both sizes, and every run cleared the individual minimum.
- After · At both sizes the share of final links carried over from the first stage averaged over half. Every run cleared the individual minimum.

**Body 1**

- Before · Across sixteen fresh runs, the share of first-stage links that survived averaged about 57% at 48 dots and 53% at 64 dots.
- After · Across sixteen fresh runs, that share averaged about 57% at 48 dots and 53% at 64 dots.

**Body 1**

- Before · The final links also tended to come from pairs that had slightly stronger connections at the very start.
- After · Pairs joined at the end also tended to have slightly stronger connections at the very start.

### Entry 71

Made the matched subset explicit and retained the budget caveat.

**Lead**

- Before · Exchanging networks between copies and cooling a single copy each produced three flat sheets in sixteen runs.
- After · Among the sixteen matched runs at 36 and 48 dots, the two cooling methods each produced three flat sheets.

**Limit**

- Before · The two schedules also spent different amounts of work updating signs, so the comparison cannot isolate the effect of exchanges.
- After · The schedules spent different amounts of work updating signs. Four extra exchange runs at 64 dots had no matched comparison and are outside these counts.

### Entry 72

Made the paired trial the unit of comparison despite 30 snapshots per trial.

**Limit**

- Before · The average distance fell in thirteen of eighteen paired runs against the uncoupled comparison. That missed the required threshold for a general claim about the pair.
- After · Mean distance fell in thirteen of eighteen paired trials against the rule that ignored curvature. That missed the required threshold. Each trial supplied 30 snapshots of the same network over time, so the trial is the independent comparison.

### Entry 77

Now points to the copied-start test in 78.

**Limit**

- Before · By the start of those ten rounds, ten networks already passed with exchanges and three without. We still need to learn whether keeping exchanges on during the final rounds helps once the starting state is identical.
- After · Ten networks already passed with exchanges and three without when the final ten rounds began. The next experiment copies the same starting state to check the effect of those last rounds.

### Entry 78

Added the failed early contrast.

**Limit**

- Before · The statistical test combined both starting conditions. The difference between them still needs its own test.
- After · The test of late exchanges combined both starting conditions. A separate test found no clear benefit from starting exchanges early. The difference between the two late gains still needs its own test.

### Entry 79

Restricted the first-success statement to exchange on.

**Lead**

- Before · Every first success came from a copy that passed both sign checks before exchanges began.
- After · With exchanges on, every first success came from a copy that passed both sign checks before exchanges began.

### Entry 83

New question title and explicit 977/2,560 exceptions.

**Title**

- Before · When one wrong bit leaves half the pattern
- After · How much comes back after one mistake?

**Lead**

- Before · A gas spread out on networks that grew their own links. Reverse every step and the original pattern came back exactly. Change one bit before rewinding and about half the contrast returned.
- After · The gas rewound exactly in all 2,560 trials when left alone. Flipping one bit before rewinding restored 51.5% of the original contrast on average. In 977 trials less than half returned.

**Body 0**

- Before · We started with one half nearly full and the other nearly empty. The network itself told us which sites were near a chosen point. With collisions, the filling difference faded. Starting from the same arrangement and running the law backward also erased the contrast.
- After · One half of the network started nearly full and the other nearly empty. We call the difference in how full they are the contrast. Collisions blurred it. Even running the rule backward from that same uneven start blurred it.

**Body 1**

- Before · Every surface that qualified could be colored with two colors so that each link joined different colors. Particles switch colors together at every step. An error on one color cannot reach the other group at the same time. Flipping a second bit at a neighboring site disturbed both groups and left little of the initial contrast.
- After · We could color every qualifying surface with two colors so each link joined opposite colors. As particles move, the two groups switch colors together. One error can disturb just one group. Flipping another bit at a neighboring dot disturbed both groups and left little of the original contrast.

**Limit**

- Before · We used 40 of 84 networks. Only six of the 48 largest qualified. The links stayed fixed while the gas moved. The two groups explain why part of the pattern survives, but they do not guarantee an exact half.
- After · Only 40 of 84 networks qualified, including six of the 48 largest. The links stayed fixed during motion. The smallest return was 19 out of 62 units of contrast, about 31%.

### Entry 84

Clarified that order scores are averaged by size.

**Title**

- Before · Three rules turn where a grid would
- After · Three rules turn near the grid value

**Lead**

- Before · Put a small magnet on every dot of a network that grew by itself. At a certain strength of pull, noise turns into order. Three different rules turned within 3 percent of the place known for an endless square grid.
- After · Put a small magnet on every dot. We compared order on networks of 36 and 64 dots as the pull between neighbors grew. For all three rules the two sizes matched within 3 percent of the pull expected for an endless square grid.

**Body 0**

- Before · We used all 84 networks from the previous entry, including those that never closed into a perfect sheet. Below the turning point a larger network looks less ordered than a smaller one. Above it the larger one looks more ordered. The point where the two agree marks the turn.
- After · We used all 84 networks from the previous entry, including ones with bent links. At each strength of pull we averaged a score for order over networks of the same size. We call the point where the curves for 36 and 64 dots cross the turn.

### Entry 85

Corrected the density and explained both readings.

**Lead**

- Before · We let 144 dots wire themselves, more than twice as many as before. Order spreads across these networks as it does on a flat sheet. The distances tell another story.
- After · We let up to 144 dots wire themselves. Magnetic order grew with network size almost as fast as on a flat sheet. Distances between dots grew more slowly.

**Body 1**

- Before · A plain explanation fits both numbers. Take a flat grid and swap a few links at random. Nearly every neighborhood stays flat, yet the long trips find a shortcut. A 12 by 12 grid with four swaps looks almost the same as our networks in every number we measured.
- After · A sheet with shortcuts can give both readings. The reviewer started with square grids wrapped around at the edges and swapped links at a rate of four swaps per 64 dots. From 64 to 144 dots, average distance grew almost exactly as it did on our networks. The three measures of magnetic order came close too.

### Entry 89

Distinguished finishing closed from ever closing.

**Lead**

- Before · Cool a network of 64 dots eight times longer and it usually closes into a perfect flat sheet. At 100 dots even sixteen times longer was not enough.
- After · With eight times as many cooling steps, 17 of 24 networks of 64 dots ended as perfect flat sheets. At 100 dots none finished flat, even with sixteen times as many steps.

**Body 1**

- Before · Slowness alone does not make a sheet. A rule without plus and minus signs had just as much time and closed none. The signs may stay fixed, though.
- After · A rule without signs had just as much time at 64 dots and finished with no perfect sheets. Yet the signs could stay fixed.

**Body 1**

- Before · At 100 dots the slow runs mended almost half of the bent links, yet none of the 36 networks closed. We had bet on at least one and lost.
- After · The slow runs at 100 dots mended almost half the bent links, but all 36 ended with defects.

**Limit**

- Before · More time may still be the answer. Held at one low temperature, all seven unfinished networks of 64 dots closed in the end, and one of 16 with 100 dots. These extra runs came after the main test. The rule also prefers four links per dot, which gives the sheet a head start. The score for space stays at 3 of 4.
- After · A later replay found that one 100-dot network closed after 14.23 million steps. The next hot wave broke it apart. Entry 93 shows what happened when we held the temperature steady. The rule already favors four links per dot.

### Entry 91

Distinguishes route cost and waiting time.

**Limit**

- Before · The peak is the lowest possible for this start when only dot 0 can flip and the rest of the grid can have at most one deletion and one opposite-sign insertion at a flip. Other starts and larger changes remain open. A random process may rarely find this route.
- After · This peak is the lowest for this start when only dot 0 can flip and the rest of the grid can have at most one deletion and one opposite-sign insertion at a flip. Entries 92, 94 and 96 extend the calculation. How long a random run would take remains open.

### Entry 93

Replaced vague stability and timing claims with the actual measurements.

**Lead**

- Before · Under waves of heat and cold none of our networks of 100 dots ended as a perfect sheet. Held at one temperature, 23 of 36 closed. That took them between 15 and 98 million steps.
- After · No 100-dot network finished the earlier heating waves as a perfect sheet. At one steady temperature, 23 of 36 closed in 15.35 to 98.40 million steps.

**Body 1**

- Before · At 144 dots only one of 24 made it, just before time ran out. For most of its 197 million steps between 7 and 25 percent of its links were bent. Then the whole sheet fitted together. Finished sheets are sturdy. We held all 39 for another 5 million steps and 38 stayed almost entirely flat.
- After · At 144 dots only one of 24 closed, just before time ran out at 200 million steps. We followed all 39 closed sheets across the three groups for another 5 million steps each. In 38, the average share of bent links stayed at or below 2 percent. A sheet can change shape during that time.

### Entry 95

Named the two-tick memory and specified the reversal window.

**Lead**

- Before · A pair of live dots runs straight ahead over every perfect sheet that our networks built. When it hits bent links, it is often thrown back along its own path.
- After · A two-dot pattern ran straight for 200 ticks across all 39 perfect sheets we tested. Bent links often threw it back along its own path.

**Body 0**

- Before · The sheets come from the last entries. Now we give each dot two states, live and dead, and a rule that only looks at the dots around it. One small pattern keeps its shape and moves one link per tick. It worked from every starting place and in every direction on all 39 sheets. Two of these travelers can meet and leave again, sometimes sideways. That happens in 9 of the 21 kinds of encounter in which they touch. Many of the others end in a mess that covers the sheet.
- After · The rule reads which dots are live now and which were live one tick ago. It also checks nearby links. A pair of live dots advanced one link per tick from every starting place in every direction on those sheets. On a square grid, two travelers leave again in 9 of 21 kinds of interacting encounter. Some turn sideways. On a small sheet, the travelers can run into themselves.

**Body 1**

- Before · On networks with bent links only 2 in 100 were still running straight after 40 ticks. At first we thought the rest had died. Then we followed them. More than half vanish for a moment or tangle briefly, and then retrace every step. The rule can run backward, and a defect can turn the film around.
- After · Across 57 networks with bent links, about 2 in 100 kept moving straight for 40 ticks. Of those that left the path, 12,776 out of 24,870 retraced it within 20 ticks. The rule is reversible. An empty pattern for one tick can turn the film around.

### Entry 97

Removed the unqualified passage claim and added the later test.

**Body 1**

- Before · Then we looked at single shapes. One twisted square grew twice as often as predicted, and the plain ring never did. We had forgotten to ask how easily a shape can be reached. The reviewer let finished sheets fall apart at a higher temperature. The kinds that hardly ever fell apart were also the kinds that hardly ever grew. When every step can be taken in both directions, a door that is hard to leave is hard to enter.
- After · One twisted square appeared about twice as often as predicted. A plain square ring never appeared. The reviewer heated finished sheets and saw that some shapes fell apart much more easily than others. Could the number of ways out also tell us how often each shape forms?

**Limit**

- Before · Our test only checked the widths, and the reviewer showed that a clearly wrong law would have passed it. The idea about doors was tested at a higher temperature than the one at which the sheets grew. Nothing here tells us the shape of much larger sheets.
- After · Our pass criteria missed the error. A separate test of individual shapes rejected counting. Later we measured escape at the growth temperature and tried again on new networks. At 64 dots the twisted square appeared 49 times against 24.5 predicted. At 100 dots there were too few closures to distinguish the two predictions reliably.

### Entry 98

Say almost full for the 95% starting side.

**Body 0**

- Before · We filled one half of a sheet with particles and left the other half almost empty.
- After · We almost filled one half of a sheet with particles and left the other half almost empty.

### Entry 99

Scope the sample and present the rim cost as a possible explanation.

**Lead**

- Before · Networks that never became perfect sheets look like a mess of bent links. Read carefully, they are closed surfaces too. Their flaws gather in two or three large faces.
- After · The bent links in a half-built sheet can look like a mess. On the networks we could read, they outlined one to six large faces.

**Body 0**

- Before · When we looked at 140 unfinished networks, most of their dots still sat between four squares.
- After · Of 171 unfinished networks, 140 met our conditions for reading the squares. Most of their dots still sat between four squares.

**Body 0**

- Before · Every network turned into a closed surface, but of a stranger kind than a ring.
- After · Each of those 140 networks turned into a closed surface, but of a stranger kind than a ring.

**Body 1**

- Before · Our energy rule explains this, because every link along the rim of a larger face costs the same. One big rim is cheaper than many small ones.
- After · One possible reason is the cost of the rim. When large faces share no links, no extra squares wind around the sheet and no pair of dots shares more than two neighbors, each rim link costs the same. At the same number of handles, fewer large faces then cost less. Three networks broke the last condition.

### Entry 100

Explain the two-tick rule, eligible starts and two allowed turn times.

**Body 0**

- Before · Under the new rule a dead dot wakes up when exactly three live dots are linked to it.
- After · Each dot starts with its state one tick ago. It flips that old state in two cases. It is dead now with exactly three live neighbors, or alive now with none.

**Body 1**

- Before · We tried this from every possible place on 39 sheets. Each of the 49,102 walkers with an old link across their path turned, at a moment we had named beforehand.
- After · We tried this on 39 sheets, leaving out starts on or next to a mark. Each of the 49,102 walkers with an old link across their path turned, at one of two ticks we had named beforehand.

### Entry 101

Specify the escape condition and distinguish entries from disorder from all visits.

**Body 0**

- Before · So we took each of the 17 perfect sheets with 64 dots and measured how easily it falls apart.
- After · So we took each of the 17 perfect sheets with 64 dots and measured how often it reached 11 bent links before becoming any perfect sheet again.

**Body 1**

- Before · The argument about doors holds for a network that has been running for a very long time.
- After · The argument counts arrivals from disorder in a network running steadily at equilibrium. It can predict the first arrival from a fresh start only if the network forgets how it started before it closes.

### Charts

**6 / 0**

- Before · Networks passing all the checks
- After · Runs passing the sparse network test
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

**6 / 2**

- Before · These checks measure wiring and connectivity. Shortcuts could still survive.
- After · The 64-site runs came from a separate review. These checks allowed shortcuts.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

**9 / 2**

- Before · The smaller map split into pieces. Connecting the larger one took many more links per site.
- After · At round 120 the retained links split the smaller map into pieces and connected all 144 sites on the larger map. The bars show average neighbor counts.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

**13 / 2**

- Before · The ten persistent signals were a separate stress test of the one-step correction.
- After · The ten runs with persistent signals were a separate stress test of the one-step correction.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

**16 / 2**

- Before · Even with cheaper bridges, the group held fewer than fifteen of the hundred sites on average.
- After · In the corrected replay, even the cheaper bridges connected fewer than fifteen of the hundred sites on average.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

**21 / 2**

- Before · On the smaller board, two patterns moving apart met again on the far side before the count ended. They did not change each other, but one detector lost track of them.
- After · On the smaller board, two patterns moving apart met again on the far side at step 86 or 88. They did not change each other, but one detector lost track of them.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

### Films

**45**

- Before · Each color marks one connected piece. Look for groups that lose their last link to the rest.
- After · Dots in a connected piece share a color. Colors repeat after four pieces. Look for groups that lose their last link to the rest.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

**47**

- Before · Follow the long routes across the network. The removal tests checked whether a single weak bridge could explain them.
- After · The three panels show one 48-point run per rule. The labels report the share of flat links. The removal tests used the finished networks.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

**51**

- Before · With a gentle cap on shared neighbors the wiring stops changing before the end, even as the drawing keeps turning.
- After · With a small penalty for extra shared neighbors the wiring stops changing before the end, even as the drawing keeps turning.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

**54**

- Before · Look for tiles that continue across the entire network. The 48-dot examples shown here retained defects.
- After · In these 48-dot examples, some tiles fit together but defects remain. The counts in the text cover the whole set of runs.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

**60**

- Before · Compare the gap between the two initial pieces as the networks evolve. Only links count as bridges.
- After · Compare the gap between the two initial groups as the networks evolve. Only links count as bridges.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

**63**

- Before · Follow the marked pair. It stays together on the three surfaces and splits up on the shuffled wiring.
- After · On the three sheets the pair stays together. The shuffled example also changes how the next link is chosen. It assigns directions at random.
- Reason · Match the plotted sample, units and limitations in the corresponding audit row.

### Shared figures and captions

- ?Each score averages 30 starts using normalized variation of information? became ?We compare the order of distances from switch histories with the order from paths. Each bar averages 30 starts.? The displayed values are rank comparisons.
- ?Which early links survived?? became ?How many final links came from the first stage?? The denominator is the final edge set.
- The film labels ?shared neighbors capped?, ?uncapped? and ?gentle cap? now describe a cost, no penalty or a small penalty. The update still permits additional common neighbors.
- ?A perfect sheet has four squares around every dot and no edge or hole? became ?A perfect sheet has four squares in a ring around every dot and no open edge.? The old text excluded the hole of a torus.
- ?In the last group a lower number means more shortcuts? became ?In the last group a lower number means trips lengthen more slowly as the network grows.? The distance slope cannot identify the cause.
- ?Who turned back?? became ?Who left the expected path on the tested stretch?? The old caption said ?We named the moment of every turn in advance. The second group is compared only along the stretch we had checked beforehand.? The revised caption says ?All 49,102 walkers meeting a mark turned at one of two predicted ticks. All 71,781 with a clear path stayed on course for the tested stretch. Later 5,125 of those turned back.? A later event does not violate the registered prediction.
