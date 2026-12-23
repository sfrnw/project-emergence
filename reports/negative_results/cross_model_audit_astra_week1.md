# Project Emergence | Week 1 independent senior referee report

**23 December 2026 · Sessions 1–7 · Cross-model audit · Decision requires major revision**

## 1. Executive ruling

**Keep the binary pseudometric theorem. Replace the pure-edge theorem with a narrower and stronger treewidth obstruction. Withdraw the claim of settled emergent space, time or particle laws.** The most informative positive results are finite-time sparse predictive couplings, reversible echo amplification, and correct Bayesian reconstruction on a supplied tree. None demonstrates a common coordinate-free substrate.

| Claim | Binding ruling |
|---|---|
| H009b | **Accept [DERIVED]** for joint fair bits, including the exact biased counterexample. No strict metric on labeled agents follows. |
| H019 | **Veto as written.** Accept bounded treewidth for *both* degree cases and the corrected degree recurrence. Specify terminal orientation, graph class, manifold criterion and spectral limit. |
| H026a/b, H028 | **[OBSERVED]** H026a at the stated stopping time. H026b misses its gate. **[REFUTED]** H028 for both implementations. Veto asymptotic logarithmic, square-root and exact clique-absorption laws alike. |
| H021a, H027, H030 | Accept the finite echo benchmark and conditional track counts. **Veto** an intrinsic arrow, a Liouville glider law and tested collision resistance. H030 remains unresolved. |
| H025, H029 | Both full registered conjunctions **miss**. Accept high-signal boundary separation and the BP implementation. The binary symmetric broadcast threshold is established theory. The simulations are finite-depth checks. |
| H015, H022 | Strong reconstruction and useful finite-size checks. Veto formal familywise error control and an exact universality claim. The registered majority slope misses. |
| Progress | 19/28 rounds to 68%. **Withdraw as a scientific completion score.** See Section 6 for a replacement evidence ledger and exact stage decisions. |

### What changes after Role 6

The Session 7 review appeared during this audit. It independently flags the coarsening transient, dead Life flips, duplicate tracks and binary depth-six miss. Credit those catches to both reviews. I disagree with its conversion of finite trajectories into impossibility or absorbing-state theorems, treatment of a failed endpoint as a clean asymptotic pass, and retention of Objects at 3/4. The following checks change the interpretation further.

* **One update disproves exact absorption.** Twenty perfect disconnected five-cliques acquire positive cross-clique weights. At N=100 after 160 epochs only 51.9% of vertices belong to isolated exact five-cliques on average. Counting all components as cliques is invalid.
* **A counterexample breaks the alleged UPGMA ceiling.** The project's own algorithm gives cophenetic Spearman 1 on exact ternary tree distances, with the same binary-resolution F1 limit as before.
* **A stronger negative control breaks the directional interpretation.** Rewinding from the Critters droplets produces 43 tracks versus 55 forward. In the entropy experiment the reverse direction also gains 0.320 bits/site. The low-entropy boundary condition selects an origin.
* **The graph proof has a false universal inequality.** Equal terminal degrees also fail to imply terminal exchange symmetry. The treewidth argument already supplies the obstruction without a spectral assertion.
* **The public FWER claim fails even under complete independence.** All ten independent-bit controls were assigned 35 spurious edges each. The same code forces connectivity by construction.
* Session 5 acknowledged a missed slope. The public summary highlights a different susceptibility. Five of 30 regenerated majority chains also fall below the advertised effective sample gate of 35.

### Evidence and reproducibility

I audited the local working tree, including uncommitted Session 7 suites, and both versions of the public files (Session 6 at bd3950c and Session 7 at 32e3b45, with concurrent working-tree edits). The checkout was active during review. The report distinguishes that snapshot from later work. I compared specifications to implementation and trial tables, read prior critiques, regenerated missing graphs in memory and ran independent diagnostics with `.\.venv\Scripts\python.exe`, Python 3.13.2, bytecode and pytest cache disabled. **58 tests passed in 54.23 s.** The three new tests check projection equivariance and torus squares, a depth-five BP contrast, and deterministic B/S replay. None tests the decisive scientific nulls below.

Reaggregating 003b, 007e, 008e, 008f and 009b from respectively 40, 180, 105, 120 and 168 trial rows matched their JSON numeric means and missingness. All 60 BP rows replayed. Summary agreement cannot establish validity. Specifications marked pre-registered are treated as the intended gates. The initially uncommitted files and provenance records do not independently establish a sealed pre-run timestamp. Extensions below are exploratory, including extra epochs, thresholds, matched controls and deeper BP. No experiment files, results, ledger or public pages were edited.

## 2. Proof audit by source line

### 2.1 `mathematics\proofs\symmetric_binary_correlation_metric_theorem.md`

| Lines | Finding |
|---|---|
| 1–9 | Accept with “pseudometric” throughout. One common joint law and exactly fair nondegenerate marginals matter. Separate pairwise datasets need not admit the coupling used below. |
| 13–14 | Correct. Affine spin conversion preserves Pearson correlation. Fairness gives zero means and unit variances. Agreement minus disagreement equals the spin product expectation. |
| 15–18 | Correct. The two sign choices are exhaustive. Twice the smaller mismatch probability equals one minus absolute correlation. Nonnegativity, symmetry and zero diagonal follow. |
| 19–20 | Correct, including ties at zero correlation. A simultaneous global sign assignment is unnecessary. |
| 21–24 | Correct event inclusion. If both signed links agree, the composite link agrees. Minimize over the endpoint sign after the union bound. Distinct indices may represent copies or complements. Quotient by almost-sure equality up to sign for a metric. |
| 26–28 | Correct. Fair margins force the two pairs of equal cells. Each cell differs from 1/4 by absolute correlation divided by four. Half the L1 sum gives TV equal to half the absolute correlation. |
| 30–32 | Correct as an existence statement. Replace “on asymmetric variables ... strictly violates” with “can violate.” For binary A,B the signed deviations are ±Cov(A,B), so TV is twice absolute covariance. Here Cov=4/27 on each incident link. The distances are 11/27, 11/27, 1. The deficit is **5/27** relative to the long side, or 5/22 relative to the short-side sum. |
| 34–38 | Restrict “strictly stronger” to the overlapping fair, nonnegative-correlation case. The extension covers arbitrary signs under fairness. Bias of at least one bit is necessary for binary failure under a common law, and is insufficient by itself. Independent biased bits give a counterexample to inevitability. Population fairness does not make an empirical history exactly balanced. |

