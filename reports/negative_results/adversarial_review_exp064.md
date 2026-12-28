# Adversarial Audit (Role 6) — Proof Referee Report on Proposed Theorem #22 (Lean 4 Formalization) & Independent Skeptical Verification of EXP-064 (`H094a`, `H094b`, `H094c`)

**Reviewer**: Role 6 (Hostile Independent Skeptical Referee & Proof Auditor)  
**Date**: 2026-12-28  
**Audited Commits & Immutable Artifacts**:
- **Pre-Registration, Proposed Proof & Lean 4 Core**: `experiments/EXP-064/SPECIFICATION.md`, `mathematics/proofs/barrier_free_wedge_local_dynamics_theorem.md`, `mathematics/lean/EmergenceProofs/BipartiteMagnetizationBound.lean`, `mathematics/lean/EmergenceProofs/WedgeRicciQuantization.lean`, `mathematics/lean/CheckAxioms.lean` (commit `df066af`, `2026-12-28 23:06:51 UTC`)
- **Runner, Pre-Data Unit Tests, Standalone Verifier & Visualizers**: `experiments/EXP-064/run_exp064.py`, `tests/test_exp064.py`, `reports/verification/check_064.py`, `src/emergence/visualize_exp064.py`, `assets/render_exp064_movie.py` (commit `3773088`, `2026-12-28 23:09:18 UTC`)
- **Primary Data & Visuals**: `results/EXP-064/runs.csv`, `results/EXP-064/summary.json`, `results/EXP-064/final_graphs.npz`, `results/EXP-064/movie_trajectories.json`, `assets/exp064-unified-wedge-local.png`, `assets/exp064-wedge-local-crystallization.gif` (commit `7c2653c`, `2026-12-28 23:32:40 UTC`)

---

## 1. Executive Summary & Binding Verdicts

1. **Proposed Theorem #22 Certification Verdict — `ACCEPT WITH MINOR EXPOSITIONAL PATCHES` (`[FORMALLY VERIFIED]` Lean 4 Core for Parts 1–2; `[DERIVED]` pending mandatory `N >= 4 -> N >= 6` boundary patch in Part 3 and Part 1 curvature-channel scope qualifier at merge time, advancing `proved_theorems: 21 -> 22`)**:
   - **Independent Lean 4.37.1 Verification**: `pytest -v tests/test_lean_proofs.py` passed `2/2`, `lake build` compiled cleanly, and `lake env lean CheckAxioms.lean` audited all `20` theorems across `EmergenceProofs` (including `wedge_frustrated_edge_deletion_barrier_free`, `bipartite_magnetization_defect_lower_bound`, and `bipartite_non_deg4_vertex_count_bound`) with **zero `sorry`**, **zero `admit`**, and **zero custom axioms** (relying exclusively on standard Lean 4 kernel axioms `propext`, `Classical.choice`, `Quot.sound`).
   - **Genuine Boundary Bug Caught in Part 3 (Mandatory Fix Before Certification)**: Part 3 claims that for $r = |J|/\alpha \in (2, 4)$ on "even $N \ge 4$", the unique connected ground state of $H_{\mathrm{uni}}$ on $\mathcal{C}_N$ is $C_N$. **This is false at $N = 4$**: $C_4$ is **not** Ricci-flat ($M(e) = 1 \implies \kappa_{\mathrm{OR}}^{(1/2)}(e) = +\frac{1}{2}$, $\sum \kappa^2(C_4) = 1$), whereas $P_4$ has $\sum \kappa^2(P_4) = \frac{1}{2}$ (strictly beating $C_4$ whenever $\gamma > 2(r - 2)\alpha$) and $K_{1,3}$ has $\sum \kappa^2(K_{1,3}) = \frac{1}{3}$ (strictly beating $C_4$ whenever $\gamma > \frac{3}{2}(r - 1)\alpha$). For example, at $\alpha = 1, r = 3, \gamma = 10, \eta = 2$, $H_{\mathrm{uni}}(K_{1,3}) = -2.6667 < H_{\mathrm{uni}}(P_4) = -2.0000 < H_{\mathrm{uni}}(C_4) = +2.0000$. Theorem 19 Part 2(a) already required $2m \ge 6$; patching `even N >= 4` to **`even N >= 6`** makes Part 3 100% exact.
   - **Part 1 Curvature-Channel Scope Catch (Mandatory Expositional Qualifier)**: While the displayed formula in Part 1 properly restricts itself to $\Delta(H_{\mathrm{spin}} + H_{\mathrm{wedge}}) = -|J| - \alpha(d_u + d_v - 2) < 0$ (and edge deletion unconditionally satisfies $\Delta \mathrm{sc} \le 0$), the prose claim that frustrated-edge deletion is "strictly downhill across all degrees $d_u, d_v \ge 2$" omits the curvature term $\gamma \Delta(\sum \kappa^2)$ in full $H_{\mathrm{uni}}$. We construct explicit `L2`- and `L3`-valid counterexamples (e.g., the 6-vertex net graph $K_3$ with one pendant leaf per vertex: deleting its unique frustrated triangle edge at $d_u = d_v = 3$ has $\Delta \mathrm{sc} = 0$ and $\Delta(\sum \kappa^2) = +\frac{1}{4}$, making full $\Delta H_{\mathrm{uni}} > 0$ whenever $\gamma > 4(|J| + 4\alpha)$).
   - **Part 2 & Part 3 ($r \in (6, 8)$) Verified Airtight**: Part 2 ($\sum_v |d_v - k| \ge k|M|$ and $\mathrm{frac}_{d=4} \le 1 - 4|M|/N$ on $\{3, 4, 5\}$) holds unconditionally for **all** finite bipartite graphs (including disconnected graphs, isolated vertices $d_v = 0$, empty edge sets, and odd $N$). Part 3's 2D claim ($r \in (6, 8)$, even $N \ge 36$) is verified airtight: Theorem 19's flat $\{2, 4\}$-mixed diagonal-boundary strips strictly lose because $f(2) - f(4) = \alpha(r - 5) > \alpha > 0$, and connected bipartite flat 2D tori exist for **every** even $N \ge 18$ (proved constructively via $\mathrm{Cay}(\mathbb{Z}_N, \{\pm 1, \pm 5\})$ for all even $N \ge 22$ plus skewed tori at $N = 18, 20$).

