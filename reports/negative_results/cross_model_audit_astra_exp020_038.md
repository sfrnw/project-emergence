# Project Emergence | Independent cross-model audit of EXP-020 through EXP-038 and frozen EXP-040

**Astra senior referee | 27 December 2026 | User-triggered review**

**Ruling. Keep 13/28. Certify 11 proof packages on the current record. Hold EXP-040 for a pre-data amendment.** The four 36-vertex surfaces are real. I recovered every one from its original random stream. The strongest mathematical overclaim is a false global-minimum assertion in proof 13. The strongest pre-run empirical defect is a bisection test that accepts a graph with a certified cut of six at a threshold of eight.

I reviewed the clean Neon tree on `neon/exp040-cyclic-warm-crystallization` at 1bcf840, with origin/main at b53d8c3. The 040 specification at fdf073e precedes the implementation and is unchanged there. No primary 040 results were present. I did not launch 040, sample its seeds or tune against its outcomes. The historical calculations below used the specified Python 3.13.2 interpreter with bytecode disabled, in-memory scripts and no project imports for the independent estimators. To test actual implementations I separately extracted the relevant function bodies by AST, including only the edge solver from 040. The requested pytest run necessarily loads runner modules. No primary artifact, specification, counter or branch was changed.

## 1. Six mathematical decisions

I count one package per ledger increment, accepting a scoped numbered result when only its interpretation overreaches. A defective numbered proposition puts the package on hold. The first seven are carried forward from the existing ledger, outside this re-audit. The numbering here follows the request. Some source comments call the last package number 12.

| Package under mathematics\proofs | Decision | Scope certified |
|---|---|---|
| 8. margolus_gas_line_invariants.md | **ACCEPT** | Both exact invariants, with the phase included |
| 9. coevolving_spin_graph_fragmentation.md | **ACCEPT** | Both fixed-size, asymptotic individual-weight maxima |
| 10. cn2_hypercube_fragmentation.md | **ACCEPT** | Proposition 3, including the attainable-size qualification |
| 11. ccm_hastings_and_flat_ricci.md | **REVISE** | Retain the energy comparison and curvature examples. Repair Proposition 1(3) |
| 12. cn2_ricci_flat_surface_theorem.md | **ACCEPT** | The five numbered conclusions as actually written |
| 13. ricci_flat_quantization_and_k23_nonmanifolds.md | **VETO** | Proposition 3(3) is false on the stated domain. Preserve the independent identities |

That makes **7 + 4 = 11**. After separately reviewing repairs to 11 and 13, both increments are recoverable. This is a mathematical review of manuscripts, not machine-checked formalization.

### 8. The phase matters

Lines 11-38 specify a permutation of all 16 blocks. On a free step both site coordinates and the anchor phase change parity. A transported bit keeps its channel. The even differences and odd sums partition sites into L disjoint signed supports, each nonempty, so single-bit tests also establish linear independence at a fixed phase. This counts the displayed family, without claiming completeness of the invariant algebra. At a fixed site the signs instead reverse. Lines 44-52 correctly compare a-e with e'-a' and b-d with d'-b'. Both differences vanish in either collision. Particle number follows by block weight.

Lines 58-74 use only product membership. At a collision the two outgoing row constraints and the two column constraints are independently reassigned exactly as written. Wrap and odd alignment do not affect that calculation. To close the negative-time step rigorously, free transport bijects the allowed sites at t and t+1. Thus the two sets of allowed configurations have the same finite cardinality. The true bijection maps the first into the second and therefore onto it. Self-inversion alone would need the correct reverse partition.

Lines 78-81 need narrower language. A damaged rewind is confined by this argument only if the perturbed midpoint still satisfies the channel restrictions. An inserted bit outside the allowed set violates the premise. A disk leaves the rectangle hypothesis, and line conservation alone proves neither a revival scale nor causation of the echo gap.

### 9. MAP is the correct quantifier

Lines 12-32 and 38-46 work for fixed admissible positive N, integer d and q, a uniform graph prior, simple regular labelled graphs with disconnected graphs allowed, and the respective divisibilities. For one copy the ferro ground multiplicity is 2^c. In the AF case only bipartite components allow complete satisfaction, again with multiplicity 2^c. One wrong bond costs 2|J|. Component minima d+1 and 2d force the stated cliques and bicliques at maximal c. At high temperature the first even edge sets are triangles and squares. The cubic coefficient selects maximal triangles for ferro and zero triangles for AF. Many graphs can tie at zero. Saturating every wedge at d-1 completions then forces equal neighborhoods across each two-step path and closes each biclique. These arguments include d=2. A finite set of competitors gives a common sufficiently small or sufficiently large positive coupling at each fixed N. At beta=0 all weights tie. Neither exact zero temperature without degeneracy nor a size-uniform interval is proved.

Delete the canonical and universal extrapolations at lines 52-55. Raising positive weights to q preserves the ordering even at q=1. It does not imply concentration for arbitrary q of order log N. For example take d=2 and 3 dividing N. Labelled long cycles number (N-1)!/2 versus N!/(6^(N/3)(N/3)!) triangle unions. Their log-count advantage is (N/3) log N + O(N). At fixed K=beta J>0 the log-weight advantage of the triangle union per copy is at most (N/3) log(1+tanh(K)^3), by the cycle expansion. Choose q rounded up from c log N with c log(1+tanh(K)^3)<1. Long cycles alone outweigh the entire maximizing orbit asymptotically. Also d=2 has no growing family of regular expanders. This refutes the proposed general inference from modes to equilibrium.

### 10. Collapse at saturation, including the omitted classification argument

Lines 22-40 count each simple square twice by opposite pairs. The sum of common-neighbor counts is 6N, and equality in the bound requires every count to be 0 or 2. Triangle freedom comes from the hypothesis or the leading AF coefficient. Lines 43-54 correctly give layer bounds 1,4,6,4,1. A third-layer vertex needs three distinct predecessors because a repeated second witness would share three neighbors with the first. The same argument forces four predecessors in layer four, exhausting degree. Empty layers terminate the search. No hard bipartition was used.