Two details for EXP-001d. For biased self-comparisons the raw TV expression gives \(1-4p(1-p)=(2p-1)^2\). `distances.py` L170–171 explicitly overwrites this diagonal. That cannot fix the three-distinct-variable violation. For the biased AND, \(\rho_{12}=\rho_{23}=\sqrt{2/5}\), hence the other deficit is \(2\sqrt{2/5}-1=0.26491\), not 18.52%. The CSV measures mean **maximum** relative excess over ten triples plus cross-triples per seed, 0.184516 TV and 0.266871 correlation over 20 seeds. The TV ordered-triple violation rate is 0.000821, a different quantity. Five designated distances pass this sample. That alone certifies neither strict separation of identical agents nor universal metricity.

### 2.2 `mathematics\proofs\pure_edge_confluent_nogo_theorem.md`

| Lines | Finding |
|---|---|
| 1–7 | Require finite simple connected loopless H, distinct persistent terminals, fresh disjoint interiors, one copy per old edge and synchronous frozen generations. If “symmetric” means an automorphism exchanging a,b, say so. Equal degrees alone do not suffice. |
| 9–10, 19 | With fixed identifications, insertions commute within a generation, even when ab is retained. The induction begins at generation 1 for the schedule claim. This establishes order independence for the same batch. It says nothing about asynchronous rewriting of newly created edges, arbitrary orientations, or general rewrite confluence. |
| 11–12, 23 | Correct bound. Keep old bags as a scaffold. Attach each decomposition of H+ab by one tree edge between bags containing the terminal pair. Delete any artificial edges afterwards. Connectedness of each vertex's bags survives and width is bounded by the maximum. Adding one endpoint along the bag path to the other costs at most one. **No terminal degree hypothesis was used.** The pair need only be an interface, not always a separating cut. |
| 13, 23 | Unbounded square-grid minors are impossible by minor monotonicity and grid width. This rules out any target definition requiring those minors. Define that requirement or another proven width-divergence condition. “Any manifold-like limit” with unspecified convergence is too broad. The K4-minus-edge example works when the pendant terminals attach to the two missing-edge endpoints and an outside path restores the missing edge as a minor. |
| 13, 23, resistance | For unit resistors and degree-one terminals, a common terminal edge forces H=K2 by connectivity. Otherwise two distinct pendant bridges carry the full unit current. Their energy is 2 even if the inner neighbors coincide. Thus \(r=2+R_{\rm core}\ge2\). Deleting the *old* edge is already allowed. No nontrivial simple unweighted counterexample exists in this class. |
| 13, 23, spectral step | The assertion “resistance-volume scaling gives exact spectral dimension” skips the definition, diffusion, boundary and limiting argument. Terminal resistance and total volume give commute-time scaling, not automatically a pointwise heat-kernel theorem. Veto the unqualified derivation. A repair for one precise convention follows below. |
| 14–16, 20–22, 24 | The recurrence and birth-cohort formula are correct with equal incidences. **L15 is false.** Take seed \(P_3\) and a diamond with terminal degrees 2. An original leaf has degree \(2^g\), below \(2\cdot2^g\). Use \(\deg_0(v)\ge1\) for each vertex and \(\Delta_g\ge\Delta_0d_H^g\) for the maximum. A fixed bound on initial cohort degrees supplies the matching big-O. Even equality of the maximum with the seed formula is too strong if an interior vertex has larger birth degree than the scaled seed maximum. Exponential levels alone do not prove a continuous power law or any specified CV threshold. |
| 26–30 | The final CSV rows agree for C01/C04/C05 respectively at sizes 4096/2732/1460, maxima 2/64/128, CV 0/1.155/2.031 and fitted dimensions 0.998/1.924/2.764. Exact schedule isomorphism was checked at **64/44/56** vertices, generations 4/2/3. Do not imply those checks ran at final size. C05 stops below the specification's 2188. |
| 32–33 | Veto “must match overlapping patterns.” A successful construction would have to escape the bounded-interface argument. Cross-copy identifications, global changes of adjacency or other operations outside the class are logically possible. Overlap is neither proved necessary nor sufficient. R05/R07/W01 fitted schedule ranges are 1.800/6.398/4.539 at N=1024. They are estimator differences on three schedules, with some diameters only 2–3. |

**Orientation witness.** Use the path a–x–y–b with an extra leaf at x. Both terminals have degree one. Replace both edges of a three-vertex path, orienting a toward the center on both, then away on both. The two degree-three vertices are distance two in the first graph and four in the second. Even a common degree recurrence allows nonisomorphic outputs.

**Scope beyond the statement.** With unequal terminal degrees the contribution is \(n_a(v)d_a+n_b(v)d_b\) where the counts refer to oriented incidences. A terminal of degree one can protect a chosen old vertex. Multiplication by the minimum degree gives a lower bound when both are at least two. The width proof still applies. Distinct labeled parallel edges with multiplicities retained admit the same incidence argument and underlying simple width bound. Merging them can destroy the recurrence, as two parallel ab edges simplified to one illustrate. Loops, endpoint contractions, weighted conductances and external shortcut edges need separate hypotheses. An old edge kept alongside a longer path changes the **effective motif** and raises terminal degrees. Arbitrary edge deletion only lowers treewidth of a given supergraph but may destroy degree, connectivity or resistance assumptions.

**A route to a valid spectral claim.** Define a finite-size integrated density exponent for the unweighted combinatorial Laplacian, normalized by number of vertices, in the intermediate range \(1\ll k\ll g\), with nontrivial degree-one motifs. A depth-k edge cell has \(\Theta(m^k)\) vertices and terminal resistance \(r^k\) by network reduction. Its resistance diameter is \(O(r^k)\). Indeed every point can reach a top terminal through successively coarser skeletons with a bounded number of depth-j terminal crossings at each j, costing at most \(C\sum_{j<k}r^j\) in the resistance metric. Extra connections only lower resistance.

