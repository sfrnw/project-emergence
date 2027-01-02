# Foundational theorems and their limits

[Find the paper and Lean source for a result](README.md) · [Search by entry or statement](https://sfrnw.github.io/project-emergence/proofs/)

**A theorem about long-run counting survived a failed prediction about growth.** At equilibrium, equally weighted labeled graphs give more weight to shapes with fewer symmetries. [Notebook 101](../docs/notebook/101.html) asked a different question. Which shape appears first after a hot start? The [forecast](../reports/negative_results/adversarial_review_exp079.md) expected 24.50 twisted squares in 100 closures at 64 dots and observed 49.

2 January 2027 · [Stage ledger](../assets/progress.json) · [Roadmap](../ROADMAP.md) · [Open questions](../OPEN_QUESTIONS.md)

## Reading the evidence

The ledger counts **29 credited theorems**. The [Lean index](lean/README.md) lists **142 checked statements in 24 modules**. One result can use several statements, and a formal proof can check a classical result or arithmetic corollary. The [review of EXP-086](../reports/negative_results/adversarial_review_exp086.md) recorded 8 integer/list algebraic and operating-point design lemma statements (`L1RicciFunnelGap.lean`, exact $4\times$ shallow-flaw amplification and simultaneous fluidity-suppression window) in the Lean index without adding a credited theorem, keeping the count at 29. The [review of EXP-066d](../reports/negative_results/adversarial_review_exp066d.md) recorded 7 linear-perturbation arithmetic bounds (`SynapticInertiaFlatBarrier.lean`, sharp `LS` ceiling $\mu^* = \gamma/(8\delta) = 12.5$) in the Lean index without adding a credited theorem, keeping the count at 29. The [review of EXP-085](../reports/negative_results/adversarial_review_exp085.md) recorded 8 discrete packing/rearrangement statements (`FlatSurfaceDistanceBound.lean`) in the Lean index without adding a credited theorem, keeping the count at 29. The [review of EXP-066c](../reports/negative_results/adversarial_review_exp066c.md) recorded 7 arithmetic and list-quantization identities (`FlatSheetLocalBarrier.lean`) in the Lean index without adding a credited theorem. The [review of four earlier modules](../reports/negative_results/adversarial_review_lean_travelers.md) credited two results, on travelers and dominoes.

| Label | Scope here |
| --- | --- |
| [ESTABLISHED] | A prior mathematical result under its original assumptions. |
| [FORMALLY VERIFIED] | The exact statement checked in Lean. The links below identify the definitions and hypotheses. |
| [DERIVED] | A written argument. Where Lean checks only the arithmetic, the graph interpretation still needs its own argument. |
| [OBSERVED] or [REPRODUCED] | Evidence in the stated runs or an independent reproduction. A finite sample cannot certify an asymptotic law. |
| [REFUTED] | A named test failed or a counterexample rules out a specific claim. |
| [ANALOGY] or [UNKNOWN] | A comparison that suggests a question, or a conclusion that remains open. |

## Recent proofs and prior work

### What can move?

The distinction is which neighbors the rule can see. Both rules remember the previous state. One counts just the directly linked dots. The other can also see across a square.

| Result | Claim and boundary | Earlier work |
| --- | --- | --- |
| [No travelers under neighbor counts](proofs/no_travelers_under_neighbor_counts.md) · [Lean](lean/EmergenceProofs/SecondOrderTravelers.lean) | [FORMALLY VERIFIED] On the infinite grid in dimension two or more, the stated second-order count rule with F(0,0) = 0 admits no nonempty finite pattern returning after a nonzero translation. A line permits travel. | The proof traces the reversible construction to Fredkin, described by Margolus and Toffoli. It credits Eppstein for the bounding-box idea and discusses Vlasov's growth examples. |
| [Dominoes on square surfaces](proofs/domino_runs_on_square_surfaces.md) · [Lean](lean/EmergenceProofs/DominoRuns.lean) | [FORMALLY VERIFIED] Counting linked dots and dots with at least two common neighbors lets the two-dot pattern run on the grid and on bipartite graphs passing the specified local ring test. The ring test alone is weaker than the project's surface test. | Vlasov described moving signals under second-order rules with a wider neighborhood. The proof makes no priority claim for the domino on the grid. |
| [Lines that crash head-on](proofs/head_on_lines_rewind.md) | [DERIVED] with a finite computer check. Under the rule of EXP-076 two lines of at least three dots retrace their paths whenever both pairs of ends fit a small table. Nothing is proved about the other crashes. | Vlasov uses moving lines of any length from three in related rules. We found no earlier condition on the two ends. |
| [When history runs backward](proofs/when_history_runs_backward.md) · [Lean](lean/EmergenceProofs/HistoryReversal.lean) | [FORMALLY VERIFIED] Under the stated reversible update, a history mirrors itself exactly when a state does not react or two consecutive states coincide. | The [review](../reports/negative_results/adversarial_review_lean_travelers.md) classifies this as classical. A mirror symmetry says nothing about typical mixing times. |

[OBSERVED] The [two-count comparison](../reports/daily/2027-01-01_exp071c_technical.md) and [conditional variance check](../reports/daily/2027-01-01_exp071d_technical.md) use the classical hypergeometric model for sampling without replacement. Count conservation fixes the totals. Uniform placement within a color is a separate hypothesis. Neither test establishes a mixing theorem.

[EXP-076](../reports/negative_results/adversarial_review_exp076.md) tested a pair on 39 closed sheets. [EXP-078](../reports/daily/2027-01-01_exp078_technical.md) changed the links themselves. Its prior-work section credits Ilachinski and Halpern for gliders leaving trails, Alonso-Sanz for links with memory, and earlier work on lattice gases and reversible graph dynamics. [OBSERVED] After the first walker was removed, all 49,102 crossing trials turned at the forecast times. The [review](../reports/negative_results/adversarial_review_exp078.md) withheld credit for mutual influence. The fixed-grid impossibility result does not cover this changing graph.

### Who grew surfaces from graphs before?

[Kelly, Trugenberger and Biancalana 2019](https://arxiv.org/abs/1901.09870) and the review [Trugenberger 2026](https://arxiv.org/abs/2512.17676) grow square surfaces from random graphs with hard conditions on links and squares. [Conrady 2010](https://arxiv.org/abs/1009.3195), [Chen and Plotkin 2012](https://arxiv.org/abs/1210.3372) and [Akara-pipattana, Chotibut and Evnin 2021](https://arxiv.org/abs/2102.11477) use local energies. [Gorsky and Valba 2021](https://arxiv.org/abs/2101.04072) find a first-order transition where Trugenberger reports a continuous one. Our growth law is a soft version of the first model. We add certified perfect closures and the list of shapes.

### What can symmetry predict?

[FORMALLY VERIFIED] [Tied shapes weigh inverse symmetry](proofs/tied_shapes_weigh_inverse_symmetry.md) · [Lean](lean/EmergenceProofs/ShapeCounting.lean). In a finite connected reversible chain with the stated rational weights, condition equilibrium on a set A of tied labeled graphs closed under relabeling. List each graph once. A shape G on n dots then has probability

$$
\Pr(G\mid A)=\frac{n!}{|A|\,|\mathrm{Aut}(G)|}.
$$

Here a symmetry is a relabeling that leaves the graph unchanged. The proof credits Harary and Palmer for labeled enumeration and points to Meng and colleagues on symmetry weights and Perry and colleagues on transitions between tied shapes. The counting argument and stationary distribution result are classical. Reachability, all labelings and equilibrium matter.

* **Exact count.** In the [480-dot bipartite census](../research/astra/A01/REPORT.md), Klein bottles account for 30 of 225 shape classes. They contribute 438 + 568 = 1,006 of the 1,258 units of **thin labeled weight**, about 80%. That denominator excludes compact and intermediate shapes. It counts weight, not a fraction of growth runs.
* **First closures.** [REFUTED] [EXP-077](../reports/negative_results/adversarial_review_exp077.md) tested 433 grown sheets. The shortest loops came close, yet the exact shape test rejected pure counting. The registered checks were too weak to catch this discrepancy.
* **Exits and returns.** [REFUTED] The [locked EXP-079 forecast](../experiments/EXP-079/GROWTH_LOCK.md) combined counting with measured exits. It failed at 64 dots. At 100 dots, 19 of 32 runs closed before the deadline. The [independent review](../reports/negative_results/adversarial_review_exp079.md) leaves that comparison with counting unresolved and retains the stationary path-reversal identity.

### How cold must a large sheet be?

[DERIVED] At fixed temperature the equilibrium share of perfect sheets is at most exp(−N(ln N − 1 − ln 3 − 5/T) + O(ln N)). The share of networks on surfaces with boundedly many handles [goes to zero too](../research/astra/valence/limit/PROOF.md). The mechanism is known. [Chen and Plotkin](https://doi.org/10.1103/PhysRevD.87.084011) derived a transition temperature proportional to 1/ln N in another model, and [Conrady](https://arxiv.org/abs/1009.3195) saw it fall. The proof uses [O'Neil's count](https://doi.org/10.1090/s0002-9904-1969-12393-1) of matrices and the theorem of [Norine, Seymour, Thomas and Wollan](https://doi.org/10.1016/j.jctb.2006.01.006) on minor-closed families. It extends the project's [earlier bound](proofs/flat_sheets_need_growing_beta.md). [OBSERVED] [Exact counts with integration](../research/astra/valence/limit/REPORT.md) place the balance at T = 0.5065, 0.4506, 0.4215 and 0.377 for 64, 100, 144 and 256 dots. The [review](../reports/negative_results/adversarial_review_session105.md) rejected a value for 400 dots. No Lean proof.

### How do flaws change the surface?

[OBSERVED] In [Notebook 99](../research/astra/valence/handles/REPORT.md), a specified rule for joining gaps among squares read 140 eligible networks as closed surfaces. At comparable handle count, flaws clustered in fewer large faces than in randomly damaged sheets. The [review](../reports/negative_results/adversarial_review_session99.md) notes related work by Kelly, Trugenberger and Biancalana. A different face rule sometimes gave a smaller count. A local change can create a handle. Slow healing remains possible. Lean checks arithmetic conditional on assumed identities here. The surface reading needs its own justification.

[DERIVED] For a single sign reversal the [general endpoint bound](../research/astra/valence/squares/PROOF.md) is 72.5. The minimum peak of 2687/36 holds [with only core deletions at reversal](../reports/negative_results/adversarial_review_session94.md) for all 56 starts on even sides from six. The [side-eight extension](../reports/negative_results/adversarial_review_session96.md) allows one new core link. The unrestricted minimum is [UNKNOWN].

## Earlier foundations by stage

The [original reference map](https://github.com/sfrnw/project-emergence/blob/db141b7a144a281bcafbc1701730531258e6bdf6/mathematics/FOUNDATIONAL_THEOREMS_MAP.md) preserves the full early bibliography, exploratory leads and historical labels. The references below identify which parts support the present claims. Background comparisons do not supply evidence checks. For the original numerical corrections see the [first cross-model review](../reports/negative_results/cross_model_audit_astra_week1.md).

### Metric · 3/4

* [FORMALLY VERIFIED] The [fair-bit proof](proofs/symmetric_binary_correlation_metric_theorem.md) and [Lean module](lean/EmergenceProofs/SymmetricBinaryMetric.lean) use disagreement on a common sample space. [Deza and Laurent](https://doi.org/10.1007/978-3-642-04295-9) give the Hamming and cut-metric background. Zero distance can identify two labels up to a sign. A biased AND example violates the triangle inequality for the proposed total-variation score by 5/27.
* [ESTABLISHED] The [tree correlation identity](derivations/ising_tree_distance_theorem.md) supplies a baseline. The [Kesten–Stigum comparison](https://doi.org/10.1214/aoap/1019487349) concerns reconstruction far down a tree. [OBSERVED] At depth six, [EXP-009c](../reports/negative_results/adversarial_review_session7.md) measured 0.108 bits for two branches, missing 0.05. A later depth-30 check was exploratory. [Long-memory errors](../reports/negative_results/adversarial_review_session19.md) still limit estimation from data.

### Space · 3/4

[DERIVED] [Pure edge substitution](proofs/pure_edge_confluent_nogo_theorem.md) limits one family of synchronous two-terminal rewrites. The degree argument tracks old vertices and the treewidth bound includes the edge between terminals. Orientation independence needs terminal symmetry. [Lean statements](lean/EmergenceProofs/PureEdgeNoGo.lean) · [Robertson and Seymour on graph minors](https://doi.org/10.1016/0095-8956(86)90030-4). The obstruction leaves other rewrite families open. [Growth at a fixed temperature](../reports/negative_results/adversarial_review_exp075.md) uses a different rule.

### Locality · 3/4

[DERIVED] A finite Rényi entropy matching four equal neighbors can still allow one neighbor more than a quarter of the weight. A finite entropy constraint alone does not force pairs to form. [Sinkhorn scaling](https://doi.org/10.1214/aoms/1177703591) supplies a normalization method. [OBSERVED] The [early fragmentation](../docs/notebook/007.html) depends on time and cutoff. The later [plaquette bounds](proofs/continuous_plaquette_locality_theorem.md) constrain square counts and link retention. [EXP-066c](../reports/negative_results/adversarial_review_exp066c.md) extended cool retention to 80 dots (`50.1%`, `rho_S = +0.436`) and closed `9/16` exact flat sheets locally at 48 and 64 dots while proving that memoryless local healing erases early links and distances (`16/16` paired drops). [DERIVED] The [flat-sheet local barrier note](proofs/flat_sheet_local_barrier_theorem.md) (`7` arithmetic and list-quantization identities `[FORMALLY VERIFIED]` in [FlatSheetLocalBarrier.lean](lean/EmergenceProofs/FlatSheetLocalBarrier.lean); graph incidence and 34-move torus checks in prose and tests) quantifies the stability gaps (`L2 >= 60`, `L3-add >= 4`, `L3-del = 6.5`, `LS >= 5.0` at `r = 7`).

### Time · 3/4

[FORMALLY VERIFIED] [Specified collision and reversal identities](lean/EmergenceProofs/CoordinateFreeReversibility.lean) and [Margolus line invariants](proofs/margolus_gas_line_invariants.md) concern particular updates. [Margolus](https://doi.org/10.1016/0167-2789(84)90252-5) and [Toffoli and Margolus](https://doi.org/10.1016/0167-2789(90)90185-R) provide the block-rule background. Reversibility alone implies neither monotone growth of coarse entropy nor sensitivity to one error. [EXP-071b](../reports/negative_results/adversarial_review_exp071b.md) tested a particular change of local directions on selected sheets.

### Objects · 3/4

[OBSERVED] Early Critters patches emitted tracks in both time directions in the [week-one replay](../reports/negative_results/cross_model_audit_astra_week1.md). [Detector repairs](../reports/verification/README.md) and [contact-relative tests](../reports/negative_results/adversarial_review_session23.md) limit claims about survival. A matching shape need not be the same individual. The traveler proofs above give sufficient conditions for particular motion.

### Scale · 2/4

The [spectrum of periodic grids](https://arxiv.org/abs/0806.2014) depends on the lengths of the sides. [EXP-083](../reports/daily/2027-01-01_exp083_technical.md) gives a finite example. A drop in the slope of the first eight modes can result from a change of proportions alone. The comparison with self-grown networks is empirical.

[EXP-084](../reports/daily/2027-01-02_exp084_technical.md) compared exact sheets and nearest distance distributions. The latter can select a different shape after one swap. The travel score detects lost square support, with no theorem identifying distant links or dimension.

The [review of Moving Links and Fixed Cells](../reports/negative_results/adversarial_review_paper15.md) accepts the builder construction under uniform local insertion and readout. The fixed-graph speed limit is standard. The geometric claims need stronger assumptions on local rings and strip periods. The draft remains under revision.

[Onsager](https://doi.org/10.1103/PhysRev.65.117), [Fortuin and Kasteleyn](https://doi.org/10.1016/0031-8914(72)90045-6) and [Wolff](https://doi.org/10.1103/PhysRevLett.62.361) supply grid benchmarks and methods. [OBSERVED] [Three grid rules](../reports/negative_results/adversarial_review_session20.md) gave similar exponents. [REFUTED] [EXP-085](../reports/negative_results/adversarial_review_exp085.md) tested unselected fixed-deadline scaling through `N = 256` (`1×` vs. `4×` cooling) and refuted all three gates (`H121a/b/c`: `OLS 0.315`, `144→256 0.261`, `flat 0.78`, `y = 0.76–0.79`). [DERIVED] + [FORMALLY VERIFIED] The [universal flat-2D distance floor](proofs/flat_surface_universal_distance_bound.md) ([FlatSurfaceDistanceBound.lean](lean/EmergenceProofs/FlatSurfaceDistanceBound.lean), 8 Lean statements; no new credited theorem) proves $9(\sum d)^2 \ge 2(N-1)^3$ and attained floors `5.6503` (`144`) and `7.5490` (`256`) across all flat square tori and Klein bottles of any aspect ratio or twist; `14/16` (`144`) and `12/12` (`256`) grown networks fell strictly below this floor, ruling out aspect-ratio confounding.

[DERIVED] + [FORMALLY VERIFIED] + [REFUTED] The [L1 curvature funnel note](proofs/l1_ricci_funnel_gap_theorem.md) ([L1RicciFunnelGap.lean](lean/EmergenceProofs/L1RicciFunnelGap.lean), 8 Lean statements; no new credited theorem) proves exact $4\times$ shallow-flaw amplification ($|\kappa|=1/4$) with unit-curvature and flat-manifold invariance (`16/3×` mixed degree-3/4 `L3`-deletion `[DERIVED]` / HiGHS LP verified). In [EXP-086](../reports/negative_results/adversarial_review_exp086.md), `L1` swept matched `L2` `8/8` on 256-dot flatness (`94.5% vs 79.7%`), eliminated all degree-5 hubs (`0/32`), and lifted OLS distance slope to `0.429`, yet failed all three gates (`0/3`) on a population-wide Weak-Neck Pinch Wall (`min-conductance Fiedler cut 2..14`, $\lambda_2 = 0.0464 = 0.305\times$ torus, `6/6` `NaN` spin crossings), bracketing `EXP-085`'s Shortcut-Torus Wall from the under-connected side.

### Reality · 1/4

[Ollivier's transport curvature](https://doi.org/10.1016/j.jfa.2008.11.001) compares neighborhoods. A [local energy identity](lean/EmergenceProofs/DiscreteEinsteinHilbert.lean) holds in the chosen model. [FORMALLY VERIFIED] [Paper XV](papers/paper_15_connected_q4_handle_and_crossed_stabilization.pdf) (`ConnectedQ4Handle.lean`, 10 statements; primal-dual graph certificate [check_connected_q4_graphs.py](../reports/verification/check_connected_q4_graphs.py)) closes Paper XIII's connected-sector gap via the connected $Q_4$-handle $C_{\mathrm{conn}}(N)$, proves the strictly tighter window $\gamma < Bt < \frac{2}{3}\gamma + 2\alpha_+$ (showing $(5,3,16,2/3)$ lies outside while $(5,3,16,1/2)$ lies inside), and separates $\alpha_+$ and $Bt$ additively on $A$ vs. $D^*$. [OBSERVED] The [equal-weight test](../reports/negative_results/adversarial_review_exp062e.md) found closer pairs at 36 and 48 dots; the [2×2 crossed follow-up](../reports/negative_results/adversarial_review_exp062f.md) separated averaging (binding, `17/18`) from positive-curvature stiffness (blocking `6/18 -> 0/18` spontaneous connected $Q_4-e$ handles, `18/18`), while refuting `H104c` (`107/108` active; one flat-torus freeze) and keeping `REALITY` at `1/4`. The [stronger comparison](../reports/negative_results/adversarial_review_exp062d.md) failed. [ANALOGY] Connections with [thermodynamic gravity](https://doi.org/10.1103/PhysRevLett.75.1260) motivate questions. No evidence here establishes a gravitational law or one common rule for space, time and matter.