2. **EXP-064 Pre-Registered Gate Verdicts — `H094a [REFUTED]`, `H094b [REFUTED]`, `H094c [OBSERVED]` (`1/3 PASS`)**:
   - **`H094a` (`REFUTED`, `2/3` sub-gates pass)**: `H094a.1` passes (`40/40` single-component connectivity with zero Tarjan/BFS, zero global moves, zero Wolff, zero target-4 on wedge arms) and `H094a.3` passes all six $N = 48$ metrics (`6/6` bipartite `frust == 0`, mean `frac_d4 = 0.8542 >= 0.85`, mean `rms_kappa = 0.0937 <= 0.12`, mean `d_s_loc_15 = 1.7265 >= 1.65`, mean `reeb_1width = 6.00 >= 5.00`, `6/6` exact MILP optima `12–15 >= 10`). However, **`H094a.2` fails** on $N = 36$ non-thin flat 2D crystallization (`3/10` vs `>= 5/10`), directly caused by `4/10` runs freezing with `|M| = 2` under zero-Wolff dynamics at large $|J| = 28.0$, where Part 2 mathematically forbids 4-regularity.
   - **`H094b` (`REFUTED`, `1/2` sub-gates pass)**: `unified_wedge_local_ctrl` produces `0/16` crystals and `0/16` bipartite graphs (`PASS`), and pooled paired bipartition passes decisively (`16` vs `0`, `p = 1.526e-5 < 0.001`), but paired $N = 36$ crystallization (`3` vs `0`) yields exact one-sided sign-test `p = 0.125 >= 0.05` (`FAIL`).
   - **`H094c` (`OBSERVED`, all sub-gates pass with confounding caveat)**: On the `8` paired $N = 36$ seeds (`s=0..7`), `unified_wedge_local_2d` beats `target4_barrier_local_ref` `8/8` vs `1/8` on exact bipartition (`7` wins, `0` losses, `1` tie on `s6`; exact one-sided sign test `p = 0.0078125 < 0.01`) with mean frustrated edges `0.00` vs `1.75 >= 1.50`. **Critical methodological disclosure**: `unified_wedge_local_2d` ($J = -28.0, \alpha = 4.0$, Phase 0 $T \in [16.0, 0.70]$) and `target4_barrier_local_ref` ($J = -3.0, \lambda = 7.5$, Phase 0 $T \in [3.6, 0.65]$) differ simultaneously in $|J|$ scale (`9.33x`) and degree-penalty functional form, whereas `EXP-056` (`H090c.1`) already demonstrated `10/10` vs `0/10` bipartition (`p = 0.000977`) by raising $|J|$ (`-6.5` vs `-3.0`) under fixed target-4 ($\lambda = 7.5$). Thus `H094c` confirms barrier-free annihilation at the unified wedge operating point, but does not isolate functional form from $|J|$ scale on its own.

3. **Independent Verification, Exact MILP, Lean-Bound Saturation & Disclosed Overrun**:
   - **Pre-data tests & standalone verifier**: `pytest -v tests/test_lean_proofs.py tests/test_exp064.py` passed `6/6` (`8.59s`), and `reports/verification/check_064.py` passed cleanly (`40/40` graphs + `2/2` bit-exact replays, `0` errors, `max_raw_diff = 4.441e-16`, `141.3s`).
   - **Exact full-optimality HiGHS MILP (`mip_rel_gap = 0.0`)**: All `6/6` $N = 48$ `unified_wedge_local_2d` graphs solved to certified global optimality (`status = 0`, `primal == dual`): **`12, 15, 12, 13, 14, 14`** (all `>= 12 > 10`).
   - **Exact `8/8` Lean 4 bound saturation**: Every single imbalanced run (`4/10` at $N = 36$ with `|M| = 2`; `4/6` at $N = 48$ with `|M| = 2, 4, 2, 2`) saturated $\sum_v |d_v - 4| = 4|M|$ with **exact equality** and obeyed the exact signed saturation structure ($d_v \in \{3, 4\}$ on the majority sublattice, $d_w \in \{4, 5\}$ on the minority sublattice).
   - **Wall-clock runtime overrun (`5.10x`) disclosed**: Primary wall time was `1223.23s` vs the pre-registered `<= 240s` target, driven by `|M| > 0` runs retaining degree-5 vertices that trigger the general MCF curvature fallback (mean `282.2s` on `|M| > 0` vs `108.5s` on `|M| = 0` wedge runs, plus `215.6s` mean on spinless controls and concurrent CPU load).
   - **Evidence Ledger Ruling**: Ledger **HELD at `14/28`** (`SPACE = 3/4`, `LOCALITY = 2/4`, zero pillar upgrades). Certified theorems advance **`proved_theorems: 21 -> 22`** once the two mandatory prose patches are applied at merge time.