* On each cell impose one zero-mean condition. The resistance inequality bounds the square of the oscillation by resistance diameter times cell energy. Summing gives \(\|f\|^2\le C(mr)^k E(f)\) on that subspace. At most one eigenvalue per cell lies below a sufficiently small constant times \((mr)^{-k}\).
* For the opposite bound set the two terminals to zero and choose an interior skeleton vertex at value one. On a fixed finer skeleton put an entire subcell at one by choosing an edge with both endpoints interior (subdivide once more if needed), then harmonically extend on every remaining subcell. Energy is \(O(r^{-k})\), squared norm \(\Omega(m^k)\). One such function per cell gives disjoint interiors with additive energy. Min–max supplies the reverse count at a larger constant.
* There are \(|E_0|m^{g-k}\) cells. Shifting k by a bounded amount absorbs the constants, giving normalized counts of order \(m^{-k}\) near \((mr)^{-k}\). This yields \(d_S=2\log m/\log(mr)<2\) **in this exponent sense**, allowing bounded scale oscillations. Bounded degrees give equivalent Rayleigh estimates for normalized diffusion. For a path \(r=m\), otherwise a shortest path uses fewer than m edges and \(r<m\). A rooted infinite-graph return law still needs its own statement and proof.

**Replacement headline [DERIVED].** Fixed finite two-terminal edge substitution with fresh interiors has uniformly bounded treewidth. For equal terminal degree d the original degrees multiply by \(d^g\). This alone suffices for the stated grid-minor obstruction.

## 3. Locality and dimension

### 3.1 What EXP-008e actually established

`run_exp008e.py` L45–63 clips, rescales rows and symmetrizes 80 times, then clips again. It enforces symmetry, zero diagonal and the absolute box. The last clip can leave a row deficit. No objective or convergence certificate makes this an exact projection onto the scaled doubly stochastic polytope. In the 008f replay the largest final absolute row error at N=36 was **0.007673** against capacity 0.85, and the maximum normalized share **0.25228**. This does not erase the empirical anti-dimer effect. It does invalidate exact normalization. The positive floor in the adaptive box modes makes the underlying weighted support complete. “Disconnected” below always means after thresholding.

The inherited `active_edge_set` uses \(W_{ij}>0.08\,\overline{\sum_j W_{ij}}\). Effective degree is mean row perplexity. Jaccard compares only the final two edge sets. The evaluation uses fresh Glauber histories, 1200/3000 train/test frames in e and 1000/2000 in f, with adjacent-frame pairs and thinning by two sweeps. The cross-entropy gain compares predicting a spin from its previous state and the sum of its top four neighbors against four random neighbors. It measures predictive coupling in a simulator **driven by that same W**. This is a legitimate generalization check for the prediction task. It does not distinguish a lattice from a clique, and a frame transition spans two sweeps. The MI ratio is a fresh same-time contrast. A single random set per node, serial dependence and adaptive selection among rules limit precision.

I replayed `run_exp008e_trial` with 35 epochs, capacity .85 and fixed subtraction .008. The first row is the registered table. The other rows are independent checks of the reviewer's extension with seeds 0–7.

| N | H026a passes | LCC fraction | Diameter | Effective degree | CE gain, bits |
|---:|---:|---:|---:|---:|---:|
|36|12/15|.9685|6.000|4.528|.02223|
|64|8/8|1.000|6.125|4.411|.01768|
|100|8/8|1.000|6.750|4.362|.01571|

H026a hits exactly 80% at 36, with approximate Wilson 95% interval 0.55–0.93 for a fixed rule. H026b reaches 9/15. At 36 the random regular control passes H026a 14/15 and the torus 15/15. The gate measures sparse predictability. Neither a diameter cutoff of six nor these three means identify a growth law. I do not reproduce the earlier 6.50 endpoint under the defaults above. The public .0222 belongs to N=36 alone. Equivariance of a matrix operation does not test the entire stochastic pipeline or label-dependent tie breaking in top-four selection.

### 3.2 EXP-008f replay and stress tests

I loaded `run_exp008f_trial` with `runpy` and captured W at entry to `evaluate_oos_scaling` without changing training. All eight seeds per size reproduced the stored diameter, ASPL and effective degree for MI, strong plaquette and both static controls at N=36,64,100. No edge matrices were archived. The generated matrices were regenerated from code and seeds. I extended the same protocol to N=144 for MI and controls, then continued MI to epoch 160 at all four sizes.

The f baseline changes shrinkage to \(0.28(0.85)/(N-1)\), noise amplitude to \(0.002(36/N)\), seeds and epoch count. The floor, sample budget of 500 per epoch, nonlinear drive normalization and fixed fractional activity threshold do not all scale with N. Attributing the entire difference to shrinkage requires a matched ablation.

**Active largest component at epoch 40.** Q is NetworkX Louvain modularity with seed 0. B and A are mean counts of bridges and articulation vertices. K4+ and K5+ are fractions of LCC vertices in a clique at least that large, using maximal cliques. Mass is the fraction of total W on active edges over the whole graph.

|N|LCC/N|diameter|ASPL|Q|B|A|K4+|K5+|planar LCC|mass|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|36|.965|5.875|3.078|.605|.125|.250|.656|.128|0/8|.972|
|64|.971|8.875|4.133|.703|.750|1.625|.654|.245|0/8|.943|
|100|.969|9.750|4.776|.722|.625|1.625|.505|.096|0/8|.865|
|144|.176|16.000|6.319|.597|22.375|18.375|0|0|8/8|.293|

The first three sizes are highly clustered and modular. At N=100 the torus and random control have Q=.557 and .482. Neither has a bridge. None of the 24 MI Louvain quotients at the first three sizes was a tree. A literal chain of modules is a poor description too. Nonplanarity alone is weak evidence since the torus control also fails planarity. At 144 the active graph has changed regime. Its largest component ranges from 10 to 45 of 144 vertices, and four of eight largest components are trees. Fitting that conditional diameter as a fourth whole-system point would be misleading.

**Scaling.** The log–log slopes of the three reported means are correct, .50626 and .43411. Adjacent slopes change from .717 to .211 for diameter and .512 to .324 for ASPL. A paired seed-index bootstrap (20,000 draws, NumPy seed 42, diameter then ASPL) gives descriptive 95% intervals [.429,.598] and [.342,.523]. They omit model choice, stopping time, threshold selection and finite-size bias. Three sizes give one residual degree of freedom. Diameter 13 on one N=64 seed matters. Torus slopes .500/.482 and random regular .224/.288 are finite-window comparators. No asymptotic power or logarithm follows. Reapplying e's numerical H026a gates to f gives **6/8, 5/8, 0/8**. Mean effective degree rises 4.61 → 5.10 → 6.29 → 30.26.