Lines 57-59 check out. In the Fano complement two same-side vertices have 7-(3+3-1)=2 common neighbors. Dividing by two gives coin sizes 7 and 8, with largest unattainable sum 41. The conclusion for all even N at least 84 follows. The expansion compares through fourth order at fixed size, where the bound can be attained. It gives no such conclusion for an arbitrary soft penalty or all smaller sizes. The product-torus count N requires sides at least five.

Line 60 cites a search and jumps from order six to all couplings. Here are independent completions.

* Label layer two by the six pairs of first neighbors. Each pair occurs exactly once. An internal edge could join only complementary pairs ij and kl by triangle freedom. Then i and kl have the common neighbor ij and cannot have another, since only ij is disjoint from kl among pairs containing i. Thus no such edge exists. All 12 outward stubs reach layer three. Each third-layer vertex sees a subset of pairs forming a simple graph on four indices in which every nonisolated index has degree two, by applying the common-neighbor condition to that index and the vertex. It is a triangle or a four-cycle. Hence 12 is either four triples or three quadruples. Repeated subsets violate the bound. The three quadruples are all four-cycles, giving the 14-vertex complement (equivalently the unique complementary seven-point triple system, obtained by taking the three triples through one point and the four parity choices on the other three pairs). The four triples are all triangles. Any two intersect in an edge, forbidding adjacency in layer three. Their four free stubs meet a single last vertex. This is the subset lattice of the four-cube.
* Let y=tanh(beta |J|)^2. After removing the common bulk factors, the even-subgraph polynomials P for the 14-vertex graph and Q for the cube are palindromic of degrees 14 and 16 in y. I enumerated all spin vectors, summing (1+x)^(m-cut)(1-x)^cut / 2^N with x^2=y. The ascending coefficients through the middle are respectively [1,0,21,168,651,3136,7007,10800] and [1,0,24,128,876,3584,13160,28032,39462]. This gives 168/14 versus 128/16 length-six cycles per vertex. In P^8-Q^7 only coefficients 4 and 108 are negative, both -672. The coefficients at indices 3,4,5 are 448,-672,68544 and the reverse triple occurs at the opposite end. Each grouped quadratic is positive by negative discriminant. Thus P^8>Q^7 for y>0. At beta |J|=0.25 and q=384 the excess log weights per vertex are 3.182929 and 2.907898. Higher log weight means lower conventional free energy.

This settles that pairwise comparison. Lines 66-70 still lack a canonical concentration theorem. The hard cap and a finite linear congestion cost are distinct ensembles.

### 11. Two valid computations and a failed interpretation

I audited the exact transport Hamiltonian in lines 12-17 against the local description in literature\index.md lines 694-702. The latter describes a Sinkhorn approximation and a proposal convention. The external v3 text was outside the authorized inspection boundary. I certify no attribution about that paper's actual implementation or data.

For K_N the residual transported mass is (N-2)/(2(N-1)), giving curvature N/(2(N-1)). For a noncomplete 4-regular graph the Laplacian bound follows even by testing the difference of two nonadjacent coordinate vectors. A feasible coupling sends 3/8 across the edge after endpoint cancellation, and at most 3/8 up to distance three. Thus kappa >= -1/2. I evaluated the stated rational coefficients at every integer in both ranges. Clique energy versus the lower bound is -25.008981 versus -5.8176 at 32 and -34.058604 versus -6.7264 at 48. At 187 the margin is 0.019897. At 188 the bound stops proving the comparison. The -0.11N test holds through 180. Avoid rounding -6.7264 upward inside a rigorous lower bound. This compares one state to each 4-regular state. It establishes neither a unique global optimum among all degrees nor equilibrium dominance over their multiplicities.

Lines 42-58 supply matching primal and dual values. In eighths, the residual tree cost is 12, the large square torus costs 8, and a perfect matching costs 6. The clique formula gives 5/8 curvature at K5. The length-five wrap changes the axial cost from 3 to 2, yielding +1/8 by the minimum assignment. The support potentials extend on the component. These are examples, not an exhaustive spectrum.

**Required repair to lines 29 and 36.** Write r=exp(-Delta H/T) and h=a(G)/b(G') for an interior addition. Correct forward acceptance is min(1,hr). Omitting h gives min(1,r). It is the forward/reverse *transition ratio* that becomes r/h. The displayed cancellation in line 36 equates r to r/h. Positive local bias T log h applies only for h>1. At K_N minus one edge it has the opposite sign. With forced directions include p_del(G')/p_add(G) in h. A truncated retry law needs its own probabilities.

There need not be any scalar bias potential. Start with triangle 012 and tail 23,34. Add 03 and 04 in either order. Nonbridge counts are initially 3, then respectively 5 or 6, finally 7. Available additions along either path are 5 then 4. The products of omitted factors differ by 6/5 around this diamond, violating path independence. The correct result concerns local odds. The exact-Hastings branch of run_exp028.py lines 393-469 does include the boundary correction.

### 12. The manuscript survives. The headline biconditional does not

Lines 20-30 and 36-40 use J<0, positive gamma and eta and integral k=d-4. The excess is exactly

    2|J| times the number of frustrated edges
    + sum_i (lambda k_i^2 - |J| k_i/2)
    + gamma sum_e kappa_e^2 + eta sum_{u<v} (cn(u,v)-2)_+^2.

Each term is nonnegative, with degree equality only at k=0 under the strict hypothesis. At equality of the parameter bound k=1 also costs zero in this decomposition. There is no assertion of attainment for arbitrary N. For an isolated singleton there are no edge measures to evaluate and the inequality still holds.