---

## 2. Check 1 — Git Provenance, Kernel Locality Lock, Archive & Pre-Data Tests

### 2.1 Strict Pre-Registration Chronology & Post-Code Immutability

Linear git ancestry verified directly via `git merge-base --is-ancestor`:
- `df066af < 3773088`: exit code `0` (`PASS`)
- `3773088 < 7c2653c`: exit code `0` (`PASS`)

| Stage | Commit | Exact UTC Timestamp | Scope | Audit Verdict |
|---|---|---|---|---|
| 1. Pre-Registration & Lean-4-Verified Proof | `df066af` | `2026-12-28 23:06:51 UTC` | `SPECIFICATION.md` (`69` lines), `barrier_free_wedge_local_dynamics_theorem.md` (`56`), `BipartiteMagnetizationBound.lean` (`123`), `EmergenceProofs.lean`, `CheckAxioms.lean` | Frozen strictly before code & data |
| 2. Runner, Pre-Data Tests, Verifier & Visualizers | `3773088` | `2026-12-28 23:09:18 UTC` | `run_exp064.py` (`791` lines), `test_exp064.py` (`132`), `check_064.py` (`207`), `visualize_exp064.py` (`151`), `render_exp064_movie.py` (`99`) | Strictly after spec (`+2m 27s`) & before data |
| 3. Primary Data & Warm-Paper Visuals | `7c2653c` | `2026-12-28 23:32:40 UTC` | `results/EXP-064/*` (`89.01 KB <= 15 MB`), `assets/exp064-unified-wedge-local.png` (`281.0 KB`), `assets/exp064-wedge-local-crystallization.gif` (`1014.3 KB`) | Strictly after code (`+23m 22s`); zero code/spec edits |

- **Post-code immutability**: `git diff --stat 3773088..7c2653c` on `SPECIFICATION.md`, `run_exp064.py`, `test_exp064.py`, `test_lean_proofs.py`, `barrier_free_wedge_local_dynamics_theorem.md`, `mathematics/lean/`, and `check_064.py` returned empty output (`0` lines modified).
- **Shared-library immutability**: `git diff --stat df066af..7c2653c` on `src/emergence/compute.py`, `src/emergence/layout3d.py`, and `experiments/EXP-050/run_exp050.py` returned empty output (`0` files modified).
- **Disjoint RNG seed stream**: Repository-wide scan of `experiments/EXP-*/run_exp*.py` confirms `SeedSequence([64064, 137])` is strictly disjoint from all prior streams (including `EXP-050 [50050, 107]`, `EXP-052 [52052, 109]`, `EXP-054 [54054, 113]`, `EXP-056 [56056, 117]`, and `EXP-058 [58058, 121]`).
- **Archive size**: `results/EXP-064/` totals exactly `91,148` bytes (`89.01 KB <= 15 MB`): `final_graphs.npz` (`27,848 B`), `movie_trajectories.json` (`52,330 B`, `7` frames each on all `3` $N = 36, s = 0$ panels), `runs.csv` (`9,801 B`), `summary.json` (`1,169 B`).

### 2.2 Direct Kernel Locality Audit & Independent Test Execution

Line-by-line inspection of `_run_stage_unified_local_numba` (`experiments/EXP-064/run_exp064.py`, lines 101–421) confirms:
- **Zero non-local graph/spin operations inside MCMC**: zero Tarjan/BFS connectivity checks, zero global pair sampling, zero global 2-switches, zero global $|E|$ Hastings ratios, zero Wolff cluster calls anywhere in the file, and exact `lam4 == 0.0, alpha_w == 4.0` across all `32` unified wedge runs.
- **Residual global scaffolding (transparently disclosed)**: as in `EXP-056`, the protocol retains uniform vertex selection $z \sim \mathrm{Unif}(V)$, a global deterministic annealing schedule $T(t)$ and move-weight schedule $(p_2(t), p_3(t))$, and a single pre-MCMC connectivity filter on $G_0$ (`make_paired_connected_er`, line 456).
- **Independent test execution**:
  - `pytest -v tests/test_lean_proofs.py tests/test_exp064.py`: **`6 passed in 8.59s`** (exact 728-connected-graph $N = 5$ Boltzmann verification for both AF and spinless wedge-local dynamics, frustrated-edge barrier sign test, random bipartite magnetization-defect bound test, source-code locality lock, zero-`sorry` scan, and Lean 4.37.1 build + axiom audit).
  - `reports/verification/check_064.py`: **`CHECK_064 PASSED: 40/40 graphs + 2/2 bit-exact replays verified | max_raw_diff=4.441e-16 | 141.3s`** (confirming the brittle `dual_lb != arch_lb` verifier bug caught in `EXP-056` was properly fixed here).

---

## 3. Check 2 — Hostile Line-by-Line Audit of Proposed Theorem #22 & Lean 4 Formalization