**Threshold sensitivity.** At N=100, thresholds .04/.08/.12 give mean diameter 7.25/9.75/12.625 and ASPL 3.76/4.78/5.52. At 144 their LCC fractions are .997/.176/.054. Calling the thresholded backbone the geometry requires a separate physical justification.

**Spectral check.** For normalized Laplacian eigenvalues including zero I used the exact finite heat-trace slope
\[
d_{\rm eff}(t)=2t\frac{\sum_i\lambda_i e^{-t\lambda_i}}{\sum_i e^{-t\lambda_i}}.
\]
Each entry lists means at t=2,4,8,16. Active uses the unweighted LCC. Weighted uses all vertices with \(I-D^{-1/2}WD^{-1/2}\).

|N|Active MI|Weighted MI|Torus|
|---:|---|---|---|
|36|1.91, 1.59, 1.33, 1.13|1.89, 1.52, 1.28, 1.10|2.21, 2.39, 1.80, .57|
|64|1.90, 1.52, 1.31, 1.40|1.92, 1.51, 1.32, 1.44|2.21, 2.42, 2.15, 1.53|
|100|1.89, 1.64, 1.56, 1.73|2.12, 1.99, 1.94, 1.95|2.21, 2.42, 2.18, 1.96|
|144|1.17, 1.01, .92, .86|3.30, 4.87, 2.30, .05|2.21, 2.42, 2.18, 2.06|

The weighted N=100 curve genuinely resembles dimension two over a short interval. Omitting it would bias the audit. It fails to persist at 144. The random regular N=100 curve is 2.28, 2.89, 3.06, 1.56. Window selection alone can yield attractive values. None of these finite slopes proves a fractal dimension.

**Continuing the same trajectories is decisive.** Mean active LCC fractions by epoch, all eight seeds per row.

|N|40|80|120|160|
|---:|---:|---:|---:|---:|
|36|.965|.948|.948|.878|
|64|.971|.668|.572|.521|
|100|.969|.644|.310|.239|
|144|.176|.944|.549|.305|

At 100 clustering rises .466 → .771 → .901 → .935. Counting an isolated K5 only when a connected component has five vertices and ten edges yields **.625, 5.875, 9.5, 10.375 components/run**. The Session 7 table's 17.7 detached K5s at 120 exceeds its own 15.3 components/run. Clique subgraphs can overlap and have outgoing edges. The discrepancy cannot be repaired by quoting 17.7 as detached. Different seed subsets can explain differences in LCC means. Finite coarsening is strongly supported. Eventual fate remains open.

**Direct veto of the generalized absorbing-state law.** Start with \(W=.85(I_{20}\otimes(J_5-I_5))/4\). Run `_weighted_glauber_numba(W,80,500,2,100)` and one unchanged f MI update at N=100. Maximum cross-clique weight becomes **.005169**, total directed cross mass **.15156**. Even without sampling noise the positive floor and finite rescaling forbid exact zero off-block weights. This check disproves exact matrix absorption. It does not show that a thresholded clique must later reconnect. The ideal deterministic uniform matrix is itself invariant under a uniform population drive by symmetry. A size cap alone proves only that a saturated isolated regular component must have at least k+1 vertices, with equality forcing a clique under exact budgets. It does not prove selection, uniqueness, convergence or treatment of remainders.

### 3.3 Plaquettes and Rényi entropy

H028 names the **two plaquette modes only**. Mild LCC fractions .955/.205/.020 and strong .295/.115/.081 suffice to refute the conjunction. Strong effective degree is 15.05/29.36/45.59 and CE .00466/.00150/.00038. There is no connected sparse lattice. Some individual gates pass, including low clustering. In the strong replay **zero of 24 graphs contained an exact K4,4 component or cube component**. All nontrivial components were bipartite. The only eight-vertex component had seven edges. At 36 there were components of orders 24,12,22,14 with 97,36,114,49 edges respectively. Some are complete bipartite and many are not. At 100 the threshold discards most mass. K4,4 has degree four and 16 edges, the ordinary cube degree three and 12 edges. They are distinct graphs.

`squares_per_edge` counts simple squares through each edge correctly, including chorded ones. A complete bipartite graph contributes \((a-1)(b-1)\) per edge, versus two for the tested square tori. Rewarding completion cannot identify surface incidence. The implementation uses clipped, normalized, approximately nonbacktracking P³, not raw P³. For row-normalized asymmetric P the exact overlap correction inside the parentheses is \(P_{ij}P_{ji}\), not \(P_{ij}^2\). This is a small error when row sums nearly match. There is no proof that every square incentive must fail.

**Precise entropy statement.** For a row with M=N−1 possible neighbors take one probability x and M−1 equal residual probabilities. For every finite **positive** order α, entropy decreases continuously from \(\log M\) at \(1/M\) to zero at 1. At x=1/4 and M>4 the nonuniform full-support row has \(H_\alpha>H_\infty=\log4\). Thus some x>1/4 meets \(H_\alpha=\log4\). Pair rows along a perfect matching for even N to satisfy symmetry too. At N=36, \(x^2+(1-x)^2/34=1/4\) gives **x=.492362**. This proves an existential violation of the exact quarter-share bound. Order zero is a support count and requires separate treatment.

It does **not** prove severe dimers at every order. For α>1, \(x\le4^{1/\alpha-1}\), so α=8 already forces x≤.29731, below the .30 gate. Extra constraints can enforce a cap as well. Conversely a cap allows four strong partners or even no active edges in a diffuse row. An active dimer is still possible. At N=36 put .25 on a perfect matching and .75/34 on every remaining neighbor. Every row satisfies the cap exactly and the .08 graph consists entirely of pairs. In `row_renyi2_homeostasis` the target precedes symmetrization, blending and Sinkhorn normalization. Actual 15-run means are **.4534 top share and 4.6328 collision degree**, with 0/15 H026a. The often quoted .4888 and 4.045 are extremes. This experiment does not isolate an exact entropy constraint or prove a universal four-way classification.

## 4. Reversibility, entropy and persistent objects

### 4.1 EXP-003b

