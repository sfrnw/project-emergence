# Adversarial Audit (Role 6) — EXP-030 (`H075a–b`) & Formal Re-Audit of Revised Proof `ccm_hastings_and_flat_ricci.md`

**Reviewer**: Role 6 (Independent Skeptical Reviewer / Adversarial Auditor)  
**Date**: 2026-12-27  
**Track / Worktree**: `project-emergence-neon` (`branch: neon/exp030-af-ricci-flat`)  
**Audited Proof (Formal Re-Audit)**:
- `mathematics/proofs/ccm_hastings_and_flat_ricci.md` (revised in commit `bd4dac2` following Role 6's `EXP-028` veto)

**Audited Experiment Specification, Code, Tests & Verifier**:
- `experiments/EXP-030/SPECIFICATION.md` (pre-registered at commit `0012d57`)
- `experiments/EXP-030/run_exp030.py`, `tests/test_exp030.py`, `reports/verification/check_030.py`, `src/emergence/visualize_exp030.py`, `assets/render_exp030_movie.py` (commit `1ee7b47`)

**Audited Outputs**:
- `results/EXP-030/runs.csv` (`64` runs), `results/EXP-030/final_graphs.npz` (`64` adjacency + spin arrays), `results/EXP-030/summary.json`, `results/EXP-030/af_ricci_movie_data.json`

---

## 1. Executive Summary & Binding Rulings

1. **Formal Proof Re-Audit (`ccm_hastings_and_flat_ricci.md`) — ACCEPT `[DERIVED]`**: All four mathematical and boundary errors vetoed in `adversarial_review_exp028.md` have been cleanly and rigorously resolved in `bd4dac2` (Fiedler vertex-connectivity inequality $\lambda_2(G_4) \le \kappa_v(G_4) \le 4$ for $N \ge 6$; exact $b(G') \le |E| + 1$ bound in Prop 1.3; $a, b \ge 6$ torus condition with $C_5 \square C_5 \to +1/8$ caveat and McShane–Whitney extension in Prop 2 Case 2; no $3$-, $4$-, or $5$-cycles with girth-$6$ $\mathrm{PG}(2,3)$ Levi verification and McShane–Whitney extension in Prop 2 Case 1). Two harmless typographic polish items are flagged (`-34.060` vs exact `-34.058604 -> -34.059`, and a redundant factor placement in Prop 1.3 prose), neither affecting validity. **`proved_theorems` is APPROVED to advance `10 -> 11`**.
2. **`EXP-030` Pre-Registration, Exactness & Verification — PASS**: Strictly obeys Golden Library Rule #1 (`0012d57 -> 1ee7b47 -> results/EXP-030/`), uses fresh disjoint seed stream `np.random.SeedSequence([30030, 59])`, stays far below compute/storage budgets (**`19.75 s <= 240 s`** runtime; **`0.1540 MB <= 15 MB`** outputs), implements a mathematically exact incremental local Ollivier–Ricci update (`in_U = N[u] ∪ N[v]`) and exact coupled spin heat-bath + connected Metropolis–Hastings detailed balance, passes `3/3` unit tests and `check_030.py`, passes full **100% zero-import SciPy HiGHS LP verification across all `64/64` saved final graphs (`7,195` edges, `0` integer mismatches, `max |diff| = 2.842e-14`)**, and bit-matches `af_ricci_movie_data.json` (`edges` and `spin0`) on all three `N = 48, s = 0` final frames.
3. **Empirical Verdict & Forensic Findings — `0/2` Gates Pass (`H075a [REFUTED]`, `H075b [REFUTED]`)**:
   - **Why `af_ricci_flat` got `0/16` bipartite AND lost to `pure_ricci_flat` on `rms_kappa`**: Not a thermodynamic failure — the ideal bipartite flat $6 \times 8$ / $8 \times 8$ Néel torus (`H = -230.40 / -307.20`) sits **`97–147` energy units below** `af_ricci_flat`'s frozen states (`-133.08 / -160.09`). Instead, three compounding kinetic bottlenecks locked the system into a spin-glass state: (i) **`48x–64x` fewer graph proposals** than `EXP-024` (`12,000` single moves vs `12,000 * N`), already dropping `af_only_null` from `6/8` bipartite at `N=48` to `1/8` at `N=64`; (ii) **`8x` lower graph acceptance (`0.028` vs `0.232`)** under `gamma = 24.0`, whose median 2-edge switch barrier (`19.04`) dominates the spin gain (`4.80`) by **`4:1`**; and (iii) **multi-copy ($q = 4$) spin-glass domain misalignment** (`mean |S_a . S_b|/N` drops from `1.000 / 0.997` in `af_only_null` to `0.848 / 0.728` in `af_ricci_flat`), leaving `13.6%–15.1%` partially frustrated edges that act as quenched pinning disorder blocking curvature relaxation (`pure_ricci_flat` beats `af_ricci_flat` on `rms_kappa`: `0.1211` vs `0.1409` at `N=48`; `0.1358` vs `0.1485` at `N=64`).
   - **Genuine Non-Pinched Growing 2D-Like Spatial Extension**: Crucially, **100% (`32/32`)** of `af_ricci_flat` and `pure_ricci_flat` runs across `N = 48, 64` are strictly **3-connected (`min node_connectivity = 3`, `min bal_cut = 10`, ZERO pinched dumbbells)** and show clean size-growing spatial extension (`af_ricci_flat`: `r3c = 1.125 -> 1.205`, `mean_dist = 3.25 -> 3.80`; `pure_ricci_flat`: `r3c = 1.130 -> 1.183`, `mean_dist = 3.29 -> 3.74`; vs `deg4_null` `1.001 -> 1.002`) with non-saturated 2D-like local spectral dimension (`d_s_loc(6) = 2.11`, `d_s_loc(15) = 1.78`, `p6_over_inv_n = 6.92`), though graphs remain defect-rich (`33%–35%` flat edges) with mild necking (`swp = 8`) in three `N = 64` seeds.

| Audit Target | Outcome / Status | Binding Role 6 Ruling | Key Verified Evidence |
|---|---|---|---|
| **Revised Proof: `ccm_hastings_and_flat_ricci.md`** | **All `4/4` `EXP-028` errors fixed & verified** (2 minor typo notes only) | **ACCEPT `[DERIVED]`** (`proved_theorems`: **`10 -> 11`**) | Exact Fiedler bound $\lambda_2(G_4) \le \kappa_v(G_4) \le 4$ ($N \ge 6$), strict $K_N$ dominance on $N \in [6, 187]$ ($<-0.11 N$ on $[6, 180]$); exact $b(G') \le |E|+1$; $C_a \square C_b$ ($a,b \ge 6$) + McShane–Whitney; girth-$\ge 6$ ($\mathrm{PG}(2,3)$ Levi = exact $-1/2$) + McShane–Whitney. |
| **`H075a`** (`af_ricci_flat` spontaneous bipartition & deeper flatness) | `H075a_g1` **FAIL** (`N=48` & `N=64`) | **`[REFUTED]`** | `0/16` bipartite (`frust = 0.094–0.099`, `pentagons/N = 0.487–0.570`), `rms_kappa = 0.1409 / 0.1485` (> `0.090` gate AND strictly worse than `pure_ricci_flat` `0.1211 / 0.1358`), `frac_flat_edges = 0.349 / 0.334` (< `0.55`). |
| **`H075b`** (`af_ricci_flat` non-pinched 3-connected spatial extension) | `H075b_g2` **FAIL** (`N=48` `r3c` & `bip_3c` at both sizes) | **`[REFUTED]`** | Passes `8/8` 3-connected at both sizes, `N=64` `r3c = 1.2045 [1.158, 1.246]`, growing `mean_dist` (`3.249 -> 3.796`), and `d_s_loc_6 = 2.112` (`p6N = 6.92`). Fails `N=48` `r3c >= 1.20` (`1.1248`) and bipartite rewired gate (`0/16` bipartite -> `nan`). |
| **Evidence Ledger & Counters** | `0/2` gates passed; revised proof accepted | **Ledger UNCHANGED (`13/28`)**; **`proved_theorems: 10 -> 11`** | `SPACE` stays `2/4`, `LOCALITY` stays `2/4`, `REALITY` stays `0/4`. Revised `ccm_hastings_and_flat_ricci.md` promoted to `[DERIVED]` (`10 -> 11`). |

---

## 2. Formal Re-Audit of Revised `mathematics/proofs/ccm_hastings_and_flat_ricci.md`

Every one of the four concrete mathematical/boundary errors vetoed in `reports/negative_results/adversarial_review_exp028.md` was re-audited line-by-line and cross-checked with independent exact arithmetic and SciPy HiGHS LP calculations:

1. **Fix #1 — Proposition 1.2 (Fiedler Bound & Clique Dominance Range) — PASS**:
   - **Verified Fix**: Replaced the unsupported `-2.5` constant and false $4N/(N-1) \le 4.2$ step (which failed on $N \in [10, 20]$) with Fiedler's exact vertex-connectivity inequality $\lambda_2(G_4) \le \kappa_v(G_4) \le \delta_{\min}(G_4) = 4$, which holds unconditionally for every non-complete simple $4$-regular graph ($N \ge 6$, since $K_5$ is the unique complete $4$-regular graph). Combined with $|E| = 2N$ and $\kappa_{\mathrm{OR}}(u, v) \ge -1/2$ (via $W_1 \le \frac{3}{8}\cdot 1 + \frac{3}{8}\cdot 3 = \frac{3}{2}$, which remains valid with triangles since shared neighbors only increase distance-0 mass), this rigorously establishes $H_{\mathrm{CCM}}(G_4) \ge -4\alpha + (2\beta - \frac{1}{2}\gamma)N$ for all $N \ge 6$.
   - **Exact Numerical Verification** at $(\alpha, \beta, \gamma) = (1.0, 0.0091, 0.15)$ across all integers $N \in [6, 220]$:
     - Strict dominance $H_{\mathrm{CCM}}(K_N) < -4\alpha + (2\beta - 0.5\gamma)N$ holds continuously across **$N \in [6, 187]$** (at $N = 187$: $-14.641497 < -14.621600$; crossing occurs at $N = 188$: $-13.864799 > -14.678400$), strictly covering the claimed $[10, 187]$.
     - $H_{\mathrm{CCM}}(K_N) < -0.11 N$ holds continuously across **$N \in [6, 180]$** (at $N = 180$: $H_{\mathrm{CCM}}(K_{180})/180 = -0.110131 < -0.11$), covering $[10, 180]$.
     - Spot values: at $N = 32$, exact $H_{\mathrm{CCM}}(K_{32}) = -25.008981$ (rounds to `-25.009`) $< -5.817600$ (rounds to `-5.818`); at $N = 48$, exact $H_{\mathrm{CCM}}(K_{48}) = -34.058604 < -6.726400$ (rounds to `-6.726`).
   - **Minor Non-Blocking Typo Note**: Lines 25 and 32 print `-34.060` (a `0.0014` third-decimal rounding slip from padding `-34.06`) where exact `-34.058604` rounds to `-34.059`. The exact formula and the `27.33`-wide inequality are completely unaffected.

2. **Fix #2 — Proposition 1.3 (Omitted Hastings Bound `b(G') <= |E| + 1`) — PASS**:
   - **Verified Fix**: Explicitly restricts to the interior away from tree and $K_N$ boundaries and corrects the off-by-one error to $b(G') \le |E(G')| = |E| + 1$, giving
     $$\frac{b(G')}{a(G)} \le \frac{|E| + 1}{\binom{N}{2} - |E|} = \frac{2(|E| + 1)}{N(N - 1) - 2|E|}.$$
     Verified exact on the `EXP-028` counterexample $C_{10}$ ($b(G')/a(G) = 11/35 = 0.314286$), $(N=48, |E|=96) \to 0.093992$, and $(N=64, |E|=128) \to 0.068326$.
   - **Minor Non-Blocking Notation Note**: On line 34, the display `$\frac{b(G')}{a(G)} e^{-\Delta H / T} \cdot \frac{a(G)}{b(G')} = e^{-(\Delta H + T \ln(a(G)/b(G')))/T}$` misplaces the factor `$\cdot \frac{a(G)}{b(G')}$` inside the equality (algebraically $e^{-\Delta H / T} = \frac{a(G)}{b(G')} \cdot \big(\frac{b(G')}{a(G)} e^{-\Delta H / T}\big) = \frac{a(G)}{b(G')} e^{-(\Delta H + T \ln(a(G)/b(G')))/T}$). The detailed-balance ratio and stated sparsity penalty $\Delta H_{\mathrm{bias}} = +T \ln(a(G)/b(G'))$ are completely sound.

3. **Fix #3 — Proposition 2, Case 2 (Flat 2D Square Torus `a, b >= 6` + McShane–Whitney Extension) — PASS**:
   - **Verified Fix**: Tightened hypothesis from $a, b \ge 5$ to **$a, b \ge 6$** everywhere in Statement, Proof, and Corollary, explicitly noting $C_5 \square C_5$ yields exact $\kappa_{\mathrm{OR}} = +\frac{1}{8}$ due to wrap-around distance $d_{C_5}(-1, 2) = 2 < 3$. Dual witness $\phi(x, y) := -x$ is now restricted to the support $S := A_u \cup B_v \cup \{u, v\}$ (where $x_1, x_2 \in \{-1, 0, 1, 2\}$ satisfy $d_{C_a}(x_1, x_2) = |x_1 - x_2| \le 3 \le a/2$ for $a \ge 6$, guaranteeing strict $1$-Lipschitzness on $(S, d_G)$) and extended to all of $V$ via the McShane–Whitney extension theorem, evaluating to $\frac{1}{8}(1) - \frac{3}{8}(-1) - \frac{2}{8}(-1) - \frac{1}{8}(-2) = 1 \implies W_1 = 1, \kappa_{\mathrm{OR}} = 0$.
   - **Independent SciPy HiGHS LP Verification**:
     - $C_4 \square C_6$: unique $\kappa_{\mathrm{OR}} = \{0.0, +0.25\}$ (`rms = 0.176777`).
     - $C_5 \square C_5$: unique $\kappa_{\mathrm{OR}} = \{+0.125\}$ (`rms = 0.125000`).
     - $C_5 \square C_6$: unique $\kappa_{\mathrm{OR}} = \{0.0, +0.125\}$ (`rms = 0.088388`).
     - $C_6 \square C_6$, $C_6 \square C_8$, $C_8 \square C_8$: unique $\kappa_{\mathrm{OR}} = \{0.0\}$ (`rms = 0.000000`).

4. **Fix #4 — Proposition 2, Case 1 (No 3-, 4-, or 5-Cycles Through `{u, v}` + McShane–Whitney Extension) — PASS**:
   - **Verified Fix**: Strengthened condition from "no $3$- or $4$-cycles" to **"no $3$-, $4$-, or $5$-cycles containing $\{u, v\}$"** in both Statement and Proof, guaranteeing $A_u \cap B_v = \emptyset$, $d(u, B_v) = d(A_u, v) = 2$, and $d(x, y) = 3$ for all $x \in A_u, y \in B_v$ (any $d(x, y) \le 2$ would close a $4$- or $5$-cycle through $\{u, v\}$). The dual witness $\phi(A_u) = +1, \phi(u) = 0, \phi(v) = -1, \phi(B_v) = -2$ is verified $1$-Lipschitz on all pairs in $(S, d_G)$, extends to $V$ by McShane–Whitney, and evaluates to $\frac{12}{8} = \frac{3}{2} \implies \kappa_{\mathrm{OR}} = -\frac{1}{2}$.
   - **Independent SciPy HiGHS LP Verification**: On the $26$-vertex $4$-regular girth-$6$ Levi graph of $\mathrm{PG}(2, 3)$ (`52` edges), **100% of all `52/52` edges satisfy exact $\kappa_{\mathrm{OR}} = -0.500000000$**.

**Binding Proof Verdict**: **ACCEPT `[DERIVED]`**. All four mathematical and boundary errors from `EXP-028` are fully resolved; **`proved_theorems` is APPROVED to advance `10 -> 11`** (the two harmless cosmetic polish items `-34.059` and line 34 notation may optionally be tidied in a later commit without re-audit).

---

## 3. Pre-Registration, Exact Incremental Local ORC & Code Audit (`EXP-030`)

1. **Git Pre-Registration Chronology (Golden Library Rule #1) — PASS**:
   - `0012d57` (`2026-12-27 15:14:21 UTC`): Froze `experiments/EXP-030/SPECIFICATION.md` (`72` lines) strictly before any code or data. `git diff 0012d57..HEAD -- experiments/EXP-030/SPECIFICATION.md` is empty.
   - `1ee7b47` (`15:18:22 UTC`): Committed `experiments/EXP-030/run_exp030.py` (`1,275` lines), `tests/test_exp030.py`, `reports/verification/check_030.py`, `src/emergence/visualize_exp030.py`, and `assets/render_exp030_movie.py`.
   - `results/EXP-030/*`: Generated strictly after `1ee7b47` (`runtime_seconds = 19.75 s <= 240 s`; total output footprint `0.1540 MB = 161,514 bytes <= 15 MB`).
   - **Language Hygiene**: `0` Cyrillic characters across all `7` audited EXP-030 files and revised `ccm_hastings_and_flat_ricci.md`.

2. **Mathematical Verification of the Incremental Local ORC Locality Theorem (`run_exp030.py`, lines 284–351) — PASS**:
   - For a single-edge toggle $\{u, v\}$, `run_exp030.py` marks $U := N_{\mathrm{old}}[u] \cup N_{\mathrm{old}}[v]$ (and for a 2-edge switch $\{u, v\}, \{x, y\} \to \{u, x\}, \{v, y\}$, marks $U := N_{\mathrm{old}}[u] \cup N_{\mathrm{old}}[v] \cup N_{\mathrm{old}}[x] \cup N_{\mathrm{old}}[y]$), and recomputes $\kappa_{\mathrm{OR}}(a, b)$ strictly for present edges with $\{a, b\} \cap U \neq \emptyset$.
   - **Exactness Proof**: Notice first that in both moves, every newly added edge connects two vertices already inside $\{u, v\}$ or $\{u, v, x, y\}$, so $U_{\mathrm{new}} \subseteq U_{\mathrm{old}} = U$. Now let $\{a, b\} \in E(G')$ have $a \notin U$ and $b \notin U$. Then neither $N[a]$ nor $N[b]$ intersects the set of modified endpoints $W$ ($\{u, v\}$ or $\{u, v, x, y\}$) in either $G$ or $G'$, so $\mu_a$ and $\mu_b$ are identically unchanged. Moreover, for every pair $(p, q) \in N[a] \times N[b]$, the path $p - a - b - q$ already guarantees $d(p, q) \le 3$ in both $G$ and $G'$. Toggling any edge $e' = \{r, s\}$ with $r, s \in W$ can change $d(p, q)$ ONLY if $e'$ lies on a path of length $1$ or $2$ between $p$ and $q$; in either case, at least one of $p$ or $q$ must belong to $\{r, s\} \subseteq W$, which implies $a \in N[p] \subseteq U$ or $b \in N[q] \subseteq U$, contradiction. Thus skipping all edges disjoint from $U$ is **100% mathematically bit-exact** (and additionally verified by full-recomputation assertions at the end of every one of the 64 runs in lines 900–906).

3. **Exact Coupled Spin Heat-Bath + Connected MH Detailed Balance (`_run_stage_numba`, lines 354–620) — PASS**:
   - **Spin updates**: When `J != 0`, each step performs `4` uniform vertex picks and updates all `q = 4` non-interacting spin copies via exact Gibbs heat-bath conditional $P(S_i^{(\alpha)} = +1) = (1 + e^{-2 J h_i^{(\alpha)} / T})^{-1}$ (commuting exact Gibbs kernel).
   - **Graph updates**: 50/50 choice between (a) exact-Hastings connected add/del using iterative Tarjan non-bridge enumeration (`_list_non_bridges_numba`) with exact tree (`b_cur == 0 -> p_add = 1`) and clique (`a_cnt == 0 -> p_del = 1`) boundary factors, and (b) strictly symmetric connected 2-edge switch (`2` forward and `2` reverse ordered draws out of `2 m (m - 1)` with `m` conserved).
   - **Zero Imposed Constraints**: Confirmed zero hard degree-4 constraint, zero hard bipartition constraint, zero explicit square counting in $H(S, G)$, and zero coordinates in the Hamiltonian (`emergence.layout3d` is invoked exclusively inside `_snap` for rendering).
   - **Tests & Verifier**: `pytest -q -p no:cacheprovider tests/test_exp030.py` passes **`3/3` in `12.90 s`**, and `reports/verification/check_030.py` passes cleanly (`64 graphs verified, 16 full SciPy HiGHS LP | max_raw_diff=2.842e-14 | max_reagg=0.000e+00 | mismatches=0`).

---

## 4. Independent Zero-Import Raw-Data, Gate & Movie Audit (`results/EXP-030/`)

A standalone zero-import script independently recomputed exact SciPy HiGHS LP Ollivier–Ricci curvature across **all `64/64` saved final graphs (`7,195` edges — 100% coverage)** together with every topological, cycle, connectivity, spectral, distance, and energy metric:

1. **Full `64/64` Graph & Spin Verification (`7,195` Edges)**:
   - Symmetry, zero diagonal, binary adjacency, `S in {-1, +1}^(4 x N)`, and connectivity: **`64/64` PASS**.
   - Integer/boolean columns (`n_edges`, `triangles`, `squares`, `pentagons`, `odd_cycle_free`, `node_connectivity`, `is_3connected`, `diam`, `perfect_flat_surface`): **`0` mismatches**.
   - Floating-point columns: **`max |diff| = 0.000e+00`** on `mean_deg`, `frac_deg4`, `frac_flat_edges`, `frac_all_flat_verts`, `triangles_per_n`, `squares_per_n`, `pentagons_per_n`, `frustrated_edge_frac`, `lambda_2`, `mean_dist`, `d_s_loc_4`, `d_s_loc_6`, `d_s_loc_8`, `p6_over_inv_n`; **`5.551e-17`** on `mean_kappa` and `rms_kappa`; **`2.842e-14`** on `final_energy`.
2. **Movie Bit-Verification (`af_ricci_movie_data.json` vs `final_graphs.npz`, `N = 48, s = 0`) — PASS**:
   - `af_only_null` (`9` frames, `step = 12000`, `96` edges): `edges_exact = True`, `spin0_exact = True`, `rms_k = 0.340`, `flat = 0.208`, `bip = True`.
   - `pure_ricci_flat` (`9` frames, `step = 12000`, `96` edges): `edges_exact = True`, `spin0_exact = True`, `rms_k = 0.116`, `flat = 0.438`, `bip = False`.
   - `af_ricci_flat` (`9` frames, `step = 12000`, `97` edges): `edges_exact = True`, `spin0_exact = True`, `rms_k = 0.136`, `flat = 0.371`, `bip = False`.
3. **Independent `10,000`-Resample Bootstrap Gate Audit (`0/2` PASS — Exact Match to `summary.json`)**:

| Arm | `N` | `bip` | `3c` | `rms_kappa` [95% CI] | `frac_flat_edges` [95% CI] | `mean_dist` [95% CI] | `dist_ratio_3c` [95% CI] | `d_s_loc_6` [95% CI] |
|---|---:|---:|---:|---|---|---|---|---|
| `af_ricci_flat` | `48` | `0/8` | `8/8` | `0.1409 [0.1365, 0.1459]` | `0.349 [0.325, 0.373]` | `3.249 [3.200, 3.297]` | `1.1248 [1.1083, 1.1411]` | `2.096 [2.067, 2.123]` |
| `af_ricci_flat` | `64` | `0/8` | `8/8` | `0.1485 [0.1430, 0.1541]` | `0.334 [0.305, 0.366]` | `3.796 [3.660, 3.929]` | `1.2045 [1.1576, 1.2462]` | `2.112 [2.079, 2.143]` |
| `pure_ricci_flat` | `48` | `0/8` | `8/8` | **`0.1211 [0.1169, 0.1251]`** | `0.366 [0.333, 0.402]` | `3.292 [3.251, 3.341]` | `1.1303 [1.1162, 1.1456]` | `2.050 [2.029, 2.071]` |
| `pure_ricci_flat` | `64` | `0/8` | `8/8` | **`0.1358 [0.1328, 0.1392]`** | `0.324 [0.296, 0.351]` | `3.741 [3.703, 3.777]` | `1.1825 [1.1724, 1.1929]` | `2.066 [2.040, 2.093]` |
| `af_only_null` | `48` | `6/8` | `8/8` | `0.3402 [0.3283, 0.3524]` | `0.147 [0.110, 0.182]` | `3.001 [2.970, 3.033]` | `1.0392 [1.0259, 1.0507]` | `2.330 [2.297, 2.363]` |
| `af_only_null` | `64` | `1/8` | `8/8` | `0.3824 [0.3683, 0.3972]` | `0.064 [0.050, 0.080]` | `3.241 [3.212, 3.274]` | `1.0302 [1.0216, 1.0391]` | `2.415 [2.383, 2.442]` |
| `deg4_null` | `48` | `0/8` | `8/8` | `0.2924 [0.2863, 0.2991]` | `0.074 [0.055, 0.094]` | `2.904 [2.875, 2.937]` | `1.0012 [0.9922, 1.0124]` | `2.289 [2.241, 2.331]` |
| `deg4_null` | `64` | `0/8` | `8/8` | `0.3289 [0.3194, 0.3388]` | `0.061 [0.044, 0.081]` | `3.160 [3.134, 3.191]` | `1.0023 [0.9933, 1.0148]` | `2.349 [2.314, 2.376]` |

- **`H075a_g1_spontaneous_bipartition_and_flatness`: FAIL -> `H075a [REFUTED]`** (`0/8` bipartite at both sizes; `triangles_per_n = 0.057 / 0.064 > 0.02`; `rms_kappa = 0.1409 / 0.1485 > 0.090` and strictly worse than `pure_ricci_flat`; `frac_flat_edges = 0.349 / 0.334 < 0.55`).
- **`H075b_g2_non_pinched_spatial_extension`: FAIL -> `H075b [REFUTED]`** (passes `8/8` 3-connected at both sizes, passes `N=64` `r3c = 1.2045 [1.158, 1.246]`, passes growing `mean_dist` and non-saturated `d_s_loc_6 = 2.112` with `p6_over_inv_n = 6.925 >= 2.0`; fails `N=48` `r3c >= 1.20` at `1.1248` and fails `dist_ratio_bip_3c` at both sizes because `0/16` runs are bipartite).

---

## 5. Forensic Diagnosis #1 — Why `af_ricci_flat` Failed Spontaneous Bipartition (`0/16`) & Lost to `pure_ricci_flat` on `rms_kappa`

Our energy-decomposition, annealing-budget, switch-barrier, and spin-overlap audits prove that the failure of `H075a` is a **three-part coupled kinetic & spin-glass freezing bottleneck**, NOT a thermodynamic competition against flat bipartite tori:

1. **Thermodynamic Ground State Is Strictly Uncontested**:
   An ideal flat $4$-regular bipartite torus ($6 \times 8$ at `N = 48`, $8 \times 8$ at `N = 64`) with exact Néel spins satisfies `E_ricci = 0`, `E_deg = 0`, and `E_spin = -0.60 * 4 * 2N = -4.8 N`:
   - At `N = 48`: ideal torus `H = -230.40` vs `af_ricci_flat` mean `H = -133.08` (`E_spin = -188.25`, `E_ricci = +46.17`, `E_deg = +9.00`) — frozen **`+97.32`** above the flat bipartite ground state!
   - At `N = 64`: ideal torus `H = -307.20` vs `af_ricci_flat` mean `H = -160.09` (`E_spin = -248.10`, `E_ricci = +68.51`, `E_deg = +19.50`) — frozen **`+147.11`** above the flat bipartite ground state!

2. **Severe Step-Budget Compression (`48x–64x` Fewer Graph Proposals Than `EXP-024`)**:
   - `EXP-024` executed `12,000` joint **sweeps** = `12,000 * N` graph proposals (`576,000` at `N = 48`, `768,000` at `N = 64`) and `12,000 * N` spin updates per copy.
   - `EXP-030` executed only **`12,000` single MC steps** total (`~125` graph proposals per edge at `N = 48`, `~94` per edge at `N = 64`, and `4` vertex spin updates per step = `1,000` / `750` updates per vertex — **`48x–64x` fewer graph moves** and **`12x–16x` fewer spin updates** than `EXP-024`).
   - Even with **zero curvature (`gamma = 0`, `af_only_null`)**, this compressed budget already runs out of steps before removing the final 1–8 pentagons at `N = 64`: `af_only_null` reaches `6/8` bipartite at `N = 48` (its 2 non-bipartite seeds `s5, s6` have `0` triangles and only `4–6` pentagons, `frust = 0.021`; movie `s0` does not turn bipartite until stage `s9`, `step = 9,000, T = 0.205`), falling to **`1/8` bipartite at `N = 64`** (`0–1` triangle, `1–8` pentagons, `frust = 0.0078–0.0233`, `acc_rate = 0.234`).

3. **Curvature–Spin Kinetic Jamming (`4:1` Barrier Ratio) & Multi-Copy ($q = 4$) Spin-Glass Pinning**:
   - Turning on `gamma = 24.0` slashes graph acceptance rate by **`8x`** — from `0.230–0.234` in `af_only_null` to **`0.0284` (`N=48`) / `0.0288` (`N=64`)** in `af_ricci_flat` — leaving only **`~340` accepted graph moves per run** (`~3.5` accepted moves per edge at `N=48`, `~2.6` per edge at `N=64`)!
   - **4:1 Local Barrier Dominance**: Across `183` sampled valid connected 2-edge switches on `af_ricci_flat` (`N = 64, s0`), the median Ricci energy change is **`|gamma * dE_ricci| = 19.04`** (mean `18.45`), **`4.0x` larger** than the median spin energy change **`|dE_spin| = 4.80`** (mean `4.03`). Because a single switch perturbs `~14–22` neighboring edges in $N[u] \cup N[v] \cup N[x] \cup N[y]$, curvature barriers overwhelm the `|J| q = 2.4` per-edge AF driving force as soon as $T$ drops below `~0.5`.
   - **Smoking Gun — Multi-Copy Spin-Glass Freezing (Why `pure_ricci_flat` Strictly Beats `af_ricci_flat` on `rms_kappa`)**:

| Arm | `N` | Mean Pairwise Copy Overlap `|S_a . S_b| / N` (`min..max`) | `frustrated_edge_frac` | Unanimously Frustrated (`4/4` copies) | Partially Frustrated (`1–3/4` copies) | `rms_kappa` | `E_ricci` | `tri / sq / c5` per `N` |
|---|---:|---|---:|---:|---:|---:|---:|---|
| `af_only_null` | `48` | `1.000` (`1.000..1.000`) | `0.0052` | `0.0052` | **`0.0000`** | `0.3402` | `0.00` | `0.000 / 0.458 / 0.026` |
| `af_only_null` | `64` | `0.997` (`0.979..1.000`) | `0.0126` | `0.0107` | **`0.0039`** | `0.3824` | `0.00` | `0.002 / 0.312 / 0.049` |
| `af_ricci_flat` | `48` | **`0.848`** (`0.549..0.979`) | `0.0941` | `0.0363` | **`0.1356`** | `0.1409` | `46.17` | `0.057 / 0.776 / 0.487` |
| `af_ricci_flat` | `64` | **`0.728`** (`0.438..0.984`) | `0.0993` | `0.0367` | **`0.1514`** | `0.1485` | `68.51` | `0.064 / 0.721 / 0.570` |
| `pure_ricci_flat` | `48` | `n/a` (`J = 0`) | `0.5104` | `n/a` | `n/a` | **`0.1211`** | **`33.87`** | `0.125 / 0.602 / 0.734` |
| `pure_ricci_flat` | `64` | `n/a` (`J = 0`) | `0.5030` | `n/a` | `n/a` | **`0.1358`** | **`56.82`** | `0.145 / 0.547 / 0.697` |

   Because `af_ricci_flat` freezes its topology early while odd cycles remain abundant (`48.7%–57.0%` pentagons/N, `5.7%–6.4%` triangles/N), the `q = 4` independent spin copies freeze into **mutually misaligned Néel domains** (`|S_a . S_b| / N` plunges to `0.728` at `N = 64`, `min = 0.438`), creating **`13.6%–15.1%` partially frustrated edges** where copies actively oppose one another! Those frozen spins then inject a quenched random-field pinning barrier (`~4.8` per switch) that blocks curvature-flattening moves `pure_ricci_flat` freely accepts — explaining why `pure_ricci_flat` strictly beats `af_ricci_flat` on `rms_kappa` (`0.1211` vs `0.1409` at `N=48`; `0.1358` vs `0.1485` at `N=64`) with non-overlapping 95% CIs, even though `af_ricci_flat` clearly shifts local cycle composition away from odd cycles and toward 4-cycles (`squares/N = 0.776 / 0.721` vs `0.602 / 0.547`; `sq=2` edges = `32.9% / 35.1%` vs `30.2% / 26.7%`).

---

## 6. Forensic Diagnosis #2 — Genuine 3-Connected, Non-Pinched, Growing Spatial Extension (`N = 48 -> 64`)

A central question after `EXP-028` (where outlier `s2` was a 1-vertex pinched dumbbell with `node_connectivity = 1, bal_cut = 2, lambda_2 = 0.054`) is whether `EXP-030`'s growing spatial extension (`af_ricci_flat`: `r3c = 1.125 -> 1.205`, `mean_dist = 3.249 -> 3.796`; `pure_ricci_flat`: `r3c = 1.130 -> 1.183`, `mean_dist = 3.292 -> 3.741`) hides thin-tube bottlenecks or represents genuine 2D-like spatial geometry:

| Ensemble / Reference (`N`) | `r3c` | `mean_d` | `rad/diam` | `min nc` (`anti_nc`) | `lambda_2` (`l3/l2`) | `bal_cut` (`min`, `swp_min`) | `flatE%` (`k<0 / k>0%`) | `sq=2%` | `d_s_loc(4, 6, 8, 12, 15)` | `V(1..5)` |
|---|---:|---:|---|---|---:|---|---:|---:|---|---|
| **Flat Torus $6\times 8$ (`48`)** | `n/a` | `3.574` | `7/7` | `4 (4)` | `0.586 (1.00)` | `12 (12, 12)` | `100.0 (0.0/0.0)` | `100.0` | `2.00/2.07/2.05/1.95/1.83` | `[5.0,13.0,24.0,35.0,43.0]` |
| **Tube $4\times 12$ (`48`)** | `n/a` | `4.085` | `8/8` | `4 (4)` | `0.268 (1.00)` | `12 (12, 8)` | `50.0 (0.0/50.0)` | `50.0` | `1.96/1.94/1.76/1.40/1.22` | `[5.0,12.0,20.0,28.0,36.0]` |
| `af_ricci_flat` (`48`) | `1.125` | `3.249` | `4.5/6.3` | `3 (4)` | `0.448 (1.75)` | `13.4 (10, 8)` | `34.9 (51.7/13.3)` | `32.9` | `2.00/2.10/2.07/1.89/1.73` | `[5.0,14.0,27.4,40.8,47.2]` |
| `pure_ricci_flat` (`48`) | `1.130` | `3.292` | `4.9/6.1` | `3 (3)` | `0.404 (1.72)` | `13.4 (10, 8)` | `36.6 (51.6/11.8)` | `30.2` | `1.96/2.05/2.02/1.86/1.72` | `[5.0,14.0,26.8,39.7,46.8]` |
| `deg4_null` (`48`) | `1.001` | `2.904` | `4.0/5.0` | `4 (4)` | `0.765` | `19.6` | `7.4` | `n/a` | `2.04/2.29/2.39/--/2.03` | `[5.0,15.6,34.8,47.0,48.0]` |
| **Flat Torus $8\times 8$ (`64`)** | `n/a` | `4.063` | `8/8` | `4 (4)` | `0.586 (1.00)` | `28 (28, 28)` | `100.0 (0.0/0.0)` | `100.0` | `2.00/2.08/2.06/2.02/1.99` | `[5.0,13.0,25.0,39.0,51.0]` |
| **Tube $4\times 16$ (`64`)** | `n/a` | `5.079` | `10/10` | `4 (4)` | `0.152 (1.00)` | `16 (16, 8)` | `50.0 (0.0/50.0)` | `50.0` | `1.96/1.94/1.76/1.40/1.22` | `[5.0,12.0,20.0,28.0,36.0]` |
| **`af_ricci_flat` (`64`)** | **`1.205`** | **`3.796`** | `5.3/7.3` | **`3 (4)`** | `0.280 (1.87)` | `14.4 (10, 8)` | `33.4 (55.6/10.9)` | `35.1` | **`2.00/2.11/2.09/1.92/1.78`** | `[5.0,14.2,27.8,43.2,55.8]` |
| **`pure_ricci_flat` (`64`)** | **`1.183`** | **`3.741`** | `5.3/7.0` | **`3 (4)`** | `0.275 (1.81)` | `15.0 (13, 10)` | `32.4 (57.0/10.6)` | `26.7` | **`1.96/2.07/2.06/1.94/1.83`** | `[5.0,14.1,27.8,43.8,57.2]` |
| `deg4_null` (`64`) | `1.002` | `3.160` | `4.5/5.5` | `4 (4)` | `0.701` | `24.1` | `6.1` | `n/a` | `2.06/2.35/2.51/--/2.38` | `[5.0,16.0,38.5,60.4,64.0]` |

Three balanced forensic conclusions follow:

1. **ZERO Pinched Dumbbells Across All `32/32` Ricci-Flat Runs**: Every single graph in `af_ricci_flat` (`16/16`) and `pure_ricci_flat` (`16/16`) satisfies `node_connectivity >= 3` and `edge_connectivity >= 3` (`af_ricci_flat`: `7/8` 4-connected at `N=48`, `4/8` 4-connected at `N=64`, `min antipodal_node_connectivity = 4` across `16/16`!), with `min bal_cut = 10`, `min sweep_cut = 8`, and `min lambda_2 = 0.171` (`max lambda_3 / lambda_2 = 3.07`, completely unlike `EXP-028`'s pinched `s2` with `nc = 1, bal_cut = 2, lambda_2 = 0.054, l3/l2 = 12.44`).
2. **Genuinely Growing, Non-Tube, 2D-Like Spatial Extension**: Between `N = 48` and `N = 64`, `af_ricci_flat` increases `mean_dist` by **`+16.8%`** (`3.249 -> 3.796`, matching 2D $\sqrt{64/48} = +15.5\%$ vs `+8.8%` logarithmic growth in `deg4_null`) and `r3c` from **`1.125 -> 1.205`** (`pure_ricci_flat`: `1.130 -> 1.183`, `+13.6%` in `mean_dist`). Critically, late-time local spectral dimension does **not** collapse toward 1D (`d_s_loc(15)` averages **`1.78`** in `af_ricci_flat` and **`1.83`** in `pure_ricci_flat`, with `p6_over_inv_n = 6.92–7.09` far above saturation), whereas a 1D tube ($4 \times 16$) plunges to `d_s_loc(15) = 1.22` and grows linearly (`V(1..5) = [5, 12, 20, 28, 36]`, well below `af_ricci_flat`'s `[5.0, 14.2, 27.8, 43.2, 55.8]`).
3. **Skeptical Caveats (Mild Anisotropy + Defect-Rich Quasi-Flatness)**: Three of the most extended `af_ricci_flat N = 64` seeds (`s0: r3c = 1.300, l2 = 0.171, bal_cut = 10, swp = 8, ds15 = 1.61`; `s5: r3c = 1.219, l2 = 0.190, swp = 8, ds15 = 1.73`; `s6: r3c = 1.188, l2 = 0.258, swp = 8, ds15 = 1.81`) exhibit mild necking/anisotropy relative to the isotropic $8 \times 8$ torus (`bal_cut = 28, l2 = 0.586, ds15 = 1.99`), and all `32/32` Ricci-flat graphs remain **defect-rich quasi-flat networks** (`32.4%–36.6%` flat edges, `2.9%–4.9%` all-flat vertices, `51.6%–57.0%` negatively curved edges, `0/32` perfect flat surfaces). Overcoming the kinetic trapping diagnosed in Section 5 (e.g., single-copy $q = 1$ or stronger AF coupling $J$ matched to $\gamma$, plus a `10x` deeper annealing schedule — easily affordable given `19.75 s` runtime!) is the exact next test to determine whether this single coordinate-free rule can crystallize all the way to defect-free flat 2D surfaces.

---

## 7. Binding Evidence Ledger Ruling

1. **Credited Evidence Ledger**: **UNCHANGED at `13/28`** (`Metric 3, Space 2, Locality 2, Time 2, Objects 2, Scale 2, Reality 0`). `SPACE` remains `2/4`, `LOCALITY` remains `2/4`, and `REALITY` remains `0/4` (`0/2` pre-registered `EXP-030` gates passed; `H075a [REFUTED]`, `H075b [REFUTED]`).
2. **Proved Theorems Counter (`proved_theorems`)**: **APPROVED to advance `10 -> 11`** — revised `mathematics/proofs/ccm_hastings_and_flat_ricci.md` (Propositions 1 & 2, commit `bd4dac2`) is formally **ACCEPTED as `[DERIVED]`** after independent verification of all four `EXP-028` boundary/scope fixes.