Lines 42-46 use bipartiteness to rule out short odd cycles. The common-neighbor cap forces the three-by-three cross graph at each edge to be a matching. Thus zero curvature is exactly two incident squares *under these conditions*. Lines 48-55 correctly exclude duplicate corners, multiple link edges and a disconnected link. A simple 2-regular graph on four vertices is C4. Edge interiors are two-sided locally, vertices have angle 2 pi, and V,E,F=N,2N,N. Compact connected closed surface classification gives precisely the two topological possibilities. Each of the N/2 twin pairs in the even blow-up contributes 4 eta, accounting for 2 eta N. Line 57 gives valid even product witnesses including side six.

The specification of 038 line 19 and 040 line 17 silently reverse item 4. **Counterexamples** include C6 x C6 with all spins positive (energy +2|J|N) and C7 x C8 with any spins (flat but nonbipartite). Even minimizing over spins fails on the latter. The correct biconditional for a connected simple graph with all simple four-cycles filled by unit squares is

    H = -2|J|N  iff  the resulting complex is closed and flat AND S is a proper two-coloring.

For the converse, four right angles force degree four and the link is a four-edge circle. Three common neighbors would give parallel link edges at a common neighbor from two different choices of opposite corner, impossible in that circle. Every edge has two faces. Apply item 3 and the coloring. The forward theorem survives unchanged. At eta=0 the congestion implication is lost. No inference from energy alone to topology is permissible for any of the four historical hits.

### 13. Quantization, magnetization and blow-ups

* Lines 19-42 are sound locally. No triangle through the edge separates the two triples. A length-two cross shortcut gives a forbidden triangle or pentagon. A maximum matching leaves no adjacent unmatched pair. The primal cost (12-2M)/8 equals the dual. A chosen minimum-cover vertex touches a cross edge, so adjacency to an uncovered same-side vertex would close a pentagon through the tested edge. This checks the easily missed potential difference of two. Work in the edge component and extend by a constant elsewhere for disconnected graphs. Integrality at scale eight follows from integral transport marginals and the bipartite flow matrix. The length-five torus and cube attain the two asserted nonzero minima across the respective classes.
* Lines 48-54 subtract the two degree sums correctly for any regular degree, including zero. For d=4 the difference is 2M, hence at least 2|M| defects. For negative M write E-- count = -2M when E++ is empty. This obstruction is for fixed spins and degree-preserving switches. Spin and degree moves can change it. Having both signs of defect is only necessary for a spin-improving switch.
* Lines 60-74 hold for all m>=6, including odd m. Three deletions empty at most one layer. If no layer empties, even a surviving K1,1 link connects adjacent layers. Removing all four neighbors isolates a vertex. The cycle projection eliminates closed odd walks of lengths three and five. The five cross edges have matching and cover size two. The K2,3 belongs to G_m, **not** to the five-edge cross graph, which cannot contain six edges. At m=5 one unmatched transport costs two instead of three, giving 7/8 cost. At m=4 the graph is K4,4.
* **Fatal error at lines 65-67 and 75.** The equation gives the energy of the displayed states, but lambda>=0 does not make it the global minimum. At N=36 take J=-1, gamma=1, lambda=0. The proposed torus and blow-up give -72. Properly colored K18,18 has 324 edges, each with curvature 1/18 (cancel common mass and match the rest across the complete bipartition at unit cost). Its energy is **-323**. This connected competitor wins even for sufficiently small positive lambda. Restrict to 4-regular graphs or require 2 lambda >= |J| for the lower bound. Use strict inequality for the clean degree implication. The actual historical parameters are safe. The C7 x C8 example has eight disjoint odd rows and a coloring with exactly eight violations, as stated.
* Lines 76-82 give diameter L for m=2L. At L>=4 the source twin joins the two distance-two pairs into a component of diameter four. Later layers cannot exceed it. For equal halves the split-layer count k is even. No split forces two transitions, all split costs 4L, and an intermediate pattern with c runs costs at least 2(k+c), plus at least four when c=1. The contiguous half attains eight, including L=2 for the cut alone. This is exact bisection, not every possible definition of a balanced separator.
* Symmetric twin modes follow the lazy cycle and antisymmetric modes have eigenvalue 1/2, in equal numbers. The infinite-line return is binomial(2t,t)/4^t. Nonzero wrap images are negligible for t tending to infinity with t/L^2 tending to zero. This yields 1/(2 sqrt(pi t)) after averaging the modes. At fixed L the return tends to 1/N. For a slope conclusion use a fixed-ratio log difference or differentiate the spectral sum with a justified limit, since a bare asymptotic equivalent need not control a derivative.
* Line 83 correctly identifies equal open neighborhoods for m>=5. Lifting the dihedral action and independently exchanging twins gives 2m times 2^m. A torus frame determines the rest by completing squares and continuing opposite edges. Thus at most 8N automorphisms. The two proper spin assignments cancel in the pairwise low-temperature orbit ratio, giving at least 2^(N/2-3) whenever the comparator exists. That ratio survives the energy error. It says nothing about total entropy over all other families.

## 2. Raw evidence and implementation

### 2.1 TIME | EXP-020c

Git order was 82bdb0c (specification), 4a16466 (code), 4dbbe9e (results). I generated the five maps by rotating binary arrays, checked each permutation and inverted it by sorting. I independently evolved both partition phases from SeedSequence([20203,44]), computed entropy by integer binomial coefficients in 4 by 4 boxes, signed line differences by a single length-L histogram, and damage shells directly from XOR grids. I compared the thermalization, echo and OTOC trial tables and all 810 OTOC curve rows with absolute tolerance 2e-12. I used the actual seed nesting, with two horizons sharing each disk. No appeal to a summary flag is needed.