### 3.1 Lean 4.37.1 Formal Verification & Definition-Fidelity Audit

Executing `lake env lean CheckAxioms.lean` under `leanprover/lean4:v4.37.1` verified all `20` registered theorems with zero `sorry` and zero custom axioms. Focusing on the three new theorems backing Proposed Theorem #22:

| Lean 4 Theorem | File | Kernel Axioms | Definition Fidelity vs Prose Theorem |
|---|---|---|---|
| `wedge_frustrated_edge_deletion_barrier_free` | `WedgeRicciQuantization.lean` (L173–178) | `propext`, `Classical.choice`, `Quot.sound` | **Algebraic post-substitution check over `Int`**: proves `0 < alpha -> 0 < J_abs -> 2 <= du -> 2 <= dv -> -J_abs - alpha * (du + dv - 2) < 0`. Does not formally derive $\Delta(H_{\mathrm{spin}} + H_{\mathrm{wedge}})$ from a graph adjacency matrix or real couplings $\alpha, |J| \in \mathbb{R}_{>0}$ (both are elementary 1-line steps proved in Section 3 prose and checked numerically in `test_exp064.py`). |
| `bipartite_magnetization_defect_lower_bound` | `BipartiteMagnetizationBound.lean` (L66–81) | `propext`, `Classical.choice`, `Quot.sound` | **High-fidelity list-level proof**: for ANY `k : Nat` and ANY two degree lists `dPlus, dMinus : List Nat` satisfying `sumDeg dPlus = sumDeg dMinus`, proves both $\pm k(|V_+| - |V_-|) \le \sum |d_v - k|$. Bridges cleanly to all finite bipartite graphs via the 1-line bipartite handshaking identity $\sum_{V_+} d_v = |E| = \sum_{V_-} d_w$. |
| `bipartite_non_deg4_vertex_count_bound` | `BipartiteMagnetizationBound.lean` (L110–121) | `propext`, `Classical.choice`, `Quot.sound` | **Exact fidelity**: assumes `absDiff d 4 <= 1` on both sides (`d_v in {3, 4, 5}`) and proves $\pm 4(|V_+| - |V_-|) \le \text{countNeq } 4\ d_+ + \text{countNeq } 4\ d_-$, matching the prose hypothesis and $\mathrm{frac}_{d=4} \le 1 - 4|M|/N$ verbatim. |

### 3.2 Part 1 Stress Test — Curvature Counterexample & Scope Audit