`reversible_ca.py` L12–70 and 73–111 implement the correct block permutation and alternating partitions on even tori. At count two all six words are fixed. Complement elsewhere, rotating the three-particle input by 180 degrees, maps count k to 4−k. The inverse rotates the one-particle input instead. I enumerated all 16 inputs, obtained 16 distinct outputs and exact inverse recovery. This agrees with [Toffoli and Margolus, Cellular Automata Machines, Critters rule](https://people.csail.mit.edu/nhm/cam-book.pdf#page=141). Critters conserves count every **two** steps, complementing it on odd steps. Gas preserves count each step. Phase belongs to the reversible description.

I reran 20 seeds per rule at L=64. The exact rewind equals the full forward history reversed, and the 1,640 saved trajectory rows give mirror-symmetric exact entropy traces. The protocol is **100 forward + 100 back**, with a center flip at the turnaround for the damaged branch. Recomputed mean ± sample SD across seeds follows.

|Rule|Hamming after rewind|Perturbed echo ΔS, bits/site|Forward ΔS|Backward ΔS from same initial state|
|---|---:|---:|---:|---:|
|Critters|.26514 ± .00630|.34494 ± .00837|.31694|.31972|
|Gas|.06416 ± .01037|.003234 ± .001925|.12957|.12752|

H021a passes its mean endpoints. **106.7×** is the ratio of mean entropy residuals, sensitive to the small gas denominator. Hamming amplification is **4.13×**. One bit changes the count sector. Include a count-preserving swap and spatially randomized sites before generalizing. Sensitivity over 100 updates is evidence of damage spreading, not a proof of chaos.

The 4×4 occupancy log multiplicity is an explicitly chosen coarse observable. A localized patch with 819 occupied sites, a fixed partition and synchronous time are supplied. Uniform fixed-count controls reach about .5525 bits/site. Microscopic ensemble entropy is preserved under a bijection. The reverse-direction control used inverse passes starting at index −1. Comparable entropy increase in both directions defeats an intrinsic time orientation. The code at L215 allows radius t+1. I directly tested the stronger periodic Chebyshev bound **radius ≤ t** for the 40 histories over 60 steps. No violation occurred. Each updated site only depends on its current 2×2 block, so the cone is imposed by the lattice rule. The fitted last-valid-time front speed is not an independent derivation of causality.

### 4.2 EXP-007e and the causal test

Explicit B/S masks fix the previous random-rule replay problem. The inherited `EXP-007d\run_exp007d.py` tracker greedily links 8-connected components of sizes 3–20 with size change ≤1 and centroid jump ≤3.2 at stride four. Seven samples span **24** elapsed steps, not 28. Low size variance, net displacement ≥8 and straightness ≥.85 are candidate criteria. They do not prove rigid translation, recurrence, identity across collisions or soliton behavior. Taking the better of phases 40 and 42 favors larger counts. A straightness of .9955 is conditional on a selection threshold.

`run_exp007e.py` L69–83 splits an already truncated `(gliders[:2] + pers[:2])[:3]` list. Gliders are persistent tracks too. The same dictionary can occupy two slots. Counts of all candidates and the perturbation sample have different denominators. L108–142 skips insufficient follow-up, checks foreground only on the unperturbed endpoint and requires an unperturbed object near the extrapolated location. That object may have changed identity. The track classification itself uses future frames. L144–168 scores the best final overlap with one reference, then shifts the reference by a random torus translation. A shift may be zero or land on occupied cells. This is a chance-overlap control, not an empty-site or matched-damage control.

The specified Euclidean or Manhattan r=3 intervention is missing. L123–129 rounds **both** centroid coordinates after adding three, with a fallback row shift. Before rounding this is Euclidean \(\sqrt{18}\) or Manhattan 6. It is not direction-relative and does not guarantee background in general.

**Replay of the headline vacuum-droplet rows.** For seeds 0–14 I regenerated each 64² history with the original generator, retained the exact eligibility test, deduplicated by track identity within seed and compared the full perturbed and reference trajectories. I propagated a Boolean dependence mask from the flipped cell by Moore dilation or the actual alternating Margolus blocks. A structural hit means that this mask intersects the final reference cell set. An actual endpoint hit means that a reference cell differs in the paired dynamics.

|Rule|Eligible entries / distinct tracks / seeds|Published seed mean|Distinct IoU passes|Structural hits|Damage gone at step 1|Actual endpoint hits|
|---|---:|---:|---:|---:|---:|---:|
|Critters|32 / 25 / 13|.9231|23/25|25/25|0/25|3/25|
|Life|6 / 5 / 5|1.000|5/5|5/5|5/5|0/5|
|HighLife|7 / 6 / 5|1.000|6/6|6/6|6/6|0/6|

**Answer to the light-cone question.** Every tested flip can reach the target by step 20 in the dependency graph. All Life and HighLife droplet replays become globally identical after one step. Their successes are trivial. Critters cannot erase a difference under bijective evolution. For **21/25** distinct trials the entire XOR history through step 20 matches the XOR of a single isolated flip in vacuum at the same position and phase. In 22/25 the endpoint object is exactly unchanged. Seeds 1, 3 and 10 have differences on the target, with only seed 3 passing IoU. Seed 12 has a non-isolated damage trace but unchanged target. Endpoint damage is a conservative diagnostic, not a complete detector of transient interactions. Conditioning on final damage biases survival downward. Do not treat 1/3 as an unbiased collision-survival probability.

The published Critters .9231 is a mean over 13 nonmissing seeds. Entry pooling gives 30/32=.9375. Deduplication gives .92. Role 6's 84–92% mixes different rules, regimes and definitions of contact. The review's separate in-path table gives 2 passes among 56 entries pooled, including 1/6 on HighLife soup. This cannot support a universal “95%+ destruction” statement. IoU failure does not prove destruction and those intervention rows are absent from the trial CSV.

Static soup means .4643/.4643/.3125 for Life/HighLife/Critters use 14/14/8 contributing seeds out of 15 each. Random B/S achieves .3333 on only three contributing soup seeds. Static survival can arise from inert occupancy. The numerical margins against translated nulls pass where evaluable. The universal null gate cannot be certified on missing tests. In 007d **97/180** rows have an evaluable translated null, not 180/180. In 007e the two null columns have 31 and 76 nonmissing rows respectively. Missing means untested. Zero mobile detections on the 90 designated null runs is real. Even under a homogeneous independent-binomial interpretation the one-sided 95% upper risk is about 3.3%, and these nulls are heterogeneous.

### 4.3 The proposed Liouville law

007d records 3.733 versus zero, with conditional straightness .98994. 007e gives 55/15=3.667 versus zero, with conditional straightness .99550 approximately. The droplet uses a 16² half-filled region on 64² for 240 steps, expected global density .03125. The soup uses 48² at .12 for 220 steps. Collision rates, occupied mass, horizon, local density, torus wraparound and detectability all change.

I randomly permuted the exact bits of each 007e droplet using its generator immediately after initialization, retaining grid, mass, phase and duration. **0/15** matched uniform runs produced a detected glider. The contrast survives this useful control. Applying the same tracker to 240 inverse steps from each droplet gives **43/15=2.867**. There is substantial radiation in both directions. Counts may also include repeated track segments. These are paired exploratory checks.

Liouville reasoning preserves the uniform measure on a finite state space, and the two-step rule permutes each count sector. It does not force the probability of a structured event to vanish. A full-support Bernoulli soup gives positive probability even to the specific droplet configurations that produce tracks. Invariance constrains the distribution, not the absence of fluctuations. **Keep [OBSERVED] initial-condition dependence of track yield. Veto a necessary Past-Hypothesis law, equilibrium impossibility and a preferred direction of time.**

## 5. Boundary inference, stitching and critical scaling

### 5.1 EXP-009b

The generator calls `nx.balanced_tree`. This is a rooted p-ary finite sector, with root degree p and internal degree p+1. Equal-depth leaves have a prefix hierarchy. Describing this as a p-adic model is reasonable with scope. Reconstructing a planted tree is distinct from deriving a bulk, unique p-adic geometry or holographic dynamics.

On a free zero-field tree, independent edge signs with mean \(\theta=\tanh\beta\) give \(\rho_{ij}=\theta^{d(i,j)}\). Thus the population negative log is just the tree path length times \(-\log\theta\) at **every** finite positive β. Equal-depth leaves are ultrametric. The most distant leaf signal is \(\theta^{2h}\). Sampling near zero introduces error of order \(1/\sqrt{T_{\rm eff}}\), absolute-value bias and amplified log errors. The indicator \(\theta^{2h}\sqrt{T_{\rm eff}}\) is a useful scale, not a sharp universal cutoff. Wolff histories are not certified independent for each product statistic. `distances.py` floors absolute correlations at \(10^{-4}\), capping the reported distance at **9.21034**. Withdraw “unbounded” for the estimator.

At β=1.20 the eight-seed means and sample SDs are as follows. The ultrametric statistic tolerates 10% discrepancy in the two largest sides of 3,000 sampled triples. The δ column is twice the sampled mean four-point half-gap divided by observed diameter, not the worst-case Gromov constant.

|System|Ultra fraction|Relative δ|Cophenetic Spearman|Clade recall / F1|
|---|---:|---:|---:|---:|
|p=2, h=5|.9011 ± .0312|.0430 ± .0016|.9911|1 / 1|
|p=3, h=3|.9813 ± .0120|.0292 ± .0028|.8587|1 / .64865|
|32-ring|.2282 ± .0127|.1545 ± .0042|.6311|inapplicable|

This separation is persuasive for those systems. The grid was tested at .25/.35/.42, never at 1.20. The H025 conjunction misses at binary β=1.05 (.7422<.75 and .0604>.06), ternary cophenetic .8587<.95, and grid β=.42 (.0882<.11). Binary recall already equals one at .70, below the root threshold. Sampled triples are dependent within a run.

**Tie audit.** I fed the true ternary h=3 leaf distance submatrix directly to `eval_logcorr_boundary`. Average linkage returned cophenetic Spearman **1.000**, recall 1 and F1 **24/37**. Equal merge heights are allowed in a binary representation. With distinct noisy merge heights, ties in the true distances split, explaining the repeated .8587. That is not an unconditional mathematical ceiling. The binary output has 25 nontrivial clades versus 12 true, so the F1 cap for that output convention is real.

### 5.2 EXP-009c

L21–37 correctly sample a fair root and independent flips with keep probability \((1+\theta)/2\). The likelihood contribution from child magnetization m for parent sign s is proportional to \(1+s\theta m\). Conditional independence adds half log-likelihood ratios, hence
\[
m_{\rm parent}=\tanh\left(\sum_j\operatorname{atanh}(\theta m_j)\right).
\]
L39–45 group siblings correctly. The leaves start at observed ±1. L47–56 correctly estimate \(1-E[h_2((1+m)/2)]\) and sample MAP accuracy with random ties. The posterior recursion is exact. The averages have Monte Carlo error. L58–73 give the exact best **single-leaf** MI \(1-h_2((1+\theta^h)/2)\), a lower bound on full boundary information. The denominator floor distorts very deep ratios.

At β=.78 the products \(p\theta^2\) are .852052 and 1.278078. The thresholds .881374 and .658479 are correct. For this symmetric binary channel the strict subcritical and supercritical limits follow from [Evans, Kenyon, Peres and Schulman, Broadcasting on Trees and the Ising Model, Theorem 1.1](https://users.cms.caltech.edu/~schulman/Papers/evansKPS00Ising.pdf#page=4). The cited theory supplies the asymptotic conclusion. A fixed β comparison between two branchings is not a measurement of a critical point.

|p|Stored MI h=2,3,4,5,6 in bits|h=6 MAP|Gate|
|---:|---|---:|---|
|2|.34467, .24037, .17789, .14235, .10848|.66925|Monotone MI, misses ≤.05 and ≤.62|
|3|.54147, .46231, .42544, .38358, .37143|.80125|Passes numerical thresholds, single leaf .00432, ratio 86.04|

**Independent depth extension.** I propagated aligned magnetizations with true spin absorbed into the sign. Start with ones at the leaves, multiply each child by an independent edge sign, then apply the above update. Each row uses 4,000 independently generated complete trees per branching, in batches of 32 with generator seed 20261223+100p+h. MI error is one Monte Carlo SE. Accuracy uses the lower-variance posterior expectation \(E[(1+|m|)/2]\).

|h|p=2 MI ± SE|Accuracy|p=3 MI ± SE|Accuracy|
|---:|---:|---:|---:|---:|
|6|.11198 ± .00187|.6620|.36899 ± .00440|.7988|
|8|.07044 ± .00128|.6278|.34005 ± .00431|.7850|
|10|.04730 ± .00089|.6044|.32228 ± .00417|.7773|
|12|.03277 ± .00065|.5869|.32868 ± .00412|.7818|

The small ternary uptick is compatible with sampling variation. True information cannot increase with depth by data processing. Passing later cannot rescue the h=6 endpoint.

**Depth 30 provenance.** The runner L82–92 and local CSV stop at 6. Role 6's h=30 numbers come from a finite resampled population. I independently used 8 populations of 50,000 aligned messages, 30 rounds, resampling p children with replacement per parent, seeds 43300+100p+i for i=0…7. Mean MI ± between-population SD was **.001626 ± .000061** and **.31088 ± .00204**, posterior accuracies .5190/.7727. The published .0016/.308 and .772 are plausible exploratory estimates. The recursion in law is exact, finite population dynamics approximate. The single-leaf h=30 value from a stable log1p evaluation is **5.511×10⁻¹²**, not 6.14×10⁻¹². The >10¹⁰ ratio is plausible but largely reflects a vanishing denominator. A ratio between successive binary MI values approaching zero is unsupported, and differs from MI itself tending to zero.

### 5.3 EXP-001d precision stitching

The high scores are real for the tested connected ferromagnetic graph families at β=.30. Each cell below gives mean edge F1 / stitched distance Spearman / marginal NVI Spearman.

|Family|N=144, eight seeds|N=256, five seeds|
|---|---|---|
|Lattice|.99976 / .99808 / .52333|1 / 1 / .39183|
|Tree|.99826 / .98794 / .11618|.99961 / .99567 / .08103|
|Regular|.99957 / .99783 / .57754|1 / 1 / .47793|
|Erdős–Rényi|.98559 / .95543 / .64061|.99847 / .99353 / .61416|

Only **15/20** size-256 trials achieve exact edge sets. Both primary accuracy thresholds pass at the family-mean level. The specification's direct NVI <.35 lattice prediction fails at both sizes. All five tree mean spin lag-one correlations (.185–.197) exceed the .12 protocol target. The observation budget and cluster updates change together across sizes, so this is not constant-budget scaling.

L46–60 estimates ridge inverse-covariance partial correlations. They are neither conditional mutual information nor a general conditional-independence oracle for binary interactions. L63–87 uses the maximum over three independently column-shuffled histories times 1.05. Shuffling breaks temporal dependence. Even under exchangeability the smallest ordinary plus-one permutation p-value is 1/4. The multiplier supplies no stated error guarantee, and global-null calibration does not establish strong familywise control under partial alternatives.

Worse, a maximum spanning tree adds N−1 edges regardless of evidence, followed by thresholded extras. The shortest-path utility counts unweighted hops. With ten independent 1500×36 fair-bit matrices the function produced **35 edges in every run**. Thus on the edgeless global null the final procedure has familywise false-positive probability one, by construction. A connectivity prior is legitimate if declared. Describe this as **MST plus shuffled-threshold precision reconstruction [OBSERVED]**, report forced versus selected edges, and reserve FWER language for a calibrated procedure allowing abstention.

### 5.4 EXP-006c and associated scale claims

`run_exp006c.py` L48–85 implements asynchronous random-site majority updates with random ties and noise .075. Lines 143–203 fit \(L^2\operatorname{Var}(|m|)\) using four log means. The archived and recomputed slope **1.951389** exceeds the registered upper limit 1.95. R²=.99864 and residual SE=.0510 with two residual degrees of freedom. This tiny miss fails the hard rule without statistically disproving Ising-like scaling. Even a naive residual-only 95% t interval is about [1.73,2.17]. Seed-level uncertainty and finite-size corrections matter.

|L|Seeds|Binder mean ± stored SD|Mean effective count|Minimum regenerated count|
|---:|---:|---:|---:|---:|
|12|8|.61633 ± .00565|119.33|76.41|
|16|8|.60842 ± .01545|70.23|24.13|
|24|8|.60810 ± .01294|61.18|21.81|
|32|6|.60842 ± .01438|49.18|18.24|

The effective-count gate passes by size mean only. Lines 25–39 stop at the first nonpositive sample autocorrelation or a cutoff. This is a heuristic on absolute magnetization. It cannot certify equilibration of a slow mode or eliminate burn-in bias. SD uses population normalization. The .25 disordered control has one chain, U=.06555. A zero stored SD there is a placeholder.

The Session 5 follow-up **1.726** refers to \(L^2\langle m^2\rangle\) with a different design. Applying that statistic to the actual regenerated four-size chains gives **1.74735**. Either is exploratory relative to the registered observable. EXP-006b Wolff gives 1.77649 and Binder .60782–.61084. Majority .6081–.6084 omits L=12. The data are compatible with the approximate .6107 reference for the specified geometry. “Exact” and “locked” overstate the precision. Boundary conditions and observable definition matter, as discussed in [Selke, Critical Binder cumulant of two-dimensional Ising models](https://arxiv.org/abs/cond-mat/0603411).

L88–133 correctly normalizes both discrete models by finite sums on integers 4 through floor(.35N), equivalent to a zeta difference for the power law. Optimization is numerical. L207–233 pool clusters over frames and seeds. Critical fitted exponents are 2.176/2.175/2.143/2.143, KS .01318/.00928/.01073/.00878, log-likelihood differences per retained cluster +.189/+.304/+.429/+.508. The disordered L=32 control gives KS .04965 and −.007883. This is a model preference on that support, not a significance test. Nested clusters within a frame and serial dependence preclude iid cluster inference. Bootstrap runs or blocks and refit the model in every replicate.

Relative to 006b the KS reductions are approximately 11.3×, 15.0×, 13.4×, 16.3×. “16×” applies to the last size. The frame stride also changes from 20 to 15 and the retained counts differ. Discrete and continuous CDF discrepancies at atoms are different targets. Do not attribute all improvement to better physics. **H022 partial [OBSERVED]**, with the individual discrete-model descriptive gates passed.

## 6. Public claims and stage decisions

### Public record checked

* **`README.md` and `assets\progress.json`.** The initial Session 6 figures 6/26/55 are historical. The Session 7 update has 7 session reviews, 29 experiment directories and 58 passing tests, consistent with the checkout. The README image alternative still describes 14/28 and stale component levels. The local test comment says 46. The claim that every result has had independent review is too strong for unaudited follow-ups and shared code. Label the review process and provenance explicitly.
* **Counts.** I find 45 literature records, not evidence that 45 papers were fully read. The knowledge graph grew from 172 nodes to 180 nodes and 61 edges. The earlier registry had 11 rejected/REFUTED versus 12 advertised. The updated registry has **12 rejected/REFUTED**, one vetoed/UNKNOWN and 13 advertised. An unknown is not a refutation. Count one accepted theorem as written plus a corrected structural lemma pending revision. Neither proof is machine-verified.
* **`docs\index.html`.** The static 50% / 14-of-28 fallback conflicts with JavaScript's 19/28. The embedded progress object matched the JSON at comparison. Plot 1 stops at h=6, plot 2 shows only epoch 40 and plot 3 reads **007d only**, despite captions combining 007d/e and claims about depth 30 and epoch 120. Missing object data can silently become zero via `|| 0`. Plot 4 mixes a dimensionless fraction and bits/site. Add denominators, intervals, explicit missing cells, separate units and archived extension tables before highlighting endpoints. This was an audit of the local HTML and data, not a deployment check.
* **Metric.** Restore “pseudometric” and distinguish conditioned inference from geometry emergence. Retain the rounded F1 and Spearman ranges as family means. Remove the FWER guarantee, “exact edges” and “exact phase transition across h=2..30.” The earlier high-SNR comparison belongs at β=1.20 only.
* **Space.** C02/C03 use face data and belong among controls for this question. EXP-002b shows 0/10 passing its common gate. Later synchronous variants and W01 use different protocols, with R05 and R07 repeated. The advertised 0/13 needs a named, deduplicated denominator and common criterion. The A500 and schedule ranges are supported. Replace generic \(2^g\) by \(d_H^g\) or an explicit lower bound. No achieved manifold.
* **Locality.** The four 008c adaptive means span 1.05–2.09 effective degree and lose to random rewiring on CE gain. This supports fragmentation under those settings, not exclusively isolated pairs. Tag the failed locality hypothesis [REFUTED] and the observed failure mode [OBSERVED]. The 008e inhibited control has mean effective degree 5.41, diameter 4.27 and gap .315 at N=36. Calling it a random four-regular expander is unsupported. Remove “K a,b cubes,” 17.7 detached K5s, universal finite-α dimerization and an exhaustive classification.
* **Time and Objects.** Keep zero reversal error and conditional echo statistics. The historical 1 versus 851 damaged cells at step 40 is a Session 4 diagnostic at density .25, not a universal ratio or a 003b endpoint. The 007b historical mobile means .55/.60 and .40/.55 and zero detections in 120 designated null trials check out. “Immune,” “0% noise,” “proves Liouville,” and “95%+ destruction” do not. In 007d the .21–.39 values are survival fractions on a mixed selected list, not mean IoUs. Neither a curvature link nor causal robustness follows.
* **Scale and Reality.** Use the registered slope and show the secondary statistic separately. EXP-006 K=2 sensitivity .987 is near the prediction, with SD .916. Life at density .30 has KS .404 in that assay. Reject that fitted description, not every possible self-organized criticality claim. Neither a bounded-observer law nor a unified coordinate-free result has been settled.

### Exact recommendations

The current vector **4,3,2,4,3,3,0** sums to **19/28=67.86%**. “Found,” “held,” “non-circular” and “settled” are distinct standards, so even the dashboard's own rules do not make all 19 points settled. Equal weights and credit for impossibilities are editorial choices. There is no calibrated percentage of the scientific goal.

For a reproducible decision I apply the checks cumulatively. I credit a general proof in lieu of held-out sampling for a purely mathematical subclaim, with its scope explicit. For empirical claims I require the stated fresh evaluation for “held.” A simulator evaluated on its training conditions, repeated seeds or a selected post hoc statistic alone do not provide strict out-of-sample validation. A valid negative result earns evidence credit without implying a constructed space.

|Stage|Current → recommended|Basis for the cap|
|---|---|---|
|Metric|4 → **3**|Fair-bit quotient result is exact and coordinate-free. The broader labeled metric, calibrated graph recovery and claimed settlement remain unsupported.|
|Space|3 → **2**|Credit the general width obstruction. The published theorem is defective and its manifold target undefined. No constructive success.|
|Locality|2 → **2**|H026a has a registered finite-time gate and fresh predictive evaluation. Long-run connectivity and independent geometric validation fail.|
|Time|4 → **1**|Reversal and echo response established on a supplied lattice. No strict held-out arrow comparison. Reverse growth survives and locality is supplied.|
|Objects|3 → **1**|Candidate yield observed. Retrospective selection, duplicate trials and failure to deliver the specified interaction prevent a valid held-out robustness check.|
|Scale|3 → **1**|Descriptive benchmarks survive. The registered cross-substrate conjunction fails and the substitute slope is exploratory.|
|Reality|0 → **0**|No common rule demonstrates the complete target.|

**Recommended ledger 10/28 (35.7% if a fraction is mechanically required). No promotions.** This is my conservative application of a partially underspecified rubric. It is not a probability. Prefer publishing the seven decisions, a separate theorem ledger and a list of failed gates. The excellent finite-rule echo and binary broadcast benchmarks deserve their own credit without counting them as derivations of spacetime.

## 7. Three highest-leverage actions for next week

1. **Test persistence before adding connectivity pressure.** Freeze seeds, N, epoch schedule and threshold sweep before the run. Archive W snapshots and all-component statistics at fixed and size-scaled times, including held-out N≥144. Compare against degree-, weight-, triangle- and modularity-matched nulls, a ring of cliques, torus and random regular controls. Require sustained connected mass, convergent row budgets, scale windows for weighted and active diffusion and predictive discrimination on unseen runs. A global Fiedler penalty explicitly rewards connectivity. Report it as an imposed prior and include its ablation.
2. **Replace retrospective survival with prospective interventions.** Detect and deduplicate using only pre-flip frames. Randomize direction and phase, verify the promised distance, and aim a live perturbation along an independently predicted path. Include sham, vacuum, internal, swap and off-path controls. Define contact before the survival endpoint and report both assignment-level and contact-conditional results, including exclusions. Match lattice, mass and duration, run both time directions and use seed-level intervals. Require recovery of shape, phase and velocity over multiple periods.
3. **Make claims traceable to tests.** Publish a corrected graph lemma, calibrate stitching on disconnected and independent nulls, and predeclare the majority observable, sizes, held-out chains and blocked uncertainty. Give each registered endpoint a machine-readable pass/miss/missing record. Keep depth-30 BP and all reviewer extensions in separate reproducible tables. Generate the README, accessible fallback, plots and stage decisions from the same checked records. A successful follow-up should never overwrite a failed primary gate.

**Final disposition.** Retain the exact elementary proof, the bounded-width obstruction, the numerical benchmarks and the negative results. Reject automatic promotion from agreement with a familiar number. The decisive evidence this week is what changes when one varies the clock, the threshold, the direction of evolution or the null.