* **G1-G3.** All 320 forward-reverse and 160 reverse-forward trials returned every bit exactly. These are 480 checks on 160 disk starts. All 120 single-bit runs obeyed the Chebyshev bound at all 81 observations (9,720 checks). For both conservative maps every measured line difference was zero on 64/64 disks together. The complementary lines are identically zero by construction. All 96 other trials changed the line vector. In rule order Critters, 1103, 1003, the mean absolute errors per active line were 2.49805, 2.80078, 2.68164 at 64 and 3.32292, 3.49349, 3.37630 at 96. The smallest individual value was 2.09375.
* **G2 definition caveat.** The threshold front is calculated from a pooled profile. EXP-020b lines 315-327 compare it to the largest radius across the 12 seeds, which is valid for pooled support. Comparing that same pooled front to each individual radius instead fails on **397 seed-ticks across 23 runs** (30+29+63 at density .50 and 173+17+85 at .20). These are not superluminal events. A tiny-support trial can lag its group. State the two inequalities separately, or compute individual threshold fronts from individual profiles. I accept the operational pooled definition inherited before 020c. A literal pooled-front-below-every-trial claim fails.
* **G4.** At 96 mean forward/backward late minima were .20615/.20837, .35075/.34852 and .31387/.31385 bits/site. Gas gave .02109/.02110 and free shift zero. Absolute mean equilibrium drift was below .0014 and relative late imbalance below .0037 for the three. The runner checks only 96 and even ticks. I also checked 64 and repeated the minima including odd ticks. They still pass. These are finite coarse entropies with a special low-entropy boundary in both directions.
* **G5-G7.** All 24 free trials retained unit mass. At .50 the three square-root mass fits have R-squared at least .9996. Speeds are .9838, .8700 and .5655 with fit R-squared above .9977. Critters' late exponent is 2.1341. Rebootstrapping 2,000 seed samples and rethresholding profiles gave speed intervals [.8533,.8817] versus [.5540,.5904] at .50 and [.7582,.7965] versus [.6138,.6950] at .20. Terminal mass intervals also separate (approximately 7077-7543 vs 2720-3204 and 3266-3541 vs 1498-1975). The inherited bootstrap index stream uses [20202,43,202]. Only the resampling indices are reused. The underlying trajectories are fresh.
* **G8-G10.** All 64 free echoes differed by one bit and absolute cell mean entropy change stayed below .001. All exact rewind entropy changes were zero. Across the 12 treatment cells mean entropy, Hamming fraction and exterior fraction were at least .2588, .2298 and .4717. Gas maxima were .02243 and .07124 for entropy and exterior fraction. Independent 2,000-draw seed intervals (audit RNG 1284) separated treatment and gas by over .23 bits/site even at the closest endpoints.

| L, horizon | Gas mean entropy change | Critters / gas | 1103 / gas | 1003 / gas |
|---|---:|---:|---:|---:|
| 64,80 | .01737 | 15.757 | 21.112 | 17.209 |
| 64,96 | .02006 | 14.536 | 18.474 | 16.690 |
| 96,120 | .02127 | 12.174 | 17.468 | 15.114 |
| 96,144 | .02242 | 12.533 | 16.883 | 15.352 |

At 96,120 the smallest treatment exterior mean divided by the largest control mean is about 6.66. Perfect ordering of five selected rule means gives empirical AUC one. It is weak evidence for prediction on new rules. The three treatments also share complementation behavior. The evidence supports **TIME 2/4** for held finite reversible response on supplied geometry. There is no directional arrow test here, independent emergence of the clock or causal proof that changing the lines alone produces the gap.

### 2.2 Independent transport certificates and actual relabeling

I joined every adjacency and spin array by arm, N and seed in both archives. I checked simple connected symmetry, spin domain, off-diagonal common-neighbor maximum, curvature RMS, energy and the perfect flags against runs.csv. For each edge I used full uncancelled measures and Floyd-Warshall distances, independent of the runner's two-hop shortcut. I scaled both marginals by 2 d_u d_v and solved the complete transportation LP with SciPy 1.18.1 HiGHS. Rounding the returned plan and equality dual to integers gave exact certificates in every case. For constraint matrix B, marginals b, costs c, I checked x>=0, Bx=b, B^T y<=c and c^T x=b^T y equal to the returned optimum. This avoids trusting floating solver success alone.

| Archive | Graphs | Edges certified | Degrees seen | Max absolute final energy difference |
|---|---:|---:|---|---:|
| EXP-036 | 64 | 5,382 | 3,4,5 | 0 |
| EXP-038 | 48 | 4,035 | 4,5 | 0 |

I separately compiled each of the seven actual integer edge functions from 028, 030, 032, 034, 036, 038 and 040. For identity, reversal and one fresh permutation per graph (default_rng(763), CSV order), I scattered edges into a **new zero matrix**, rebuilt degrees and A squared, enumerated the upper triangle in new numeric order, then pulled the full curvature matrix back. Each compared byte-for-byte equal to the LP reference, **197,757 archived edge evaluations**. Three additional preferential-attachment graphs (8,15,28 vertices, two attachments, seed equal to size) passed too. The shortcut is justified because each cross-support distance is at most three. The signed flow has integral costs, reverse residual arcs and a queue larger than the maximum number of simultaneously queued nodes. I found no Week 1 permutation bug in this solver. This test does not certify bitwise invariance of floating total reductions, a fixed pseudorandom trajectory or the downstream cut heuristic.

### 2.3 The four surfaces, independently reconstructed

I also replayed the four historical jobs in memory from [36036,71] and [38038,73], child index 8+seed, using the extracted historical update functions, a separately constructed initial graph and the original temperature lists. All four initial graphs were nonbipartite. Initial edge counts in table order were 74,72,69,74 and degree ranges 2-8,1-9,1-8,1-9. I checked degree, A squared and full curvature matrices at every stage boundary. Final adjacency **and spins matched exactly** in every case.

Independently of the runner's surface label, I generated squares from pairs of common neighbors, deduplicated up to dihedral order, constructed links and computed the kernel dimension of the oriented edge-face boundary over the reals. Each graph has V,E,F=36,72,36, chi=0, 72 edges incident to exactly two faces, 36 links isomorphic to C4, degree four, maximum common-neighbor count two, S^T A S=-144, zero maximum absolute LP curvature and **H=-216.0**. For a connected closed surface the top Betti number distinguishes the two types. I used igraph 1.0.0 BLISS canonical permutations and automorphism counts, then independently compared every pair by NetworkX VF2++.