1. **Exactness of the spin-plus-wedge channel**: Deleting a frustrated edge ($S_u S_v = +1$) removes $+|J|$ from $H_{\mathrm{spin}}$ (contributing $-|J|$ — notably correcting a factor-of-2 prose typo `2\lambda - 2|J|` that appeared in `EXP-056/SPECIFICATION.md` to the exact `2\lambda - |J|`) and reduces $\binom{d_u}{2} + \binom{d_v}{2}$ by $(d_u - 1) + (d_v - 1)$, giving exact $\Delta(H_{\mathrm{spin}} + H_{\mathrm{wedge}}) = -|J| - \alpha(d_u + d_v - 2) \le -|J| - 2\alpha < 0$ for all $d_u, d_v \ge 2$.
2. **Congestion channel never opposes deletion**: Removing edge $\{u, v\}$ satisfies $A' \le A$ entrywise, hence $(A')^2 \le A^2$ entrywise, so $\Delta \mathrm{sc} = \sum_{x < y}[\max(0, (A'^2)_{xy} - 2)^2 - \max(0, (A^2)_{xy} - 2)^2] \le 0$ unconditionally.
3. **Hostile Counterexample on Full $H_{\mathrm{uni}}$ (Curvature $\gamma \Delta(\sum \kappa^2)$ CAN Oppose Deletion!)**:
   - Consider the 6-vertex **net graph** $G_{\mathrm{net}}$ with triangle $(0, 1, 2)$ and pendant leaves $(0, 4), (1, 5), (2, 3)$ ($N = 6, |E| = 6$, degrees $d_0 = d_1 = d_2 = 3$, $d_3 = d_4 = d_5 = 1$), spins $S = (+1, +1, -1, +1, -1, -1)$ so $(0, 1)$ is the **unique frustrated edge**, deletable via a strictly local **`L2` move** centered at $z = 2$.
   - Exact SciPy/rational Ollivier–Ricci curvatures before deletion: $\kappa(0, 1) = \kappa(0, 2) = \kappa(1, 2) = +\frac{1}{6}$, $\kappa(0, 4) = \kappa(1, 5) = \kappa(2, 3) = +\frac{1}{3}$, yielding $\sum \kappa^2(G_{\mathrm{net}}) = \frac{5}{12}$ and $\mathrm{sc} = 0$.
   - After deleting $(0, 1)$: $\kappa(0, 2) = \kappa(1, 2) = -\frac{1}{6}$, $\kappa(0, 4) = \kappa(1, 5) = +\frac{1}{2}$, $\kappa(2, 3) = +\frac{1}{3}$, yielding $\sum \kappa^2(G_{\mathrm{net}} \setminus \{(0, 1)\}) = \frac{2}{3}$ and $\mathrm{sc} = 0$.
   - Thus $\Delta(\sum \kappa^2) = \frac{2}{3} - \frac{5}{12} = +\frac{1}{4} > 0$, and the **full** Hamiltonian change is
     $$\Delta H_{\mathrm{uni}} = -|J| - 4\alpha + \frac{1}{4}\gamma > 0 \quad \text{for every } \gamma > 4(|J| + 4\alpha).$$
   - An analogous 5-vertex, 6-edge `L3`-deletable counterexample gives $\Delta(\sum \kappa^2) = +\frac{31}{144}$ with $\Delta \mathrm{sc} = 0$.
   - **Verdict on Part 1**: The displayed equation is 100% exact as written (scoped to $\Delta(H_{\mathrm{spin}} + H_{\mathrm{wedge}})$), and at the `EXP-064` operating point ($|J| = 28, \alpha = 4, \gamma = 10$, where $-|J| - \alpha(d_u + d_v - 2) \le -36$), curvature increments are easily overwhelmed; however, the concluding prose sentence must explicitly qualify that strict negativity holds for $\Delta(H_{\mathrm{spin}} + H_{\mathrm{wedge}} + H_{\mathrm{cong}})$ rather than unconditionally for full $\Delta H_{\mathrm{uni}}$ at arbitrary $\gamma \gg |J| + \alpha$.

### 3.3 Part 2 Stress Test — Edge Cases & Exact Saturation Characterization

- **Edge cases verified**: Tested empty graphs, disconnected graphs, isolated vertices ($d_v = 0$), and odd-$N$ bipartite graphs across $k \in \{0, 1, 2, 3, 4, 5\}$: $\sum_v |d_v - k| \ge k|M|$ holds unconditionally because $\sum_{V_+} d_v = |E| = \sum_{V_-} d_w$ requires only bipartiteness. Bipartiteness is strictly necessary (e.g., $K_5$ partitioned $(4, 1)$ has $|M| = 3$ and $\sum |d_v - 4| = 0 < 12$).
- **Exact equality characterization**: Writing $M = |V_+| - |V_-| \ge 0$ without loss of generality, equality in the triangle inequality $\left|\sum_{V_-}(d_w - k) - \sum_{V_+}(d_v - k)\right| \le \sum_{V_-}|d_w - k| + \sum_{V_+}|d_v - k|$ holds **if and only if** every majority vertex $v \in V_+$ satisfies $d_v \le k$ and every minority vertex $w \in V_-$ satisfies $d_w \ge k$. In particular, for $k = 4$ inside $\{3, 4, 5\}$, the ceiling $\mathrm{frac}_{d=4}(G) = 1 - 4|M|/N$ is saturated **if and only if** every majority vertex has $d_v \in \{3, 4\}$, every minority vertex has $d_w \in \{4, 5\}$, and $n_3^+ + n_5^- = 4|M|$ (with $n_5^+ = n_3^- = 0$). Notice also that if vertices outside $\{3, 4, 5\}$ are allowed (e.g., $d = 2$ or $d = 6$), fewer than $4|M|$ non-degree-4 vertices can absorb $4|M|$ units of defect, so the unit-defect-band hypothesis in both prose and Lean (`hunitP, hunitM`) is strictly necessary.

### 3.4 Part 3 Stress Test — Mandatory `N >= 4 -> N >= 6` Catch & 2D Existence Proof

1. **Counterexample refuting `even N >= 4` for $r \in (2, 4)$**:
   Evaluating exact $H_{\mathrm{uni}}$ across all `6` non-isomorphic connected graphs on $N = 4$ at $\alpha = 1.0, |J| = 3.0$ ($r = 3.0 \in (2, 4)$), $\eta = 2.0$:

   | Connected $N = 4$ Graph | Degree Seq. | Bipartite | Exact $\sum \kappa^2$ | $\mathrm{sc}$ | $E_{\mathrm{spin+wedge}}$ | $H_{\mathrm{uni}}(\gamma = 1)$ | $H_{\mathrm{uni}}(\gamma = 10)$ |
   |---|---|---|---:|---:|---:|---:|---:|
   | $C_4$ | `(2, 2, 2, 2)` | Yes | `1.0000` (`1`) | `0` | `-8.00` | `-7.0000` | **`+2.0000`** |
   | $P_4$ | `(1, 2, 2, 1)` | Yes | `0.5000` (`1/2`) | `0` | `-7.00` | `-6.5000` | **`-2.0000`** |
   | $K_{1,3}$ | `(1, 1, 1, 3)` | Yes | `0.3333` (`1/3`) | `0` | `-6.00` | `-5.6667` | **`-2.6667`** |
   | Paw ($K_3$ + leaf) | `(1, 2, 2, 3)` | No | `1.0208` | `0` | `-1.00` | `+0.0208` | `+9.2083` |
   | Diamond ($K_4 - e$) | `(2, 2, 3, 3)` | No | `1.4444` | `0` | `-1.00` | `+0.4444` | `+13.4444` |
   | $K_4$ | `(3, 3, 3, 3)` | No | `2.6667` | `0` | `+6.00` | `+8.6667` | `+32.6667` |

   Because every edge of $C_4$ lies in $M(e) = 1$ four-cycle, $\kappa_{\mathrm{OR}}^{(1/2)}(e) = \frac{1}{2} + \frac{2}{2} - 1 = +\frac{1}{2} \neq 0$, so $P_4$ strictly beats $C_4$ for all $\gamma > 2(r - 2)\alpha$ and $K_{1,3}$ strictly beats $C_4$ for all $\gamma > \frac{3}{2}(r - 1)\alpha$. For **every even $N \ge 6$**, $C_N$ has $M(e) = 0 \implies \kappa \equiv 0$ and $\mathrm{sc} = 0$, attaining the exact global minimum $N f(2)$ uniquely on $\mathcal{C}_N$ for all $\gamma, \eta > 0$. **Mandatory Patch**: replace `even N >= 4` with **`even N >= 6`**.

2. **Verification of $r \in (6, 8)$ on even $N \ge 36$**:
   - **Exclusion of Theorem 19's flat $\{2, 4\}$-mixed diagonal-boundary strips**: On $r \in (6, 8)$, $f(2) - f(4) = \alpha(r - 5) > \alpha > 0$ (and Lean 4's `dimensional_staircase_unique_minimizer` at $D = 2$ proves $f(4) < f(d)$ for every $d \neq 4$). Thus every $\{2, 4\}$-mixed flat strip incurs strictly positive excess energy $n_2 \alpha(r - 5) > 0$ above any 4-regular flat 2D surface.
   - **Constructive non-emptiness for all even $N \ge 18$ (hence all even $N \ge 36$)**: For every even $N \ge 22$, the 4-regular circulant torus $\mathrm{Cay}(\mathbb{Z}_N, \{\pm 1, \pm 5\})$ is connected ($\gcd(1, N) = 1$), bipartite (all generators odd), satisfies $(A^2)_{uv} \le 2$ (its non-zero 2-step multisums $\{\pm 2, \pm 4, \pm 6, \pm 10\}$ are pairwise distinct mod $N$ for all even $N \ge 22$), and has $M(e) = 2$ on every edge ($\kappa \equiv 0$), explicitly verified across all even $N \in [22, 100]$. Combined with skewed tori at $N = 18$ (`(a,b,c) = (6,3,3)`) and $N = 20$ (`(10,4,2)`), exact connected flat 2D ground states exist for **every** even $N \ge 18$ (and fail to exist for even $N \le 16$).

### 3.5 Summary of Required & Expositional Patches for Proposed Theorem #22

1. **Mandatory Patch 1 (Part 3 boundary)**: Change `even N >= 4` to **`even N >= 6`** for the $r \in (2, 4)$ Hamiltonian cycle $C_N$ ground-state claim (excluding non-flat $C_4$, matching Theorem 19 Part 2(a)).
2. **Mandatory Patch 2 (Part 1 curvature-channel scope)**: Qualify the prose claim following $\Delta(H_{\mathrm{spin}} + H_{\mathrm{wedge}}) < 0$ to state explicitly that local frustrated-edge deletion is unconditionally downhill in $H_{\mathrm{spin}} + H_{\mathrm{wedge}} + H_{\mathrm{cong}}$ (since $\Delta \mathrm{sc} \le 0$), whereas full $\Delta H_{\mathrm{uni}}$ also contains $\gamma \Delta(\sum \kappa^2)$ which can be positive at large $\gamma$ relative to $|J| + \alpha(d_u + d_v - 2)$.
3. **Minor Expositional Patch 3 (Part 3 & Lean fidelity notes)**: Note explicitly that (i) $\{2, 4\}$-mixed flat strips strictly lose at $r \in (6, 8)$ since $f(2) - f(4) = \alpha(r - 5) > 0$, (ii) connected flat 2D square-tiled surfaces exist for all even $N \ge 18$ (hence all even $N \ge 36$), and (iii) `wedge_frustrated_edge_deletion_barrier_free` formally certifies the post-substitution integer sign inequality over `Int`.

---

## 4. Check 3 — Independent Exact MILP, Lean-Bound Saturation & Forensic Gate Audit of EXP-064

### 4.1 Independent Exact Full-Optimality HiGHS MILP (`N = 48 unified_wedge_local_2d`)

Solving the exact min-bisection MILP to **certified global optimality (`mip_rel_gap = 0.0`, no early-stop threshold)** on all `6/6` $N = 48$ `unified_wedge_local_2d` graphs confirms every graph strictly exceeds the `>= 10` threshold:

| Seed | Degree Distribution | `\|M\|` | $\sum \|d_v - 4\|$ | `rms_kappa` | Archived `(ub, lb)` | Independent Exact MILP Optimum (`primal == dual`) | Solve Time | Meets `>= 10` |
|---:|---|---:|---:|---:|---:|---:|---:|:---:|
| `s0` | `{4: 48}` | `0` | `0` | `0.0884` | `(12, 10)` | **`12`** (`status = 0`) | `9.56 s` | PASS |
| `s1` | `{3: 5, 4: 40, 5: 3}` | `2` | `8` | `0.0847` | `(16, 10)` | **`15`** (`status = 0`) | `17.34 s` | PASS |
| `s2` | `{3: 8, 4: 32, 5: 8}` | `4` | `16` | `0.1163` | `(12, 12)` | **`12`** (`status = 0`) | `3.92 s` | PASS |
| `s3` | `{3: 2, 4: 46}` | `0` | `2` | `0.0755` | `(15, 10)` | **`13`** (`status = 0`) | `15.71 s` | PASS |
| `s4` | `{3: 4, 4: 40, 5: 4}` | `2` | `8` | `0.1022` | `(14, 10)` | **`14`** (`status = 0`) | `9.64 s` | PASS |
| `s5` | `{3: 4, 4: 40, 5: 4}` | `2` | `8` | `0.0949` | `(15, 10)` | **`14`** (`status = 0`) | `12.66 s` | PASS |

### 4.2 Exact `8/8` Saturation of the Lean 4 Magnetization-Defect Bound & Signed Sublattice Audit

Across all `16/16` `unified_wedge_local_2d` runs (`10` at $N = 36$, `6` at $N = 48$), **`16/16` reached exact bipartition with `frust = 0`**, and every single run obeyed $\sum_v |d_v - 4| \ge 4|M|$. Strikingly, **all `8/8` (`100%`) imbalanced runs (`|M| > 0`) saturated the Lean 4 bound with exact equality** and exact signed sublattice segregation:

| Run | $N$ | `\|M\|` | $\sum \|d_v - 4\|$ vs $4\|M\|$ | `frac_d4` vs $1 - 4\|M\|/N$ | Majority Sublattice Degrees | Minority Sublattice Degrees | Exact Saturation |
|---|---:|---:|---:|---:|---|---|---|
| `N36_s4` | `36` | `2` | `8 == 8` | `0.7778 == 0.7778` | `{3: 5, 4: 14}` | `{4: 14, 5: 3}` | **EXACT** |
| `N36_s6` | `36` | `2` | `8 == 8` | `0.7778 == 0.7778` | `{3: 4, 4: 15}` | `{4: 13, 5: 4}` | **EXACT** |
| `N36_s7` | `36` | `2` | `8 == 8` | `0.7778 == 0.7778` | `{3: 4, 4: 15}` | `{4: 13, 5: 4}` | **EXACT** |
| `N36_s8` | `36` | `2` | `8 == 8` | `0.7778 == 0.7778` | `{3: 5, 4: 14}` | `{4: 14, 5: 3}` | **EXACT** |
| `N48_s1` | `48` | `2` | `8 == 8` | `0.8333 == 0.8333` | `{3: 5, 4: 20}` | `{4: 20, 5: 3}` | **EXACT** |
| `N48_s2` | `48` | `4` | `16 == 16` | `0.6667 == 0.6667` | `{3: 8, 4: 18}` | `{4: 14, 5: 8}` | **EXACT** |
| `N48_s4` | `48` | `2` | `8 == 8` | `0.8333 == 0.8333` | `{3: 4, 4: 21}` | `{4: 19, 5: 4}` | **EXACT** |
| `N48_s5` | `48` | `2` | `8 == 8` | `0.8333 == 0.8333` | `{3: 4, 4: 21}` | `{4: 19, 5: 4}` | **EXACT** |

- **Physical root cause of the `|M| > 0` freeze-out**: Compared to `EXP-056` (`|J| = 6.5`, where only `0/10` $N = 36$ and `1/6` $N = 48$ runs froze with `|M| > 0`), `EXP-064` runs at `|J| = 28.0` (`4.31x` larger). Under zero-Wolff single-spin heat-bath updates, flipping a single aligned degree-4 spin incurs an energy barrier of $8|J| = 224.0$ (vs $52.0$ in `EXP-056`), freezing the sublattice imbalance $|M| \in \{2, 4\}$ early in Phase 0 before magnetization can diffuse to $0$. Once frozen at $|M| > 0$, Part 2 mathematically precludes crystallization on those `4/10` $N = 36$ and `4/6` $N = 48$ runs; among the `6/10` balanced (`|M| = 0`) $N = 36$ runs, `3/6` (`50%`) crystallized to exact compact flat 2D tori (`s1: torus-36-5-1`, `s2: torus-18-4-2`, `s3: diagonal-6-6-0`, all $L_{\mathrm{sys}} = 6$).
- **Permutation equivariance verified (`5/5` on all `4` crystals)**: All `3` $N = 36$ `unified_wedge_local_2d` crystals (`s1, s2, s3`) and the `1` `target4_barrier_local_ref` crystal (`s6: diagonal-6-6-0`) passed `5/5` random vertex-permutation invariance checks on strict flat-surface classification, `A01` surface key, systole, `d_s_loc_15` (`< 1e-11`), and `reeb_1width`.

### 4.3 Strict Pre-Registered Gate Audit (`1/3 PASS` — Zero Goalpost Moving)

| Gate | Verdict | Sub-Gate Status | Exact Numbers, Margins & Confounding Audit |
|---|---|---|---|
| **`H094a`** | **`REFUTED`** | `H094a.1` PASS; `H094a.2` **FAIL**; `H094a.3` PASS | `40/40` connected (`0` Tarjan/BFS, `0` Wolff, `0` target-4 on wedge arms). $N = 36$: `10/10` bip (`frust = 0`), `3/3` crystals have `\|M\| = 0`, `16/16` obey Lean 4 bound, **but only `3/10` crystals vs `>= 5/10` required (`FAIL`)**. $N = 48$: `6/6` bip (`frust = 0`), `frac_d4 = 0.8542 >= 0.85`, `rms_kappa = 0.0937 <= 0.12`, `d_s_loc_15 = 1.7265 >= 1.65`, `reeb_1width = 6.00 >= 5.00`, `6/6` exact MILP `12–15 >= 10` (`PASS`). |
| **`H094b`** | **`REFUTED`** | `H094b.1` PASS; `H094b.2` **FAIL** | Spinless control gave `0/16` crystals and `0/16` bipartite (`PASS`); pooled bipartition `16` vs `0` gave `p = 1.526e-5 < 0.001` (`PASS`), **but $N = 36$ paired crystallization `3` vs `0` yielded one-sided `p = 0.125 >= 0.05` (`FAIL`)**. |
| **`H094c`** | **`OBSERVED`** | All sub-gates PASS (caveat noted) | On paired $N = 36$ `s=0..7`: `8/8` vs `1/8` exact bipartition (`7` wins, `0` losses, `1` tie on `s6`; exact one-sided sign test `p = 0.0078125 < 0.01`); mean `frust = 0.00` vs `1.75 >= 1.50` (`7/8` target-4 runs trapped at exact `{4: 36}`, `|M| = 0`, `frust = 2` with `10/14` frustrated edges in triangles, all `7/7` becoming bipartite upon deleting those 2 edges). **Caveat**: `J = -28.0` vs `J = -3.0` confounds `|J|` scale (`9.33x`) and Phase 0 temperature range with degree-penalty functional form (see `EXP-056` `H090c.1`, which already isolated `J = -6.5` vs `J = -3.0` under fixed $\lambda = 7.5$). |

### 4.4 Disclosed Wall-Clock Runtime Overrun (`5.10x`)

The primary run required **`1223.23 s`** (`n_workers = 6`) vs the pre-registered `<= 240 s` target (`5.10x` overrun). Exact per-arm runtime forensics explain the entire overrun:
- `target4_barrier_local_ref` ($N = 36$, `8` runs, all `{4: 36}`): mean `42.8 s` (`26.2–69.9 s`).
- `unified_wedge_local_2d` with `|M| == 0` (`8` runs, mostly 4-regular): mean `108.5 s` (`56.2–183.6 s`).
- `unified_wedge_local_2d` with `|M| > 0` (`8` runs, all containing `3–8` degree-5 vertices): mean **`282.2 s`** (`225.5–363.3 s`, peaking at `363.3 s` on `N48_s2` with `|M| = 4` and `8` degree-5 vertices), because every edge touching a degree-5 vertex bypasses the fast degree-4 curvature lookup and falls back to the general integer MCF solver.
- `unified_wedge_local_ctrl` (`16` runs, spinless with frequent degree fluctuations and `~30,000` accepted moves/run): mean **`215.6 s`** (`170.6–284.1 s`).
- Total CPU-seconds summed across all `40` runs was `6,918.0 s` (`6918 / 6 = 1153 s`, plus scheduling tail and concurrent host CPU load yielding `1223.23 s`).

---

## 5. Final Binding Rulings & Evidence Ledger Summary

| Item | Binding Audit Verdict | Ledger Impact |
|---|---|---|
| **Proposed Theorem #22** (`barrier_free_wedge_local_dynamics_theorem.md` + Lean 4.37.1 core) | **`ACCEPT WITH MINOR EXPOSITIONAL PATCHES`** (`[FORMALLY VERIFIED]` Parts 1–2 Lean 4 core; `[DERIVED]` upon applying mandatory `N >= 4 -> N >= 6` fix in Part 3 and Part 1 curvature-channel qualifier) | **`proved_theorems: 21 -> 22`** (upon merge with patches) |
| **`H094a`** (Unified zero-target-4 + strictly local 2D emergence) | **`REFUTED`** (`H094a.1` & `H094a.3` PASS; `H094a.2` missed $N = 36$ crystals `3/10` vs `>= 5/10` due to `4/10` `|M| = 2` freeze-outs) | No upgrade |
| **`H094b`** (Causal spin necessity under unified wedge-local law) | **`REFUTED`** (`0/16` ctrl PASS, pooled bip `p = 1.53e-5` PASS; $N = 36$ paired crystals `3` vs `0`, `p = 0.125 >= 0.05` FAIL) | No upgrade |
| **`H094c`** (Head-to-head local barrier elimination) | **`OBSERVED`** (`8/8` vs `1/8` bip, `p = 0.0078125 < 0.01`; mean `frust = 0.00` vs `1.75`; `|J|`-scale vs functional-form confounding explicitly noted) | No upgrade |
| **Evidence Ledger (`SPACE`, `LOCALITY`, Total)** | **UNCHANGED / HELD** | **`SPACE = 3/4`**, **`LOCALITY = 2/4`**, **Total `14/28`** |
| **Non-Retroactive Follow-Up Action Items** | (1) Apply the 2 mandatory patches (`N >= 4 -> N >= 6` in Part 3; curvature-channel scope qualifier in Part 1) and 1 minor note to `barrier_free_wedge_local_dynamics_theorem.md` at merge; (2) To isolate wedge vs target-4 functional form without $|J|$-scale confounding, pair at matched $|J|$ (or matched $\alpha$ scaling); (3) To overcome zero-Wolff $|M| > 0$ freeze-out at large $|J|$, test gentler Phase 0 cooling or smaller $\alpha$ (e.g., $\alpha = 1.0, |J| = 7.0$); (4) Implement fast bipartite mixed-degree curvature evaluation (Theorem 19 Part 1) to eliminate the `5.10x` degree-5 MCF runtime bottleneck. | Do not mutate archived `EXP-064` data |
