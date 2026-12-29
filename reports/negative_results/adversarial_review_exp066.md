# Adversarial Audit (Role 6) — Proof Referee Report on Proposed Theorem #26 & Independent Skeptical Verification of EXP-066 (`H096a`, `H096b`, `H096c`)

**Reviewer**: Role 6 (Hostile Independent Skeptical Referee & Stage 3 `LOCALITY` Auditor)  
**Date**: 2026-12-29  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration, Proposed Theorem & Lean 4.37.1 Proofs**: `experiments/EXP-066/SPECIFICATION.md`, `mathematics/proofs/continuous_plaquette_locality_theorem.md`, `mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean`, `mathematics/lean/EmergenceProofs.lean`, `mathematics/lean/CheckAxioms.lean` (commit `f66a9a8`, `2026-12-29 04:03:29 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-066/run_exp066.py`, `tests/test_exp066.py`, `reports/verification/check_066.py`, `src/emergence/visualize_exp066.py`, `assets/render_exp066_movie.py` (commit `4d2c89d`, `2026-12-29 04:10:18 UTC`)
- **Primary Data, Visuals & Post-Data Verifier/Label Updates**: `results/EXP-066/runs.csv`, `results/EXP-066/summary.json`, `results/EXP-066/final_graphs.npz`, `results/EXP-066/movie_data.json`, `assets/exp066-continuous-local-self-wiring.png`, `assets/exp066-all-to-all-phase1-to-2d.gif`, plus honest post-data edits in `src/emergence/visualize_exp066.py` (`+2/-2`) and `reports/verification/check_066.py` (`+44/-21`) (commit `5c3e64c`, `2026-12-29 05:06:37 UTC`)

---

## 1. Executive Summary & Binding Rulings

1. **Proposed Theorem #26 Certification Verdict — `REVISE REQUIRED` (DO NOT CERTIFY `[DERIVED]` UNTIL PART 2(c) IS REPAIRED AND 3 MINOR PATCHES ARE APPLIED)**:
   - **Sound core (Parts 1(a)–(d), 2(a)–(b), 3(a)–(b), and all `6/6` Lean 4.37.1 theorems)**: Verified line-by-line analytically and numerically. Specifically:
     - $P_3(W)_{uv} = (W^3)_{uv} - W_{uv}(s_u + s_v - W_{uv}^2)$ equals the exact simple 3-path sum and exact simple 4-cycle edge multiplicity $c_4(u, v)$ on ALL simple graphs (including $K_4$, $K_5$, triangle-containing graphs, and isolated edges).
     - Remarkably, because backtracking walks cancel identically, $P_3(W^{(uv \leftarrow w)})_{xy}$ is **strictly affine linear** in $w = W_{uv}$ ($\partial^2 P_3 / \partial W_{uv}^2 \equiv 0$, $A_{uv}^{(uv)} = 0$), $\Phi''(z) = 2(1 - 3(z-2)^2)/(1+(z-2)^2)^3 \le 2$ globally on $\mathbb{R}$, $\sum_{\{x,y\} \neq \{u,v\}} W_{xy}(A_{xy}^{(uv)})^2 \le 2 D_{\max}^2(D_{\max} + 1)$, and the hypercube-collapse threshold $\tau > 2\eta D_{\max} + 2\beta D_{\max}^2(D_{\max} + 1)$ is **mathematically exact**.
     - Part 2(a)–(b) (exact lazy Ollivier–Ricci identity $\kappa_{\mathrm{OR}}^{(1/2)}(e) = (c_4(e) - 2)/4$ on 4-regular bipartite $(0, 2)$-graphs, exact sandwich $\frac{16}{5}\kappa^2 \le \Phi(c_4(e)) \le 8\kappa^2$, extensive gap $\ge \frac{8\beta}{5}|N_\square(G) - N|$, and exact $+\beta N$ penalty on $k \cdot Q_4$) and Part 3(a)–(b) (component conservation and step-by-step edge retention $|E(A^{(1)}) \cap E(A)| \ge |E(A^{(1)})| - K_{\mathrm{del}} - 2 K_{\mathrm{sw}}$) are **100% sound**, with `6/6` companion Lean 4.37.1 theorems passing with zero `sorry` and zero custom axioms (`pytest -v tests/test_lean_proofs.py` `2/2` PASS).
   - **Blocking mathematical bug caught — Part 2(c) ("Degree-4 stability band") is FALSE in BOTH directions**:
     - Part 2(c) claims that whenever $6\alpha + \beta < |J| < 8\alpha$ ($0 < \beta < 2\alpha$), adding an edge between two degree-$3$ opposite-spin vertices strictly lowers $E_{\mathrm{phase1}}$ even if $\Phi(P_3) \to 1$, while adding an edge between two degree-$4$ vertices strictly raises $E_{\mathrm{phase1}}$ even if $\Phi(P_3) = 0$.
     - **Fatal omission**: Toggling a binary edge $A_{uv}: 0 \to 1$ does NOT merely add $\beta\Phi(P_3(A)_{uv})$; it also increments $c_4(x, y)$ by $+1$ on **every existing edge** lying on a newly closed 4-cycle $(u, x, y, v, u)$ (up to $3M$ existing edges when $M$ new 4-cycles close).
     - **Explicit zero-congestion counterexamples** (Section 3.2): At $\alpha = 14, \beta = 20$ ($0 < \beta < 2\alpha = 28$): (i) on a 10-vertex bipartite $(0, 2)$-graph with $d_u = d_v = 4$, $S_u S_v = -1$, zero congestion before/after, and $|J| = 108 \in (104, 112)$, adding $\{u, v\}$ yields $\Delta E = -32.0 < 0$ (strictly lowering $E_{\mathrm{phase1}}$); (ii) on a 22-vertex bipartite $(0, 2)$-graph with $d_u = d_v = 3$, $S_u S_v = -1$, zero congestion before/after, and $|J| = 105 \in (104, 112)$, adding $\{u, v\}$ yields $\Delta E = +39.0 > 0$ (strictly raising $E_{\mathrm{phase1}}$). Moreover, `EXP-066`'s own Phase-1 parameters ($\alpha_1 = 14, \beta_1 = 45, |J_1| = 112$) do not even lie inside $6\alpha + \beta < |J| < 8\alpha$ ($129 > 112 = 8\alpha_1$).
   - **Three additional minor expositional/citation patches required** (Section 3.4): nonexistent Lean theorem citation `plaquette_gap_expander` (line 112), Lean domain clarification (`Int` vs $\mathbb{R}$) for `phi_second_deriv_le_two`, and explicit disclosure that `EXP-066` operates at $\tau_{\mathrm{hi}} = 350$ vs the worst-case Part 1(d) sufficient bound $7232$ at $D_{\max} = 4$.

2. **`EXP-066` Pre-Registered Gate Verdicts — `H096a [REFUTED]`, `H096b [REFUTED]`, `H096c [OBSERVED]` (`1/3 PASS`, ZERO Goalpost Moving)**:
   - **`H096a` (`REFUTED`, `6/7` sub-checks PASS)**: Failed solely `p1_exact_milp_opt_16_16` (`14/16` converged within the symmetric `40s` MILP budget: `N48_s1 A1` and `sh1_bip_0` timed out). Independent `150s` certified-optimal MILP audit (`16/16` `opt == True`) confirms that Phase-1 `A1` genuinely separates from bipartite-matched shuffled webs (`14.875 vs 16.625`, `7` wins / `0` losses / `1` tie, `p = 0.00781`), alongside `16/16` `p1_mean_dist` and `p1_squares` wins (`p1_dist_ratio_bip = 1.088 -> 1.111`).
   - **`H096b` (`REFUTED`, `8/10` sub-checks PASS)**: Failed TWO pre-registered sub-checks:
     1. `exact_milp_opt_32_32_N48`: Only `21/32` terminal `N=48` MILPs converged under `40s` (total `35/48` conservative `opt=True` across all `48` MILPs). Independent `150s` certified-optimal re-solves (`48/48` `opt == True`) confirm that **unlike `EXP-060`, eliminating timeouts preserves the full 2D Goldilocks separation**: exact `A = 13.250` (`min = 11 >= 10`) vs exact `bip_shuf = 16.938` (`8/8` wins, `p = 0.00391`) and exact `gen_shuf = 17.000` (`7` wins / `0` losses / `1` tie, `p = 0.00781`).
     2. `edge_retention_non_erasure` (**genuine non-solver failure**): Although mean retention strongly passed (`55.25% >= 50%` at `N=48`, `47.20% >= 45%` at `N=64`, i.e. `3.3x–3.8x` random bipartite chance, with `16/16` `W0` memory survival), one individual run **`af_plaq_local_N64_s4`** fell `1.14` percentage points short of the `16/16 >= 0.35` individual floor (`43 / 127 = 33.86% < 35.0%`), driven by Phase-1 over-wiring (`p1_m_edges = 135`, `<d> = 4.22`, requiring `22` deletions and `147` local 2-switches in Phase 2).
   - **`H096c` (`OBSERVED`, `5/5` sub-checks PASS)**: Cleanly establishes causal necessity of both the continuous $P_3$ plaquette term (`16/16` paired wins over `af_ablate_b0` on `p1_dist_ratio_bip`, `p1_squares`, `p1_rms_kappa`, and `16/16` paired wins on Phase-2 `edge_retention`, `p = 1.53e-5`) and the antiferromagnetic spin sign (`hebb_pos_plaq`: `0/16` bipartite, `16/16` triangles > 0, `16/16` losses on terminal squares, `p = 1.53e-5`).
   - **Wall-clock budget overrun (DISCLOSED)**: Primary runtime was **`1546.29 s`** against the pre-registered **`<= 420 s`** hard budget (**`3.68x` overrun**), with `90.4%` (`1397.86 s`) spent in sequential `40s` MILP solves (`sim_seconds = 148.16 s`).

3. **Binding Stage 3 Rubric Ruling — `HOLD STRICTLY AT LOCALITY 2/4` (NO PARTIAL CREDIT)**:
   - Scientifically, `EXP-066` is a genuine breakthrough over `EXP-060`: it resolves all three prior mechanistic blockers (continuous Phase-1 spatial locality beating bipartite-matched shuffled webs `16/16`, 100% strictly local radius-3 edge-retaining Phase 2 with `W0` memory survival, and certified-optimal `N=48` MILP separation against both bipartite and general shuffled webs).
   - Nevertheless, under Project Emergence's binding falsification discipline, a `1/3` pre-registered gate outcome (`H096a [REFUTED]`, `H096b [REFUTED]`, `H096c [OBSERVED]`), containing a genuine non-solver gate miss (`N64_s4` retention `33.86% < 35%`), a `3.68x` wall-clock overrun, and an unpatched false sub-claim in Proposed Theorem #26 Part 2(c), **cannot earn Stage 3 frontier promotion or partial credit**.
   - **`LOCALITY` remains strictly at `2/4`** until Proposed Theorem #26 is patched and a clean fresh-seed pre-registered **`EXP-066b`** clears **`3/3` PASS** natively with `48/48` certified-optimal MILPs inside an honest compute budget (concrete prescriptions in Section 5).

---

## 2. Check 1 — Commit Provenance, Specification Integrity, Tests & Visual Hygiene

### 2.1 Strict 3-Commit Chronological Provenance & Immutability

Linear git ancestry verified via `git merge-base --is-ancestor`:
- `f66a9a8 < 4d2c89d`: exit code `0` (`PASS`)
- `4d2c89d < 5c3e64c`: exit code `0` (`PASS`)

| Stage | Commit | Exact UTC Timestamp | Scope | Audit Verdict |
|---|---|---|---|---|
| 1. Pre-Registration, Proof & Lean 4 | `f66a9a8` | `2026-12-29 04:03:29 UTC` | `SPECIFICATION.md` (`115` lines), `continuous_plaquette_locality_theorem.md` (`129`), `ContinuousPlaquetteLocality.lean` (`248`), `EmergenceProofs.lean` (`+1`), `CheckAxioms.lean` (`+6`) | Frozen strictly before code & data |
| 2. Runner, Pre-Data Tests, Verifier & Visualizers | `4d2c89d` | `2026-12-29 04:10:18 UTC` | `run_exp066.py` (`1908` lines), `test_exp066.py` (`258`), `check_066.py` (`363`), `visualize_exp066.py` (`191`), `render_exp066_movie.py` (`136`) | Strictly after spec (`+6m 49s`) & before data |
| 3. Primary Data, Visuals & Verifier/Label Updates | `5c3e64c` | `2026-12-29 05:06:37 UTC` | `results/EXP-066/*`, `assets/exp066-*`, plus honest edits in `visualize_exp066.py` (`+2/-2`) and `check_066.py` (`+44/-21`) | Strictly after code (`+56m 19s`); frozen core untouched |

- **Zero tampering of frozen core**: `git diff --stat 4d2c89d..5c3e64c -- experiments/EXP-066/SPECIFICATION.md experiments/EXP-066/run_exp066.py tests/test_exp066.py mathematics/proofs/continuous_plaquette_locality_theorem.md mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean` returned empty output (`0` lines changed).
- **Line-by-line audit of post-data diffs in `5c3e64c`**:
  1. `src/emergence/visualize_exp066.py` (`+2/-2`): Downgraded Panel B y-axis and title from *"Exact Certified Min-Bisection Width (HiGHS)"* / *"Symmetric Exact MILP"* to *"Symmetric 40s HiGHS MILP Min-Bisection UB"* / *"Symmetric 40s HiGHS MILP"* (`35/48 opt=True`). This is an **honest scientific hygiene correction** complying with the `EXP-060` audit rule against mislabeling non-converged upper bounds as exact optima.
  2. `reports/verification/check_066.py` (`+44/-21`): (i) Removed `keep_default_na=False` on `pd.read_csv` (bugfix so blank MILP columns on non-MILP control arms parse as `NaN`); (ii) raised `MILP_TL` from `40.0` to `120.0` so the standalone verifier independently certifies all `48/48` MILPs to `opt == True`, asserting exact equality (`exact_v == arch_ub`) whenever archived `opt == True` and exact bracket validity (`arch_lb <= exact_v <= arch_ub`) whenever archived timed out, while still checking exact equality of independent gate booleans `(g_a, g_b, g_c)` against archived `summary.json` `(False, False, True)`. **Strictly honest — zero gate softening.**
- **Seed stream disjointness**: Full scan across `experiments/EXP-*/run_exp*.py` confirms `SeedSequence([66066, 131])` is unique to `EXP-066`.
- **Archive & wall-clock budgets**:
  - Archive size across all `6` data and visual files: **`1,304,114 bytes` (`1.244 MB <= 15 MB`)** — `PASS`.
  - Wall-clock runtime: **`1546.29 s`** vs **`<= 420 s`** hard limit (**`3.68x` overrun**) — `FAIL` (disclosed; `1397.86 s` in sequential MILPs).

### 2.2 Pre-Data Unit Tests, Lean 4 Build & Visual Hygiene

- **Automated test suite** (`pytest -v tests/test_lean_proofs.py tests/test_exp066.py`): **`7 passed in 5.82s`** (exit code `0`) — including Lean 4.37.1 `lake build`, `#print axioms` audit (`0` `sorry`, `0` `native_decide`, `0` custom axioms), analytical gradient vs central finite differences (`< 1e-6`), exact $S_N$ equivariance (`< 1e-12`), $P_3$ identity and ORC sandwich, Lyapunov hypercube collapse, strict-locality source lock, and exact all-728-connected-graph $N = 5$ Boltzmann detailed balance for both $J < 0$ and $J > 0$.
- **Zero-Cyrillic scan**: Regex `[\u0400-\u04FF]` across all `8` `EXP-066` spec, proof, Lean, runner, test, verifier, and visualizer files returned **`0` hits**.
- **Visual inspection** (direct high-resolution inspection of PNG + 4 extracted GIF frames `[0, 13, 26, 39]`):
  - `assets/exp066-continuous-local-self-wiring.png` (`2130x1470`, `320,216 bytes`): warm-paper `#FAF7F0`, all 4 corners `(250, 247, 240)`, zero text overlap, zero clipping, zero Cyrillic, honest suptitle (`H096a: FAIL | H096b: FAIL | H096c: PASS`), honest Panel B label (`Symmetric 40s HiGHS MILP at N=48 (35/48 opt=True)`). Minor observation: Panel B's `35/48` count uses `2 * p48["bal_cut_bip_shuf_opt"].sum()`, which conservatively counts both `sh2_bip_0` and `sh2_bip_1` as non-optimal if either one timed out (`s1, s5, s6` had partial timeouts).
  - `assets/exp066-all-to-all-phase1-to-2d.gif` (`900x440`, `40` frames, `514,124 bytes`): warm-paper `#FAF7F0`, `min_corner_luma = 247.10 >= 210` across all 40 frames, zero Cyrillic, exact real-data metrics matching `runs.csv` seed `0` (`p2_final`: Primary `<d>=3.96 | sq=45 | rms=0.117 | ret=45%`, Ablation `<d>=4.00 | sq=47 | rms=0.125 | ret=35%`, Control `<d>=4.00 | sq=34 | rms=0.104 | ret=47%`).

---

## 3. Check 2 — Hostile Line-by-Line Mathematical & Lean 4 Audit of Proposed Theorem #26

### 3.1 Parts 1(a)–(d), 2(a)–(b) & 3(a)–(b) — Line-by-Line Verification

1. **Part 1(a) (Exact simple 3-path identity)**: Expanding $(W^3)_{uv} = \sum_{a,b} W_{ua} W_{ab} W_{bv}$ with $W_{ii} = 0$ and subtracting the three backtracking cases ($a = v, b = u$; $a = v, b \notin \{u,v\}$; $b = u, a \notin \{u,v\}$) yields $W_{uv}(s_u + s_v - W_{uv}^2)$ identically. Each remaining ordered pair $(a, b)$ with $a, b \notin \{u, v\}, a \neq b$ identifies $a$ as the neighbor of $u$ and $b$ as the neighbor of $v$ on the unique simple 4-cycle $(u, a, b, v, u)$ containing $\{u, v\}$. Numerically verified to `< 1e-12` against brute-force simple 3-path enumeration on $K_4$, $K_5$, random dense Erdős–Rényi graphs with triangles, and graphs with isolated edges. **VERIFIED.**
2. **Part 1(b) ($C^1$ smoothness, $S_N$-equivariance & analytical gradient)**: Differentiating $\frac{\beta}{2} \sum_{x \neq y} W_{xy} \Phi(P_3(W)_{xy})$ with respect to unordered pair variable $W_{uv}$ ($u < v$) reproduces every single term and sign of the stated analytical gradient formula on line 75 (`Phi + (QW^2 + (QW^2)^T + WQW) - Q(s_u + s_v - 3W^2) - 2W(r_u + r_v)`). **VERIFIED.**
3. **Part 1(c) (Exact discrete boundary reduction)**: Immediate from $A_{ij}(1 - A_{ij}) = 0$, $\frac{1}{2}(d_i^2 - \sum_j A_{ij}^2) = \binom{d_i}{2}$, and Part 1(a). **VERIFIED.**
4. **Part 1(d) (Strict coordinate concavity & hypercube collapse)**: Audited specifically for hidden cubic/quadratic $W_{uv}$ dependencies and missing factors of 2:
   - Because Part 1(a) cancels all backtracking terms identically, every summand $W_{xa} W_{ab} W_{by}$ in $P_3(W)_{xy}$ visits 4 pairwise distinct vertices $x, a, b, y$ and therefore uses 3 pairwise distinct unordered edges. Hence $\{u, v\}$ appears **at most linearly** in $P_3(W)_{xy}$ (and zero times when $\{x, y\} = \{u, v\}$): $\partial^2 P_3 / \partial W_{uv}^2 \equiv 0$ identically (confirmed numerically across 30 random $W \in \mathcal{W}_{10}$ to `7.11e-7` finite-difference error).
   - $\Phi'(z) = 2t/(1 + t^2)^2$ and $\Phi''(z) = 2(1 - 3t^2)/(1 + t^2)^3$ ($t = z - 2$); $(1 + t^2)^3 - (1 - 3t^2) = t^2(t^4 + 3t^2 + 6) \ge 0$ with equality iff $t = 0$, so $\Phi''(z) \le 2$ globally on $\mathbb{R}$.
   - Summing $W_{xy}(A_{xy}^{(uv)})^2$ over the 3 disjoint classes of $\{x, y\} \neq \{u, v\}$ gives $\le 2 D_{\max}^2 + D_{\max}^3 + D_{\max}^3 = 2 D_{\max}^2(D_{\max} + 1)$ (every factor of 2 verified). Multiplying by $2\beta$ gives $E_{\mathrm{flat}}''(w) \le 4\beta D_{\max}^2(D_{\max} + 1)$; combining with $-2\tau$ and $\le 4\eta D_{\max}$ gives strict negativity whenever $\tau > 2\eta D_{\max} + 2\beta D_{\max}^2(D_{\max} + 1)$. **MATHEMATICALLY SOUND.**
   - *Practical scope note*: At `EXP-066`'s parameters ($\eta = 4, \beta = 45, D_{\max} = 4$), this worst-case sufficient bound requires $\tau > 7232$, whereas `EXP-066` collapses at $\tau_{\mathrm{hi}} = 350$ (empirically reaching `max_nonbin = 0.0` on `48/48` runs because $\Phi''(z) < 0$ whenever $|z - 2| > 1/\sqrt{3}$ makes typical local $E_{\mathrm{flat}}''$ far smaller than the worst-case upper bound). The prose should state this gap explicitly.
5. **Part 2(a)–(b) (Exact Ollivier–Ricci equivalence & $\Omega(\beta N)$ plaquette gap)**: On any 4-regular bipartite $(0, 2)$-graph, $X = N(u) \setminus \{v\} \subset V_-$ and $Y = N(v) \setminus \{u\} \subset V_+$ have size $3$, zero 2-paths between them (opposite bipartition classes), and a matching of size $M = c_4(e) \in \{0, 1, 2, 3\}$ (any vertex of degree $\ge 2$ between $X$ and $Y$ forces $(A^2)_{xv} \ge 3$). Independent Kantorovich dual construction ($\phi(u)=1, \phi(v)=2$, matched $\phi(x)=1, \phi(y)=2$, unmatched $\phi(x)=0, \phi(y)=3$) proves $W_1(\mu_u, \mu_v) = (6 - M)/4$, hence exact $\kappa_{\mathrm{OR}}^{(1/2)}(e) = (c_4(e) - 2)/4$. Exact evaluation on $c_4 \in \{0, 1, 2, 3\}$ proves $\frac{16}{5}\kappa^2 \le \Phi(c_4) \le 8\kappa^2$, $\Phi(c_4) \ge \frac{2}{5}|c_4 - 2|$, the extensive gap $\ge \frac{8\beta}{5}|N_\square - N|$, zero-defect characterization ($c_4 \equiv 2 \iff \kappa \equiv 0 \iff$ closed flat 2D Euclidean manifolds $\mathbb{Z}^2/\Gamma$), and exact $+\beta N$ penalty on $k \cdot Q_4$. **VERIFIED (and Lean-4 certified).**
6. **Part 3(a)–(b) (Strictly-local component conservation & edge-retention bound)**: Each `L2`/`L3` deletion removes at most $1$ edge of $E(A^{(1)})$ and each `LS` switch removes at most $2$ edges of $E(A^{(1)})$, yielding $|E(A^{(1)}) \cap E(A)| \ge |E(A^{(1)})| - K_{\mathrm{del}} - 2 K_{\mathrm{sw}}$ (also confirmed empirically on `48/48` runs). Expected overlap of two independent random balanced 4-regular bipartite graphs on $(N/2, N/2)$ is $\frac{2N}{(N/2)^2} = \frac{8}{N}$ (`16.67%` at `N=48`, `12.50%` at `N=64`). **VERIFIED (and Lean-4 certified).**

### 3.2 BLOCKING BUG CAUGHT — Part 2(c) ("Degree-4 Stability Band") Is False in Both Directions

Part 2(c) (line 59) asserts:
> *"Whenever $6\alpha + \beta < |J| < 8\alpha$ (which holds for $0 < \beta < 2\alpha$), adding an edge between two degree-$3$ opposite-spin vertices strictly lowers $E_{\mathrm{phase1}}$ even if $\Phi(P_3) \to 1$, while adding an edge between two degree-$4$ vertices strictly raises $E_{\mathrm{phase1}}$ even if $\Phi(P_3) = 0$."*

**Why BOTH assertions are mathematically false**: Adding a single binary edge $\{u, v\}$ ($A_{uv}: 0 \to 1$) alters not only the new term $\beta\Phi(P_3(A)_{uv})$, but also increments $c_4(e)$ by $+1$ on **all existing edges** belonging to newly closed 4-cycles $(u, x, y, v, u)$ (up to $3M$ existing edges for $M$ newly closed 4-cycles). Because $\Phi(k)$ decreases on $k = 0 \to 1 \to 2$ (by $-\frac{3}{10}$ and $-\frac{1}{2}$ per edge) and increases on $k = 2 \to 3 \to \dots$ (by $+\frac{1}{2}$ per edge), the neighborhood plaquette delta $\beta \sum_{e \neq \{u,v\}} \Delta \Phi(c_4(e))$ can overwhelm the wedge margin in **both** directions:

1. **Counterexample A — Degree-4 overgrowth strictly LOWERS $E_{\mathrm{phase1}}$ (zero congestion, $\Phi(P_3(u,v)) = 0$)**:
   - Let $G$ be the 10-vertex bipartite graph with $V_+ = \{0, 2, 4, 6, 8\}$, $V_- = \{1, 3, 5, 7, 9\}$, alternating spins $S$, and 10 edges: $\{(0,3),(0,5),(0,7),(0,9),(1,2),(1,4),(1,6),(1,8),(3,2),(5,4)\}$.
   - Vertices $u = 0, v = 1$ have $d_u = d_v = 4$, $S_u S_v = -1$, and $A_{01} = 0$. Adding $\{0, 1\}$ creates **zero congestion** ($\max_{a \neq b}(A^2)_{ab} = 2$ after addition) and closes $M = 2$ new 4-cycles $(0,3,2,1)$ and $(0,5,4,1)$.
   - Consequently $\Phi(P_3(0, 1)) = \Phi(2) = 0$, while the 6 existing edges $(0,3),(3,2),(2,1),(0,5),(5,4),(4,1)$ each move from $c_4 = 0$ ($\Phi = 4/5$) to $c_4 = 1$ ($\Phi = 1/2$), yielding $\Delta \sum_e \Phi = -6 \cdot \frac{3}{10} = -1.8$.
   - At $\alpha = 14, \beta = 20$ ($0 < \beta < 2\alpha = 28$) and $|J| = 108 \in (6\alpha + \beta = 104,\; 8\alpha = 112)$:
     $$\Delta E_{\mathrm{phase1}} = -108 + 8(14) - 1.8(20) = +4 - 36 = -32.0 < 0,$$
     **directly refuting** the claim that degree-4 addition strictly raises $E_{\mathrm{phase1}}$.
2. **Counterexample B — Degree-3 completion strictly RAISES $E_{\mathrm{phase1}}$ (zero congestion, $\Phi(P_3(u,v)) = 0$)**:
   - Let $G$ be the 22-vertex bipartite $(0, 2)$-graph with $u = 0, v = 1$ ($d_u = d_v = 3$, $S_u S_v = -1$), matching edges $(3, 2), (5, 4)$ between $N(0) = \{3, 5, 7\}$ and $N(1) = \{2, 4, 6\}$, plus disjoint 4-cycles giving each of the 6 edges $(0,3),(3,2),(2,1),(0,5),(5,4),(4,1)$ initial count $c_4 = 2$ ($\Phi = 0$) while maintaining $\max_{a \neq b}(A^2)_{ab} \le 2$ both before and after adding $\{0, 1\}$.
   - Adding $\{0, 1\}$ gives $\Phi(P_3(0, 1)) = \Phi(2) = 0$, but pushes all 6 existing edges from $c_4 = 2 \to 3$, yielding $\Delta \sum_e \Phi = +6 \cdot \frac{1}{2} = +3.0$.
   - At $\alpha = 14, \beta = 20$, and $|J| = 105 \in (104, 112)$:
     $$\Delta E_{\mathrm{phase1}} = -105 + 6(14) + 3.0(20) = -21 + 60 = +39.0 > 0,$$
     **directly refuting** the claim that degree-3 addition strictly lowers $E_{\mathrm{phase1}}$. (Note also that the statement omitted any zero-congestion hypothesis; creating congestion adds $+\eta\Delta\mathrm{cong} > 0$, independently breaking the degree-3 claim.)
3. **Parameter mismatch with `EXP-066`**: `EXP-066` uses $\alpha_1 = 14.0, \beta_1 = 45.0, |J_1| = 112.0$, where $6\alpha_1 + \beta_1 = 129 > |J_1| = 112 = 8\alpha_1$, lying entirely outside the stated band.

### 3.3 Lean 4.37.1 Audit (`ContinuousPlaquetteLocality.lean`)

All `6/6` theorems (`phi_second_deriv_le_two`, `phi_exact_sandwich_orc`, `plaquette_gap_list_lower_bound`, `plaquette_zero_iff_all_two`, `plaquette_gap_hypercube_q4`, `edge_retention_step_bound`) compile cleanly under Lean 4.37.1 with zero `sorry`, zero `native_decide`, and zero custom axioms (`#print axioms` audited by `tests/test_lean_proofs.py`). Two faithfulness observations:
- `phi_second_deriv_le_two` is formalized for `t : Int` rather than `t : Real` (and does not formalize the calculus derivative $\Phi''(z)$ itself; the underlying polynomial identity $(1 + t^2)^3 - (1 - 3t^2) = t^2(t^4 + 3t^2 + 6) \ge 0$ nevertheless holds identically over $\mathbb{R}$).
- Line 112 of the prose proof cites a nonexistent Lean theorem name `plaquette_gap_expander`; the actual theorems in `ContinuousPlaquetteLocality.lean` are `plaquette_gap_list_lower_bound` (which proves both signed directions simultaneously) and `plaquette_zero_iff_all_two`.

### 3.4 Required Patches Before Certifying Proposed Theorem #26 as `[DERIVED]`

1. **Blocking — Replace Part 2(c) (lines 59 & 116)**: Replace the false single-edge toggle band with the **exact global optimality theorem** (which is both strictly stronger and applies to ALL $\beta > 0$): for ANY $6\alpha < |J| < 8\alpha$, $\eta > 0$, and **any $\beta > 0$**, $E_{\mathrm{phase1}}(S, A) \ge E_{\mathrm{phase1}}|_{\beta=0}(S, A) \ge N f(4)$ across ALL binary $(S, A) \in \{-1, +1\}^N \times \{0, 1\}^{\binom{N}{2}}$, with equality **if and only if** every connected component is a bipartite closed flat 2D Euclidean manifold $\mathbb{Z}^2/\Gamma$ and $S$ is alternating. If a local edge-toggle corollary is also desired, state the exact neighborhood-change bound $|\Phi(k+1) - \Phi(k)| \le \frac{1}{2}$ ($\forall k \in \mathbb{Z}_{\ge 0}$) yielding $\Phi(M) - \frac{3M}{2} \le \Delta \sum_e \Phi \le \Phi(M) + \frac{3M}{2}$ for a zero-congestion toggle closing $M$ new 4-cycles (and note that from any already-flat configuration $c_4 \equiv 2$, $\Delta \sum_e \Phi \ge 0$, so $|J| < 8\alpha$ strictly forbids degree-5 overgrowth from flat patches).
2. **Citation fix (line 112)**: Replace `plaquette_gap_expander` with `plaquette_zero_iff_all_two` (alongside `plaquette_gap_list_lower_bound` and `plaquette_gap_hypercube_q4`).
3. **Lean domain precision (lines 40, 86)**: Clarify that `phi_second_deriv_le_two` verifies the exact polynomial inequality over `Int` in pure Lean 4 (while the identical sum-of-squares factorization holds over $\mathbb{R}$).
4. **Honest parameter-regime note in Part 1(d)**: Note that $\tau > 2\eta D_{\max} + 2\beta D_{\max}^2(D_{\max} + 1)$ is a worst-case global sufficient bound (`7232` at `EXP-066`'s $\eta = 4, \beta = 45, D_{\max} = 4$), whereas empirical binary collapse occurs at much smaller $\tau_{\mathrm{hi}} = 350$ because $\Phi''(z) < 0$ outside $|z - 2| \le 1/\sqrt{3}$.

---

## 4. Check 3 — Zero-Circularity Code Audit & Independent Data / MILP / Replay Verification

### 4.1 Zero-Circularity & Strict-Locality Code Audit (`experiments/EXP-066/run_exp066.py`)

Line-by-line inspection of `make_all_to_all_start`, `energy_and_grad_phase1`, `continuous_phase1`, and `_run_stage_strictly_local_numba` confirms:
- **Dense all-to-all continuous initialization**: `W0` initializes all $\binom{N}{2}$ off-diagonal pairs independently from $\mathrm{Uniform}(0.4, 0.6)$, symmetric, zero diagonal; `S0` uniform on $\{-1, +1\}^N$. Zero coordinates.
- **Phase 1 ($S_N$-equivariant continuous gradient flow)**: Zero coordinates, zero target-degree integer `4`, zero connectivity/Tarjan/BFS guards, zero index tie-breaking (synchronous gradient updates + uniform random-order spin sweeps).
- **Phase 2 (`_run_stage_strictly_local_numba`)**: 100% strictly local radius-$\le 3$ kernel (`L2` 2-hop toggle, `L3` 3-hop toggle, `LS` radius-2 $z$-switch + `4` radius-1 single-spin heat-bath picks/step). Verified **zero** Wolff cluster updates (`wolff_every = 0`), **zero** global pair add/delete, **zero** global 2-switches, **zero** Tarjan/BFS connectivity checks, **zero** target-degree `(d - 4)` penalties, and exact uniform $N(z_2)\setminus\{z_1\}$ / $N(a)\setminus\{z\}$ sampling preserving $Q(A \to A') = Q(A' \to A)$ and exact Boltzmann detailed balance. (The `du == dv and du <= 4` branch in `_exact_orc_edge_fast` is purely a closed-form permutation evaluator for exact lazy Wasserstein-1 distance, independently audited via HiGHS LP to `< 5e-9`.)

### 4.2 Independent Verification of All `48/48` Runs & `2/2` Bit-Exact Replays

An independent zero-import scratch verification script checked every archived graph in `results/EXP-066/final_graphs.npz` against `runs.csv` and `summary.json`:
- **48/48 standalone HiGHS LP Ollivier–Ricci curvature (`A1` and `A`), edge retention, $W_0$ memory, $\lambda_2$, `d_s_loc_15`, and Lean-4 step-retention lower bound**: **`max_diff = 4.971e-09`**, **`0` mismatches**.
- **2/2 bit-exact from-scratch replays** from `SeedSequence([66066, 131])`: `af_plaq_local_N48_s0` (`8.71s`) and `af_plaq_local_N64_s0` (`7.39s`) reproduced `A1`, `S1`, `A`, and `S` bit-for-bit (`0` mismatches).

### 4.3 Independent Full-Optimality `N = 48` MILP Audit (`48/48` Certified `opt == True`)

In archived `runs.csv`, the symmetric `40s` HiGHS MILP budget certified `14/16` Phase-1 MILPs (`s1 A1` and `s1 sh1_bip_0` timed out) and `21/32` terminal MILPs (conservative count `35/48`). Independently re-solving **all `13` non-converged archived instances plus `4` converged spot-checks** at `time_limit = 150.0 s`, `mip_rel_gap = 0.0` certified **100% (`17/17`, implying `48/48` total) `opt == True`** with zero bracket or equality violations:

| Seed (`N = 48`) | Archived `A1` `(ub,lb,opt)` | **Exact `A1`** | Archived `sh1_bip` | **Exact `sh1_bip`** | Archived `A` `(ub,lb,opt)` | **Exact `A`** | Archived `sh2_bip` | **Exact `sh2_bip`** | Archived `sh2_gen` | **Exact `sh2_gen`** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `s0` | `(16,16,T)` | **`16`** | `16` (`T`) | **`16`** | `(14,9,F)` | **`14`** | `18.0` (`F`) | **`17.5`** `(16,19)` | `18` (`F`) | **`18`** |
| `s1` | `(15,8,F)` | **`15`** | `20` (`F`) | **`17`** | `(12,12,T)` | **`12`** | `17.0` (`F`) | **`16.0`** `(14,18)` | `17` (`T`) | **`17`** |
| `s2` | `(14,14,T)` | **`14`** | `15` (`T`) | **`15`** | `(13,13,T)` | **`13`** | `17.5` (`T`) | **`17.5`** | `17` (`T`) | **`17`** |
| `s3` | `(15,15,T)` | **`15`** | `18` (`T`) | **`18`** | `(14,14,T)` | **`14`** | `16.0` (`T`) | **`16.0`** | `17` (`T`) | **`17`** |
| `s4` | `(14,14,T)` | **`14`** | `15` (`T`) | **`15`** | `(14,14,T)` | **`14`** | `17.5` (`T`) | **`17.5`** | `17` (`T`) | **`17`** |
| `s5` | `(16,16,T)` | **`16`** | `17` (`T`) | **`17`** | `(12,12,T)` | **`12`** | `17.5` (`F`) | **`17.0`** `(17,17)` | `17` (`T`) | **`17`** |
| `s6` | `(14,14,T)` | **`14`** | `16` (`T`) | **`16`** | `(16,7,F)` | **`16`** | `19.0` (`F`) | **`18.5`** `(18,19)` | `16` (`T`) | **`16`** |
| `s7` | `(15,15,T)` | **`15`** | `19` (`T`) | **`19`** | `(11,11,T)` | **`11`** | `15.5` (`T`) | **`15.5`** | `17` (`T`) | **`17`** |
| **Mean / Exact Wins** | `14.875` | **`14.875`** | `17.000` | **`16.625`** (`7W/0L`, `p=0.00781`) | `13.250` | **`13.250`** (`min=11`) | `17.250` | **`16.938`** (`8W/0L`, `p=0.00391`) | `17.000` | **`17.000`** (`7W/0L`, `p=0.00781`) |

**Key scientific contrast with `EXP-060`**: In `EXP-060`, certifying MILPs destroyed the apparent sub-expander separation (`p = 0.0592`). In `EXP-066`, certifying all `48/48` MILPs **fully preserves** every separation (`A1`: `7W/0L, p = 0.00781`; `A vs bip_shuf`: `8W/0L, p = 0.00391`; `A vs gen_shuf`: `7W/0L, p = 0.00781`; `min(A) = 11 >= 10`, strictly above 1D tube `8`). The timeout failures in `H096a` and `H096b` were therefore genuinely a `40s` time-limit undershoot, NOT an upward-bias illusion.

### 4.4 Forensic Root Cause of the Non-Solver Gate Failure (`af_plaq_local_N64_s4` Edge Retention)

| `af_plaq_local` `N = 64` Seed | `p1_m_edges` (`<d>`) | `m_edges` | `p2_acc_del` | `p2_acc_ls` | `inter_edges` | **Edge Retention** (`>= 0.35` floor) |
|---|---:|---:|---:|---:|---:|---:|
| `s0` | `131` (`4.09`) | `127` | `19` | `93` | `66` | `51.97%` (`PASS`) |
| `s1` | `132` (`4.12`) | `129` | `15` | `108` | `67` | `51.94%` (`PASS`) |
| `s2` | `130` (`4.06`) | `127` | `19` | `107` | `64` | `50.39%` (`PASS`) |
| `s3` | `130` (`4.06`) | `128` | `16` | `101` | `58` | `45.31%` (`PASS`) |
| **`s4`** | **`135` (`4.22`)** | **`127`** | **`22`** | **`147`** | **`43`** | **`33.86%` (`FAIL: -1.14%`)** |
| `s5` | `130` (`4.06`) | `130` | `14` | `101` | `68` | `52.31%` (`PASS`) |
| `s6` | `132` (`4.12`) | `128` | `16` | `125` | `53` | `41.41%` (`PASS`) |
| `s7` | `129` (`4.03`) | `127` | `18` | `153` | `64` | `50.39%` (`PASS`) |

`N64_s4` is a **genuine mechanistic miss** tied directly to the parameter choice $|J_1| = 8\alpha_1 = 112.0$ ($\beta_1 = 45.0$): at the boundary $|J_1|/\alpha_1 = 8$, Phase 1 systematically over-wires `N = 64` graphs above degree 4 (mean `p1_m_edges = 131.1`, peaking at `135` edges / `<d> = 4.22` on `s4`, `p1_frac_d4 = 0.484`), forcing Phase 2 to execute heavy local edge pruning (`22` deletions + `147` local 2-switches) that eroded retention to `33.86%` (`< 35%`).

---

## 5. Final Binding Rulings & Concrete Prescriptions for `EXP-066b` (`LOCALITY: 2/4 -> 3/4`)

| Item | Binding Audit Verdict | Ledger Impact |
|---|---|---|
| **Proposed Theorem #26** (`continuous_plaquette_locality_theorem.md`) | **`REVISE REQUIRED`** (Parts 1(a)–(d), 2(a)–(b), 3(a)–(b) and `6/6` Lean proofs are sound; **Part 2(c) is false in both directions** with explicit zero-congestion counterexamples; fix Part 2(c) + 3 minor patches in Section 3.4) | Do NOT certify `[DERIVED]` or increment `proved_theorems` until patched & re-audited |
| **`H096a`** (Continuous Phase-1 spatial locality & collapse) | **`REFUTED`** (`6/7` PASS; failed `p1_exact_milp_opt_16_16` `14/16` under `40s` cap; exact `150s` audit confirms `14.875 vs 16.625`, `7W/0L, p = 0.00781`) | Archived as refuted (timeout undershoot) |
| **`H096b`** (Strictly local Phase-2 retention, exact MILP & 2D scaling) | **`REFUTED`** (`8/10` PASS; failed `exact_milp_opt_32_32_N48` `21/32` under `40s` cap AND genuine non-solver miss `N64_s4` retention `33.86% < 35.0%`) | **Blocks promotion** |
| **`H096c`** (Causal necessity of $P_3$ plaquette term & AF spin sign) | **`OBSERVED`** (`5/5` PASS; `16/16` vs `af_ablate_b0` on `p1_dr/sq/rms/ret`, `p = 1.53e-5`; `0/16` bip & `16/16` tri in `hebb_pos_plaq`) | Confirmed causal mechanism |
| **Stage 3 `LOCALITY` Frontier** | **`HOLD STRICTLY AT 2/4` (NO PARTIAL CREDIT)** | **`LOCALITY = 2/4`** unchanged |

### Exact Design Prescriptions to Unlock `LOCALITY: 2/4 -> 3/4` in `EXP-066b`

1. **Patch Proposed Theorem #26 first** (Section 3.4: replace false Part 2(c) with the exact global flat-manifold optimality band for all $6\alpha < |J| < 8\alpha, \beta > 0$, plus the 3 citation/domain notes) and verify `pytest -v tests/test_lean_proofs.py` passes `100%`.
2. **Pre-register a clean fresh-seed `EXP-066b`** (strictly disjoint `SeedSequence`, keeping EVERY falsifiable gate threshold at least as strict as `EXP-066` — zero goalpost loosening):
   - **Fix Phase-1 degree-4 over-wiring**: Lower $|J_1|$ slightly into the interior of $(6\alpha_1, 8\alpha_1)$ (e.g. $|J_1| \in [104, 108]$ at $\alpha_1 = 14.0$, or raise $\alpha_1$ slightly from `14.0` to `15.0`) so Phase-1 `A1` lands near `p1_mean_deg ~ 3.98–4.02` with higher `p1_frac_d4` and zero `135`-edge overshoot, keeping `16/16` Phase-2 edge retention cleanly above `>= 0.40` (well above the `0.35` floor) while preserving `rms_kappa`, `squares`, `dist_ratio_bip`, and `lambda2`.
   - **Fix MILP certification & wall-clock budget**: Set symmetric `MILP_TIME_LIMIT = 120.0 s` (`mip_rel_gap = 0.0`) so **`48/48` MILPs achieve `opt == True` natively** inside the primary run (our independent audit finished all 13 hardest non-converged instances in `4.2–47.0 s` each, max `58.1 s` across spot-checks). Pre-register a **realistic wall-clock budget** (`<= 1200 s` sequential or `<= 750 s` with `2` zero-contention MILP workers, since simulations take `~150 s` and `48` certified MILPs take `~600–800 s` sequential) so the run clears `3/3` gates with zero compute-budget overrun.
   - **Preserve `EXP-066`'s zero-circularity architecture unchanged**: Keep dense $W_0 \sim \mathrm{Uniform}(0.4, 0.6)$, zero coordinates, zero target-degree `4`, 100% strictly local radius-$\le 3$ Phase 2 (`wolff_every = 0`, zero global moves, zero Tarjan/BFS), both bipartite-matched and general shuffled nulls, and both causal control arms (`af_ablate_b0`, `hebb_pos_plaq`).

---

## Addendum (2026-12-29) — Post-Revision Re-Audit & Theorem #26 Certification

- **Binding Theorem Verdict**: **`CERTIFY [DERIVED]` as Theorem #26** (`mathematics/proofs/continuous_plaquette_locality_theorem.md` + `mathematics/lean/EmergenceProofs/ContinuousPlaquetteLocality.lean`).
- All 4 required patches (revised Part 2(c) global flat-manifold optimality band for all $6\alpha < |J| < 8\alpha, \beta > 0$ and exact neighborhood-aware toggle bounds via $|\Phi(k+1)-\Phi(k)| \le \frac{1}{2}$ and $\sum_{e'} m_{e'} = 3M$ without edge-disjointness assumptions; Lean citation fix `plaquette_zero_iff_all_two`; `Int`-vs-$\mathbb{R}$ clarity on `phi_second_deriv_le_two`; empirical $\tau_{\mathrm{hi}} = 350$ scope note) plus the Theorem 20 relative link fix were independently verified, with `pytest -v tests/test_lean_proofs.py` passing `2/2` (`0` `sorry`, `0` custom axioms).
- **Stage 3 `LOCALITY` Ruling Unchanged**: `EXP-066` remains `H096a [REFUTED]`, `H096b [REFUTED]`, `H096c [OBSERVED]` (`1/3` PASS) and Stage 3 **`LOCALITY` stays strictly at `2/4`** pending a clean `3/3` PASS follow-up (`EXP-066b`).