| Archive and arm | Seed | Top Betti number | Topology | Automorphisms | Class | Mean distance |
|---|---:|---:|---|---:|---|---:|
| 036 no_cn2_af_ricci_sa_wolff | 1 | 1 | torus | 72 | A | 3.085714 |
| 036 no_cn2_af_ricci_sa_wolff | 4 | 0 | Klein bottle | 24 | B | 3.142857 |
| 038 pure_3term_eta00 | 0 | 0 | Klein bottle | 24 | B | 3.142857 |
| 038 pure_3term_eta00 | 3 | 1 | torus | 72 | C | 3.142857 |

Reproducible representatives matched by canonical adjacency follow. A is the circulant on Z/36 with steps +/-1 and +/-5. B is the square grid modulo the group generated by translation (6,-6) and glide (x,y) -> (y+3,x+3). C has two rows of 18, horizontal cycle edges in each, and edges from (i,1) to (i,0) and (i+4 mod 18,0). Only B repeats. Mean distance, orientation or automorphism order alone would not resolve all three.

I also screened all 112 states without any spin, energy or bipartition filter. At degree four the number of simple squares on uv is (A^3)_uv - 7, by subtracting the two kinds of backtracking walks with one overlap. Requiring nine length-three walks on every edge and maximum common-neighbor count two returned exactly the same four candidates. The null issue below is prospective.

All four came from the **eta=0 comparator**. Each suite gave 2/8 at 36 and 0/8 at 48 in that arm. The 038 primary eta=.5 gave 0/16. Preserve the failed registered conjunctions. A 2/8 exact binomial 95% interval is [.032,.651]. Independent replication of existence is credible. A high success probability, equilibrium selection or scaling law is not established.

### 2.4 Code path and detailed balance in 036, 038 and 040

I compared the source line by line across the three implementations, including differences in initialization, measurement and schedule. The 036 stage (481-810) and 038 stage (449-777) differ only in a docstring. The former uses 20 stages of 8,000 attempts from 7.50 to .06. The latter uses 20 stages of 10,000 from 6.50 to .12 followed by six more stages starting back at .22 and ending at .04. This includes a reheat. The 040 stage (455-782) adds a probability argument and replaces 0.5 by that argument. The full-state and toggle implementations in 036/038 differ only in docstrings. I give 040 line numbers below for the shared operations.

| Lines | Finding |
|---|---|
| 93-176, 1081-1094 | Hard simple connected state space, rejection-sampled ER with expected degree four before conditioning. After 1,000 misses the helper silently stitches components. This did not occur on the four replays. Fail explicitly instead. |
| 180-414 | Integer flow, degree and common-neighbor updates are graph-only. A changed support or a changed cross-distance of one or two requires a tested endpoint in the closed neighborhood of an edited endpoint. The old union suffices because every new neighbor introduced by the edit is itself an edited endpoint. Sequential toggles telescope. |
| 418-451, 491-510 | Uniform-site heat bath has conditional plus probability logistic(2 J h/T). Wolff explores satisfied bonds with probability 1-exp(-2 abs(J)/T). Internal satisfied bonds are unchanged on flipping the cluster. If a and b boundary bonds are respectively satisfied and unsatisfied, the proposal ratio forward/back is exp(-2 abs(J)(a-b)/T), exactly the Boltzmann ratio. No global bipartition is needed, including on frustrated graphs. |
| 512-671 | Write a,b for nonedges and nonbridges. For addition the reverse/forward factor is p_del(new) a(old) / (p_add(old) b(new)). Deletion uses the reciprocal on the reversed pair. Forced tree/clique directions are included. Spin and degree increments have the right signs. |
| 672-782 | Two distinct edges are sampled, one orientation randomized. Overlaps, duplicates and disconnects produce self-loops. Each legal switch has the same reverse proposal mass because edge count is unchanged. Degree cost cancels. Removed curvature entries are cleared and rejected toggles unwound. The acceptance denominator skips some invalid switches, so acc_rate is not accepts per MC tick. |
| 807-905, 1104-1179, 1207-1257 | Explicit four-cycle counting, link classification and drawing coordinates are diagnostics. They feed no acceptance decision. The 036 and 038 jobs use the same separation. Their older perfect flag omitted the energy test, a real specification mismatch for 038 line 58. Independent evaluation found no changed historical hit. |
| 036 lines 452-478, 1120-1224 | The separate PT arm uses the full joint energy and the correct adjacent-swap exponent (beta_i-beta_j)(H_i-H_j), exchanging cached graph and spin state together. Its output is not one of the four hits. |

**No hidden hard degree-four test, hard bipartition, explicit square-count term, coordinate feedback or target face list was found in the four generation paths.** Degree four is deliberately favored by the prior and the quadratic cost. Curvature plus congestion implicitly selects the two-square condition in the regular bipartite sector. Connectivity is imposed, graph moves can connect distant vertices and Wolff is nonlocal. The implementation establishes coordinate-free optimization, without deriving microscopic locality or dimension from unrestricted bits.

**Detailed balance must be scoped to elementary steps at fixed T.** The state-independent graph mixture is reversible in ideal arithmetic. Each spin kernel is also reversible. Ordered composition preserves the fixed-temperature law but generally fails detailed balance. An explicit check uses the four-site test parameters and a step without Wolff. For all-plus to all-plus the fourth power of the random-site heat-bath matrix gives .000405966004 on K4 and .001218154232 on K4 minus edge 01. The graph transition between them already balances at those spins. Multiplying by these unequal probabilities breaks pairwise reversibility. I obtained them by enumerating the 16 spin states and four choices of site per update. A changing-temperature schedule has no common Boltzmann target. Modulo draws and 53-bit probability comparisons are also finite-precision approximations. The word exact applies to the transport optimum and analytic subkernel ratios, not to the full annealer.

