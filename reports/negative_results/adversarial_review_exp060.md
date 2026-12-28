# Adversarial Audit (Role 6) — Proof Referee Report on Proposed Theorem & Independent Skeptical Verification of EXP-060 (`H092a`, `H092b`, `H092c`)

**Reviewer**: Role 6 (Hostile Independent Skeptical Referee & Proof Auditor)  
**Date**: 2026-12-28  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration & Proposed Proof**: `experiments/EXP-060/SPECIFICATION.md`, `mathematics/proofs/all_to_all_emergent_locality_theorem.md` (commit `a5a4af7`, `2026-12-28 22:25:38 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-060/run_exp060.py`, `tests/test_exp060.py`, `reports/verification/check_060.py`, `src/emergence/visualize_exp060.py`, `assets/render_exp060_movie.py` (commit `62bdffa`, `2026-12-28 22:36:22 UTC`)
- **Primary Data, Visuals & Label-Offset Patch**: `results/EXP-060/runs.csv`, `results/EXP-060/summary.json`, `results/EXP-060/final_graphs.npz`, `results/EXP-060/movie_data.json`, `assets/exp060-emergent-locality.png`, `assets/exp060-all-to-all-self-wiring.gif`, plus a 10-line label-offset edit in `src/emergence/visualize_exp060.py` (commit `ab77f7e`, `2026-12-28 22:57:19 UTC`)

---

## 1. Executive Summary & Binding Rulings

1. **Proposed Theorem Certification Verdict — `ACCEPT WITH MINOR EXPOSITIONAL PATCHES` (`[DERIVED]`, eligible for `proved_theorems: 19 -> 20` after applying the 4 non-blocking patches in Section 3.5)**:
   - Every claimed inequality and characterization in Parts 1–4 of `mathematics/proofs/all_to_all_emergent_locality_theorem.md` is **mathematically true**.
   - **Exhaustive flat-surface verification of Part 3(a)–(b)**: Implementing the proof's exact explicit bisection constructions directly on all **`526/526` bipartite `A01` surfaces** (`research/astra/A01/classes.csv`, up to `N = 480`), all **`189/189` admissible bipartite flat surfaces at small even `N in [18, 64]`**, and **`8/8` odd-`q` axial Klein bottles** yielded **`0` cut violations**, **`0` sub-claim violations**, and **`0` diameter/mean-distance bound violations**. The sharpest explicit ratio across all 526 `A01` surfaces is `0.9380` on `diagonal-30-16-0` (`N = 480`, `cut = 60` vs `2*sqrt(2N) + 2 = 63.97`), confirming the Minkowski/AM-GM leading constant `2*sqrt(2)` is asymptotically tight.
   - **Four minor non-blocking expositional patches identified**: (i) Part 3(c) line 130 has a genuine off-by-one slip in the proof step ($B(u, r_0') \cap B(v, r_0') \neq \emptyset$ yields $2r_0'$, not $2r_0' - 1$, which exceeds $2\lceil \dots \rceil + 1$ when $\frac{\ln(N/2)}{\ln(1+c/4)} \in \mathbb{Z}$), cleanly repaired in two lines via $k = \lceil \frac{\ln(N/2)}{\ln(1+c/4)} \rceil$ and edge expansion across a disjoint $(N/2, N/2)$ partition; (ii) Part 3(a) line 97 contains an inaccurate parenthetical remark for odd $M$ (`unless |s_tilde_i| = 0, which only reduces crossing edges to 0!`), cleanly repaired by noting $0 < |p_0|, |q_0| \le \sqrt{2N}/g < N/g = M$ for $N \ge 18$, so $\tilde{s}_i = 0$ is impossible when $p_0, q_0 \neq 0$; (iii) Part 4 line 137 should replace the informal "4-edge-connected on each side" sentence with the exact 3-line fiber-count proof of $b(C_{2L}[2K_1]) = 8$; (iv) minor notation clarification in Part 1(c) ($c = c_{uk} - 2$) and Part 2(a) ($\max_{u \neq v}(A^2)_{uv} \le 2$ vs strict $(0, 2)$-graph terminology, plus the one-line multilinearity bound showing $E_{\mathrm{phase1}}(S, W) \ge N f(4)$ over the full continuous hypercube $\mathcal{W}_N$).

2. **`EXP-060` Pre-Registered Gate Verdicts — `H092a [OBSERVED]`, `H092b [REFUTED]`, `H092c [OBSERVED]` (`2/3 PASS`)**:
   - **`H092a` (`OBSERVED`, `9/9` sub-checks PASS)**: `16/16` dense `[0.4, 0.6]` starts collapsed cleanly to exact binary (`max_nonbin = 0.0`), `16/16` Phase-1 bipartite, `16/16` connected bipartite 4-regular triangle-free terminal graphs, yielding `6/8` (`75%`) exact `A01` flat 2D manifolds at `N = 36` (`rms_kappa = 0.0194`, `squares = 35.75`) and `2/8` (`25%`) at `N = 48` (`rms_kappa = 0.0648`, `squares = 46.625`).
   - **`H092b` (`REFUTED`, `6/9` archived sub-checks PASS; `7/9` under certified exact MILP)**:
     - Archived `8s`/`6s` MILPs failed `diam_gt_shuf_16_16` (`15/16`, `af_info_ricci_N48_s6` has `diam = 5` vs `diam_shuf = 5.1`), `non_pinched_3conn_milp_N36` (`dual_lb_min = 5 < 6`), and `non_pinched_3conn_milp_N48` (`dual_lb_min = 5 < 8`).
     - **Critical forensic discovery (asymmetric `8s` vs `6s` MILP timeout confound)**: Solving **all `16/16` primary AF graphs AND all `32/32` paired shuffled webs to certified global optimality (`48/48` `opt = True`)** proves that `bal_cut >= 12` on **`16/16`** AF runs (`min = 12`, means `13.25` at `N = 36` and `14.25` at `N = 48`), flipping `non_pinched_3conn_milp` to `PASS` — **but simultaneously exposes massive upward bias in the `6s`-timeout shuffled-web upper bounds (`16.25 -> 13.75` at `N = 36`, `23.31 -> 16.75` at `N = 48`), flipping `cut_lt_shuf_pooled_ge12_p05` from `PASS` (`13/16, p = 0.0106`) to `FAIL` (`11/16` wins, `4` losses, `1` tie, `p = 0.0592 >= 0.05`)!** Thus **`H092b` remains strictly `REFUTED` even after eliminating all solver timeouts.**
   - **`H092c` (`OBSERVED`, `5/5` sub-checks PASS)**: `hebb_pos_ricci` produced `0/16` flat 2D manifolds and `0/16` bipartite graphs (`16/16` triangles; paired flat-yield `p = 0.00391`), while pinching into 1-/2-connected necks in `4/8` runs at `N = 48` (`bal_cut = 2..6`, inflating naive `dist_ratio` to `1.283` above `AF + Ricci`'s `1.191`, which Part 4's anti-pinch + `Reeb 1-width` + `d_s_loc_15` diagnostics cleanly detect); `hebb_pos_pure` stayed expander-like (`dist_ratio = 0.998 / 0.993`, `0/16` flat, losing `16/16` on `mean_dist` and `squares`).

3. **Binding Stage 3 Rubric Ruling — `VETO PROMOTION: LOCALITY STAYS STRICTLY AT 2/4 (TOTAL 14/28)`**:
   - Beyond `H092b`'s strict refutation (both archived and under certified exact MILP), forensic analysis of `A1` vs `A` establishes a **fundamental mechanistic gap** relative to the `LOCALITY` frontier (`EXP-008v`):
     1. **Phase 1 (the continuous all-to-all dynamics) produces ZERO spatial locality**: Against bipartite-matched degree-preserving shuffled webs, Phase 1's output `A1` has `dist_ratio = 0.9949` (`N = 36`) and `0.9961` (`N = 48`), with fewer squares than random bipartite graphs (`22.75 vs 24.54` and `22.00 vs 23.60`), `Reeb 1-width = 4.00`, `rms_kappa = 0.30–0.34`, and `0/16` flat manifolds. Its modest `1.033 / 1.031` ratio against non-bipartite shuffled webs is purely a bipartite-vs-nonbipartite artifact.
     2. **Phase 2 erases 100% of `W0` and `A1`'s edge structure via global non-local discrete MCMC moves**: Edge recall `|E(A1) ∩ E(A)| / |E(A)|` is **`19.62%`** at `N = 36` (below random bipartite chance `72/324 = 22.22%`) and **`14.19%`** at `N = 48` (below random bipartite chance `96/576 = 16.67%`). Mean `W0` on terminal edges `A` drops to pure noise (`0.5028 / 0.5026` vs `0.4997 / 0.4993`; `1/16` at `p < 0.05`). Only the 1-bit balanced spin bipartition survives (`16/16`, `100%`). Phase 2 is the discrete `EXP-054` MCMC crystallizer (with global uniform edge add/delete, global 2-switches, and global Wolff cluster flips) warm-started at `T = 10.0` from `A1`.
     3. **Severe `3.96x` runtime overrun (`830.79 s` vs `210 s` hard budget)** and Panel B figure-label overstatement (plotting non-converged asymmetric-timeout UBs under the axis label "Exact HiGHS MILP Min-Bisection Width" and `p = 0.011`).

---

## 2. Check 1 — Git Provenance, Budgets, Pre-Data Tests, Verifier & Visual Hygiene

### 2.1 Chronological Git Ancestry & Post-Code Immutability

Strict linear ancestry verified via `git merge-base --is-ancestor`:
- `a5a4af7 < 62bdffa`: exit code `0` (`PASS`)
- `62bdffa < ab77f7e`: exit code `0` (`PASS`)

| Stage | Commit | Exact UTC Timestamp | Scope | Audit Verdict |
|---|---|---|---|---|
| 1. Pre-Registration & Proof | `a5a4af7` | `2026-12-28 22:25:38 UTC` | `experiments/EXP-060/SPECIFICATION.md` (`101` lines), `mathematics/proofs/all_to_all_emergent_locality_theorem.md` (`141` lines) | Frozen strictly before code & primary data |
| 2. Runner, Tests & Verifier | `62bdffa` | `2026-12-28 22:36:22 UTC` | `run_exp060.py` (`1813` lines), `test_exp060.py` (`248`), `check_060.py` (`343`), `visualize_exp060.py` (`183`), `render_exp060_movie.py` (`136`) | Strictly after spec (`+10m 44s`) & before data |
| 3. Primary Data & Visuals | `ab77f7e` | `2026-12-28 22:57:19 UTC` | `results/EXP-060/*`, `assets/exp060-*`, plus 10-line label-offset fix in `src/emergence/visualize_exp060.py` | Strictly after code (`+20m 57s`); frozen core untouched |

- **Post-code immutability**: `git diff --stat 62bdffa..ab77f7e -- experiments/EXP-060/SPECIFICATION.md experiments/EXP-060/run_exp060.py tests/test_exp060.py reports/verification/check_060.py mathematics/proofs/all_to_all_emergent_locality_theorem.md` returned empty output (`0` lines modified).
- **Post-data visualizer diff (`ab77f7e`)**: Inspected via `git show ab77f7e -- src/emergence/visualize_exp060.py`; solely moves Panel B mean annotations above column scatter maxima to prevent text overlap (`+8/-2` lines, zero data or metric alteration).
- **Seed stream disjointness**: Full scan across `experiments/EXP-*/run_exp*.py` confirms `SeedSequence([60060, 127])` appears exclusively in `experiments/EXP-060/run_exp060.py`.
- **Archive budget**: Total archived size across all `6` data and visual files (`results/EXP-060/*` + `assets/exp060*`) is **`1,227,840 bytes` (`1.171 MB <= 15 MB`)** — `PASS`.
- **Wall-clock budget overrun (DISCLOSED)**: Primary execution took **`830.79 s`** against the pre-registered **`<= 210 s`** hard limit (**`3.96x` overrun**). Root cause: `hebb_pos_ricci` at `N = 48` ran `71.3–252.4 s` per job (`946.4` CPU-seconds across 8 runs alone) because non-bipartite triangles/mixed degrees bypass both the equal-degree Birkhoff fast path and the triangle-free Theorem 19 fast path, falling back to general integer MCF; combined with `48` runs of `8s`/`6s`/`4s`/`3s` MILP timeouts across `4` workers, `<= 210 s` was unachievable.

### 2.2 Independent Execution of Unit Tests, Standalone Verifier & Visual Audit

1. **Pre-data unit tests** (`pytest -v tests/test_exp060.py`): **`5 passed in 5.67s`** (exit code `0`) — confirming analytical gradient vs finite difference (`< 1e-8`), exact $S_N$ equivariance of $E_{\mathrm{phase1}}$, $\nabla_W E_{\mathrm{phase1}}$, and deterministic Phase-1 flow, Lyapunov monotonicity and exact binary hypercube collapse, `[0.4, 0.6]` dense initialization, zero-target-4 source lock, exact all-1,024-graph $N = 5$ Boltzmann detailed balance for both AF ($J < 0$) and Hebbian ($J > 0$), and Part 3 sanity checks.
2. **Standalone verifier** (`reports/verification/check_060.py`):
   - Output: `EXP-060 FULL 48/48 standalone HiGHS LP + MILP + A01 + Reeb + 2/2 bit-exact replays (293.0s): max_raw_diff=0.000e+00 | max_reagg=0.000e+00 | replays=2/2 | gates_indep=(True, False, True) | mismatches=0` (exit code `0`).
3. **Visual quality & hygiene audit**:
   - `assets/exp060-emergent-locality.png` (`2070x1440`, `297,272 bytes`): warm-paper `#FAF7F0`, all 4 corners `(250, 247, 240)`, `min_corner_luma = 247.10 >= 210`, zero text overlap, zero clipping, zero Cyrillic. **Critical scientific critique of Panel B**: Panel B plots the non-converged `8s` (AF) vs `6s` (shuffled) timeout primal upper bounds (`14.1 vs 16.2` at `N=36`, `18.1 vs 23.3` at `N=48`, `p = 0.011`) while labeling the y-axis *"Exact HiGHS MILP Min-Bisection Width"*, even though `0/16` AF and `0/32` shuffled runs reached MILP optimality (`bal_cut_opt = False`). As proved in Section 4.1, exact optimality shrinks the gap to `13.25 vs 13.75` (`N=36`) and `14.25 vs 16.75` (`N=48`, pooled `p = 0.059`).
   - `assets/exp060-all-to-all-self-wiring.gif` (`900x440`, `50` frames, `610,879 bytes`): warm-paper `#FAF7F0`, `min_corner_luma = 247.10 >= 210` across all 50 frames, zero Cyrillic.
   - **Zero Cyrillic scan**: Regex `[\u0400-\u04FF]` across all 7 `EXP-060` code, proof, spec, test, verifier, and visualizer files returned **`0` hits**.

---

## 3. Check 2 — Hostile Line-by-Line Audit of the Proposed Theorem

### 3.1 Part 1 — $S_N$ Equivariance, Boundary Reduction & Hypercube Collapse

- **Part 1(a) ($S_N$ equivariance & $C^1$ smoothness)**: Every term in $E_{\mathrm{phase1}}(S, W)$ is symmetric over unordered pairs $\{i, j\}$ or vertices $i$, and $(P_\pi W P_\pi^T)^2 = P_\pi W^2 P_\pi^T$. Because $z \mapsto \max(0, z - 2)^2$ is continuously differentiable everywhere with derivative $2\max(0, z - 2)$, $\nabla_W E_{\mathrm{phase1}}$ exists everywhere on $\mathcal{W}_N$ and transforms equivariantly as $P_\pi \nabla_W E_{\mathrm{phase1}}(S, W) P_\pi^T$. Checking `continuous_phase1` in `run_exp060.py` confirms zero index tie-breaking leaks (synchronous gradient updates + uniform random-order spin sweeps, though note `order = rng.permutation(n)` is reused across the 3 inner spin sweeps per outer step — still strictly $S_N$-equivariant in law). **VERIFIED.**
- **Part 1(b) (Exact discrete boundary reduction)**: On $W = A \in \{0, 1\}^{\binom{N}{2}} \cap \mathcal{W}_N$, $A_{ij}(1 - A_{ij}) = 0$, $\frac{1}{2}(d_i^2 - \sum_j A_{ij}^2) = \binom{d_i}{2}$, and $H_{\mathrm{cont}}(S, A)$ coincides identically with the discrete zero-target-degree Hamiltonian of Theorem 19. **VERIFIED.**
- **Part 1(c) (Strict coordinate concavity & hypercube collapse)**:
  - Fixing $S, W$ and varying $w = W_{uv} = W_{vu} \in (0, 1)$ ($u < v$): spin and multilinear wedge terms are strictly linear in $w$ ($g'' = 0$); binarization $\tau w(1 - w)$ has $g'' = -2\tau$; in $E_{\mathrm{cong}}(w)$, $(W^2)_{uv}$ is independent of $w$ (as $W_{uu} = W_{vv} = 0$), and the only affected unordered pairs are $\{u, k\}$ ($k \notin \{u, v\}$, slope $W_{vk} \ge 0$) and $\{v, k\}$ ($k \notin \{u, v\}$, slope $W_{uk} \ge 0$).
  - At $(W^2)_{uk} = 2$, $\max(0, W_{vk} w + c_{uk} - 2)^2$ has left second derivative $0$ and right second derivative $2 W_{vk}^2$, so BOTH one-sided second derivatives of $g$ at $W_{uv}$ are bounded above by $-2\tau + 2\eta \sum_{k \notin \{u, v\}} (W_{vk}^2 \mathbf{1}[(W^2)_{uk} \ge 2] + W_{uk}^2 \mathbf{1}[(W^2)_{vk} \ge 2]) < 0$, and the symmetric second difference quotient is strictly negative for small $\varepsilon > 0$.
  - Since $W_{ij} \in [0, 1] \implies W_{ij}^2 \le W_{ij}$, the sum is $\le d_u(W) + d_v(W) - 2W_{uv} < 2D_{\max}$, so $\tau > 2\eta D_{\max}$ is globally sufficient on $\{\max_i d_i(W) \le D_{\max}\}$. Note that `EXP-060` ($\tau = 20, \eta = 2 \implies D_{\max} < 5$) starts outside this region ($d_i(W(0)) \approx 17.5–23.5$) and enters it after congestion/wedge pruning drives $d_i \to 4$; the theorem honestly scopes the collapse claim to local minima *in the concavity region* and strictly to $E_{\mathrm{phase1}}$ (correctly avoiding $H_{\mathrm{cont}}$, whose discontinuous $\gamma \sum \kappa^2(A(W))$ step at $W_{uv} = 1/2$ could trap boundary discontinuities). **VERIFIED.**

### 3.2 Part 2 — Hebbian-Positive ($J > 0$) vs Antiferromagnetic ($J < 0$) Asymmetry

- **Part 2(a)**: For $J > 0$ and $W_{ij} \ge 0$, $S \equiv \pm 1$ minimizes $-J \sum_{i<j} W_{ij} S_i S_j$ term-by-term with zero odd-cycle frustration. Moreover, we independently verified that **no continuous interior weight matrix $W \in \mathcal{W}_N$ can beat $N f(4)$ at $\gamma = 0$**: because $E_{\mathrm{cong}} \ge 0$ and $E_{\mathrm{bin}} \ge 0$, $E_{\mathrm{phase1}}(+1, W) \ge E_{\mathrm{phase1}}(+1, W)|_{\eta=\tau=0}$, which is multilinear in the $\binom{N}{2}$ entries of $W \in [0, 1]^{\binom{N}{2}}$ and therefore achieves its global minimum at a binary vertex $A \in \{0, 1\}^{\binom{N}{2}}$, where $\sum_i f(d_i) \ge N f(4)$ for all $r = J/\alpha \in (6, 8)$. Thus every 4-regular graph with $\max_{u \neq v}(A^2)_{uv} \le 2$ (including non-bipartite girth-$\ge 5$ expanders or triangle-containing graphs with at most 2 common neighbors per pair) attains the exact continuous global minimum $N f(4)$. **VERIFIED.**
- **Part 2(b)**: Standard odd-cycle parity product ($\prod_{e \in C} S_u S_v = +1 \implies$ at least one $+1$ edge contributing $+2|J|$ per edge-disjoint odd cycle) plus exact ground-state characterization from Theorem 19 Part 3 and Theorem 1. **VERIFIED.**

### 3.3 Part 3 — Universal Flat-Surface Min-Bisection Upper Bound & Expander Separation

#### Exhaustive Hostile Stress Test Across All `526` Bipartite `A01` Surfaces + Small Even `N`

Every case of Part 3(a) (Minkowski shortest $\ell_1$-vector homomorphism cut on flat tori; Cut 1 & reflection-symmetric Cut 2 on axial Klein bottles; Cut 1 & reflection-symmetric Cut 2 on diagonal Klein bottles) and Part 3(b) ($\mathbb{Z}^2$ sphere-packing diameter and mean-distance lower bounds) was coded directly from the proof and evaluated against exact graph quotients:

| Surface Family Tested | Surfaces | Explicit Bisection `|U| = N/2` Violations | Cut `> 2*sqrt(2N) + 2` Violations | Proof Sub-Formula Violations | Part 3(b) `diam`/`mean_dist` Violations | Sharpest Ratio `cut / (2*sqrt(2N) + 2)` |
|---|---:|---:|---:|---:|---:|---|
| **All bipartite `A01` surfaces** (`N in {36..480}`) | **`526`** | `0` | **`0`** | `0` | `0` (`N <= 144`) | **`0.9380`** (`diagonal-30-16-0`, `N=480`: `60 / 63.97`) |
| **All bipartite flat surfaces** (`even N in [18, 64]`) | **`189`** | `0` | **`0`** | `0` | `0` | — |
| **Non-bipartite odd-`q` axial Klein bottles** (`N in {18..60}`) | **`8`** | `0` | **`0`** | `0` (`c2 <= 2p + 4`) | — | — |

- **Case 1 (Flat Tori) line-by-line audit**: Minkowski's Convex Body Theorem on $B_1(\sqrt{2N})$ (area $2(\sqrt{2N})^2 = 4N = 2^2\det(\Lambda)$) gives a primitive shortest $\ell_1$ vector $v_1 = (p, q) \in \Lambda \setminus \{0\}$ with $\|v_1\|_1 \le \sqrt{2N}$. The homomorphism $h(x, y) = q_0 x - p_0 y \pmod M$ ($M = N/g$) is surjective with fibers of size $g$. For even $M$, $|E(U, V\setminus U)| = 2g(|\tilde{s}_1| + |\tilde{s}_2|) \le 2\|v_1\|_1 \le 2\sqrt{2N}$. For odd $M$ ($g$ even):
  - **Caught expositional slip (line 97)**: In the subcase $p_0 \neq 0, q_0 \neq 0$, the proof writes *"no edge lies inside $L_{r^*}$ (unless $|\tilde{s}_i| = 0$, which only reduces crossing edges to $0$!)"*. That parenthetical is false: if $\tilde{s}_i = 0$ occurred with an arbitrary half $H_+ \subset L_{r^*}$, intra-layer edges could cross between $H_+$ and $L_{r^*} \setminus H_+$. **Why the theorem remains 100% true**: For all $N \ge 18$, $0 < |p_0|, |q_0| < |p_0| + |q_0| = \|v_1\|_1/g \le \sqrt{2N}/g < N/g = M$, so $M \nmid p_0$ and $M \nmid q_0$; hence $\tilde{s}_1, \tilde{s}_2 \neq 0$ automatically and no edge can lie inside $L_{r^*}$.
  - When $p_0 = 0$ or $q_0 = 0$, primitivity of $v_1$ forces $L_{r^*}$ to be a single cycle $C_g$ ($g \ge 4$ even in a simple graph), so a contiguous arc $H_+$ of size $g/2$ contributes exactly $2$ intra-layer edges, giving $2\|v_1\|_1 + 2 \le 2\sqrt{2N} + 2$.
- **Case 2 (Axial Klein Bottles) & Case 3 (Diagonal Klein Bottles)**: Seam reflection arithmetic verified for both parities of $p, q$ and $k \in \{0, 1\}$. Across all `526` `A01` surfaces, diagonal Klein bottles actually achieved `c2 - 2p <= 0` (exact `2p` for both odd and even $q$ because the $2$ seam crossings when $q$ is even replace $2$ boundary crossings at $u = p - 1 \to 0$), so $c_2 \le 2p + 2$ holds with room to spare; AM-GM $\min(4q, 2p) \le \sqrt{8pq} = 2\sqrt{2N}$ is exact and approached to `93.8%` on `diagonal-30-16-0`.
- **Part 3(b) (Sphere-packing distance lower bounds)**: Exact $|B_{\mathbb{Z}^2}(r)| = 1 + 2r(r+1)$ and Abel-summation greedy saturation give exact bounds $\bar{d}(G_{36}) \ge 100/35 \approx 2.8571$, $\bar{d}(G_{48}) \ge 155/47 \approx 3.2979$, and $\frac{\sqrt{2}}{3}\sqrt{N} - O(1)$. **VERIFIED.**
- **Part 3(c) (Expander bounds — caught off-by-one proof slip on line 130!)**:
  - Bisection lower bound $b(R_N) \ge \max(c/2, \lambda_2/4) N$: **VERIFIED.**
  - Diameter upper bound $\mathrm{diam}(R_N) \le 2\lceil \frac{\ln(N/2)}{\ln(1 + c/4)} \rceil + 1$: **The stated inequality IS TRUE, but line 130's proof step is flawed.** Specifically, intersecting balls $B(u, r_0') \cap B(v, r_0') \neq \emptyset$ implies $d(u, v) \le 2 r_0'$, **not** $2 r_0' - 1$; when $x := \frac{\ln(N/2)}{\ln(1 + c/4)} \in \mathbb{Z}$, $r_0' = x + 1$ gives $2 r_0' = 2x + 2 > 2\lceil x \rceil + 1$. **Clean 2-line repair**: Set $k := \lceil \frac{\ln(N/2)}{\ln(1 + c/4)} \rceil$, so $|B(u, k)| \ge \min((1+c/4)^k, N/2) \ge N/2$ (and similarly $|B(v, k)| \ge N/2$). Either $B(u, k) \cap B(v, k) \neq \emptyset$ (giving $d(u, v) \le 2k$) or $B(u, k)$ and $B(v, k)$ partition $V$ into two halves of size $N/2$, between which $h(R_N) \ge c > 0$ forces at least one crossing edge (giving $d(u, v) \le 2k + 1$).

### 3.4 Part 4 — Non-Pinched 2D Goldilocks Window

- **1D tube $b(C_{2L}[2K_1]) = 8$ ($L \ge 3$, $N = 4L \ge 12$)**: True, though line 137's justification ("since $C_{2L}[2K_1]$ is $4$-edge-connected on each side of the cycle") is informal because a bisection need not have connected halves. **Rigorous 3-line fiber-count proof**: Let $s_t := |U \cap F_t| \in \{0, 1, 2\}$ for each 2-vertex fiber $F_t$ ($t \in \mathbb{Z}_{2L}$, $\sum s_t = 2L$). Between adjacent fibers is a $K_{2,2}$ contributing $e(s_t, s_{t+1}) = s_t(2 - s_{t+1}) + (2 - s_t)s_{t+1}$ cut edges ($e(0, 0) = e(2, 2) = 0$, $e(0, 2) = 4$, $e(1, \cdot) = 2$). Let $k$ (even) be the number of split fibers ($s_t = 1$): if $k = 0$, at least two $0 \leftrightarrow 2$ transitions give $\ge 8$; if $k = 2$, non-adjacent split fibers touch $4$ base edges ($4 \times 2 = 8$), while adjacent split fibers touch $3$ base edges ($6$) plus at least one $0 \leftrightarrow 2$ transition ($+4$, total $\ge 10$); if $k \ge 4$, split fibers touch $\ge k \ge 4$ base edges (in fact $\ge k + 1$ unless $k = 2L \ge 6$), giving $\ge 8$.
- **Rectangular torus $b(C_a \square C_b) = 2a$ ($a, b \ge 6$ even, $a \le b$)**: Follows directly from Bollobás–Leader (1991) edge-isoperimetric theorem on the discrete 2-torus. **VERIFIED.**

### 3.5 Required Non-Blocking Expositional Patches Before Upgrading `proved_theorems: 19 -> 20`

1. **Part 3(c) proof (line 130)**: Replace the erroneous $2r_0' - 1$ ball-intersection step with the $k = \lceil \frac{\ln(N/2)}{\ln(1+c/4)} \rceil$ partition-edge argument above.
2. **Part 3(a) Case 1 proof (line 97)**: Replace `(unless |\tilde{s}_i| = 0, which only reduces crossing edges to 0!)` with the explicit inequality $0 < |p_0|, |q_0| < \|v_1\|_1/g \le \sqrt{2N}/g < N/g = M$ ($N \ge 18$), proving $\tilde{s}_1, \tilde{s}_2 \neq 0$ automatically.
3. **Part 4 proof (line 137)**: Replace the informal 4-edge-connected remark with the 3-line fiber-count proof of $b(C_{2L}[2K_1]) = 8$.
4. **Part 1(c) & Part 2(a) polish**: Note $c = c_{uk} - 2$ on line 75; clarify in Part 2(a) that "$(0, 2)$-graph" denotes $\max_{u \neq v}(A^2)_{uv} \le 2$ (allowing triangles) and include the 1-line multilinearity argument proving $E_{\mathrm{phase1}}(S, W) \ge N f(4)$ on the full continuous hypercube $\mathcal{W}_N$.

---

## 4. Check 3 — Hostile Forensic Audit of `EXP-060`

### 4.1 Independent Full-Optimality HiGHS MILP Audit (`48/48` Certified Optimal) — Exposing the `8s` vs `6s` Timeout Asymmetry

In archived `results/EXP-060/runs.csv`, **`0/16`** `af_info_ricci` MILPs (`time_limit = 8.0 s`) and **`0/32`** paired shuffled-web MILPs (`time_limit = 6.0 s`) reached optimality (`bal_cut_opt = False` across the board). We independently solved **all `16/16` primary AF graphs AND all `32/32` exact paired shuffled webs** (regenerated bit-for-bit from `SeedSequence([60060, 127])`) to **100% certified global optimality** (`mip_rel_gap = 0.0`, `primal_ub == dual_lb`, `opt = True` on all `48/48` instances):

| Run Key | `a01_key` | Archived AF `(ub, lb)` [`8s`] | **Exact AF `b(G)`** [`opt=True`] | Archived Shuf `ub` [`6s`] | **Exact Shuf `b(G_shuf)`** [`opt=True`] | Exact Win (`AF < Shuf`) |
|---|---|---:|---:|---:|---:|:---:|
| `af_info_ricci_N36_s0` | — | `(14, 7)` | **`14`** | `15.5` | **`13.0`** `(14, 12)` | Loss |
| `af_info_ricci_N36_s1` | `torus-12-5-3` | `(16, 8)` | **`16`** | `15.0` | **`14.0`** `(14, 14)` | Loss |
| `af_info_ricci_N36_s2` | `diagonal-6-6-0` | `(12, 10)` | **`12`** | `16.0` | **`14.0`** `(14, 14)` | Win |
| `af_info_ricci_N36_s3` | `torus-12-5-3` | `(16, 7)` | **`16`** | `15.0` | **`13.0`** `(12, 14)` | Loss |
| `af_info_ricci_N36_s4` | `axial-6-6-0` | `(12, 8)` | **`12`** | `15.0` | **`13.0`** `(12, 14)` | Win |
| `af_info_ricci_N36_s5` | `axial-6-6-0` | `(16, 7)` | **`12`** | `17.0` | **`15.0`** `(16, 14)` | Win |
| `af_info_ricci_N36_s6` | — | `(12, 7)` | **`12`** | `18.0` | **`15.0`** `(14, 16)` | Win |
| `af_info_ricci_N36_s7` | `diagonal-6-6-0` | `(15, 5)` | **`12`** | `18.5` | **`13.0`** `(14, 12)` | Win |
| **`N = 36` Mean / Wins** | `6/8` flat | `14.125` | **`13.25`** | `16.25` | **`13.75`** | **`5/8`** (`3` losses) |
| `af_info_ricci_N48_s0` | — | `(18, 7)` | **`14`** | `24.0` | **`17.0`** `(18, 16)` | Win |
| `af_info_ricci_N48_s1` | `diagonal-6-8-0` | `(18, 5)` | **`12`** | `25.0` | **`17.0`** `(18, 16)` | Win |
| `af_info_ricci_N48_s2` | — | `(21, 7)` | **`16`** | `26.0` | **`16.0`** `(16, 16)` | Tie |
| `af_info_ricci_N48_s3` | — | `(21, 7)` | **`12`** | `19.0` | **`16.0`** `(16, 16)` | Win |
| `af_info_ricci_N48_s4` | — | `(19, 7)` | **`14`** | `26.0` | **`18.0`** `(18, 18)` | Win |
| `af_info_ricci_N48_s5` | `torus-16-7-3` | `(18, 7)` | **`16`** | `22.0` | **`17.0`** `(16, 18)` | Win |
| `af_info_ricci_N48_s6` | — (`diam=5`) | `(18, 7)` | **`18`** | `21.0` | **`16.0`** `(14, 18)` | Loss |
| `af_info_ricci_N48_s7` | — | `(12, 7)` | **`12`** | `23.5` | **`17.0`** `(16, 18)` | Win |
| **`N = 48` Mean / Wins** | `2/8` flat | `18.125` | **`14.25`** | `23.3125` | **`16.75`** | **`6/8`** (`1` loss, `1` tie) |

**Three decisive findings from the exact MILP audit**:
1. **True `bal_cut >= 12` holds on `16/16` AF runs (`min = 12`)**: The two `non_pinched_3conn_milp` failures in `runs.csv` (`dual_lb_min = 5`) were purely an 8s-timeout solver artifact.
2. **`cut_lt_shuf_pooled_ge12_p05` FAILS at exact optimality (`11/16` wins, `4` losses, `1` tie, one-sided sign test `p = 0.05923 >= 0.05`)**: Comparing an `8s`-timeout primal UB against a `6s`-timeout primal UB on hard random-graph MILPs introduced an asymmetric bias that inflated `bal_cut_shuf_ub` by `+2.50` edges at `N = 36` and **`+6.56` edges** at `N = 48`, fabricating a spurious `13/16 (p = 0.0106)` pass. At `N = 36`, skewed compact tori (`torus-12-5-3`, exact `b = 16`) actually have LARGER bisection widths than random 4-regular webs (`13–14`); clear sub-expander separation only begins to emerge at `N = 48` (`14.25 vs 16.75`, `6` wins / `1` loss / `1` tie).
3. **`af_info_ricci_N48_s6` is a genuine locality failure**: It has `diam = 5` (vs `5.1` shuffled), `radius = 5`, `Reeb 1-width = 4`, exact `bal_cut = 18` (exceeding its shuffled webs' exact `16.0`), and `7` negatively curved shortcut edges (`1` edge at $\kappa = -0.5$, `6` edges at $\kappa = -0.25$). Thus **`H092b` is genuinely `REFUTED` on both archived and certified-exact grounds.**

### 4.2 Deep Forensic Audit of Phase 1 vs Phase 2 — Does `EXP-060` Solve Continuous All-to-All Self-Wiring?

A central claim of `EXP-060` is that it resolves `EXP-008v`'s negative result by growing spatial 2D locality *"directly from dense noisy all-to-all continuous weights"*. We audited the archived Phase-1 binary output `A1`, initial weights `W0`, and Phase-2 terminal graph `A` across all `48/48` runs, and evaluated `A1` and `A` against both the registered non-bipartite shuffled null AND the stricter **bipartite-preserving** degree-matched shuffled null:

| Arm & Size | Phase-1 `A1` `dist_ratio` (Non-Bip Shuf) | **Phase-1 `A1` `dist_ratio` (Bip-Matched Shuf)** | Phase-1 `A1` `squares` (vs Bip Shuf) | Phase-1 `A1` `rms_kappa` / `Reeb 1w` | **Edge Recall `|E(A1)∩E(A)|/|E(A)|`** (Random Bip Chance) | `W0` Mean on `A1` vs off `A1` (`p<0.05`) | **`W0` Mean on Final `A` vs off `A` (`p<0.05`)** | Phase-2 `A` `dist_ratio` (vs Bip Shuf) |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| `af_info_ricci N=36` | `1.0333` | **`0.9949`** | `22.75` (`24.54`) | `0.295` / `4.00` | **`19.62%`** (`22.22%`) | `0.5735` vs `0.4906` (`8/8`) | **`0.5028` vs `0.4997` (`1/8`)** | `1.0949` (`8/8` md) |
| `af_info_ricci N=48` | `1.0309` | **`0.9961`** | `22.00` (`23.60`) | `0.341` / `4.00` | **`14.19%`** (`16.67%`) | `0.5805` vs `0.4921` (`8/8`) | **`0.5026` vs `0.4993` (`0/8`)** | `1.1483` (`8/8` md) |
| `hebb_pos_ricci N=36` | `0.9955` | — | `11.12` (—) | `0.250` / `4.00` | `12.85%` (`11.43%`) | `0.5846` vs `0.4892` (`8/8`) | `0.4990` vs `0.5002` (`0/8`) | — |
| `hebb_pos_ricci N=48` | `1.0044` | — | `12.00` (—) | `0.293` / `4.25` | `7.68%` (`8.51%`) | `0.5884` vs `0.4913` (`8/8`) | `0.5004` vs `0.4995` (`0/8`) | — |
| `hebb_pos_pure N=36` | `0.9982` | — | `11.12` (—) | `0.250` / `4.00` | `9.90%` (`11.43%`) | `0.5846` vs `0.4892` (`8/8`) | `0.4970` vs `0.5005` (`0/8`) | — |
| `hebb_pos_pure N=48` | `1.0055` | — | `12.00` (—) | `0.293` / `4.25` | `7.55%` (`8.51%`) | `0.5884` vs `0.4913` (`8/8`) | `0.4985` vs `0.4996` (`0/8`) | — |

**Mechanistic smoking gun**:
1. **Continuous Phase 1 (`A1`) creates ZERO spatial locality**: Against bipartite-matched degree-preserving shuffled webs, `A1` scores `dist_ratio = 0.9949` (`N = 36`) and `0.9961` (`N = 48`) with *fewer* squares than random bipartite graphs (`22.75 vs 24.54` and `22.00 vs 23.60`), `Reeb 1-width = 4.00`, `rms_kappa = 0.30–0.34`, and `0/16` flat manifolds. Its apparent `1.033 / 1.031` advantage over non-bipartite shuffled webs vanishes completely once bipartiteness is matched. Thus continuous Phase 1 reproduces `EXP-008v`'s sparse random-web outcome (simply restricted to a balanced bipartite graph).
2. **Phase 2 wipes out Phase 1's graph and `W0` completely**: While Phase 1 strongly imprints `W0` into `A1` (`0.574–0.581` vs `0.491–0.492`, `16/16` `p < 0.05`) and locks a balanced `(18, 18)` / `(24, 24)` bipartition (`16/16` `100%` preserved through Phase 2), Phase 2's warm equilibration (`T = 10.0 -> 0.72`, `26,000` steps) plus `360,000–470,000` annealing steps scramble the edge set completely: `A1 -> A` edge recall (`19.62%` at `N = 36`, `14.19%` at `N = 48`) sits **below** independent random bipartite chance (`22.22%`, `16.67%`), and `W0` correlation with final edges `A` collapses to pure uniform noise (`0.5028 / 0.5026`, `1/16` `p < 0.05`).
3. **Phase 2 is discrete global-move MCMC, not continuous or strictly local self-wiring**: Phase 2 is identical in kernel architecture to `EXP-054` — running discrete global uniform edge add/delete (`0.2%–55%` of steps), global 2-switches across arbitrary vertex pairs (`3.5%–15%` of steps), and global Wolff cluster flips (`wolff_every = 80`). To be completely fair, Phase 2 *genuinely* builds spatial 2D geometry even against the stricter bipartite-matched shuffled null (`dist_ratio = 1.095 -> 1.148`, `16/16` `mean_dist` wins, `squares = 35.75 / 46.62` vs `21.60 / 21.90`, `8/16` exact flat 2D manifolds). However, demonstrating that `EXP-054`'s discrete global-move crystallizer also works when initialized from a continuous-pruned random bipartite graph `A1` (instead of an Erdős–Rényi start) is a **valid bridge result**, NOT a solution to strictly local or continuous all-to-all emergent locality.

### 4.3 Pinched-Control Diagnostic (`hebb_pos_ricci` at `N = 48`)

A subtle empirical nuance visible in Panel A of `assets/exp060-emergent-locality.png` deserves explicit scientific credit and scrutiny: at `N = 48`, `hebb_pos_ricci` attains a **higher** naive `dist_ratio` (`1.283`) and **lower** mean bisection width (`12.875`) than `af_info_ricci` (`1.191`, exact cut `14.25`). Forensic inspection of `runs.csv` confirms this is **not** 2D spatial locality — `4/8` `hebb_pos_ricci_N48` runs (`s0, s2, s6, s7`) pinched into 1- or 2-connected quasi-1D necks (`node_connectivity = 1–2`, `bal_cut = 2, 4, 6`, `d_s_loc_15 = 1.10–1.25`, `Reeb 1-width = 4`), whereas `af_info_ricci_N48` remained `8/8` 4-vertex-connected with `bal_cut >= 12`, `d_s_loc_15 = 1.761`, and `Reeb 1-width = 5.75`. This confirms empirically why naive distance-ratio or cut-reduction metrics alone are gameable by 1D pinching and why Part 4's Goldilocks anti-pinch criteria are indispensable.

---

## 5. Final Binding Rulings & Stage 3 (`LOCALITY`) Rubric Decision

| Item | Binding Audit Verdict | Ledger Impact |
|---|---|---|
| **Proposed Theorem** (`all_to_all_emergent_locality_theorem.md`) | **`ACCEPT WITH MINOR EXPOSITIONAL PATCHES`** (`[DERIVED]`, `0/526` `A01` + `0/189` small-$N$ counterexamples; apply 4 patches in Section 3.5) | Eligible for `proved_theorems: 19 -> 20` once patched |
| **`H092a`** (All-to-all continuous-to-2D emergence) | **`OBSERVED`** (`9/9` sub-checks PASS; `6/8` `N=36`, `2/8` `N=48` flat 2D manifolds) | Valid bridge observation (disclose Phase-1 erasure & Phase-2 global moves) |
| **`H092b`** (Spatial locality separation vs shuffled webs) | **`REFUTED`** (`6/9` archived; `7/9` exact MILP: `diam` miss `N48_s6` `5 vs 5.1`, and exact MILP flips `cut_lt_shuf` to `11/16, p = 0.0592 >= 0.05`) | **Blocks promotion** |
| **`H092c`** (Causal necessity vs Hebbian-positive controls) | **`OBSERVED`** (`5/5` sub-checks PASS; `0/16` flat/bipartite in both controls, `p = 0.00391`) | Confirmed AF spin-sign necessity |
| **Stage 3 `LOCALITY` & Total Evidence Ledger** | **`VETO PROMOTION — STAYS STRICTLY AT 2/4`** | **`LOCALITY = 2/4`**, **Total `14/28`** |

### Concrete Requirements to Unlock `LOCALITY: 2/4 -> 3/4`

1. **Pass ALL pre-registered gates (`3/3`) with ZERO solver-timeout asymmetry**: Solve both emergent and shuffled-web MILPs to certified global optimality (`mip_rel_gap = 0.0`, equal generous time budgets) and test sizes where $2\sqrt{2N}$ cleanly separates from random 4-regular expanders (`N = 48, 64` rather than `N = 36`, where `torus-12-5-3` exact `b = 16` exceeds random 4-regular `13–14`), benchmarking against **bipartite-matched** shuffled webs as well as general degree-matched shuffled webs.
2. **Eliminate the Phase-1 erasure / global-move Phase-2 loophole**: Either (a) incorporate a continuous or differentiable curvature/plaquette proxy directly into continuous all-to-all weight dynamics so continuous evolution itself beats bipartite shuffled webs (`dist_ratio >> 1.0`, growing with $N$) without a global-move MCMC reset, OR (b) restrict Phase 2 to **strictly local rewiring moves** (zero global 2-switches, zero global non-edge additions, zero global Wolff flips) starting directly from `A1` and demonstrate genuine edge/neighborhood retention (`|E(A1) ∩ E(A)|` well above random chance).
3. **Honor the wall-clock compute budget**: Avoid general MCF bottlenecks on non-bipartite controls (or budget runtime realistically before freezing `SPECIFICATION.md`) and never label non-converged primal upper bounds as "Exact MILP" in figures.
