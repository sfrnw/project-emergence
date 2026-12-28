# Adversarial Audit (Role 6) — Proof Referee Report on Proposed Theorem #20 & Independent Skeptical Verification of EXP-056 (`H090a`, `H090b`, `H090c`)

**Reviewer**: Role 6 (Hostile Independent Skeptical Reviewer & Proof Referee)  
**Date**: 2026-12-28  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration & Proposed Proof**: `experiments/EXP-056/SPECIFICATION.md`, `mathematics/proofs/strictly_local_topological_conservation_theorem.md` (commit `cb303bf`, `2026-12-28 21:36:34 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-056/run_exp056.py`, `tests/test_exp056.py`, `reports/verification/check_056.py`, `src/emergence/visualize_exp056.py`, `assets/render_exp056_movie.py` (commit `56854ff`, `2026-12-28 21:40:02 UTC`, followed by pre-data movie-helper signature fix in commit `08d621e`, `2026-12-28 21:43:49 UTC`)
- **Primary Data, Visuals & Verifier Relaxation**: `results/EXP-056/runs.csv`, `results/EXP-056/summary.json`, `results/EXP-056/final_graphs.npz`, `results/EXP-056/movie_trajectories.json`, `assets/exp056-strictly-local-dynamics.png`, `assets/exp056-strictly-local-crystallization.gif`, plus post-data MILP upper-bound check relaxation in `reports/verification/check_056.py` and visualizers (commit `c20701d`, `2026-12-28 22:11:14 UTC`)

---

## 1. Executive Summary & Binding Verdicts

1. **Theorem #20 Certification Verdict — `ACCEPT WITH MINOR EXPOSITIONAL PATCHES` (`[DERIVED]`, `proved_theorems: 19 -> 20`)**:
   - Every claim in Parts 1–4 of `mathematics/proofs/strictly_local_topological_conservation_theorem.md` was audited line-by-line and independently brute-forced in **exact rational arithmetic (`fractions.Fraction`)** across **all `1,096` labeled simple graphs on $N \in \{3, 4, 5\}$ (`11,958` positive transitions)** plus **`194` diverse/dense/chordal/clique/bridged graphs on $N = 6$ (`4,169` positive transitions)**, directly simulating the exact swap-with-last indexing logic of `_run_stage_strictly_local_numba` (`if v == z1: v = adj[z2, dz2 - 1]`, `if c == z: c = adj[a, da - 1]`).
   - **Zero counterexamples, zero symmetry violations, zero formula discrepancies, zero adjacency-order discrepancies, and zero component-partition violations** occurred across all `16,127` checked transitions. All four parts are mathematically sound.
   - **Three minor non-blocking expositional patches** are logged in Section 3.5: (i) distinguish strict reversibility of a random mixture (or palindromic sweep) from factor-wise detailed balance / $\pi_\beta$-invariance of an asymmetric deterministic sweep $P_{\mathrm{spin}}^k P_{\mathrm{graph}}$ (the latter is non-reversible in general while retaining exact stationary distribution $\pi_\beta$); (ii) under a deterministic sweep at $H \equiv 0, p_2 = 1$, route spin reachability through $K_{1, N-1}$ rather than $K_N$ (since `L2` has zero self-loop probability at $K_N$ when $H \equiv 0, p_2 = 1$); and (iii) clarify that algorithmic radius-1/radius-3 locality of Metropolis/heat-bath evaluations requires $H(S, G)$ itself to be a sum of bounded-radius local interactions (while Parts 1–4 hold mathematically for any real-valued $H$).

2. **EXP-056 Pre-Registered Gate Verdicts — `H090a [REFUTED]`, `H090b [REFUTED]`, `H090c [REFUTED]` (`0/3 PASS`)**:
   - Strict zero-goalpost-moving enforcement confirms **all three pre-registered gates FAIL**:
     - **`H090a` (`REFUTED`, `2/3` sub-gates pass)**: `H090a.1` passes (`50/50` connected with zero Tarjan/BFS, `4/4` unit tests pass) and `H090a.2` passes (`6/10` $N = 36$ zero-Wolff flat 2D crystals, `10/10` bipartite, `10/10` `|M| = 0`), but `H090a.3` misses by **1 run** on $N = 48$ exact bipartition + zero frustration + zero magnetization (`4/6` vs `>= 5/6`, with `s0` at `frust = 1` and `s4` at `frust = 2, |M| = 2`), even though all six other $N = 48$ metrics pass (`mean frac_d4 = 0.9722`, `mean rms_kappa = 0.0565`, `mean frac_flat = 0.8545`, `mean d_s_loc_15 = 1.8449`, `mean reeb_1width = 5.833`, `6/6` exact MILP cuts `>= 10`) and `2/6` $N = 48$ runs crystallize to exact zero-Wolff flat 2D tori (`diagonal-8-6-0`, `axial-8-6-0`).
     - **`H090b` (`REFUTED`, `1/2` sub-gates pass)**: `H090b.1` passes cleanly (`0/16` crystals and `0/16` bipartite graphs in `strictly_local_edge_ctrl`), but `H090b.2` fails both statistical cutoffs: `6` vs `0` paired crystals at $N = 36$ yields one-sided exact `p = 0.015625 >= 0.01`, and paired $N = 48$ `rms_kappa` wins `5/6` (`p = 0.109375 >= 0.02`, losing only on defect-trapped `s4`: `0.0885` vs `0.0744`).
     - **`H090c` (`REFUTED`, `1/2` sub-gates pass)**: `H090c.1` passes decisively (`strictly_local_j65` beats `strictly_local_j3_barrier` `10/10` vs `0/10` on bipartition, `p = 0.0009766`, and `+6` on crystals, `6/10` vs `0/10`), but `H090c.2` fails zero-Wolff non-inferiority (`5/8` vs `7/8` crystals against `local_plus_wolff_j65` on paired seeds `s=0..7`, despite `mean |M| = 0.0 <= 2.0`).

3. **Critical Forensic Catches & Scope Discipline**:
   - **Standalone verifier `check_056.py` fails (`exit code 1`, `5` errors) due to a brittle time-dependent MILP equality assertion**: Line 164 requires `dual_lb == arch_lb` on a `15 s` time-limited HiGHS call. Under lighter CPU load, HiGHS returned **strictly stronger** lower bounds (`11, 16, 14, 16, 12`) than the archived feasibility-pass `10` on `N = 48 s1..s5`. Independent full-optimality HiGHS MILP (`mip_rel_gap = 0.0`, no early stop) solved all `6/6` graphs to exact global optimality (`14, 16, 16, 14, 16, 12`, all `>= 12 > 10`), all `50/50` non-MILP observables verified to `max_raw_diff = 6.661e-16` (`0` errors), and `2/2` independent bit-exact replays matched archived `A` and `S` bit-for-bit.
   - **Permutation equivariance verified**: Both $N = 48$ strictly local crystals (`s2: diagonal-8-6-0`, `s5: axial-8-6-0`) are `5/5` invariant under random vertex permutations on A01 key, systole, `d_s_loc_15`, and `reeb_1width`.
   - **Runtime overrun (`2.89x`) & minor spec notation mismatch**: Total wall time was `692.47 s` vs `<= 240 s` target (single defect run `strictly_local_j65_N48_s4` took `366.4 s` due to general MCF fallback on degree-$5$ edges). `SPECIFICATION.md` Section 2.1 wrote the congestion sum over non-edges $\{u, v\} \notin E(G)$, whereas the code/tests/verifier sum over all pairs $u < v$ (zero impact on all `50/50` archived final graphs, which have `0` edges with $(A^2)_{u,v} > 2$).
   - **Honest accounting of residual global structure**: While all graph transitions, energy deltas, and primary-arm spin updates are strictly radius-$\le 3$ local with zero Tarjan/BFS and zero Wolff, the protocol still uses a global uniform vertex sampler $z \sim \mathrm{Unif}(V)$, a shared global annealing schedule $T(t)$ and mixture weights $(p_2, p_3, p_s)$, a single pre-MCMC connectivity filter on $G_0$, and global Wolff cluster flips on the `8`-run `local_plus_wolff_j65` comparison arm.
   - **Evidence Ledger Ruling**: Ledger **HELD at `14/28`** (`SPACE = 3/4`, `LOCALITY = 2/4`, zero gate upgrades). Certified theorem counter advances **`proved_theorems: 19 -> 20`**.

---

## 2. Check 1 — Git Provenance, Kernel Locality Lock & Pre-Data Tests

### 2.1 Strict Pre-Registration Chronology & Post-Code Immutability

Linear git ancestry verified via `git merge-base --is-ancestor`:
- `cb303bf < 56854ff`: exit code `0` (`PASS`)
- `56854ff < 08d621e`: exit code `0` (`PASS`)
- `08d621e < c20701d`: exit code `0` (`PASS`)

| Stage | Commit | Exact UTC Timestamp | Scope | Audit Verdict |
|---|---|---|---|---|
| 1. Pre-Registration & Proof | `cb303bf` | `2026-12-28 21:36:34 UTC` | `SPECIFICATION.md` (`93` lines), `strictly_local_topological_conservation_theorem.md` (`82` lines) | Frozen strictly before code & primary data |
| 2. Runner, Tests & Verifier | `56854ff` | `2026-12-28 21:40:02 UTC` | `run_exp056.py` (`798` lines), `test_exp056.py` (`148`), `check_056.py` (`218`), visualizers | Strictly after spec (`+3m 28s`) & before data |
| 3. Pre-Data Snapshot Fix | `08d621e` | `2026-12-28 21:43:49 UTC` | `run_exp056.py` (`+13/-8` lines, `_snapshot_frame` `positions()` call only) | Strictly before primary data; kernel untouched |
| 4. Primary Data & Visuals | `c20701d` | `2026-12-28 22:11:14 UTC` | `results/EXP-056/*` (`114.1 KB <= 15 MB`), visuals, `check_056.py` MILP UB relaxation | Strictly after code (`+27m 25s`); frozen spec/runner/tests untouched |

- **Post-code immutability**: `git diff --stat 08d621e..c20701d -- experiments/EXP-056/SPECIFICATION.md experiments/EXP-056/run_exp056.py tests/test_exp056.py mathematics/proofs/strictly_local_topological_conservation_theorem.md` returned empty output (`0` lines changed).
- **Shared-library immutability**: `git diff --stat cb303bf..c20701d -- src/emergence/compute.py src/emergence/layout3d.py experiments/EXP-050/run_exp050.py` returned empty output (`0` files changed).
- **Seed stream disjointness**: Repository-wide scan of `experiments/EXP-*/run_exp*.py` confirms `SeedSequence([56056, 117])` is strictly disjoint from all prior streams (`EXP-001e..EXP-054`, including `EXP-050 [50050, 107]`, `EXP-052 [52052, 109]`, and `EXP-054 [54054, 113]`).

### 2.2 Direct Locality Audit of `_run_stage_strictly_local_numba`

Line-by-line inspection of `_run_stage_strictly_local_numba` (`experiments/EXP-056/run_exp056.py`, lines 105–420) and its called Numba helpers (`_toggle_fast`, `_eval_local_orc_delta_ultra`, `_wolff_fast` in `experiments/EXP-050/run_exp050.py`):

- **Verified ZERO non-local graph operations**:
  - `0` Tarjan bridge DFS, BFS, or global connectivity checks anywhere in the MCMC loop.
  - `0` global pair sampling across $V \times V$ and `0` global 2-edge switches across $E(G) \times E(G)$.
  - `0` global edge-count $|E(G)|$ counters or Hastings log-ratio corrections (acceptance uses pure symmetric Metropolis `u01 < math.exp(-dH * inv_T)`).
  - `wolff_every == 0` enforced across all `5` strictly local arm specs (`42/50` runs); `_wolff_fast` executes only when `wolff_every > 0` (`local_plus_wolff_j65`, `8` runs).
  - Every energy delta (`d_spin`, `d_deg`, `d_cong`, `d_k2`) inspects only vertices/edges within graph radius $\le 3$ of the modified edge(s). Running accumulators `sum_k2` and `sum_cong` are never read inside any proposal or acceptance decision.
- **Residual global / non-local elements (explicitly documented)**:
  1. **Uniform vertex index selection** ($z \sim \mathrm{Unif}(V)$ for each graph move and `spin_picks = 4` sequential uniform vertex picks per step): standard fixed-$N$ asynchronous Glauber/Metropolis clock over $V = \{0, \dots, N-1\}$.
  2. **Global annealing schedule $T(t)$ and mixture weights $(p_2(t), p_3(t), p_s(t))$**: external spatially uniform temperature/protocol clock across all $N$ vertices.
  3. **Pre-MCMC initial connectivity filter**: `make_paired_connected_er` (line 448) resamples $G_0 \sim G(N, 4.5/(N-1))$ until `nx.is_connected` *once before MCMC begins* to initialize inside $\mathcal{C}_N$.
  4. **Non-local comparison arm**: `local_plus_wolff_j65` (`8` runs) deliberately enables global Wolff cluster flips (`wolff_every = 80`) as a benchmark.
  5. **Minor Hamiltonian sum notation mismatch**: `SPECIFICATION.md` Section 2.1 writes $\eta \sum_{\{u, v\} \notin E(G)} \max(0, c(u, v) - 2)^2$, whereas `_compute_full_state`, `_toggle_fast`, `test_exp056.py`, and `check_056.py` sum over all unordered pairs $u < v$ (including edges with $(A^2)_{u,v} \ge 3$). Both definitions are identical on every triangle-free/bipartite graph, and direct inspection confirmed `0/50` archived final graphs contain any edge with $(A^2)_{u,v} > 2$.

### 2.3 Pre-Data Unit Tests & Standalone Verifier Audit

1. **Pre-data unit tests** (`pytest -v tests/test_exp056.py`):
   - `test_exact_n5_728_connected_boltzmann_both_af_and_spinless`: **PASSED**
   - `test_theorem20_part2_disconnected_component_partition_conservation`: **PASSED**
   - `test_theorem20_part4_star_graph_fixed_point_without_l2`: **PASSED**
   - `test_strictly_local_source_code_lock`: **PASSED**
   - Result: **`4 passed in 7.52s`** (exit code `0`).

2. **Standalone verifier (`reports/verification/check_056.py`) — Forensic Bug Catch**:
   - Executing `reports/verification/check_056.py` directly returned **exit code `1` (`CHECK_056 FAILED`, `5 errors in 42.4s`)**:
     - `strictly_local_j65_N48_s1 MILP dual_lb mismatch: indep=11 vs arch=10`
     - `strictly_local_j65_N48_s2 MILP dual_lb mismatch: indep=16 vs arch=10`
     - `strictly_local_j65_N48_s3 MILP dual_lb mismatch: indep=14 vs arch=10`
     - `strictly_local_j65_N48_s4 MILP dual_lb mismatch: indep=16 vs arch=10`
     - `strictly_local_j65_N48_s5 MILP dual_lb mismatch: indep=12 vs arch=10`
   - **Root cause**: `exact_min_bisection_milp(A, threshold=10, time_limit=15.0)` in `run_exp050.py` stops after `15 s` and, if `dual_lb < 10`, runs a feasibility pass that returns `dual_lb = 10` on infeasibility. During the `12`-worker primary run, CPU contention pushed all `6` runs into the feasibility pass (`arch_lb = 10`), whereas under lighter load `check_056.py` achieved **strictly stronger** lower bounds (`11–16 >= 10`). Commit `c20701d` relaxed `primal_ub == arch_ub` in `check_056.py` (lines 162–168) but left the brittle equality `if dual_lb != arch_lb or dual_lb < 10:`.
   - **Independent full verification**: Running all `50/50` non-MILP checks (exact SciPy HiGHS LP curvature, congestion, energy, degrees, bipartiteness, frustration, magnetization, A01 classification, `d_s_loc_15`, `reeb_1width`, `summary.json` gate recomputation) passed with **`0` errors (`max_raw_diff = 6.661e-16`)**, and **`2/2` independent bit-exact replays** (`strictly_local_j65_N36_s0`, `94.67 s`, `E = -468.0`, `torus-36-5-1`; `strictly_local_edge_ctrl_N36_s0`, `53.82 s`, `E = -462.21875`) matched archived `A` and `S` bit-for-bit (`A_eq = S_eq = True`).

---

## 3. Check 2 — Hostile Line-by-Line Audit of Proposed Theorem #20

### 3.1 Part 1 — Exact Proposal Symmetry & Swap-With-Last Sampling Verification

A critical code-to-proof check targeted the swap-with-last neighbor exclusion in `_run_stage_strictly_local_numba`:
- In `L3` (lines 193–196): `ib = rb % (dz2 - 1); v = adj[z2, ib]; if v == z1: v = adj[z2, dz2 - 1]`.
- In `LS` (lines 310–319): `ic = rc % (da - 1); c = adj[a, ic]; if c == z: c = adj[a, da - 1]` (and identically for `d` from `adj[b]`).

**Exact uniformity proof**: Because `z1` is guaranteed to appear exactly once in `adj[z2, 0 : dz2]` (simple undirected graph with unique adjacency entries), `ib` ranges uniformly over `{0, ..., dz2 - 2}`:
- If `z1` sits at index `dz2 - 1`, `v == z1` is never triggered and `adj[z2, 0 : dz2 - 1]` enumerates $N(z_2) \setminus \{z_1\}$ bijectively.
- If `z1` sits at index $p < d_{z_2} - 1$, indices $\{0, \dots, d_{z_2}-2\} \setminus \{p\}$ hit every element of $N(z_2) \setminus \{z_1, \text{adj}[z_2, d_{z_2}-1]\}$ once each, and index $p$ maps to $\text{adj}[z_2, d_{z_2}-1] \neq z_1$.
Hence both `L3` and `LS` sample **exactly uniformly** over $N(z_2) \setminus \{z_1\}$, $N(a) \setminus \{z\}$, and $N(b) \setminus \{z\}$ for **every** permutation of `adj` (up to standard `uint64 % k` bias $< 10^{-17}$).

**Exhaustive exact rational brute-force verification (`fractions.Fraction`)**:
We coded the exact sampling logic of `_run_stage_strictly_local_numba` (with randomly shuffled AND reversed adjacency lists to test `z1`/`z` at index `0`, interior indices, and index `deg - 1`) and compared every positive transition against both its reverse transition $Q(G' \to G)$ and the closed-form formulas in Theorem 20 Section 2 (explicitly checking chordal/clique subgraphs like $K_4$, $K_5$, $K_6$, and $K_6 - e$ where multiple paths/chords overlap):

| Graph Set | Graphs Checked | Positive Transitions (`L2` / `L3` / `LS`) | Symmetry Violations (`L2, L3, LS`) | Formula vs Code Mismatches | Adjacency-Order Mismatches | Part 2 Partition Violations |
|---|---:|---|---:|---:|---:|---:|
| **All $N = 3$** | `8` (`4` conn.) | `6` / `0` / `0` | `0, 0, 0` | `0` | `0` | `0` |
| **All $N = 4$** | `64` (`38` conn.) | `168` / `84` / `0` | `0, 0, 0` | `0` | `0` | `0` |
| **All $N = 5$** | `1,024` (`728` conn.) | `5,920` / `4,940` / `840` | `0, 0, 0` | `0` | `0` | `0` |
| **$N = 6$ stress suite** ($K_6$, all $15$ $K_6 - e$, $K_{1,5}$, $C_6$, $K_{3,3}$, $W_6$, octahedron, $K_3 \cup K_3$, barbell, $P_6$, $170$ ER $p \in [0.2, 0.9]$) | `194` | `1,894` / `1,852` / `423` | `0, 0, 0` | `0` | `0` | `0` |

Every algebraic expression in Theorem 20 Section 2 (`L2`, `L3`, `LS`), including chordal double-contributions in `L3` (ordered $(z_1, z_2)$ pairs vs $(z_2, z_1)$ pairs on $K_4 - e$) and dual-bridge centers in `LS` (a center $z$ adjacent to all four of $\{a, b, c, d\}$ appearing in both sums), is **100% exact**.

### 3.2 Part 2 — Connected-Component Partition Conservation

- **`L2`**: Path $u - z - v$ avoids $\{u, v\}$ and persists in $G$ and $G'$.
- **`L3`**: Distinctness of $\{z_1, z_2, u, v\}$ ensures 3-path $u - z_1 - z_2 - v$ avoids $\{u, v\}$ and persists in $G$ and $G'$.
- **`LS`**: Distinctness of $\{z, a, b, c, d\}$ preserves $\{z, a\}, \{z, b\} \in E(G) \cap E(G')$; any walk using $\{a, c\}$ reroutes via $a - z - b - c$ in $G'$ and any walk using $\{b, d\}$ reroutes via $b - z - a - d$ in $G'$ (and symmetrically for $G' \to G$).
- **Brute-force check**: `0` violations across all `16,127` transitions on $N = 3, 4, 5, 6$. **AIRTIGHT.**

### 3.3 Part 3 — Global Ergodicity on $\mathcal{C}_N$ & Edge-Case Audit

- **Edge case $N = 3$**: $\mathcal{C}_3$ consists of three copies of $P_3 = K_{1,2}$ and $K_3$. `L2` connects every $P_3 \leftrightarrow K_3$ directly and stays at $P_3$ with probability $2/3 > 0$ even when $H \equiv 0$ and $p_2 = 1$.
- **General $N \ge 3, T > 0, p_2 > 0$**: Every non-complete connected $G$ has a distance-2 pair $u - z - v$ along a shortest path between any non-adjacent pair; `L2` strictly increases $|E(G)|$ with positive probability until reaching $K_N$, and exact symmetry (Part 1) + $T > 0$ yields positive reverse probability to any $G' \in \mathcal{C}_N$.
- **All disconnected partitions**: Brute-force graph BFS verified that `L2` alone (`p_2 = 1`) is irreducible AND has a strictly positive self-loop on every non-trivial partition across all `5` partitions at $N = 3$, all `15` partitions at $N = 4$, and all `52` partitions at $N = 5$.
- **Two subtle deterministic-sweep edge cases discovered** (logged in Section 3.5 as non-blocking expositional patches):
  1. An asymmetric deterministic sweep $P_{\mathrm{spin}}^k P_{\mathrm{graph}}$ (such as `spin_picks = 4` followed by `1` graph move in `run_exp056.py`) is **not reversible** in general because $P_{\mathrm{spin}}$ and $P_{\mathrm{graph}}$ do not commute; however, each factor satisfies detailed balance with respect to $\pi_\beta$, so $\pi_\beta P_{\mathrm{spin}}^k P_{\mathrm{graph}} = \pi_\beta$, preserving exact unique stationarity.
  2. When $H \equiv 0$ and $p_2 = 1$, `L2` has zero self-loop probability at $K_N$ (every vertex has degree $N - 1 \ge 2$ and every edge deletion is accepted with probability `1`). Under a random mixture, $N$ consecutive spin picks still occur at $K_N$ with positive probability; under a deterministic sweep, spin reachability holds identically by routing through $K_{1, N-1}$ (which has graph self-loop probability $\ge (N - 1)/N > 0$ even at $H \equiv 0, p_2 = 1$) rather than $K_N$.

### 3.4 Part 4 — Necessity of `L2` ($p_2 > 0$) on $K_{1, N-1}$

- For $N = 3$, $K_{1,2} = P_3 \neq K_3$ has insufficient vertices for `L3` ($4$) and `LS` ($5$).
- For $N \ge 4$, the unique vertex of degree $\ge 2$ is the center `0`, whose neighbors all have degree `1 < 2`, rejecting `100%` of `L3` and `LS` proposals.
- Computationally confirmed across all $N = 3..10$: exact `0` `L3` transitions, `0` `LS` transitions, and $\binom{N-1}{2}$ `L2` transitions on $K_{1, N-1}$. **AIRTIGHT.**

### 3.5 Minor Non-Blocking Expositional Patches (Theorem #20)

1. **Part 3 reversibility wording**: Qualify "reversible" as holding for random mixtures (or palindromic sweeps $P_{\mathrm{spin}}^{k/2} P_{\mathrm{graph}} P_{\mathrm{spin}}^{k/2}$), whereas asymmetric deterministic sweeps $P_{\mathrm{spin}}^k P_{\mathrm{graph}}$ preserve $\pi_\beta$ via factor-wise detailed balance (global balance).
2. **Section 4 deterministic-sweep spin reachability at $H \equiv 0, p_2 = 1$**: Note that under deterministic sweeps, arbitrary spin flips are realized at $K_{1, N-1}$ (which retains a positive graph self-loop $\ge (N - 1)/N > 0$ even when $H \equiv 0, p_2 = 1$) rather than staying at $K_N$.
3. **Section 1 locality scope of $H(S, G)$**: Clarify that Parts 1–4 hold mathematically for any real-valued $H(S, G)$ (using exact single-spin conditional heat-bath), while strict radius-1/radius-3 *algorithmic* locality of energy evaluations requires $H$ itself to be a sum of bounded-radius local terms (as in Theorem 1).

---

## 4. Check 3 — Independent Exact MILP, Permutation Equivariance & Forensic Gate Audit of EXP-056

### 4.1 Independent Exact Global-Optimality MILP Min-Bisection (`N = 48 strictly_local_j65`)

Solving the exact min-bisection MILP to **certified global optimality (`mip_rel_gap = 0.0`, no early-stop threshold)** on all `6` $N = 48$ `strictly_local_j65` graphs confirms every single graph substantially exceeds the `>= 10` threshold:

| Seed | Degree Distribution | Bipartite / `frust` / `\|M\|` | A01 Surface Class | Archived `(ub, lb)` | Independent Exact MILP Optimum (`primal == dual`) | Status | Meets `>= 10` |
|---:|---|---|---|---:|---:|:---:|:---:|
| `s0` | `{4: 46, 5: 2}` | `False` / `1` / `0` | — | `(17, 10)` | **`14`** | `0` (exact) | PASS |
| `s1` | `{4: 48}` | `True` / `0` / `0` | — | `(18, 10)` | **`16`** | `0` (exact) | PASS |
| `s2` | `{4: 48}` | `True` / `0` / `0` | `diagonal-8-6-0` (compact, $L=8$) | `(16, 10)` | **`16`** | `0` (exact) | PASS |
| `s3` | `{4: 46, 5: 2}` | `True` / `0` / `0` | — | `(22, 10)` | **`14`** | `0` (exact) | PASS |
| `s4` | `{4: 44, 5: 4}` | `False` / `2` / `2` | — | `(20, 10)` | **`16`** | `0` (exact) | PASS |
| `s5` | `{4: 48}` | `True` / `0` / `0` | `axial-8-6-0` (intermediate, $L=6$) | `(12, 10)` | **`12`** | `0` (exact) | PASS |

### 4.2 Independent Permutation-Equivariance Audit (`N = 48` Zero-Wolff Crystals)

Both $N = 48$ strictly local crystals were subjected to `5` independent random vertex relabelings $A' = P A P^\top$:
- `strictly_local_j65_N48_s2` (`diagonal-8-6-0`, $L_{\mathrm{sys}} = 8$, `d_s_loc_15 = 1.840188`, `reeb_1width = 6`): **`5/5` invariant** (`classify_flat_surface_strict`, A01 key, systole, `d_s_loc_15` within `1e-12`, `reeb_1width`).
- `strictly_local_j65_N48_s5` (`axial-8-6-0`, $L_{\mathrm{sys}} = 6$, `d_s_loc_15 = 1.814260`, `reeb_1width = 6`): **`5/5` invariant** across all five invariants.

### 4.3 Strict Pre-Registered Gate Audit (`0/3 PASS` — Zero Goalpost Moving)

| Gate | Verdict | Sub-Gate Status | Exact Numbers & Failing Margins |
|---|---|---|---|
| **`H090a`** | **`REFUTED`** | `H090a.1` PASS; `H090a.2` PASS; `H090a.3` **FAIL** | `50/50` connected (`0` Tarjan/BFS); $N=36$: `6/10` crystals (`>= 5/10`), `10/10` bip (`>= 9/10`), `10/10` `\|M\| = 0`; $N=48$: **missed `bip & frust==0 & |M|==0` by 1 run (`4/6` vs `>= 5/6`)** (`s0` has `frust = 1`, `s4` has `frust = 2, |M| = 2`). All 6 other $N=48$ checks pass (`frac_d4 = 0.9722 >= 0.90`, `rms_kappa = 0.0565 <= 0.12`, `frac_flat = 0.8545 >= 0.70`, `d_s_loc_15 = 1.8449 >= 1.65`, `reeb_1width = 5.833 >= 5.20`, `6/6` exact MILP `12–16 >= 10`). |
| **`H090b`** | **`REFUTED`** | `H090b.1` PASS; `H090b.2` **FAIL** | Spinless control gave `0/16` crystals and `0/16` bipartite (`PASS`), but `H090b.2` missed both p-value cutoffs: $N=36$ paired crystals `6` vs `0` gives one-sided `p = 0.015625 >= 0.01`, and $N=48$ paired `rms_kappa` won **`5/6`** (`p = 0.109375 >= 0.02`; lost on `s4`: `0.088497` vs `0.074390`). |
| **`H090c`** | **`REFUTED`** | `H090c.1` PASS; `H090c.2` **FAIL** | Local barrier confirmed cleanly (`10/10` vs `0/10` bip, `p = 0.0009766 < 0.02`; `6/10` vs `0/10` crystals, $\Delta = +6 \ge +4$). Zero-Wolff non-inferiority failed on paired `s=0..7`: **`5/8` vs `7/8`** crystals (`strictly_local_j65` won `s6`, lost `s2, s3, s5` to `local_plus_wolff_j65`), despite `mean |M| = 0.0 <= 2.0`. |

### 4.4 Separating What IS Robustly Established From What Failed

- **Robustly Established Scientific Findings**:
  1. **Exact zero-Tarjan topological conservation**: `50/50` (`100%`) primary runs remained single-component (`lcc_frac == 1.0`) across `> 26 million` strictly local graph steps with zero global connectivity guards, matching Theorem 20 Part 2.
  2. **First zero-Wolff, zero-global-move flat 2D manifold crystals**: `6/10` at $N = 36$ (`diagonal-6-6-0` $\times 3$, `torus-36-5-1` $\times 2$, `torus-12-5-3` $\times 1$) and `2/6` at $N = 48$ (`diagonal-8-6-0`, `axial-8-6-0`) reached exact zero-curvature flat 2D square-tiled manifolds (`rms_kappa = 0.0`, `sum_cong = 0`, `|M| = 0`) under 100% strictly local radius-$\le 3$ dynamics.
  3. **Exact mechanistic confirmation of the local odd-cycle barrier (`2\lambda - 2|J|`)**: On `10/10` paired $N = 36$ seeds, `strictly_local_j3_barrier` ($+9.0$ barrier) vs `strictly_local_j65` ($+2.0$ barrier) produced `0/10` vs `10/10` bipartite (`p = 0.0009766`) and `0/10` vs `6/10` crystals. Forensic inspection showed every `10/10` `j3` graph ended as a balanced `{4: 36}`, `|M| = 0` graph with **exactly `2` frustrated edges** (`14/20` in triangles, `6/20` in 5-cycles; deleting those 2 edges makes `10/10` graphs bipartite) — the minimal non-zero frustration count forced by degree-sum parity ($|E_{++}| = |E_{--}| = 1$) once the two odd-cycle defects separate beyond `LS`'s radius-2 reach.
  4. **Causal necessity of AF spins**: `0/16` spinless matched-energy control graphs reached bipartition or flatness, vs `14/16` bipartite and `8/16` exact flat 2D crystals under active AF spins (`J = -6.5`).
- **Genuine Limitations Exposed by the Failed Gates**:
  1. **Wolff kinetic advantage remains real (`7/8` vs `5/8` at $N = 36$)**: Turning on global Wolff cluster flips (`wolff_every = 80`) improved crystallization on `3` paired seeds (`s2, s3, s5`) while losing `1` (`s6`) and cut mean $N = 36$ runtime from `108.6 s` to `73.4 s`. Purely local single-spin heat-bath self-balances magnetization (`|M| = 0` on `10/10` at $N = 36$) but anneals residual domain/curvature defects more slowly than Wolff.
  2. **Incomplete $N = 48$ bipartition (`4/6`)**: Two $N = 48$ runs (`s0`, `s4`) retained `2–4` degree-$5$ vertices and `1–2` frustrated edges under the strictly local schedule, causing `H090a.3` to fail and driving `s4`'s paired `rms_kappa` loss in `H090b.2`.
  3. **Wall-clock overrun (`692.47 s` vs `<= 240 s`, `2.89x`)**: Non-4-regular defects trigger the general integer MCF curvature fallback (`s4` at $N = 48$ took `366.4 s` alone vs `95–104 s` for `{4: 48}` runs).

---

## 5. Final Binding Rulings & Evidence Ledger Summary

| Item | Binding Audit Verdict | Ledger Impact |
|---|---|---|
| **Proposed Theorem #20** (`strictly_local_topological_conservation_theorem.md`) | **`ACCEPT WITH MINOR EXPOSITIONAL PATCHES`** (`[DERIVED]`) | **`proved_theorems: 19 -> 20`** |
| **`H090a`** (Strictly local conservation & 2D crystallization) | **`REFUTED`** (`H090a.1` & `H090a.2` PASS; `H090a.3` missed `bip&frust0&mag0` by `1` run: `4/6` vs `>= 5/6`) | No upgrade |
| **`H090b`** (Causal necessity of AF spins, strictly local) | **`REFUTED`** (`0/16` ctrl PASS; `N=36` `p = 0.015625 >= 0.01`, `N=48` rms wins `5/6`, `p = 0.1094`) | No upgrade |
| **`H090c`** (Local barrier & zero-Wolff non-inferiority) | **`REFUTED`** (`H090c.1` PASS `10/10` vs `0/10`, `p = 0.000977`; `H090c.2` FAIL `5/8` vs `7/8` against Wolff) | No upgrade |
| **Evidence Ledger (`SPACE`, `LOCALITY`, Total)** | **UNCHANGED / HELD** | **`SPACE = 3/4`**, **`LOCALITY = 2/4`**, **Total `14/28`** |
| **Non-Retroactive Follow-Up Action Items** | (1) Apply the 3 minor expositional patches to Theorem #20 (Section 3.5); (2) Fix brittle `dual_lb != arch_lb` assertion in `reports/verification/check_056.py` (or solve MILP to exact optimality) in future verifier templates; (3) Add fast bipartite mixed-degree curvature evaluation to eliminate the `2.89x` runtime overrun on degree-$5$ defects; (4) Fix the minor non-edge vs all-pair congestion notation discrepancy in future specifications. | Do not mutate archived `EXP-056` data |