### 2.5 Spot checks and tests

**EXP-022b H071b | retain [OBSERVED] as a finite crossover.** I rebuilt the bipartite configuration-model controls by rejection, loaded the final archived 017 neighbor tables, and replayed all 236 Wolff chains with a separate stack, visited set, SplitMix stream and direct lag dot products. The largest errors in mean absolute magnetization, Binder U4, connected susceptibility and first-zero effective size were 0, 0, 6.8e-15 and 1.2e-11 respectively. Minimum effective size was 4743.826. I independently resampled graph rows 2,000 times and recovered all required interval orderings.

| N | Surface runs / distinct canonical graphs | U4 at 2D beta, surface / control | U4 at Bethe beta, surface / control | Surface chi at 2D beta | Ratio to control |
|---|---|---|---|---:|---:|
| 36 | 24 / 6 | .61375 / .62185 | .41363 / .43670 | .72977 | 1.187 |
| 48 | 23 / 12 | .60987 / .62825 | .36795 / .41443 | .99810 | 1.476 |
| 64 | 9 / 4 | .60603 / .63649 | .31216 / .39604 | 1.36866 | 2.021 |
| 80 | 3 / 3 | .59204 / .64267 | .26892 / .38837 | 2.00373 | 3.155 |

At 64 the chi intervals were [1.269,1.467] vs [.657,.698]. At 80 the smallest surface value exceeded the largest control by .831. The surface sample is conditioned on two-square successes (022 lines 125-154), reused from 022 after threshold calibration. Spin samples and controls are fresh. Multiple independent starts can legitimately weight a shape more than once for the conditional run distribution. They are not independent new shape classes. The first-zero statistic on |m| truncated at lag 400 cannot certify equilibrium. Two prescribed couplings and three largest-size graphs do not estimate a critical point or universality class. Do not transfer the result to 036/038 without testing their substrates.

**EXP-026 H073a/b | retain [OBSERVED] for their numeric gates.** I reconstructed triangles, squares by edge incidence, degrees, bipartition and connected components from all 64 arrays. These agreed with runs.csv. Independent 2,000-draw seed intervals satisfy the separations. Means below use eight seeds per row.

| Arm | N | Mean degree | Triangles/N | Squares/N | Largest fraction | Bipartite | Vertices in exact target components |
|---|---:|---:|---:|---:|---:|---:|---|
| ferro | 32 | 4.1172 | 1.9258 | 3.2695 | .2813 | 0 | 155/256 in K5 |
| ferro | 48 | 4.0052 | 1.6823 | 2.6094 | .3281 | 0 | 225/384 in K5 |
| AF | 32 | 4 | 0 | 4.5 | .2500 | 8 | 256/256 in K4,4 |
| AF | 48 | 4 | 0 | 4.25 | .1927 | 8 | 328/384 in K4,4 |
| null with congestion | 32 | 4 | .1758 | .2734 | 1 | 0 | - |
| null with congestion | 48 | 4 | .1120 | .2526 | 1 | 0 | - |

No ferro run can be a union of K5 at either size by divisibility. Thirty vertex occurrences at 32 belong to K6. Pure biclique unions occur in 8/8 and 6/8 AF runs. The lower AF square interval endpoints 4.50 and 3.891 exceed the null upper endpoints .348 and .289. The uncongested arms change both coupling and congestion relative to the single null (026 lines 62-67). Add J=0, kappa=0 before isolating a spin effect. The penalty is soft, the ramp changes the law, and the final mean AF switch acceptance at 32 is zero. No equilibrium or exact MAP theorem follows. The congested AF arm at 48 is fully connected and 0/8 bipartite despite zero triangles. Keep H073c failed. Contrary to the specification's full-state promise, the archive stores S16, only 16 of 384 copies. Full spin energies cannot be authenticated from those arrays alone.

**Tests.** Under the prescribed interpreter, bytecode disabled, I ran

    python -B -m pytest -q -p no:cacheprovider --capture=sys tests\test_exp038.py tests\test_exp040.py

**4 passed in 21.15 s.** The following defects survive those tests.

## 3. Frozen EXP-040 | hold before primary data

### 3.1 Specification fidelity

The arms, constant couplings, paired initial arrays, separate dynamics streams, final-only scoring, explicit 31 temperatures and 280,000 ticks agree (runner lines 46-73, 1137-1180, 1332-1358). No best-state selection is visible. The 80/20 branch probability is correct and is independent of state. I would keep the listed schedules and existing scientific thresholds. Publish a dated amendment against fdf073e and a new code revision before sampling. Preserve both originals.

