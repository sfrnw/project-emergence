# Adversarial Audit (Role 6) — Hostile Referee Report on Proposed Theorem & Independent Verification of EXP-058 (`H091a`, `H091b`, `H091c`) and the Stage 7 `REALITY` Rubric

**Reviewer**: Role 6 (Hostile Independent Skeptical Referee & Proof Auditor)  
**Date**: 2026-12-28  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration & Proposed Proof**: `experiments/EXP-058/SPECIFICATION.md`, `mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md` (commit `97a48f9`, `2026-12-28 22:02:31 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-058/run_exp058.py`, `tests/test_exp058.py`, `reports/verification/check_058.py`, `src/emergence/visualize_exp058.py`, `assets/render_exp058_movie.py` (commit `c63c531`, `2026-12-28 22:07:43 UTC`)
- **Primary Data, Visuals & Figure Layout Adjustment**: `results/EXP-058/runs.csv`, `results/EXP-058/summary.json`, `results/EXP-058/ctrl_graphs.npz`, `results/EXP-058/curves.npz`, `results/EXP-058/wave_movie_data.json`, `assets/exp058-unified-reality.png`, `assets/exp058-unified-reality-wave.gif`, plus 8-line label-placement edit in `src/emergence/visualize_exp058.py` (commit `2f12d17`, `2026-12-28 22:10:48 UTC`)

---

## 1. Executive Summary & Binding Verdicts

1. **Proposed Theorem Verdict — `VETO / REJECT` AS WRITTEN (`proved_theorems` held at `19`, recoverable to `20` after 3 mandatory text patches)**:
   - **Mathematical substance is sound**: Independent pure-Python verification across `13` adversarial edge-case graphs ($K_4, K_5, K_{4,4}, Q_3, Q_4$, the 14-vertex Heawood bipartite complement, $C_4 \square C_6$, Petersen, Zachary's Karate Club irregular graph, a disconnected graph with an isolated vertex, non-bipartite $C_5 \square C_5$, non-bipartite `axial-5-5-0`, non-bipartite random 4-regular graph) AND **all `1,048` flat surfaces in the `A01` census (`526` bipartite + `522` non-bipartite)** confirms zero counterexamples to the true underlying mathematical results (Parts 1–3, corrected Part 4, and Part 5's exact 3-way topological holonomy trichotomy).
   - **Three blocking errors remain in the frozen manuscript text**, forcing a `VETO / REJECT` under the project's rule that a defective numbered theorem statement puts a proof package on hold:
     1. **False numbered theorem conclusion (Section 2, Part 4(3), lines 86–90)**: The formal theorem statement still asserts an *"Exact Period-2 Localized Square Breather"* with $\sigma_{2k} = \mathbf{1}_Q$, $\sigma_{2k+1} = \mathbf{1}_{\{v_1, v_3\}}$. That equation is **mathematically false** and directly contradicted by the manuscript's own Section 3 proof (which caught that the true period is **6 half-steps / 3 full ticks $U^3(\mathbf{1}_Q) = \mathbf{1}_Q$**, yet never updated Section 2!).
     2. **False hypothesis in Part 4 (Section 2, line 79)**: Part 4 defines a connected bipartite flat unit-square 2D surface as having **$(A^2)_{uw} \in \{0, 2\}$ for all $u \neq w$** and **$\mathrm{sys}(G) \ge 4$**. **Zero** flat 2D square surfaces satisfy $(A^2)_{uw} \in \{0, 2\}$ for all $u \neq w$: every axial distance-2 pair (such as $(0, 0)$ and $(2, 0)$) has $(A^2)_{uw} = 1$, so the off-diagonal set is $\{0, 1, 2\}$ (i.e., $(A^2)_{uw} \le 2$). By certified Theorem #10 (`mathematics/proofs/cn2_hypercube_fragmentation.md`), the *only* connected triangle-free 4-regular graphs with $(A^2)_{uw} \in \{0, 2\}$ for all $u \neq w$ are $Q_4$ ($N=16$) and the 14-vertex Heawood bipartite complement — neither is a flat 2D surface, and both have **`active_frac == 0.0`** under `ISPG`! Furthermore, bipartiteness + admissibility strictly exclude $\mathrm{sys}(G) = 4$, forcing **$\mathrm{sys}(G) \ge 6$** (`min = 6` across all `526/526` bipartite `A01` surfaces).
     3. **False formula in Section 4 Remark 2 (lines 206–207)**: The remark asserts that non-bipartite odd-$q$ `axial-(p, q, 0)` Klein bottles have $\mu_{\mathrm{Mob}} = 1/(2q)$ due to having only one fixed row ($y = 0$). **False**: independent verification across all `13/13` odd-$q$ axial surfaces in `A01` plus `6` smaller instances (`axial-5-5-0`, `axial-6-5-0`, `axial-7-5-0`, `axial-5-7-0`, `axial-6-3-0`, `axial-5-3-0`) proves **$\mu_{\mathrm{Mob}} = 1/q$** identically! The remark missed that the antipodal adjacent rows $y = (q-1)/2$ and $y = (q+1)/2$ satisfy $-y \equiv y + 1 \pmod q$ and therefore undergo **exact particle exchange (`sw = 1`)** at $t = p$, contributing an additional $4p$ pairs alongside the $4p$ period-doubled pairs at $y = 0$ ($4p + 4p = 8p \implies 8p/(8pq) = 1/q$).

2. **EXP-058 Pre-Registered Gate Verdicts — `H091a [OBSERVED]` (`6/6`), `H091b [OBSERVED]` (`5/5`), `H091c [REFUTED]` (`4/5`) (`15/16` subchecks PASS, `2/3` gates PASS)**:
   - Git pre-registration chronology (`97a48f9 < c63c531 < 2f12d17`), post-code immutability, disjoint seed stream `SeedSequence([58058, 121])`, budgets (`15.04 s <= 180 s`, `0.313 MiB <= 15 MB`), `pytest -v tests/test_exp058.py` (`5/5 PASSED`), and `reports/verification/check_058.py` (`0` mismatches) all pass.
   - **Verifier coverage gap caught & closed**: `reports/verification/check_058.py` claimed in its docstring (lines 11–15) and in `SPECIFICATION.md` §5 to independently verify 2-particle solitons, `mobius_frac`, `orientable_intrinsic`, `F_bip`, `self_cross`, `CF-Q2R` 4-cycle breathers, bootstrap CIs, and gate booleans, but actually omitted those checks (only verifying `a01_surface.classify`, `active_frac`, `diameter`, `ispg_E3`, 1-trial rev/perm/LC, 4 movie panels, and CSV-to-JSON means/sign tests). Role 6 executed a full independent zero-import recomputation of all omitted quantities across all `100` graphs plus `10,000`-resample bootstrap CIs: **`0` mismatches**.
   - **Major scientific confounds disclosed**:
     - `H091a` subcheck 5 (`ISPG` echo amplification `46/47` wins, `p = 3.41e-13`) is an **inactivity artifact of reflection trapping** on controls (`active_frac = 0.363`): under `100%-active R-PG` on the exact same controls, random webs have **`1.31x–2.78x` LARGER** echo amplification than emergent surfaces (`27.96 vs 21.34` at `N=36`, `32.02 vs 14.96` at `N=48`, `32.23 vs 11.60` at `N=64`), while `CF-Q2R` echo Hamming distance is identical (`0.50` vs `0.50`).
     - Under literal `ISPG`, reflection trapping on controls causes particles to bounce in place (`pair_coh_t12 = 0.805` pooled, `0.953` at `N=64`), requiring a *different* rule (`R-PG`) to show soliton collapse (`0.170`, `47/47`, `p = 7.11e-15`).
     - Under `100%-active R-PG`, `ISPG` shows **zero causal-cone flood suppression** at `N = 36, 48` (`ispg_dmg_t6 = 0.1823 vs 0.1810` and `0.1494 vs 0.1490`), forcing `EXP-058` to rely on a **second, unrelated rule (`CF-Q2R`)** to pass `H091b`.

3. **BINDING RUBRIC RULING ON STAGE 7 `REALITY` — HOLD STRICTLY AT `0/4` (Total Ledger unchanged at `14/28`)**:
   - Promoting `REALITY: 0/4 -> 1/4` is **VETOED**. Running **two separate fixed-substrate probe rules (`ISPG` + `CF-Q2R`)** with an external synchronous clock on **static graphs grown offline by a third non-reversible annealing rule** — with zero dynamical matter-geometry coupling/back-reaction, a strict failure on `H091c`, an inactivity-confounded `H091a` s5, and a vetoed companion theorem — does not satisfy `assets/progress.json`'s explicit standard (*"Until one rule does everything without hidden coordinates, REALITY stays honestly at 0/4"*) and would violate consistency with prior Role 6 rulings on `EXP-022b`, `EXP-047`, and `A02`–`A05`.

---

## 2. Check 1 — Hostile Line-by-Line Audit of the Proposed Theorem

Audited file: `mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md` (`215` lines, frozen in `97a48f9`).

### 2.1 Part-by-Part Mathematical & Computational Stress-Test

An independent pure-Python/NumPy script (zero project imports except `research/astra/A01/surface.py` for normal-form census keys) tested Parts 1–5 across `13` adversarial edge-case graphs AND all `1,048` flat surfaces (`526` bipartite + `522` non-bipartite) in `research/astra/A01/classes.csv`.

#### Part 1 — Exact Bijectivity, Involution Time-Reversal, and Conservation Laws (`SOUND`)
- **`ISPG`**: $R^2 = \mathrm{Id}$ and block-diagonal $K = \bigoplus_v K_v$ with $K_v^2 = \mathrm{Id}$ (both on inactive vertices where $K_v = \mathrm{id}$ and on active degree-4 vertices where the two head-on states $(1,1,0,0) \leftrightarrow (0,0,1,1)$ swap and the 14 non-head-on states are permuted by the involution $\pi_v^*$) hold on **every** finite simple graph. Thus $T_+ = R \circ K$ is an exact bijection with $T_- = K \circ R = R T_+ R$, $R T_+^t R = T_-^t$ for all $t \in \mathbb{Z}$, and exact mass conservation $N_p(T_+ x) = N_p(x)$.
- **Signed geodesic currents $J_\gamma$**: On any fully active 4-regular graph ($\pi_v$ fixed-point-free for all $v \in V$, **even if non-bipartite**), $R \circ h \circ R = h^{-1}$ rules out $\gamma = \bar{\gamma}$ because a dihedral orientation-reversing involution on a finite cycle must fix either a port ($R(e') = e'$, impossible without self-loops) or a hop ($R(e') = h(e') = R(\pi(e')) \implies \pi(e') = e'$, impossible since $\pi$ is fixed-point-free). Every head-on collision annihilates $(+1 - 1) = 0$ on $\{\gamma, \bar{\gamma}\}$ and injects $(+1 - 1) = 0$ on $\{\delta, \bar{\delta}\}$ (valid even at self-crossings $\delta \in \{\gamma, \bar{\gamma}\}$).
- **`CF-Q2R`**: Connectedness fixes the unordered bipartition $\{V_0, V_1\}$ uniquely; each $V_c$ is an independent set, so $F_{V_c}^2 = \mathrm{Id}$, $U^{-1} = F_{V_0} \circ F_{V_1}$, and every flipped spin $v \in V_c$ has neighbor spin sum $\sum_{u \in N(v)} s_u = 0$ across disjoint bond sets, yielding exact half-step conservation $E(F_{V_c}\sigma) = E(\sigma)$.

#### Part 2 — Exact Coordinate-Free Permutation Equivariance (`SOUND`)
- Verified via full **relabel-and-rebuild** (scattering edges into a fresh zero adjacency matrix $A'_{P(u),P(v)} = A_{uv}$, rebuilding all port tables, matchings, and bipartitions from scratch) across all `13` edge cases and all `100` `EXP-058` graphs (`0` mismatches).
- Because $c_v(u, w) = (A^2)_{uw} - 1$ is purely adjacency-derived and ties deterministically fall back to $\pi_v = \mathrm{id}$ with zero index tie-breaking, `ISPG` is strictly equivariant on all finite simple graphs (including irregular and disconnected graphs). Source-anchored `CF-Q2R` ($V_0 := [v_0]_{\mathrm{bip}}$) is strictly equivariant on all connected bipartite 4-regular graphs.

#### Part 3 — Strict Discrete Lieb–Robinson Causal Lightcone Bound (`SOUND`)
- Checked both induction steps for `ISPG` at $t \to t+1$:
  - Forward $T_+ = R \circ K$: $(T_+ x_t)(u \to v) = (K_u x_t|_{\mathrm{in}(u)})(v \to u)$ depends only on $\mathrm{in}(u)$, and $d_G(v, S_0) > t+1 \implies d_G(u, S_0) > t$.
  - Backward $T_- = K \circ R$: $(T_- x_t)(u \to v) = (K_v (R x_t)|_{\mathrm{in}(v)})(u \to v)$ depends only on $x_t(v \to w) \in \mathrm{in}(w)$ for $w \in N(v)$, and $d_G(v, S_0) > t+1 \implies d_G(w, S_0) > t$.
- Checked `CF-Q2R`: $(F_{V_c} \sigma_t)(v)$ depends only on $\{v\} \cup N(v)$, giving $d_G(v, S_0) > t \implies \sigma_t(v) = \tau_t(v)$ with exact sharp speed $c_{\mathrm{Q2R}} = 1$ edge/half-step (attained when $S_0 \subset V_{1-c}$ on the first half-step; note that when $S_0 = \{v_0\} \subset V_0$ and $F_{V_0}$ acts first, $d_G(v, v_0) \le t - 1 < t$ for $t \ge 1$).
- **Edge-case stress-test summary (all `13/13` passed Parts 1–3 with `0` errors)**:

| Adversarial Graph | $N$ | Directed Ports $m$ | `active_frac` | Off-Diagonal $(A^2)_{uw}$ Values | Parts 1–3 Check |
|---|---:|---:|---:|---|---|
| $K_4$ | `4` | `12` | `0.00` | `{2}` | PASS |
| $K_5$ | `5` | `20` | `0.00` | `{3}` | PASS |
| $K_{4,4}$ | `8` | `32` | `0.00` | `{0, 4}` | PASS |
| $Q_3$ | `8` | `24` | `0.00` | `{0, 2}` | PASS |
| $Q_4$ (4-cube) | `16` | `64` | `0.00` | `{0, 2}` | PASS |
| Heawood bipartite complement | `14` | `56` | `0.00` | `{0, 2}` | PASS |
| $C_4 \square C_6$ (inadmissible $\mathrm{sys}=4$) | `24` | `96` | `1.00` | `{0, 1, 2}` | PASS |
| Petersen graph | `10` | `30` | `0.00` | `{0, 1}` | PASS |
| Zachary's Karate Club (irregular) | `34` | `156` | `0.06` | `{0, 1, ..., 94}` | PASS |
| $C_4 \sqcup K_5 \sqcup K_1$ (disconnected) | `10` | `28` | `0.00` | `{0, 2, 3}` | PASS |
| Non-bipartite $C_5 \square C_5$ | `25` | `100` | `1.00` | `{0, 1, 2}` | PASS (incl. $J_\gamma$) |
| Non-bipartite `axial-5-5-0` | `25` | `100` | `1.00` | `{0, 1, 2}` | PASS (incl. $J_\gamma$) |
| Non-bipartite random 4-regular | `20` | `80` | `0.55` | `{0, 1, 2, 3}` | PASS |

#### Part 4 — Coherent Excitations on Flat 2D Surfaces (`2 BLOCKING TEXTUAL DEFECTS`)
- **Part 4(1) & 4(2) (Substance SOUND)**: On every bipartite admissible quotient $\mathbb{Z}^2/\Gamma$ (where $\mathrm{sys}(G) \ge 6$), every vertex is active (`active_frac = 1.0`), single particles achieve exact $d_G(v_t, v_0) = t$ for $0 \le t \le \lfloor \mathrm{sys}(G)/2 \rfloor$, and parallel plaquette pairs lift to $((1+t, 0), (1+t, 1))$ with $\{u_t, v_t\} \in E(G)$ for all $t \in \mathbb{Z}$, forcing $u_t \neq v_t$ (in fact already by simplicity, and opposite bipartition classes by bipartiteness), zero scattering, and $d_G(u_t, v_t) \equiv 1$ forever.
- **BLOCKING DEFECT #1 (Section 2, Part 4(3), lines 86–90 — False Period-2 Formula)**:
  - The formal theorem statement reads:
    > *"(Exact Period-2 Localized Square Breathers in `CF-Q2R`) ... produces an exact period-2 localized bound breather: $\sigma_{2k} = \mathbf{1}_Q$, $\sigma_{2k+1} = \mathbf{1}_{\{v_1, v_3\}}$ for all $k \in \mathbb{Z}$"*
  - Independent execution on `torus-6-0-6` ($Q = \{0, 1, 3, 6\}$ with $V_0 \cap Q = \{0, 6\}$, $V_1 \cap Q = \{1, 3\}$) confirms the Section 3 proof and refutes the Section 2 statement:
    - $t=0$: $\{0, 1, 3, 6\}$ (`1_Q`)
    - $t=1$ ($F_{V_0}$): $\{1, 3\}$
    - $t=2$ ($F_{V_1}$): $\{1, 3\} \neq \mathbf{1}_Q$ (**falsifies $\sigma_{2k} = \mathbf{1}_Q$**)
    - $t=3$ ($F_{V_0}$): $\{0, 1, 3, 6\}$ (`1_Q`)
    - $t=4$ ($F_{V_1}$): $\{0, 6\}$
    - $t=5$ ($F_{V_0}$): $\{0, 6\}$
    - $t=6$ ($F_{V_1}$): $\{0, 1, 3, 6\}$ (`1_Q`, exact period **6 half-steps = 3 full ticks $U^3(\mathbf{1}_Q) = \mathbf{1}_Q$**).
  - The $K_{2,3}$ congestion-leakage converse holds as proved: on $K_{4,4}$, $\sigma_0 = \mathbf{1}_{\{0,1,4,5\}}$ immediately leaks at half-step 1 to $\{2, 3, 4, 5\}$.
- **BLOCKING DEFECT #2 (Section 2, Part 4 hypothesis, line 79 — False $(A^2)_{uw} \in \{0, 2\}$ and Sloppy $\mathrm{sys}(G) \ge 4$)**:
  - Line 79 characterizes bipartite closed flat unit-square 2D surfaces by *"$(A^2)_{uw} \in \{0, 2\}$ for all $u \neq w$, equivalently a quotient $\mathbb{Z}^2/\Gamma$ ... with systole $\mathrm{sys}(G) \ge 4$"*.
  - On `torus-6-0-6` and across all bipartite surfaces in `A01`, off-diagonal entries of $A^2$ take **all three values `{0, 1, 2}`** (`(A^2)_{(0,0),(2,0)} = 1`). Restricting off-diagonal $A^2$ to $\{0, 2\}$ strictly excludes every flat 2D square surface and leaves only $Q_4$ and the 14-vertex Heawood bipartite complement (Table above: both have `offdiag_A2 = [0, 2]` and `active_frac = 0.00`!).
  - Furthermore, admissibility forbids noncontractible length-4 cycles, and bipartiteness forbids odd cycles, so every bipartite flat unit-square 2D surface has **$\mathrm{sys}(G) \ge 6$** (and $q \ge 6$ for bipartite axial Klein bottles, whereas $C_4 \square C_6$ has $\mathrm{sys}=4$ and a non-$C_4$ chorded vertex link, and $Q_4 = C_4 \square C_4$ has $\mathrm{sys}=4$ and `active_frac = 0`).

#### Part 5 — Topological Orientation Obstruction & 3-Way Holonomy Trichotomy (`SOUND ON ALL 1,048 A01 SURFACES; 1 FALSE REMARK IN SECTION 4`)
- **Full `A01` Census Exhaustive Verification (`1,048/1,048` flat surfaces, `48.76 s`)**:
  - **All `526/526` bipartite surfaces** (`430` tori, `41` axial Klein bottles, `55` diagonal Klein bottles; `min systole = 6`): **`0` exceptions**!
    - `430/430` tori: `F_bip == True`, `self_cross == 0`, `mu_Mob == 0.0` (`0` period-2x, `0` swaps).
    - `41/41` bipartite axial Klein bottles: `F_bip == True`, `self_cross == 0`, `|mu_Mob - 1/q| < 1e-12`, with exact parity split (`k = 0 => 8p` period-doublings & `0` swaps; `k = 1 => 8p` swaps & `0` period-doublings).
    - `55/55` bipartite diagonal Klein bottles: `F_bip == False`, `self_cross >= 1`, `mu_Mob == 0.0` (`0` period-2x, `0` swaps).
  - **All `522/522` non-bipartite surfaces** (`min systole = 3`): **`0` exceptions** to the exact same 3-way trichotomy with **`mu_Mob == 1/q`** on every axial Klein bottle!
- **BLOCKING DEFECT #3 (Section 4 Remark 2, lines 206–207 — False Odd-$q$ Axial Formula $\mu_{\mathrm{Mob}} = 1/(2q)$)**:
  - Section 4(2) claims that on odd-$q$ non-bipartite `axial-(p, q, 0)` Klein bottles ($q \ge 3$ odd), $y \mapsto -y \pmod q$ has only 1 fixed row ($y = 0$), giving $\mu_{\mathrm{Mob}} = 1/(2q)$.
  - **Counterexamples across ALL `13/13` odd-$q$ axial surfaces in `A01` and `6/6` small witnesses**:
    - `axial-5-5-0` ($N=25, q=5$): `20` period-2x + `20` swaps = `40 / 200 = 0.200000 = 1/5` (NOT `1/10`)
    - `axial-6-3-0` ($N=18, q=3$): `24` period-2x + `24` swaps = `48 / 144 = 0.333333 = 1/3` (NOT `1/6`)
    - `axial-12-3-0` ($N=36, q=3$, in `A01`): `48` period-2x + `48` swaps = `96 / 288 = 1/3` (NOT `1/6`)
    - `axial-8-9-0` ($N=72, q=9$, in `A01`): `32` period-2x + `32` swaps = `64 / 576 = 1/9` (NOT `1/18`).
  - **Exact mechanism missed by the author**: For odd $q$, row $y = 0$ is fixed ($4p$ period-doubled pairs), AND the adjacent rows $y = (q-1)/2$ and $y = (q+1)/2$ satisfy $-y \equiv y + 1 \pmod q$ and **swap at $t = p$** (`sw = 1`, contributing $4p$ swapped pairs), so $\mu_{\mathrm{Mob}} = (4p + 4p)/(8pq) = 1/q$ universally for *both* even and odd $q$!

### 2.2 Prior-Art Attribution Scope Note
For honest epistemic provenance (`mathematics/FOUNDATIONAL_THEOREMS_MAP.md`), note that `ISPG`'s port-matching definition, $K^2 = R^2 = \mathrm{Id}$, mass + $C$ signed geodesic current conservation ($J_\gamma$), and unit-speed Lieb–Robinson cone on flat surfaces were previously established in `research/astra/A02/REPORT.md` and `research/astra/A04/CURRENTS.md` (Theorem #16). The genuinely new mathematical results of this manuscript are Part 4(2) (collision-free 2-particle parallel plaquette solitons), Part 4(3) (corrected 6-half-step `CF-Q2R` square breathers + $K_{2,3}$ leakage converse), and Part 5 (the exact 3-way intrinsic topological holonomy trichotomy).

### 2.3 Required Mandatory Patches Before Re-Certification (`proved_theorems: 19 -> 20`)
1. **Patch Section 2, Part 4(3)** to replace *"Exact Period-2"* and $\sigma_{2k} = \mathbf{1}_Q, \sigma_{2k+1} = \mathbf{1}_{\{v_1, v_3\}}$ with the true **exact period-6 half-step (period-3 full-tick $U^3(\mathbf{1}_Q) = \mathbf{1}_Q$)** cycle $\mathbf{1}_Q \to \mathbf{1}_{\{v_1, v_3\}} \to \mathbf{1}_{\{v_1, v_3\}} \to \mathbf{1}_Q \to \mathbf{1}_{\{v_0, v_2\}} \to \mathbf{1}_{\{v_0, v_2\}} \to \mathbf{1}_Q$.
2. **Patch Section 2, Part 4 (line 79)** to replace *"$(A^2)_{uw} \in \{0, 2\}$ for all $u \neq w$"* with **$(A^2)_{uw} \le 2$ for all $u \neq w$** (i.e., $(A^2)_{uw} \in \{0, 1, 2\}$) and replace *"$\mathrm{sys}(G) \ge 4$"* with **$\mathrm{sys}(G) \ge 6$** (and note $q \ge 6$ in Proof of Part 5).
3. **Patch Section 4 Remark 2 (lines 206–207)** to replace $\mu_{\mathrm{Mob}} = 1/(2q)$ with the true universal value **$\mu_{\mathrm{Mob}} = 1/q$** ($4p$ period-doubled pairs at $y = 0$ plus $4p$ swapped pairs across $y = (q \pm 1)/2$).

---

## 3. Check 2 — Forensic Audit of `EXP-058` (`SPECIFICATION.md`, Code, Data & Visuals)

### 3.1 Provenance, Chronology, Budgets, Tests & Verifier Gap

- **Strict Pre-Registration Git Ancestry — PASS**:
  - `git merge-base --is-ancestor 97a48f9 c63c531` -> exit code `0` (`+5m 12s`).
  - `git merge-base --is-ancestor c63c531 2f12d17` -> exit code `0` (`+3m 05s`).
  - `git diff --stat c63c531..2f12d17 -- experiments/EXP-058/ tests/test_exp058.py reports/verification/check_058.py mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md` -> **empty** (`0` post-code modifications to spec, runner, tests, verifier, or theorem).
  - The sole non-data code diff in `2f12d17` is an 8-line cosmetic label/axis tweak in `src/emergence/visualize_exp058.py`.
- **Budgets, Seed Hygiene & Language — PASS**:
  - `SeedSequence([58058, 121])` verified strictly disjoint from every prior `EXP-*` runner.
  - Wall-clock runtime: `15.04 s <= 180 s` (`ProcessPoolExecutor(max_workers=4)`).
  - Archived `results/EXP-058/` size: `328,629 bytes` (`0.313 MiB <= 15 MB`).
  - Zero Cyrillic characters across all 7 audited scripts/documents.
- **Unit Tests & Standalone Verifier**:
  - `pytest -v tests/test_exp058.py`: **`5 passed in 2.22s`** (exit code `0`).
  - `reports/verification/check_058.py`: **`100/100 graphs + 4/4 N=64 movie replays bit-exact | max_num_diff=0.000e+00 | max_reagg=0.000e+00 | mismatches=0`** (exit code `0`).
  - **Forensic Catch — Undelivered Promises in `check_058.py`**: `SPECIFICATION.md` §5 and `check_058.py` lines 11–15 state that `check_058.py` independently verifies 2-particle parallel solitons, `mobius_frac`, `orientable_intrinsic`, `F_bip`, `self_cross`, `CF-Q2R` 4-cycle breathers, bootstrap CIs, and `H091a/b/c` gate booleans. Line-by-line inspection shows `check_058.py` **never computes any of those** — lines 290–303 only call `a01_surface.classify(G)` and line 378 prints `summary["gates"]` verbatim from `summary.json`!
  - **Independent Role 6 Closure**: Role 6 wrote an independent zero-import verifier across all `100` archived graphs recomputing all 4-cycle `CF-Q2R` breathers, independent edge-face 2-coloring orientability, `F_bip`, `self_cross`, `n_geodesics`, `mobius_frac`, `period_2x_count`, `swapped_count`, and `10,000`-resample bootstrap CIs (`q2r_dmg_t4`: emergent `0.2573 [0.2442, 0.2706]` vs ctrl `0.3318 [0.3200, 0.3438]`; `q2r_t25`: emergent `4.5306 [4.3777, 4.6862]` vs ctrl `3.9441 [3.8564, 4.0332]`): **`0` mismatches across all `100` graphs**.

### 3.2 Strict Gate-by-Gate Audit (`2/3` PASS, `1/3` REFUTED — Zero Goalpost Moving)

| Gate | Binding Verdict | Tally | Verified Numbers & Mandatory Scope Disclosures |
|---|---|---:|---|
| **`H091a`** | **`OBSERVED`** (with critical confound disclosure) | `6 / 6` | `0` rev/time-rev/perm/conservation errors across `100` graphs; `ISPG` disk $\Delta S_{\mathrm{fwd}} = 0.232, 0.159, 0.094 \ge 0.06$, $A_{\mathrm{echo}} = 21.34, 14.96, 11.60 \ge 8.0$ (free `1.0`), $\Delta S_{\mathrm{echo}} = 0.105, 0.056, 0.037 \ge 0.025$; `s5` literal `ISPG` echo `46/47` wins (`p = 3.41e-13`; sole loss `EXP-048 N48 s3 diagonal-16-3-0`: `4.125 vs 7.250`); `CF-Q2R` echo `0.498, 0.504, 0.505 >= 0.35`. **CRITICAL CONFOUND (see §3.3)**: `s5` reverses completely under `100%-active R-PG`, and disk entropy growth is $T$-symmetric, not an intrinsic arrow of time. |
| **`H091b`** | **`OBSERVED`** | `5 / 5` | `0` Lieb–Robinson lightcone violations across `100` graphs (all rules); `CF-Q2R` `f_dmg(t=4)` strictly lower at every size (`0.315 vs 0.378`, `0.244 vs 0.324`, `0.183 vs 0.257`; `46/47` wins, `p = 3.41e-13`, non-overlapping 10k-boot CIs `[0.244, 0.271]` vs `[0.320, 0.344]`; sole loss `EXP-046 N36 s2 torus-12-5-3`); `t_25` strictly delayed (`3.88 vs 3.63`, `4.67 vs 3.99`, `5.39 vs 4.50`; `45/47`, `p = 8.02e-12`); strict monotone 2D finite-size drop `0.315 > 0.244 > 0.183`; `47/47` exact `E_3 == 1.0000`. |
| **`H091c`** | **`REFUTED`** | `4 / 5` | **STRICT FAIL on `s2`**: pooled `bip_rrg4_ctrl` `active_frac = 0.3629 >= 0.35` (missed by `+0.0129`, driven by `N=36` [`0.4209`] and `N=48` [`0.3628`] accidental 4-cycles breaking ties, dropping to `0.2125` at `N=64`). All other clauses of `s2` (`ispg_E3 = 0.455 < 0.55`, `rpg_E3 = 0.927 < 0.96`, `rpg_pair_coh_t4 = 0.173 < 0.35`, `rpg_pair_coh_t12 = 0.170 < 0.30`, `47/47`, `p = 7.11e-15`) and `s1` (`47/47` dispersionless solitons, `0` collisions), `s3` (`47/47` breathers `1.000`, `41/41` non-tied wins with `6` control ties at `1.000`, `p = 4.55e-13`), `s4` (`53/53` exact 3-way trichotomy), and `s5` (`6/6` canonical fidelity) pass cleanly. |

### 3.3 Three Critical Scientific Confounds Exposed by Role 6

A naive reading of `EXP-058` could overstate what a single rule achieves. Raw `runs.csv` forensics expose three structural confounds across the two laws:

| Metric (`emergent_surface` vs `bip_rrg4_ctrl`) | `N = 36` | `N = 48` | `N = 64` | Forensic Takeaway |
|---|---:|---:|---:|---|
| `ISPG` echo bits: emergent vs **literal `ISPG` ctrl** | `21.34 vs 4.74` | `14.96 vs 3.95` | `11.60 vs 1.77` | Passes `H091a` s5 **only via control inactivity** (`active_frac = 0.363`) |
| `ISPG` echo bits: emergent vs **`100%-active R-PG` ctrl** | `21.34 vs 27.96` | `14.96 vs 32.02` | `11.60 vs 32.23` | **REVERSES (`1.31x–2.78x` larger on random webs!)** |
| `CF-Q2R` echo Hamming: emergent vs ctrl | `0.498 vs 0.502` | `0.504 vs 0.500` | `0.505 vs 0.500` | **No separation** between 2D surfaces and random webs |
| `ISPG` `f_dmg(t=6)`: emergent vs **`100%-active R-PG` ctrl** | `0.1823 vs 0.1810` | `0.1494 vs 0.1490` | `0.1049 vs 0.1371` | **Zero causal-cone advantage at `N=36, 48`**; needed `CF-Q2R` for `H091b` |
| Literal `ISPG` `pair_coh(t=12)`: emergent vs **literal `ISPG` ctrl** | `1.000 vs 0.757` | `1.000 vs 0.801` | `1.000 vs 0.953` | Reflection trapping freezes control pairs in place; needed `R-PG` (`0.170`) |

Thus **neither `ISPG` alone nor `CF-Q2R` alone** delivers all four pillars cleanly against fair `100%-active` controls: `ISPG` gives ballistic solitons and topological holonomy (but loses causal-cone flood suppression at `N=36, 48` and reverses echo amplification against `R-PG`), while `CF-Q2R` gives fair causal-cone flood suppression and stationary breathers (but has no mobile solitons and no echo contrast against random webs).

### 3.4 Visual Inspection (`assets/exp058-unified-reality.png` & `assets/exp058-unified-reality-wave.gif`)

- **`assets/exp058-unified-reality.png` (`2070 x 1440`)**: Warm paper `#FAF7F0` verified (`corner_rgb = [250, 247, 240]`, `corner_luma = 247.1 >= 210`, `median_luma = 247.1`, `83.3%` pixels `>= 210`). Zero Cyrillic, zero text overlap, honest suptitle (`H091a: PASS | H091b: PASS | H091c: FAIL`). **Two minor visual inaccuracies logged**:
  1. Panel C title states **`(47/47 vs 0/47)`**, which holds for the first three bar pairs but is inaccurate for the fourth (`CF-Q2R 4-Cycle Breathers`), where `6/47` random controls also hit `100%` survival (`41/41` non-tied wins, `6` ties).
  2. Panel C's red legend says `(active)`, whereas the first red bar (`ISPG Active Vertices = 36.3%`) is literal `ISPG`, not `100%-active R-PG`; and Panel A omits the `100%-active R-PG` echo bars (`28.0x, 32.0x, 32.2x`) that reverse the literal-`ISPG` visual contrast.
- **`assets/exp058-unified-reality-wave.gif` (`880 x 580`, `52` frames = `13` ticks $\times$ `4` sub-steps)**: Warm paper `#FAF7F0` verified across all frames (`corner_rgb = [250, 247, 240]`, `corner_luma = 247.1 >= 210`, `95.7%–96.4%` background pixels `>= 210`). Visually inspected frames `0` (`t=00/12`) and `48` (`t=12/12`): crisp layout, zero text overlap, zero Cyrillic, exact visual match to bit-exact `wave_movie_data.json` replays. Note honestly that the GIF composites two independent dynamical evolutions (`CF-Q2R` causal wave + `ISPG`/`R-PG` 2-particle soliton) onto the same static graph.

---

## 4. Check 3 — Binding Rubric Decision for Stage 7 `REALITY` (`0/4` vs `1/4`)

### 4.1 Governing Rubric & Precedents
- **`assets/progress.json`**:
  - Project goal: *"ONE COORDINATE-FREE RULE FOR GEOMETRY, LOCALITY, TIME AND OBJECTS"*.
  - Stage 7 `REALITY`: `plain_title = "One unified rule"`, `plain_question = "Has one single rule produced space, time, and particles together?"`, `goal = "Unify geometry, locality, time, curvature, and objects in one coordinate-free rule."`, `plain_caveat = "This is the real summit. Until one rule does everything without hidden coordinates, REALITY stays honestly at 0/4."`
- **`START_HERE.md`**: *"If one single rule ever produces all of these together without cheating, Stage 7 (`REALITY`) unlocks. Right now `REALITY` is honestly `0/4`."*
- **Cross-Model Audit #1 (`reports/negative_results/cross_model_audit_astra_week1.md` §6) & Cross-Model Audit #2 (`reports/negative_results/cross_model_audit_astra_exp020_038.md` §4)**: `REALITY: 0/4` — *"No common autonomous rule yet."* Audit #2 §4 explicitly states that genuine unification requires coupling bits back to bounded-radius reversible edge edits in a single trajectory and instructs referees to *"Reject a claim of unification if only an external clock, global Wolff step or supplied geometry carries the effect."*
- **Consistent Prior Role 6 Precedents (`EXP-022b`, `EXP-047`, `A02`–`A05`)**: Every prior multi-pillar study running coordinate-free reversible dynamics (`CF-Q2R` / `ISPG`) on frozen self-grown flat 2D surfaces (`EXP-017`, `EXP-036/038/040`, `EXP-046`) was held strictly at **`REALITY: 0/4`** because the substrate was static and grown by a separate rule.

### 4.2 Four Independent Grounds for Vetoing `REALITY: 0/4 -> 1/4`
1. **Three separate rules, not one**: Graph creation uses non-reversible simulated annealing + nonlocal AF Wolff (`EXP-046/048/050/054`); soliton/holonomy probes use `ISPG`; fair causal-cone and breather probes use `CF-Q2R`. Neither probe rule alone closes all four pillars against fair active controls (§3.3).
2. **Zero dynamical matter-geometry coupling / back-reaction**: Every graph in `EXP-058` is 100% frozen throughout every trajectory, driven by an external synchronous clock (plus global bipartition sublattice alternation for `CF-Q2R`).
3. **Unmet strict experimental & proof bars**: Pre-registered gate `H091c` strictly failed (`4/5`), `H091a` s5 is confounded by control inactivity, and the companion theorem is vetoed pending 3 mathematical text patches.
4. **Zero double standards**: Awarding `REALITY: 1/4` to `EXP-058` while denying `REALITY` credit to `EXP-047` and `A02`–`A05` (which ran the same static-surface probes on the same self-grown surfaces) would move the goalposts on the project's most important summit stage.

### 4.3 Binding Ruling & Clear Path to `REALITY: 1/4`
- **Binding Ledger Ruling**: Hold **`REALITY = 0/4`** strictly (**Total Evidence Ledger unchanged at `14/28`**; `proved_theorems` held at **`19`** pending the 3 patches to the Proposed Theorem).
- **Non-Moving Bar for `REALITY: 0/4 -> 1/4` (`found`)**: Demonstrate a **single** coordinate-free dynamical law that **jointly co-evolves both internal bit/particle states and graph edges** in one trajectory (with bidirectional matter-geometry coupling — e.g., local reversible/stochastic excitations perturbing or sustaining emergent flat 2D geometry while propagating inside a finite Lieb–Robinson causal cone as coherent packets), passing all pre-registered primary gates against static-graph, scrambled-bit, and degree-matched random controls.

---

## 5. Summary of Binding Rulings

| Item | Binding Audit Verdict | Ledger Impact |
|---|---|---|
| **Proposed Theorem** (`coordinate_free_emergent_surface_reversibility_theorem.md`) | **`VETO / REJECT` AS WRITTEN** (3 blocking text errors: Part 4(3) period-2 vs period-6 contradiction; Part 4 false $(A^2)_{uw} \in \{0, 2\}$ & $\mathrm{sys} \ge 4$; Section 4(2) false odd-$q$ $\mu_{\mathrm{Mob}} = 1/(2q)$ vs $1/q$. Underlying math sound across all `1,048` `A01` surfaces + `13` edge cases; immediately certifiable upon patching.) | **`proved_theorems` held at `19`** (recoverable to `20` on patched re-audit) |
| **`H091a`** (Reversibility, equivariance, conservation & echo) | **`OBSERVED`** (`6/6` subchecks PASS; disclose `s5` inactivity confound reversing under `R-PG` & $T$-symmetric disk entropy) | No stage change |
| **`H091b`** (Strict Lieb–Robinson cone & 2D locality vs flood) | **`OBSERVED`** (`5/5` subchecks PASS; fair `100%-active CF-Q2R` separation, `0` LC violations, `47/47` `E_3 = 1.0`) | No stage change |
| **`H091c`** (Solitons, breathers & 3-way holonomy trichotomy) | **`REFUTED`** (`4/5` subchecks PASS; strict fail on `s2` ctrl `active_frac = 0.3629 >= 0.35`; `s1, s3, s4, s5` & `47/47` soliton / `41/41` breather separations pass decisively) | No stage change |
| **Stage 7 `REALITY` & Total Evidence Ledger** | **`VETO` promotion — HOLD `REALITY = 0/4`** (3 separate rules, static frozen graphs, zero back-reaction, `H091c` fail, consistency with `EXP-047`/`A02`–`A05`) | **`REALITY = 0/4`**, **Total `14/28`** |
| **Operational Action Items** | Patch the 3 mathematical errors in the theorem manuscript; update `check_058.py` docstring or add the omitted soliton/breather/foliation/gate checks in future verifiers; fix Panel C title (`47/47` vs `41/41` breathers) & legend if regenerated. | Non-retroactive (do not edit frozen `EXP-058` data/runner) |


---

## Post-Patch Re-Audit Sign-Off

**Date**: 2026-12-28  
**Re-Audited File**: `mathematics/proofs/coordinate_free_emergent_surface_reversibility_theorem.md` (Theorem 21, patched on integration branch `exp058-certify`)

All three blocking textual defects identified in Sections 1 and 2 have been cleanly repaired and independently re-verified line-by-line:
1. **Part 4 hypothesis (line 78)**: Repaired to off-diagonal $(A^2)_{uw} \le 2$ for all $u \neq w$ (explicitly noting $(A^2)_{uw} = 2$ on diagonal corners and $(A^2)_{uw} = 1$ on axial distance-2 pairs) and bipartite admissible systole $\mathrm{sys}(G) \ge 6$. **VERIFIED.**
2. **Part 4(3) formal theorem statement (lines 84–86)**: Repaired to the exact **period-6 half-step / period-3 full-tick ($U^3(\mathbf{1}_Q) = \mathbf{1}_Q$)** localized breather cycle $\mathbf{1}_Q \to \mathbf{1}_{\{v_1,v_3\}} \to \mathbf{1}_{\{v_1,v_3\}} \to \mathbf{1}_Q \to \mathbf{1}_{\{v_0,v_2\}} \to \mathbf{1}_{\{v_0,v_2\}} \to \mathbf{1}_Q$ with zero leakage outside $Q$, eliminating the Section 2 vs Section 3 contradiction. **VERIFIED.**
3. **Section 4 Remark 2 (line 212)**: Repaired to the exact universal odd-$q$ axial Klein formula $\mu_{\mathrm{Mob}} = (4p + 4p)/(8pq) = 1/q$ combining the $4p$ period-doubled pairs at $y = 0$ and the $4p$ swapped pairs across $y = (q-1)/2 \leftrightarrow (q+1)/2$, consistent with all `1,048/1,048` flat surfaces in `A01` (`0` exceptions; holds already for $q \ge 3$ odd, including `axial-12-3-0`). **VERIFIED.**
4. **Header & scope alignment**: Updated to `Theorem 21` and `Stage 7 REALITY` with explicit static-substrate, zero-back-reaction scoping. Three minor non-blocking expositional nits remain in narrative prose (Section 3's legacy subheading before its inline correction, weaker-but-true $\ge 4$ inequalities inside Proofs 4–5, and Section 4(5)'s `2/4..4/4` wording where `1/4..4/4` applies under the accepted `REALITY: 0/4` ruling); none affects mathematical validity.

**Final Binding Sign-Off**:
- **Theorem 21 (`coordinate_free_emergent_surface_reversibility_theorem.md`)**: **`CERTIFIED [DERIVED]`** — advances **`proved_theorems: 20 -> 21`** (scoped honestly to static-substrate reversible dynamics on flat 2D surfaces, crediting `research/astra/A02/REPORT.md` and `research/astra/A04/CURRENTS.md` for prior `ISPG` / signed-current foundations).
- **Stage 7 `REALITY` & Total Evidence Ledger**: Accepted unchanged at **`REALITY = 0/4`**, **Total `14/28`**.