1. **The spin kernel differs.** Specification line 32 says Metropolis. Lines 492-508 implement heat bath, which gives a flip probability of 1/2 at zero field where Metropolis flips with probability one. Kinetics is the actual hypothesis. Freeze the intended variant explicitly. My preference is to retain heat bath for continuity with 038. Wolff occurs at local steps 0,10,..., equally often as specified, with no cluster for J=0. The null skips spin updates entirely, so its spin diagnostics refer to frozen initial spins. The switch chooses among all distinct edge pairs with overlap rejection, rather than sampling directly from disjoint pairs. Both laws are symmetric but differ in elapsed attempts. Forced boundary directions also depart from a literal 50/50 coin.
2. **The window test changed bounds.** In [0.28,0.80] there are 7+6+5 stages, **180,000/280,000 = 64.29%**, about 144,000 attempted switches before invalid draws. The 038 geometric schedule has five such stages, giving 25,000 expected switches. The comparable multiplier is 5.76. Test line 107 lowers the bound to .24 to count 200,000, in conflict with its docstring and specification lines 39 and 87. Keep the explicit temperatures, correct the claim and test every temperature and duration. The >70% condition as written fails pre-data. Healing selected old defects under a different protocol does not prove a purely kinetic cause, absence of entropy competition or protection against remelting.
3. **The N=4 check cannot test eta.** Two distinct vertices have at most N-2=2 common neighbors. Both eta values multiply zero for every graph. Test lines 35-58 enumerate 38 graph weights with spins summed out using the runner's own energy routine. Lines 67-89 compare an empirical graph marginal, use Wolff every five steps and never test pair flux or the joint law. Preserve this smoke test. Add an independent connected N=5 enumeration including K2,3, compare spin-graph probabilities or elementary fluxes and congestion-changing increments, and test the actual ten-step cadence. K2,3 has exactly one excess unit, so changing eta by .5 must multiply its relative weight against a zero-excess state by exp(-.5/T).
4. **The verifier cannot certify the promise.** Specification lines 55 and 88-90 require 48/48 LP checks and independent aggregation and gates. In reports\verification\check_040.py lines 206-239 only seeds 0,1 and already declared perfect rows get LP, energy and width. Only flagged positives get topology. Lines 263-273 compare one count and six means. There is no independent gate implementation, bootstrap replay, exact bisection, rewire audit or complete key check. Topology logic substantially duplicates the runner. A missing or misclassified negative, edited gate flag or wrong denominator can escape. Require the exact 3 x 2 x 8 key set and matching arrays, binary simple connected graphs, legal spins and fixed arm parameters. Recompute all metrics and labels from arrays, including negatives, reject unexpected nonfinite values, reproduce the seeded confidence intervals and every Boolean, and abort on discrepancy. Use independent opposite-pair faces and oriented incidence as above. Treat runtime and output budgets as measured constraints. The runner records only seed 0 at 48 for movies. It cannot promise a successful trajectory in advance.

### 3.2 H080a and H080b

The literal numeric comparisons at lines 1474-1539 implement the listed counts, inequalities and endpoints for complete inputs. The following distinctions are material.

**H080a.** The flag now checks energy and topology. Using RMS <1e-9 instead of exact maximum is harmless at these sizes because any nonzero curvature is at least 1/(2(N-1)^2) in magnitude. Independently certify the integer numerator. The extra node connectivity >=3 at line 1253 is absent from the perfect definition. Report the literal predicate separately and leave connectivity in H080b. A mean degree near four can average degrees three and five. Separate 7/8 bipartite and zero-magnetization counts need not describe the same seven runs. Report joint counts and per-run regularity without changing the registered gate.

**The null is partly circular.** With bipartition required in the outcome, zero bipartite nulls implies zero perfect nulls. A spinless graph can be a perfect flat surface and still fail both counted labels. For a concrete witness at either size, take a 6 by b grid with b=6 or 8, periodic horizontally, and shift the vertical seam by one horizontal site. The shortest nontrivial translation has length at least six, so there are no extra short cycles through length five, the ordinary square links survive, cn<=2 and curvature is zero. The seam creates an odd cycle of length b+1. This is a flat torus with H=0 for J=0, scored as a null failure. **Freeze a spin-blind surface outcome in all arms** using connectedness, degree, all-square incidences, links and flat angle sum, without a spin, energy or bipartition filter. Retain the original gate separately. This control uses the same archived graphs and costs no extra dynamics. A matched J=0 arm with an edge reward -3|E| would further distinguish the AF preference for alternating spins from simple densification.

At the minimum passing counts 4/8 and 2/8 versus zero, best-case one-sided paired sign probabilities for the individual sizes are .0625 and .25. Zero of eight has a two-sided exact 95% upper endpoint .369. A bootstrap interval of [0,0] on such a count would mislead. Predeclare a paired contrast and treatment of sizes for any inferential claim. Zero hits cannot prove causal necessity. No matched monotone-cooling arm or factorial switch control isolates which change helped. H080a can test performance of the combined procedure.

**H080b has a demonstrable false-pass mechanism.** Lines 920-974 take a Fiedler ordering, bisect and greedily improve by exchanges. A feasible value is an **upper bound** on the minimum. The gate needs a lower bound. On archived 038 gentle eta=.5 N36 s5 and pure eta=0 N36 s7 I obtained 14 or 16 after numeric rebuilds, while independent binary optimization returned **12** for each. The 038 and 040 cut functions are identical. Here is a compact independent counterexample in graph6, using numeric vertex order.

    c?nuF_AA??????OA_D_@k?M__[????C???????????F_??UC??k???k???????????????@?D??@????G??s?A??k???OK_???@s???GF?

Decode with NetworkX from_graph6_bytes. It is connected, bipartite, 4-regular, has 36 vertices, 72 edges and vertex connectivity three. The frozen heuristic returns **8** here. Vertices 0 through 17 versus 18 through 35 cut **6**. HiGHS returned primal and dual bound 6. Use binary x_i, sum x_i=N/2, and minimize sum z_e subject to z_uv >= x_u-x_v and z_uv >= x_v-x_u. Fix one vertex to break complement symmetry. Require a certified optimum or infeasibility of a cut <=7, with unresolved jobs marked unknown. This is a direct relabeling failure in a downstream observable despite correct edge curvature.

**Other H080b limitations.** The 3-connected bipartite distance ratio uses just five 12m-attempt rewires per graph and drops nonbipartite rows. The code guards an empty ratio, yet H080b alone can use a single qualifying graph. Joint passage leaves at least seven. Publish denominators, raw rewire draws, attempt counts and independent null uncertainty. Prefer a preregistered sensitivity check against independent connected bipartite regular configuration draws where applicable. The nonoverlapping percentile intervals use eight independent seeds per size and 2,000 resamples. They establish a finite distance contrast, consistent also with logarithmic growth. One eta=1 hit pooled across sizes cannot establish multi-size robustness.

I recovered local slopes .987776 for the 48-vertex blow-up and 1.833703 for C6 x C8, with layer widths 4 and 6. But **C6 x C80** gives 1.843849 at the same time and is a fixed-width tube. C6 x C24 already gives 1.843849 and layer width 8. The minimum over BFS sources of maximum two-step layer-component diameter is a useful diagnostic, not a lower bound on unrestricted Urysohn width. Averages can also mix high-width defects with thin perfect states. Publish shortest noncontractible loop lengths and widths for the actual successes. No fixed-time slope and two-size distance increase prove an extended two-dimensional limit.

### 3.3 Binding promotion rule

**No promotion from the frozen flags alone. Yes to 3/4 for a clean, corrected, independently verified finite construction.** The third check in assets\progress.json is non-circularity, specifically freedom from hidden coordinates, supplied faces and null leaks. It does not impose a new N=64 or equilibrium requirement. The earlier 036 review line 196 is guidance. Its example cut of ten is stronger than the registered eight. Do not replace the registered threshold after seeing outcomes.

Before primary data, reconcile the kinetic and schedule contradictions, fix the cut certificate, freeze the independent all-row verifier and the spin-blind null comparison. For this referee decision I require the unchanged two-size hit thresholds and both full gates on fresh terminal states, exact cuts, and a strictly positive paired mean advantage in spin-blind surface incidence over J=0 at each size, independently checked with uncertainty disclosed. The last condition is my proposed non-circularity safeguard, separate from the historical H080 definitions. If a spinless arm crystallizes equally often, credit the construction separately and withdraw the spin-specific interpretation pending a new comparison. If these conditions hold, award **SPACE 3/4 and 14/28** for finite coordinate-free production with a soft valence prior and hard connectivity. Reserve claims of thermodynamic selection, exclusion of thin families and settlement for larger sizes, equilibrium evidence and competing mechanisms.

## 4. Ledger and parallel work order

**Keep the current score at 13/28.** This is a cumulative evidence score. It has no calibrated interpretation as percent completion.

| Stage | Credit | Boundary |
|---|---:|---|
| METRIC | 3 | Retain scoped fair-bit quotient result |
| SPACE | 2 | Width obstruction and finite constructions, failed full multi-size gates |
| LOCALITY | 2 | No demonstration that connectivity and locality jointly emerge in the new kernel |
| TIME | 2 | Fresh reversible damage and entropy tests on supplied geometry |
| OBJECTS | 2 | Carry forward prior detector and interaction evidence |
| SCALE | 2 | Conditional probe crossover adds no independent universality result |
| REALITY | 0 | No common autonomous rule yet |

Only the new stage claims and their implications were adjudicated here. Earlier unrelated results were not re-certified. Apply these corrections in priority order.

1. **Blocking before data.** Resolve the 040 Metropolis/heat-bath and active-window conflicts, replace the heuristic gate certificate, implement complete independent verification and register the spin-blind comparator. Preserve the frozen versions. Do not select a new schedule by looking at 040 outcomes.
2. **Blocking for mathematical credit.** Withdraw the unrestricted minimum in 13 and repair 11's transition-odds statement. Correct the graph-only biconditional wherever repeated. Record 11 certified packages pending repairs. Remove the unsupported canonical corollaries of 9 and 10 and include a checkable classification and polynomial argument.
3. **High scientific priority.** Keep all primary failures and comparator labels visible. Separate reversibility, stationarity and annealing. Report conditional denominators, finite-size uncertainty, null limitations and the distinction between local dimension proxies and asymptotic dimension.
4. **Reproducibility.** State pooled versus individual fronts, publish exact cut bounds, record complete spin states when promised, distinguish invalid proposals from rejections, and label retrospective rescues and selected movies as exploratory.

### Non-overlapping assignments

These are proposed reservations only. No worktree, experiment or thread was created.

| Owner | Exclusive IDs and files | Next falsifiable deliverable |
|---|---|---|
| Gemini Neon in project-emergence-neon | EXP-040 and even EXP-042, 044 onward. Own the 040 amendment, runner, tests, verifier and historical manuscript errata | First resolve the pre-data defects. Then run the fixed 48 jobs once. Archive full terminal states, independent gate table, exact cut certificates and paired null outcomes including failures. |
| Neon, EXP-042 | Even-ID experiment directories and outputs only | Freeze the chosen rule at 64 and a larger compatible size such as 96. Cross schedule (monotone/cyclic) with switch probability (.50/.80) at equal attempted steps per vertex, paired starts and identical terminal scoring. Include spinless and edge-reward controls. Report exact success, systole divided by sqrt(N), aspect ratio and time-rescaled return curves against thin and well-proportioned quotients. Separate optimization from any equilibrium study. |
| Astra High in a distinct future checkout based on b53d8c3 | A01, A02, A03 only. Exclusive subtree research\astra\Axx\ with specs, code, tests, data and reports | A01 builds an independent intrinsic classifier for all-square quotients, deck translations, glide type, automorphism weights and shortest essential loops. Test on the four known states, twisted spinless tori and adversarial tubes. Predeclare a label-invariant comparison of compact versus thin families across admissible sizes. This addresses entropy inside the exact sector only. |
| Astra High, A02 and A03 | Same private subtree. Read immutable Neon archives by commit and key | A02 tests a reversible local bit update on the resulting graphs with no face list, using independent damage cones, forward/backward entropy and persistent mobile-object controls. Include nonbipartite graphs or disclose a coloring requirement. A03 couples the bits back to bounded-radius reversible edge edits and tests topology survival, finite influence speed and object transport in a single trajectory. Compare frozen graph, scrambled bits and degree-matched random controls. Reject a claim of unification if only an external clock, global Wolff step or supplied geometry carries the effect. |

Leave all odd EXP IDs, including 041a, to Opus. Neon should own its experiment paths and proposed patches to the existing six manuscripts. Astra should neither edit shared runners nor regenerate central files. Reserve progress, state, logs, knowledge graph, dashboard and shared indexes for one designated integration pass after review. Exchange immutable commit IDs, array keys, parameter manifests and verdict tables. Give the implementer and the independent reviewer separate sign-off roles. A01 can start immediately using the archived states, without waiting for any new primary data.
